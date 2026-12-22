from pathlib import Path

from coverage_support import InstrumentedLuaRuntime as LuaRuntime

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "scripts/mods/BetterInventory"


def main():
    # Nexus request (5zY7rqRfzm5hwgRYh): Name A-Z / Z-A follow custom names.
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute('''
        package.preload["scripts/utilities/items"] = function()
            return {
                display_name = function(item) return item.native_name end,
                is_item_id_favorited = function() return false end,
            }
        end
        get_mod = function() return {} end
    ''')
    path = RUNTIME / "BetterInventory_feature_sorting.lua"
    lua.globals().Sorting = lua.execute(path.read_text(encoding="utf-8"), name=str(path))
    lua.execute('''
        local function entry(gear_id, native_name)
            return {item = {gear_id = gear_id, native_name = native_name}}
        end
        local custom = {
            ["axe"] = {name = "Zulu"},
            ["blade"] = {name = "Alpha\\nOne"},
            ["colour-only"] = {name_color = {255, 1, 2, 3}},
        }
        settings = {}
        local mod = {get = function(_, key) return settings[key] end}
        Sorting.set_item_customization_provider({get = function(_, gear_id) return custom[gear_id] end})

        local native_name_sort = function(left, right)
            return left.item.native_name < right.item.native_name
        end
        local function manager()
            return Sorting.new_comparator_manager({
                begin_view_session = function() end,
                contracts = {
                    safe_call = function(callback, ...) return true, callback(...) end,
                    safe_method = function() return false, nil end,
                },
                is_armoury_sort_view = function() return false end,
                is_sortable_view = function() return true end,
                name_sort_order = function(option) return option.order end,
                perfect_roll_dump_stat_value = function() return nil end,
                register_view_session_cleanup = function() end,
            })
        end
        local function sorted(order)
            local view = {__class_name = "InventoryWeaponsView", _sort_options = {{order = order, sort_function = native_name_sort}}}
            local comparators = manager()
            comparators.configure(mod, view)
            local layout = {
                entry("axe", "Axe"), entry("blade", "Blade"),
                entry("colour-only", "Maul"), entry("plain", "Club"),
            }
            table.sort(layout, view._sort_options[1].sort_function)
            local ids = {}
            for i = 1, #layout do ids[i] = layout[i].item.gear_id end
            comparators.restore(view)
            assert(view._better_inventory_sort_name_cache == nil)
            return table.concat(ids, ",")
        end

        -- Shown names: AlphaOne, Club, Maul, Zulu (newline stripped like native).
        assert(sorted("asc") == "blade,plain,colour-only,axe", sorted("asc"))
        assert(sorted("desc") == "axe,colour-only,plain,blade", sorted("desc"))
        -- Non-name options keep the native comparator (native names).
        assert(sorted(nil) == "axe,blade,plain,colour-only", sorted(nil))
        -- Disabling custom names reverts Name sorts to native names.
        settings.enable_custom_item_name_and_colors = false
        assert(sorted("asc") == "axe,blade,plain,colour-only", sorted("asc"))
        settings.enable_custom_item_name_and_colors = nil

        -- A rename while the view stays configured reaches the next sort.
        local view = {__class_name = "InventoryWeaponsView", _sort_options = {{order = "asc", sort_function = native_name_sort}}}
        manager().configure(mod, view)
        local layout = {entry("axe", "Axe"), entry("plain", "Club")}
        table.sort(layout, view._sort_options[1].sort_function)
        assert(layout[1].item.gear_id == "plain")
        custom["axe"] = {name = "Able"}
        Sorting.invalidate_custom_names()
        table.sort(layout, view._sort_options[1].sort_function)
        assert(layout[1].item.gear_id == "axe")
        -- A Name It "sub" name is the subtitle; the title (native name) is sorted.
        custom["axe"] = {name = "Zed", name_target = "sub"}
        Sorting.invalidate_custom_names()
        table.sort(layout, view._sort_options[1].sort_function)
        assert(layout[1].item.gear_id == "axe")
        assert(Sorting.custom_name(mod, {gear_id = "axe"}) == nil)
        -- Curio cards title any custom name, "sub" included, so their sort follows it.
        local curio = {gear_id = "curio", native_name = "Blessed Curio", item_type = "GADGET"}
        custom["curio"] = {name = "Zeta", name_target = "sub"}
        assert(Sorting.custom_name(mod, curio) == "Zeta")
        local curio_layout = {{item = curio}, entry("plain", "Club")}
        table.sort(curio_layout, view._sort_options[1].sort_function)
        assert(curio_layout[1].item.gear_id == "plain", "Curio sub name sorted by native name")

        -- ItemSorting's own Name options (new/equipped/MyFavorites groups inside
        -- an opaque closure) keep their comparator; custom names are not applied.
        local item_sorting_name = function(left, right)
            return left.item.native_name > right.item.native_name
        end
        Sorting.set_integration({
            is_enabled = function() return true end,
            io_dofile = function()
                return {customized_vanilla_methods = {inventory = {{id = "name_asc", sort_function = item_sorting_name}}}}
            end,
        })
        local item_sorting_view = {__class_name = "InventoryWeaponsView", _sort_options = {{order = "asc", sort_function = item_sorting_name}}}
        manager().configure(mod, item_sorting_view)
        local item_sorting_layout = {entry("axe", "Axe"), entry("plain", "Club")}
        table.sort(item_sorting_layout, item_sorting_view._sort_options[1].sort_function)
        assert(item_sorting_layout[1].item.gear_id == "plain")
        -- With ItemSorting on, a comparator outside BI's definitions copy (native
        -- or another mod's) still follows custom names.
        assert(Sorting.is_item_sorting_comparator(item_sorting_name) == true)
        assert(Sorting.is_item_sorting_comparator(native_name_sort) == false)
        custom["axe"] = {name = "Zulu"}
        Sorting.invalidate_custom_names()
        local function first_by_name(sort_function)
            local other_view = {__class_name = "InventoryWeaponsView", _sort_options = {{order = "asc", sort_function = sort_function}}}
            manager().configure(mod, other_view)
            local other_layout = {entry("axe", "Axe"), entry("plain", "Club")}
            table.sort(other_layout, other_view._sort_options[1].sort_function)
            return other_layout[1].item.gear_id
        end
        assert(first_by_name(native_name_sort) == "plain", "non-ItemSorting comparator lost custom names")
        -- No definitions copy: every comparator may be ItemSorting's, so none gets custom names.
        Sorting.set_integration({is_enabled = function() return true end})
        assert(Sorting.definitions() == nil)
        assert(Sorting.is_item_sorting_comparator(native_name_sort) == true)
        assert(first_by_name(native_name_sort) == "axe")
        -- ItemSorting disabled: nothing is treated as its comparator.
        Sorting.set_integration({is_enabled = function() return false end})
        assert(Sorting.is_item_sorting_comparator(native_name_sort) == false)
        assert(first_by_name(native_name_sort) == "plain")
        Sorting.set_integration(nil)

        -- A custom name equal to another item's native name ties; the native
        -- comparator breaks the tie whatever the input order.
        custom["axe"] = {name = "Club"}
        Sorting.invalidate_custom_names()
        for _, layout in ipairs({{entry("axe", "Axe"), entry("plain", "Club")}, {entry("plain", "Club"), entry("axe", "Axe")}}) do
            table.sort(layout, view._sort_options[1].sort_function)
            assert(layout[1].item.gear_id == "axe" and layout[2].item.gear_id == "plain")
        end

        -- Randomized: ties, priorities and custom names must form a valid strict
        -- weak order (no "invalid order function") and sort to one order.
        math.clamp = math.clamp or function(value, low, high) return math.max(low, math.min(high, value)) end
        math.randomseed(4040)
        local names = {"Axe", "Blade", "Club", "Maul", "Zulu"}
        local entries = {}
        for i = 1, 80 do
            local id = string.format("g%02d", i)
            local roll = math.random(4)
            custom[id] = roll == 1 and {name = names[math.random(#names)]} or roll == 2 and {name = names[math.random(#names)], name_target = "sub"} or nil
            entries[i] = {item = {gear_id = id, native_name = names[math.random(#names)], dump = math.random(3) == 1 and (59 + math.random(4)) or nil}}
        end
        Sorting.invalidate_custom_names()
        local tie_broken_sort = function(left, right)
            if left.item.native_name ~= right.item.native_name then
                return left.item.native_name < right.item.native_name
            end
            return left.item.gear_id < right.item.gear_id
        end
        local reference
        for _, order in ipairs({"asc", "desc"}) do
            for run = 1, 8 do
                local random_view = {__class_name = "InventoryWeaponsView", _sort_options = {{order = order, sort_function = tie_broken_sort}}}
                local random_manager = Sorting.new_comparator_manager({
                    begin_view_session = function() end,
                    contracts = {
                        safe_call = function(callback, ...) return true, callback(...) end,
                        safe_method = function() return false, nil end,
                    },
                    is_armoury_sort_view = function() return false end,
                    is_sortable_view = function() return true end,
                    name_sort_order = function(option) return option.order end,
                    perfect_roll_dump_stat_value = function(item) return item.dump end,
                    register_view_session_cleanup = function() end,
                })
                random_manager.configure(mod, random_view)
                local compare = random_view._sort_options[1].sort_function
                local layout = {}
                for i = 1, #entries do layout[i] = entries[i] end
                for i = #layout, 2, -1 do
                    local j = math.random(i)
                    layout[i], layout[j] = layout[j], layout[i]
                end
                table.sort(layout, compare)
                for i = 1, #layout do
                    for j = i + 1, #layout do
                        assert(not compare(layout[j], layout[i]), "inconsistent order at " .. i .. "/" .. j)
                    end
                end
                local ids = {}
                for i = 1, #layout do ids[i] = layout[i].item.gear_id end
                ids = table.concat(ids, ",")
                if run == 1 then reference = ids end
                assert(ids == reference, "shuffled input sorted differently")
                random_manager.restore(random_view)
            end
        end
    ''')

    # A rename must re-sort open views even with Equipment Text Search off
    # (search's reorder path was the only one that re-sorted).
    bootstrap = (RUNTIME / "BetterInventory.lua").read_text(encoding="utf-8")
    start = bootstrap.index('if type(ItemCustomization.set_change_listener) == "function" then')
    stop = bootstrap.index("AccountMutationGuard.configure(", start)
    lua.execute(
        '''
        local source = ...
        local listener, requested, invalidated = nil, {}, 0
        local view_a, view_b = {}, {}
        local env = setmetatable({
            ItemCustomization = {set_change_listener = function(callback) listener = callback end},
            Layout = {},
            Features = {
                _sorting = {invalidate_custom_names = function() invalidated = invalidated + 1 end},
                -- Text Search off: the search facade reorders nothing.
                search_settings_changed = function() return 0 end,
                _registered_sort_views = {[view_a] = true, [view_b] = true},
                request_inventory_resort = function(view) requested[#requested + 1] = view end,
            },
        }, {__index = _G})
        local chunk = (loadstring or load)(source, "=change_listener", "t", env)
        if setfenv then setfenv(chunk, env) end
        chunk()
        listener("axe")
        assert(invalidated == 1)
        assert(#requested == 2, "resorts requested " .. #requested)
        ''',
        bootstrap[start:stop],
    )
    # Nexus request (L10nheart): equipped and favorited items are kept on top independently.
    lua.execute('''
        package.loaded["scripts/utilities/items"].is_item_id_favorited = function(gear_id) return gear_id == "fav" or gear_id == "both" end
        settings = {}
        local split_mod = {get = function(_, key) return settings[key] end}
        local function order(equipped, favorites)
            settings.prioritize_equipped_favorites, settings.prioritize_favorites = equipped, favorites
            local view = {__class_name = "InventoryWeaponsView", _sort_options = {{sort_function = function(left, right) return left.item.gear_id < right.item.gear_id end}}}
            local split_manager = Sorting.new_comparator_manager({
                begin_view_session = function() end,
                contracts = {
                    safe_call = function(callback, ...) return true, callback(...) end,
                    safe_method = function(_, _, item) return true, item.gear_id == "worn" or item.gear_id == "both" end,
                },
                is_armoury_sort_view = function() return false end,
                is_sortable_view = function() return true end,
                perfect_roll_dump_stat_value = function() return nil end,
                register_view_session_cleanup = function() end,
            })
            split_manager.configure(split_mod, view)
            local layout = {}
            for _, id in ipairs({"aaa", "fav", "worn", "both"}) do
                layout[#layout + 1] = {item = {gear_id = id, slots = {"slot_primary"}}}
            end
            table.sort(layout, view._sort_options[1].sort_function)
            local ids = {}
            for i = 1, #layout do ids[i] = layout[i].item.gear_id end
            return table.concat(ids, ",")
        end
        assert(order(nil, nil) == "both,worn,fav,aaa", order(nil, nil))
        assert(order(true, false) == "both,worn,aaa,fav", order(true, false))
        assert(order(false, true) == "both,fav,aaa,worn", order(false, true))
        assert(order(false, false) == "aaa,both,fav,worn", order(false, false))

        -- Text Search configures Hadron, Melk and Brunt too. They get its rank partition,
        -- but not the equipped and favorite order (Nexus audit, 4.0.0).
        settings.prioritize_equipped_favorites, settings.prioritize_favorites = nil, nil
        for _, class_name in ipairs({"CraftingMechanicusModifyView", "MarksVendorView", "CreditsGoodsVendorView"}) do
            local view = {__class_name = class_name, _sort_options = {{sort_function = function(left, right) return left.item.gear_id < right.item.gear_id end}}}
            local search_manager = Sorting.new_comparator_manager({
                begin_view_session = function() end,
                contracts = {
                    safe_call = function(callback, ...) return true, callback(...) end,
                    safe_method = function(_, _, item) return true, item.gear_id == "worn" or item.gear_id == "both" end,
                },
                is_armoury_sort_view = function() return false end,
                is_sortable_view = function() return true end,
                perfect_roll_dump_stat_value = function() return 60 end,
                register_view_session_cleanup = function() end,
                search_rank = function(_, entry) return entry.item.gear_id == "worn" and 1 or 0 end,
            })
            search_manager.configure(split_mod, view)
            local function sorted_ids()
                local layout = {}
                for _, id in ipairs({"worn", "fav", "both", "aaa"}) do
                    layout[#layout + 1] = {item = {gear_id = id, slots = {"slot_primary"}}}
                end
                table.sort(layout, view._sort_options[1].sort_function)
                local ids = {}
                for i = 1, #layout do ids[i] = layout[i].item.gear_id end
                return table.concat(ids, ",")
            end
            assert(sorted_ids() == "aaa,both,fav,worn", class_name .. " " .. sorted_ids())
            assert(view._better_inventory_search_ranked_sort == nil)
            view._better_inventory_search_rank_active = true
            assert(sorted_ids() == "worn,aaa,both,fav", class_name .. " " .. sorted_ids())
            -- Search reads its tie-break order elsewhere once a sort was ranked.
            assert(view._better_inventory_search_ranked_sort == true)
        end

        -- Custom-named Curios sort by the name their card shows at Hadron too
        -- (Nexus: entropy8at; lost in 4.0.0).
        for _, class_name in ipairs({"InventoryWeaponsView", "CraftingMechanicusModifyView"}) do
            for _, direction in ipairs({"asc", "desc"}) do
                local names = {guardian = "Guardian", reliquary = "Reliquary", aquila = "Aquila"}
                local items = require("scripts/utilities/items")
                local native_display_name = items.display_name
                items.display_name = function(item) return names[item.gear_id] end
                Sorting.set_item_customization_provider({get = function(_, gear_id) return gear_id == "reliquary" and {name = "Alpha"} or nil end})
                local view = {__class_name = class_name, _sort_options = {{sort_function = function(left, right)
                    local a, b = names[left.item.gear_id], names[right.item.gear_id]
                    if direction == "desc" then return a > b end
                    return a < b
                end}}}
                Sorting.new_comparator_manager({
                    begin_view_session = function() end,
                    contracts = {
                        safe_call = function(callback, ...) return true, callback(...) end,
                        safe_method = function() return true, false end,
                    },
                    is_armoury_sort_view = function() return false end,
                    is_sortable_view = function() return true end,
                    name_sort_order = function() return direction end,
                    perfect_roll_dump_stat_value = function() return nil end,
                    register_view_session_cleanup = function() end,
                }).configure(split_mod, view)
                local layout = {}
                for _, id in ipairs({"guardian", "reliquary", "aquila"}) do
                    layout[#layout + 1] = {item = {gear_id = id, item_type = "GADGET"}}
                end
                table.sort(layout, view._sort_options[1].sort_function)
                local sorted = layout[1].item.gear_id .. "," .. layout[2].item.gear_id .. "," .. layout[3].item.gear_id
                items.display_name = native_display_name
                assert(sorted == (direction == "asc" and "reliquary,aquila,guardian" or "guardian,aquila,reliquary"), class_name .. " " .. direction .. " " .. sorted)
            end
        end
    ''')

    print("Custom-name sort checks passed.")


if __name__ == "__main__":
    main()
