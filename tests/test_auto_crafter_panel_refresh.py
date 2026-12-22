"""Auto Crafter panel: Ctrl+V edge, layout signature and per-frame refresh caches."""

from coverage_support import InstrumentedLuaRuntime as LuaRuntime

from auto_crafter_test_support import load_panel


def main() -> None:
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.globals().PanelModule = load_panel(lua)

    # Ctrl+V: a V tap shorter than the 0.1 s input poll interval still pastes,
    # exactly once per press, and button indices are resolved once.
    lua.execute(
        r'''
        local held, pressed, index_calls = {}, {}, 0
        local names = {["v"] = 1, ["left ctrl"] = 2, ["right ctrl"] = 3}
        Keyboard = {
            button_index = function(name) index_calls = index_calls + 1 return names[name] end,
            button = function(index) return held[index] and 1 or 0 end,
            pressed = function(index) return pressed[index] == true end,
        }
        local pastes, typing = 0, false
        local panel = PanelModule.new({
            is_typing = function() return typing end,
            games_lantern_paste = function() pastes = pastes + 1 return true end,
            games_lantern_queue_snapshot = function() return {queue_id = "q", state = "empty", jobs = {}, job_count = 0} end,
            games_lantern_import_snapshot = function() return {state = "idle"} end,
        })
        panel._panel = {}
        panel._view = {}
        panel.render = function() return true end
        panel._update_pivot = function() return true end
        local frame = 1 / 60
        for _ = 1, 10 do panel:update(frame) end
        held[2] = true
        panel:update(frame)
        held[1] = true
        panel:update(frame)
        held[1] = nil
        for _ = 1, 3 do panel:update(frame) end
        assert(pastes == 1, "short V tap pasted " .. pastes .. " times")
        held[1] = true
        for _ = 1, 30 do panel:update(frame) end
        assert(pastes == 2, "held V pasted " .. pastes .. " times")
        held[1] = nil
        panel:update(frame)
        -- Pressed and released inside one frame: only Keyboard.pressed sees it.
        pressed[1] = true
        panel:update(frame)
        pressed[1] = nil
        panel:update(frame)
        assert(pastes == 3, "sub-frame tap pasted " .. pastes .. " times")
        held[2] = nil
        held[1] = true
        panel:update(frame)
        assert(pastes == 3, "V without Ctrl pasted")
        held[1] = nil
        -- Ctrl+V into the search box pastes there, not into the import queue.
        typing = true
        held[2] = true
        panel:update(frame)
        held[1] = true
        for _ = 1, 10 do panel:update(frame) end
        typing = false
        for _ = 1, 10 do panel:update(frame) end
        assert(pastes == 3, "Ctrl+V while typing started an import")
        held[1], held[2] = nil, nil
        panel:update(frame)
        assert(index_calls <= 7, "button indices resolved " .. index_calls .. " times")
        Keyboard = nil
        '''
    )

    # Layout signature: an identical rebuilt plan does not rebuild the rows,
    # anything a row captures at build time does.
    lua.execute(
        r'''
        local settings = {values = {}, get = function(self, key) return self.values[key] end, set = function(self, key, value) self.values[key] = value return true end}
        local panel = PanelModule.new({settings = settings})
        local queued = 0
        local queue_layout = panel._queue_layout
        panel._queue_layout = function(self, ...) queued = queued + 1 return queue_layout(self, ...) end
        local catalog = {available = true, parent_pattern = "p", perks = {}, blessings = {}}
        local function state(overrides, data)
            local plan = {
                trait_catalog = catalog,
                dump_target = 60,
                custom_stats_enabled = false,
                dump_stat_candidates = {{name = "damage_stat", display_name_key = "loc_damage"}},
                wallet = {credits = 100},
            }
            for key, value in pairs(overrides or {}) do plan[key] = value end
            return {phase = "idle", plan = plan, data = data or {store = {offer_count = 3}, gear = {item_count = 10}}}
        end
        local function sync(s) queued = 0 panel:sync_controller_snapshot(s) return queued end
        assert(sync(state()) == 1, "first plan must lay out")
        assert(sync(state()) == 0, "identical rebuilt plan re-laid out the panel")
        assert(sync(state({wallet = {credits = 5}})) == 0, "refresh-only field re-laid out the panel")
        assert(sync(state({dump_target = 70})) == 1, "dump target change ignored")
        assert(sync(state({dump_target = 70})) == 0)
        assert(sync(state({dump_target = 70, dump_stat_candidates = {{name = "mobility_stat"}}})) == 1, "candidate change ignored")
        assert(sync(state({dump_target = 70, dump_stat_candidates = {{name = "mobility_stat"}}}, {store = {offer_count = 3}, gear = {item_count = 11}})) == 0, "a purchase re-laid out the whole panel")
        local gear_row
        for _, entry in ipairs(panel:_entries(panel._snapshot)) do
            if string.find(tostring(entry.initial_content.detail), "11", 1, true) and entry.refresh then gear_row = entry end
        end
        assert(gear_row, "the gear row must show the count")
        panel._snapshot.gear.item_count = 12
        local gear_widget = {content = {}}
        gear_row.refresh(gear_widget)
        assert(string.find(gear_widget.content.detail, "12", 1, true), "the gear count must refresh in place")
        queued = 0
        panel:set_phase("purchase_inflight")
        for _ = 1, 5 do panel:set_phase("purchase_inflight") end
        assert(queued == 1, "an unchanged phase re-laid out the panel")
        catalog = {available = true, parent_pattern = "p", perks = {}, blessings = {}}
        assert(sync(state({dump_target = 70, dump_stat_candidates = {{name = "mobility_stat"}}}, {store = {offer_count = 3}, gear = {item_count = 11}})) == 1, "new trait catalog ignored")
        settings.values.auto_crafter_cap_by_max_purchases = true
        assert(sync(state({dump_target = 70, dump_stat_candidates = {{name = "mobility_stat"}}}, {store = {offer_count = 3}, gear = {item_count = 11}})) == 1, "row-set setting change ignored")
        local same = panel._plan
        assert(sync({phase = "idle", plan = same, data = panel._snapshot}) == 0)
        panel:detach()
        panel._view = nil
        assert(sync(state()) == 1, "reattached panel must lay out again")
        '''
    )

    # display_stat_name is memoized; an unresolved localization key is not pinned.
    lua.execute(
        r'''
        local localize_calls, ready = 0, false
        Localize = function(key)
            localize_calls = localize_calls + 1
            if key == "loc_late" and not ready then return key end
            return "L:" .. key
        end
        local panel = PanelModule.new({})
        panel._plan = {dump_stat_candidates = {
            {name = "a_stat", display_name_key = "loc_a"}, {name = "b_stat", display_name_key = "loc_b"},
            {name = "c_stat", display_name_key = "loc_c"}, {name = "d_stat", display_name_key = "loc_d"},
            {name = "e_stat", display_name_key = "loc_late"},
        }}
        local labels = panel:_custom_stat_labels()
        assert(labels[1] == "L:loc_a" and labels[5] == "E", tostring(labels[5]))
        local after_first = localize_calls
        for _ = 1, 50 do panel:_custom_stat_labels() end
        assert(localize_calls - after_first == 50, "resolved labels re-localized: " .. (localize_calls - after_first))
        ready = true
        assert(panel:_custom_stat_labels()[5] == "L:loc_late")
        local settled = localize_calls
        for _ = 1, 50 do panel:_custom_stat_labels() end
        assert(localize_calls == settled, "labels re-localized after resolving")
        Localize = nil
        '''
    )

    # Trait grid: static labels/icons are written once per options table, the
    # selected indices follow the settings every refresh.
    lua.execute(
        r'''
        local settings = {values = {auto_crafter_perk_1_target = "a", auto_crafter_perk_2_target = "keep"}, get = function(self, key) return self.values[key] end, set = function(self, key, value) self.values[key] = value return true end}
        local panel = PanelModule.new({settings = settings})
        local options = {{value = "a", label = "A", icon = "icon_a"}, {value = "b", label = "B"}}
        local entry = panel:_entry("", "", {variant = "trait_grid", trait_options = options, target_1_setting = "auto_crafter_perk_1_target", target_2_setting = "auto_crafter_perk_2_target"})
        local writes = 0
        local store = {}
        local content = setmetatable({}, {__index = store, __newindex = function(_, key, value)
            if type(key) == "string" and string.find(key, "^trait_label_") then writes = writes + 1 end
            store[key] = value
        end})
        local widget = {content = content, style = {trait_icon_1 = {material_values = {}}}}
        entry.refresh(widget)
        assert(content.trait_label_1 == "A" and content.trait_icon_1 == "icon_a")
        assert(widget.style.trait_icon_1.material_values.icon == "icon_a")
        assert(content.trait_target_1_index == 1 and content.trait_target_2_index == 0)
        local first_writes = writes
        settings.values.auto_crafter_perk_2_target = "b"
        for _ = 1, 20 do entry.refresh(widget) end
        assert(writes == first_writes, "static trait labels rewritten every frame")
        assert(content.trait_target_2_index == 2, "selection did not follow the setting")
        '''
    )

    # UIWidget.create_definition seeds unset text values with "placeholder_text",
    # so the custom-stat total label must not be gated on nil.
    lua.execute(
        r'''
        local panel = PanelModule.new({})
        local widget = {content = {custom_stat_total_label = "placeholder_text"}, style = {}}
        panel:_refresh_custom_stat_widget(widget)
        local label = widget.content.custom_stat_total_label
        assert(label ~= "placeholder_text", "custom-stat total label kept UIWidget's placeholder")
        widget.content.custom_stat_total_label = "changed elsewhere"
        panel:_refresh_custom_stat_widget(widget)
        assert(widget.content.custom_stat_total_label == "changed elsewhere", "label re-localized every frame")
        '''
    )

    print("Auto Crafter panel refresh tests passed.")


if __name__ == "__main__":
    main()
