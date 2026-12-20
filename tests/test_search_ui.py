from pathlib import Path

from coverage_support import InstrumentedLuaRuntime as LuaRuntime


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = (
    PROJECT_ROOT / "scripts" / "mods" / "BetterInventory" / "BetterInventory_search_ui.lua"
)


def main() -> None:
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute(
        r'''
        function clone_table(source)
            local copy = {}
            for key, value in pairs(source or {}) do
                copy[key] = type(value) == "table" and clone_table(value) or value
            end
            return copy
        end
        table.clone = clone_table
        Utf8 = {
            string_length = function(value)
                local _, length = string.gsub(value or "", "[^\128-\193]", "")
                return length
            end,
        }
        Managers = {
            ui = {using_cursor_navigation = function() return not controller_active end},
        }
        ui_widget = {
            create_definition = function(passes, scenegraph_id, initial)
                local content = clone_table(initial or {})
                content.hotspot = content.hotspot or {}
                return {content = content, passes = passes, scenegraph_id = scenegraph_id, style = {}}
            end,
        }
        input_templates = {simple_input_field = {}}
        function require(path)
            if path == "scripts/managers/ui/ui_widget" then return ui_widget end
            if path == "scripts/ui/pass_templates/text_input_pass_templates" then return input_templates end
            error(path)
        end
        settings = {
            enable_inventory_search = true,
            enable_inventory_search_brunt = false,
            enable_inventory_search_melk = true,
            inventory_search_inventory_top_padding = 14,
            inventory_search_inventory_bottom_padding = 46,
            inventory_search_armoury_top_padding = 22,
            inventory_search_armoury_bottom_padding = 34,
            inventory_search_hadron_top_padding = 34,
            inventory_search_hadron_bottom_padding = 50,
            inventory_search_melk_limited_top_padding = -40,
            inventory_search_melk_limited_bottom_padding = 40,
            inventory_search_melk_multi_top_padding = -40,
            inventory_search_melk_multi_bottom_padding = 45,
            inventory_search_focus_keybind = "off",
        }
        test_mod = {
            get = function(_, id) return settings[id] end,
            localize = function(_, id) return "loc:" .. id end,
        }
        last_query = nil
        last_time = nil
        set_calls = 0
        release_calls = 0
        features = {
            search_query = function() return "remembered" end,
            search_set_query = function(_, query, time)
                set_calls = set_calls + 1
                last_query = query
                last_time = time
                return query ~= "invalid", query == "invalid" and "bad" or nil
            end,
            search_release = function()
                release_calls = release_calls + 1
                return true
            end,
        }
        input_service = {
            actions = {
                back = false,
                confirm_pressed = false,
                focus_action = false,
                navigate_down_continuous = false,
                navigate_up_continuous = false,
            },
            has = function(self, action) return self.actions[action] ~= nil end,
            get = function(self, action)
                assert(self:has(action), "attempted to read an unavailable input action: " .. tostring(action))
                return self.actions[action] == true
            end,
        }
        keyboard_escape = false
        Keyboard = {
            button_index = function(name)
                assert(name == "escape")
                return 27
            end,
            pressed = function(index)
                assert(index == 27)
                return keyboard_escape
            end,
        }
        mouse_left = false
        Mouse = {
            button_id = function(name)
                assert(name == "left")
                return 1
            end,
            pressed = function(index)
                assert(index == 1)
                return mouse_left
            end,
        }
        ''',
    )
    search_ui = lua.execute(MODULE_PATH.read_text(encoding="utf-8"), name=str(MODULE_PATH))
    lua.globals().SearchUIUnderTest = search_ui

    definitions = lua.table_from(
        {
            "grid_settings": lua.table_from({"title_height": 108}),
            "scenegraph_definition": lua.table_from(
                {
                    "native": lua.table_from({}),
                    "item_grid_pivot": lua.table_from({}),
                }
            ),
            "widget_definitions": lua.table_from({"native": lua.table_from({})}),
        }
    )
    view = lua.table_from({"__class_name": "InventoryWeaponsView"})
    decorated = search_ui.decorate_definitions(definitions, view, lua.globals().test_mod)
    assert decorated is not definitions
    assert definitions.grid_settings.title_height == 108
    assert definitions.grid_settings.top_padding is None
    assert decorated.grid_settings.title_height == 108
    assert decorated.grid_settings.top_padding == 46
    assert decorated.grid_settings.better_inventory_search_clip_pivot_y == 158
    assert decorated.scenegraph_definition.better_inventory_search_input.position[2] == 122
    assert decorated.scenegraph_definition.better_inventory_search_input.size[1] == 568
    assert decorated.scenegraph_definition.better_inventory_search_filters is None
    assert decorated.widget_definitions.better_inventory_search_clear is None
    lua.globals().decorated_once = decorated
    lua.globals().decorated_twice = search_ui.decorate_definitions(
        decorated, view, lua.globals().test_mod
    )
    assert lua.execute("return decorated_once == decorated_twice") is True
    # P19: one deep clone per decoration; the sub-tables stay private to the
    # decorated copy (source definitions untouched, missing ones created).
    lua.globals().clone_probe_definitions = lua.table_from(
        {
            "grid_settings": lua.table_from({"title_height": 108}),
            "scenegraph_definition": lua.table_from({"item_grid_pivot": lua.table_from({})}),
            "widget_definitions": lua.table_from({"native": lua.table_from({})}),
        }
    )
    lua.globals().clone_probe_view = view
    lua.execute(
        '''
        local real_clone, clone_calls = table.clone, 0
        table.clone = function(...) clone_calls = clone_calls + 1 return real_clone(...) end
        local probed = SearchUIUnderTest.decorate_definitions(clone_probe_definitions, clone_probe_view, test_mod)
        table.clone = real_clone
        assert(clone_calls == 1, "deep clones per decoration: " .. clone_calls)
        assert(probed.grid_settings ~= clone_probe_definitions.grid_settings and probed.grid_settings.top_padding ~= nil)
        assert(probed.scenegraph_definition ~= clone_probe_definitions.scenegraph_definition)
        assert(probed.widget_definitions ~= clone_probe_definitions.widget_definitions and probed.widget_definitions.native ~= clone_probe_definitions.widget_definitions.native)
        assert(clone_probe_definitions.grid_settings.top_padding == nil and clone_probe_definitions.scenegraph_definition.better_inventory_search_input == nil)
        local sparse = SearchUIUnderTest.decorate_definitions({scenegraph_definition = {item_grid_pivot = {}}}, clone_probe_view, test_mod)
        assert(type(sparse.grid_settings) == "table" and type(sparse.widget_definitions) == "table")
        '''
    )

    # A single search row extends native content padding without moving native
    # title geometry. Armoury Requisition and Multi-Operative Supply share the
    # CreditsVendorView route and receive additional tab/header clearance.
    crafting_definitions = lua.table_from(
        {
            "grid_settings": lua.table_from({"title_height": 80}),
            "scenegraph_definition": lua.table_from({"item_grid_pivot": lua.table_from({})}),
            "widget_definitions": lua.table_from({}),
        }
    )
    crafting = search_ui.decorate_definitions(
        crafting_definitions,
        lua.table_from({"__class_name": "CraftingMechanicusModifyView"}),
        lua.globals().test_mod,
    )
    assert crafting.grid_settings.title_height == 80
    assert crafting.grid_settings.top_padding == 50
    assert crafting.grid_settings.better_inventory_search_clip_pivot_y == 70
    assert crafting.scenegraph_definition.better_inventory_search_input.position[2] == 34

    vendor_definitions = lua.table_from(
        {
            "grid_settings": lua.table_from({"title_height": 0, "top_padding": 80}),
            "scenegraph_definition": lua.table_from({"item_grid_pivot": lua.table_from({})}),
            "widget_definitions": lua.table_from({}),
        }
    )
    vendor = search_ui.decorate_definitions(
        vendor_definitions,
        lua.table_from({"__class_name": "CreditsVendorView"}),
        lua.globals().test_mod,
    )
    assert vendor.grid_settings.title_height == 0
    assert vendor.grid_settings.top_padding == 114
    assert vendor.grid_settings.better_inventory_search_clip_pivot_y == 138
    assert vendor.scenegraph_definition.better_inventory_search_input.position[2] == 102

    brunt_view_disabled = lua.table_from({"__class_name": "CreditsGoodsVendorView"})
    general_vendor_disabled = search_ui.decorate_definitions(
        vendor_definitions,
        brunt_view_disabled,
        lua.globals().test_mod,
    )
    lua.globals().vendor_definitions = vendor_definitions
    lua.globals().general_vendor_disabled = general_vendor_disabled
    assert lua.execute("return vendor_definitions == general_vendor_disabled") is True
    assert general_vendor_disabled.widget_definitions.better_inventory_search_input is None
    assert brunt_view_disabled._better_inventory_search_ui_unavailable is True
    assert search_ui.enabled(lua.globals().test_mod, brunt_view_disabled) is False

    lua.globals().settings.enable_inventory_search_brunt = True
    brunt_view_enabled = lua.table_from({"__class_name": "CreditsGoodsVendorView"})
    general_vendor = search_ui.decorate_definitions(
        vendor_definitions,
        brunt_view_enabled,
        lua.globals().test_mod,
    )
    assert general_vendor.grid_settings.top_padding == 128
    assert general_vendor.scenegraph_definition.better_inventory_search_input.position[2] == 84
    assert search_ui.enabled(lua.globals().test_mod, brunt_view_enabled) is True
    lua.globals().settings.enable_inventory_search_brunt = False

    # Native Limited Time Acquisitions and GlobalStore Multi-Operative Supply
    # share MarksVendorView but retain independent spacing and reject unknown
    # custom Marks services.
    melk_limited_view = lua.table_from({"__class_name": "MarksVendorView"})
    melk_limited = search_ui.decorate_definitions(
        vendor_definitions,
        melk_limited_view,
        lua.globals().test_mod,
        lua.table_from({}),
    )
    assert melk_limited.grid_settings.top_padding == 120
    assert melk_limited.grid_settings.better_inventory_search_clip_pivot_y == 76
    assert melk_limited.scenegraph_definition.better_inventory_search_input.position[2] == 40

    melk_multi_view = lua.table_from({"__class_name": "MarksVendorView"})
    melk_multi = search_ui.decorate_definitions(
        vendor_definitions,
        melk_multi_view,
        lua.globals().test_mod,
        lua.table_from(
            {"optional_store_service": "get_all_characters_marks_store_custom"}
        ),
    )
    assert melk_multi.grid_settings.top_padding == 125
    assert melk_multi.grid_settings.better_inventory_search_clip_pivot_y == 76
    assert melk_multi.scenegraph_definition.better_inventory_search_input.position[2] == 40
    assert melk_multi_view._better_inventory_search_melk_route == "multi"

    # Melk actually enters ItemGridViewBase with sparse vendor definitions;
    # the shared pivot/grid settings are merged by Darktide only after our
    # hook. The decorator must resolve that effective table itself.
    sparse_melk_definitions = lua.table_from(
        {
            "scenegraph_definition": lua.table_from({}),
            "widget_definitions": lua.table_from({"purchase_button": lua.table_from({})}),
        }
    )
    shared_item_grid_definitions = lua.table_from(
        {
            "grid_settings": lua.table_from({"title_height": 0, "top_padding": 80}),
            "scenegraph_definition": lua.table_from(
                {"item_grid_pivot": lua.table_from({})}
            ),
            "widget_definitions": lua.table_from({"native": lua.table_from({})}),
        }
    )
    sparse_melk_view = lua.table_from({"__class_name": "MarksVendorView"})
    sparse_melk = search_ui.decorate_definitions(
        sparse_melk_definitions,
        sparse_melk_view,
        lua.globals().test_mod,
        lua.table_from({}),
        shared_item_grid_definitions,
    )
    assert sparse_melk is not sparse_melk_definitions
    assert sparse_melk.grid_settings.top_padding == 120
    assert sparse_melk.scenegraph_definition.better_inventory_search_input.position[2] == 40
    assert sparse_melk.widget_definitions.purchase_button is not None
    assert sparse_melk.widget_definitions.native is not None
    assert sparse_melk_definitions.scenegraph_definition.item_grid_pivot is None
    assert shared_item_grid_definitions.widget_definitions.better_inventory_search_input is None

    mystery_view = lua.table_from({"__class_name": "MarksGoodsVendorView"})
    mystery_result = search_ui.decorate_definitions(
        vendor_definitions, mystery_view, lua.globals().test_mod
    )
    lua.globals().mystery_result = mystery_result
    lua.globals().vendor_definitions = vendor_definitions
    assert lua.execute("return mystery_result == vendor_definitions") is True
    assert search_ui.supported(mystery_view) is False

    unknown_melk_view = lua.table_from({"__class_name": "MarksVendorView"})
    unknown_melk = search_ui.decorate_definitions(
        vendor_definitions,
        unknown_melk_view,
        lua.globals().test_mod,
        lua.table_from({"optional_store_service": "unknown_marks_service"}),
    )
    lua.globals().unknown_melk = unknown_melk
    lua.globals().vendor_definitions = vendor_definitions
    assert lua.execute("return unknown_melk == vendor_definitions") is True
    assert unknown_melk_view._better_inventory_search_ui_unavailable is True

    lua.globals().settings.enable_inventory_search_melk = False
    disabled_melk_view = lua.table_from({"__class_name": "MarksVendorView"})
    disabled_melk = search_ui.decorate_definitions(
        vendor_definitions,
        disabled_melk_view,
        lua.globals().test_mod,
        lua.table_from({}),
    )
    lua.globals().disabled_melk = disabled_melk
    assert lua.execute("return disabled_melk == vendor_definitions") is True
    assert disabled_melk_view._better_inventory_search_ui_unavailable is True
    lua.globals().settings.enable_inventory_search_melk = True

    sacrifice_view = lua.table_from({"__class_name": "CraftingMechanicusBarterItemsView"})
    sacrifice = search_ui.decorate_definitions(
        definitions, sacrifice_view, lua.globals().test_mod
    )
    lua.globals().sacrifice = sacrifice
    lua.globals().definitions = definitions
    assert search_ui.supported(sacrifice_view) is False
    assert lua.execute("return sacrifice == definitions") is True
    assert lua.execute(
        "return sacrifice.scenegraph_definition.better_inventory_search_input == nil"
    ) is True

    # Inventory, Armoury, and Hadron modify use independent pixel sliders.
    lua.globals().settings.inventory_search_inventory_top_padding = 18
    lua.globals().settings.inventory_search_inventory_bottom_padding = 42
    custom_inventory = search_ui.decorate_definitions(
        definitions,
        lua.table_from({"__class_name": "InventoryWeaponsView"}),
        lua.globals().test_mod,
    )
    assert custom_inventory.grid_settings.top_padding == 42
    assert custom_inventory.grid_settings.better_inventory_search_clip_pivot_y == 162
    assert custom_inventory.scenegraph_definition.better_inventory_search_input.position[2] == 126
    lua.globals().settings.inventory_search_armoury_top_padding = 26
    lua.globals().settings.inventory_search_armoury_bottom_padding = 44
    custom_armoury = search_ui.decorate_definitions(
        vendor_definitions,
        lua.table_from({"__class_name": "CreditsVendorView"}),
        lua.globals().test_mod,
    )
    assert custom_armoury.grid_settings.top_padding == 124
    assert custom_armoury.grid_settings.better_inventory_search_clip_pivot_y == 142
    assert custom_armoury.scenegraph_definition.better_inventory_search_input.position[2] == 106

    lua.globals().settings.inventory_search_hadron_top_padding = 20
    lua.globals().settings.inventory_search_hadron_bottom_padding = 24
    custom_hadron = search_ui.decorate_definitions(
        crafting_definitions,
        lua.table_from({"__class_name": "CraftingMechanicusModifyView"}),
        lua.globals().test_mod,
    )
    assert custom_hadron.grid_settings.title_height == 80
    assert custom_hadron.grid_settings.top_padding == 24
    assert custom_hadron.grid_settings.better_inventory_search_clip_pivot_y == 56
    assert custom_hadron.scenegraph_definition.better_inventory_search_input.position[2] == 20

    lua.globals().settings.inventory_search_melk_limited_top_padding = 18
    lua.globals().settings.inventory_search_melk_limited_bottom_padding = 40
    custom_melk_limited = search_ui.decorate_definitions(
        vendor_definitions,
        lua.table_from({"__class_name": "MarksVendorView"}),
        lua.globals().test_mod,
        lua.table_from({}),
    )
    assert custom_melk_limited.grid_settings.top_padding == 120
    assert custom_melk_limited.grid_settings.better_inventory_search_clip_pivot_y == 134
    assert custom_melk_limited.scenegraph_definition.better_inventory_search_input.position[2] == 98

    lua.globals().settings.inventory_search_melk_multi_top_padding = 28
    lua.globals().settings.inventory_search_melk_multi_bottom_padding = 38
    custom_melk_multi = search_ui.decorate_definitions(
        vendor_definitions,
        lua.table_from({"__class_name": "MarksVendorView"}),
        lua.globals().test_mod,
        lua.table_from(
            {"optional_store_service": "get_all_characters_marks_store_custom"}
        ),
    )
    assert custom_melk_multi.grid_settings.top_padding == 118
    assert custom_melk_multi.grid_settings.better_inventory_search_clip_pivot_y == 144
    assert custom_melk_multi.scenegraph_definition.better_inventory_search_input.position[2] == 108

    # Melk's native shared grid already reserves a large header inset. Its two
    # top sliders uniquely allow a negative additive correction while the
    # resulting field position retains the hard scenegraph safety floor.
    lua.globals().settings.inventory_search_melk_limited_top_padding = -50
    negative_melk_limited = search_ui.decorate_definitions(
        vendor_definitions,
        lua.table_from({"__class_name": "MarksVendorView"}),
        lua.globals().test_mod,
        lua.table_from({}),
    )
    assert negative_melk_limited.scenegraph_definition.better_inventory_search_input.position[2] == 30
    assert negative_melk_limited.grid_settings.better_inventory_search_clip_pivot_y == 66

    lua.globals().settings.inventory_search_melk_multi_top_padding = -50
    negative_melk_multi = search_ui.decorate_definitions(
        vendor_definitions,
        lua.table_from({"__class_name": "MarksVendorView"}),
        lua.globals().test_mod,
        lua.table_from(
            {"optional_store_service": "get_all_characters_marks_store_custom"}
        ),
    )
    assert negative_melk_multi.scenegraph_definition.better_inventory_search_input.position[2] == 30
    assert negative_melk_multi.grid_settings.better_inventory_search_clip_pivot_y == 66

    missing_geometry = lua.table_from(
        {
            "grid_settings": lua.table_from({}),
            "scenegraph_definition": lua.table_from({}),
            "widget_definitions": lua.table_from({}),
        }
    )
    missing_view = lua.table_from({"__class_name": "InventoryWeaponsView"})
    lua.globals().missing_geometry = missing_geometry
    lua.globals().missing_result = search_ui.decorate_definitions(missing_geometry, missing_view)
    assert lua.execute("return missing_geometry == missing_result") is True
    assert missing_view._better_inventory_search_ui_unavailable is True

    unsupported = lua.table_from({"__class_name": "InventoryCosmeticsView"})
    same = search_ui.decorate_definitions(definitions, unsupported)
    lua.globals().original_definitions = definitions
    lua.globals().same_definitions = same
    assert lua.execute("return original_definitions == same_definitions") is True

    lua.globals().decorated_defs = decorated
    lua.execute(
        r'''
        function make_widget(name)
            return clone_table(decorated_defs.widget_definitions[name])
        end
        ''',
    )
    widgets = lua.table_from(
        {
            "better_inventory_search_input": lua.globals().make_widget(
                "better_inventory_search_input"
            )
        }
    )
    view._widgets_by_name = widgets
    lua.execute(
        r'''
        legend_entry = {
            input_action = "back",
            extra_input_actions = {keyboard = {"escape"}},
			is_visible = true,
			visibility_function = function()
				legend_visibility_calls = (legend_visibility_calls or 0) + 1
				assert(legend_entry.input_action ~= nil)
				return true
			end,
        }
		parent_inspect_entry = {
			input_action = "hotkey_item_inspect",
			is_visible = true,
			visibility_function = function() return true end,
		}
		parent_compare_entry = {
			input_action = "hotkey_item_compare",
			is_visible = true,
			visibility_function = function() return true end,
		}
		parent_legend = {
			_entries = {parent_inspect_entry, parent_compare_entry},
		}
        controller_view = nil
        '''
    )
    view._input_legend_element = lua.table_from(
        {"_entries": lua.table_from([lua.globals().legend_entry])}
    )
    lua.execute(
        r'''
		search_parent = {
			_element = function(_, name)
				return name == "input_legend" and parent_legend or nil
			end,
		}
		'''
    )
    view._parent = lua.globals().search_parent

    assert search_ui.sync_query(lua.globals().test_mod, lua.globals().features, view) is True
    input_widget = widgets.better_inventory_search_input
    assert input_widget.content.input_text == "remembered"
    input_widget.content.force_caret_update = False
    assert search_ui.sync_query(lua.globals().test_mod, lua.globals().features, view) is True
    assert input_widget.content.force_caret_update is False
    search_ui.update(lua.globals().test_mod, lua.globals().features, view, 1)
    assert input_widget.content.placeholder_text == "loc:inventory_search_placeholder"
    assert lua.globals().set_calls == 0

    view.item_type = "GADGET"
    search_ui.update(lua.globals().test_mod, lua.globals().features, view, 1.5)
    assert (
        input_widget.content.placeholder_text
        == "loc:inventory_search_curio_placeholder"
    )
    view.item_type = "WEAPON_MELEE"
    search_ui.update(lua.globals().test_mod, lua.globals().features, view, 1.75)
    assert input_widget.content.placeholder_text == "loc:inventory_search_placeholder"

    input_widget.content.input_text = "sword"
    search_ui.update(lua.globals().test_mod, lua.globals().features, view, 2)
    assert lua.globals().last_query == "sword"
    assert lua.globals().last_time == 2
    assert lua.globals().set_calls == 1

    # The supported-view post-update seam owns both field delivery and the
    # scalar-gated runtime update, avoiding a separate ItemGridViewBase hook.
    view._better_inventory_search_needs_update = True
    lua.execute(
        "features.search_update = function(target, time) runtime_update_view = target; runtime_update_time = time; target._better_inventory_search_needs_update = nil end"
    )
    search_ui.update_view(lua.globals().test_mod, lua.globals().features, view, 2.5)
    assert lua.execute("return runtime_update_view == ...", view) is True
    assert lua.globals().runtime_update_time == 2.5

    input_widget.content.input_text = "invalid"
    search_ui.update(lua.globals().test_mod, lua.globals().features, view, 3)
    assert lua.globals().last_query == "invalid"
    input_widget.content.input_text = ""
    search_ui.update(lua.globals().test_mod, lua.globals().features, view, 4)
    assert lua.globals().last_query == ""

    input_widget.content.input_text = "sword"
    assert search_ui.focus(view) is True
    assert search_ui.is_writing(view) is True
    assert lua.globals().legend_entry.input_action == "back"
    assert lua.globals().legend_entry.extra_input_actions.keyboard[1] == "escape"
    assert lua.globals().legend_entry.is_visible is False
    assert lua.globals().legend_entry.visibility_function() is False
    assert lua.globals().parent_inspect_entry.input_action == "hotkey_item_inspect"
    assert lua.globals().parent_compare_entry.input_action == "hotkey_item_compare"
    assert lua.globals().parent_inspect_entry.is_visible is False
    assert lua.globals().parent_compare_entry.is_visible is False
    assert lua.globals().parent_inspect_entry.visibility_function() is False
    assert lua.globals().parent_compare_entry.visibility_function() is False
    assert search_ui.defocus(view) is True
    assert input_widget.content.input_text == "sword"
    assert lua.globals().legend_entry.is_visible is False
    search_ui.update(lua.globals().test_mod, lua.globals().features, view, 1.1)
    assert lua.globals().legend_entry.input_action == "back"
    assert lua.globals().legend_entry.extra_input_actions.keyboard[1] == "escape"
    assert lua.globals().legend_entry.is_visible is True
    assert lua.globals().legend_entry.visibility_function() is True
    assert lua.globals().parent_inspect_entry.is_visible is True
    assert lua.globals().parent_compare_entry.is_visible is True
    assert lua.globals().parent_inspect_entry.visibility_function() is True
    assert lua.globals().parent_compare_entry.visibility_function() is True
    assert lua.globals().legend_visibility_calls == 1

    # Caret positions count UTF-8 codepoints rather than bytes, so Simplified
    # Chinese input remains editable without corrupting field state.
    input_widget.content.input_text = "动力剑"
    assert search_ui.focus(view) is True
    assert input_widget.content.caret_position == 4
    assert search_ui.defocus(view) is True

    # Controller Up from any card in the first row transfers selection to the
    # search field. Confirm activates native text entry; Down restores the
    # current result grid's first item. Lower rows retain native grid input.
    lua.globals().controller_view = view
    lua.execute(
        r'''
        controller_active = true
        selected_index = 2
        grid_widgets = {
            {content = {row = 1}},
            {content = {row = 1}},
            {content = {row = 2}},
        }
        controller_view._item_grid = {
            _grid = {},
            selected_grid_index = function() return selected_index end,
            first_interactable_grid_index = function() return 1 end,
            widget_by_index = function(_, index) return grid_widgets[index] end,
            select_grid_index = function(_, index) selected_index = index end,
            select_first_index = function() selected_index = 1 return 1 end,
            input_disabled = function() return grid_input_disabled end,
            disable_input = function(_, disabled) grid_input_disabled = disabled end,
        }
        grid_input_disabled = false
        input_service.actions.navigate_up_continuous = true
        '''
    )
    assert search_ui.handle_view_input(
        lua.globals().test_mod, view, lua.globals().input_service
    ) is True
    assert lua.globals().selected_index is None
    assert lua.globals().grid_input_disabled is True
    assert input_widget.content.hotspot.is_selected is True
    assert search_ui.is_writing(view) is False
    assert search_ui.handle_view_input(
        lua.globals().test_mod, view, lua.globals().input_service
    ) is True
    lua.globals().input_service.actions.navigate_up_continuous = False
    lua.globals().input_service.actions.confirm_pressed = True
    assert search_ui.handle_view_input(
        lua.globals().test_mod, view, lua.globals().input_service
    ) is True
    assert input_widget.content.hotspot.force_input_pressed is True
    lua.globals().input_service.actions.confirm_pressed = False
    lua.globals().input_service.actions.navigate_down_continuous = True
    assert search_ui.handle_view_input(
        lua.globals().test_mod, view, lua.globals().input_service
    ) is True
    assert lua.globals().selected_index == 1
    assert lua.globals().grid_input_disabled is False
    assert input_widget.content.hotspot.is_selected is False
    lua.globals().input_service.actions.navigate_down_continuous = False
    lua.execute("selected_index = 3; input_service.actions.navigate_up_continuous = true")
    assert search_ui.handle_view_input(
        lua.globals().test_mod, view, lua.globals().input_service
    ) is False
    assert lua.globals().grid_input_disabled is False
    # Hide mode with no match leaves nothing selectable; Up still reaches the field.
    lua.execute(
        "selected_index = nil; controller_view._item_grid.first_interactable_grid_index = function() return nil end"
    )
    assert search_ui.handle_view_input(
        lua.globals().test_mod, view, lua.globals().input_service
    ) is True
    assert input_widget.content.hotspot.is_selected is True
    assert search_ui.defocus(view) is True
    lua.execute("controller_view._item_grid.first_interactable_grid_index = function() return 1 end")
    lua.execute("controller_active = false; input_service.actions.navigate_up_continuous = false")

    # Native ViewElementGrid centers its mask. Search clipping moves only the
    # top edge below the field and preserves the native bottom edge.
    lua.execute(
        r'''
        clip_grid = {
            _menu_settings = {
                better_inventory_search_clip_pivot_y = 158,
                title_height = 108,
            },
            _display_name_key = "Primary Weapon",
            sizes = {
                grid_background = {596, 737},
                grid_mask = {680, 701},
                grid_interaction = {680, 701},
            },
            positions = {grid_mask = {0, 18, 2}},
            _scenegraph_size = function(self, id)
                return self.sizes[id][1], self.sizes[id][2]
            end,
            scenegraph_position = function(self, id)
                return self.positions[id]
            end,
            _set_scenegraph_size = function(self, id, width, height)
                self.sizes[id] = {width or self.sizes[id][1], height or self.sizes[id][2]}
            end,
            _set_scenegraph_position = function(self, id, x, y)
                local position = self.positions[id] or {0, 0, 0}
                position[1] = x or position[1]
                position[2] = y or position[2]
                self.positions[id] = position
            end,
        }
        clip_before_bottom = 737 * 0.5 + clip_grid.positions.grid_mask[2] + clip_grid.sizes.grid_mask[2] * 0.5
        '''
    )
    assert search_ui.finalize_grid_clip(lua.globals().clip_grid) is True
    assert lua.globals().clip_grid.sizes.grid_mask[2] == 671
    assert lua.globals().clip_grid.sizes.grid_interaction[2] == 671
    assert lua.globals().clip_grid.positions.grid_mask[2] == 33
    assert (
        lua.globals().clip_grid.sizes.grid_mask[2] * 0.5
        + lua.globals().clip_grid.positions.grid_mask[2]
        + 737 * 0.5
        == lua.globals().clip_before_bottom
    )
    assert search_ui.finalize_grid_clip(lua.table_from({})) is False

    # Missing actions must never be passed to InputService:get: Darktide crashes
    # instead of returning false when its action rule does not exist.
    input_widget.content.input_text = "sword"
    lua.globals().settings.inventory_search_focus_keybind = "missing_action"
    assert search_ui.handle_view_input(
        lua.globals().test_mod, view, lua.globals().input_service
    ) is False
    lua.globals().settings.inventory_search_focus_keybind = "focus_action"
    lua.globals().input_service.actions.focus_action = True
    assert search_ui.handle_view_input(
        lua.globals().test_mod, view, lua.globals().input_service
    ) is True
    assert search_ui.is_writing(view) is True
    assert lua.globals().grid_input_disabled is False
    lua.globals().input_service.actions.focus_action = False
    assert search_ui.handle_view_input(
        lua.globals().test_mod, view, lua.globals().input_service
    ) is True
    assert search_ui.is_writing(view) is True
    lua.globals().input_service.actions.back = True
    assert search_ui.handle_view_input(
        lua.globals().test_mod, view, lua.globals().input_service
    ) is True
    assert search_ui.is_writing(view) is False
    assert lua.globals().grid_input_disabled is False
    assert lua.globals().legend_entry.input_action == "back"
    assert lua.globals().legend_entry.is_visible is False
    search_ui.update(lua.globals().test_mod, lua.globals().features, view, 4.5)
    assert lua.globals().legend_entry.input_action == "back"
    assert lua.globals().legend_entry.is_visible is True
    assert input_widget.content.input_text == "sword"

    # Focused Melk text passes suppress mapped Back before the parent can see it.
    # Stingray's physical "escape" key must defocus on the first press, while a
    # second press delegates to the native view. Cover both Melk routes.
    lua.globals().input_service.actions.back = False
    for optional_store_service in (None, "get_all_characters_marks_store_custom"):
        melk_view = lua.table_from(
            {
                "__class_name": "MarksVendorView",
                "_optional_store_service": optional_store_service,
                "_widgets_by_name": lua.table_from(
                    {
                        "better_inventory_search_input": lua.globals().make_widget(
                            "better_inventory_search_input"
                        )
                    }
                ),
            }
        )
        assert search_ui.focus(melk_view) is True
        lua.globals().keyboard_escape = True
        assert search_ui.handle_view_input(
            lua.globals().test_mod, melk_view, lua.globals().input_service
        ) is True
        assert search_ui.is_writing(melk_view) is False
        assert search_ui.handle_view_input(
            lua.globals().test_mod, melk_view, lua.globals().input_service
        ) is False
        lua.globals().keyboard_escape = False

        # Clicking inside retains text focus; clicking anywhere else, including
        # empty grid space, releases it without requiring an item-card callback.
        assert search_ui.focus(melk_view) is True
        melk_input = melk_view._widgets_by_name.better_inventory_search_input
        melk_input.content.hotspot.is_hover = True
        lua.globals().mouse_left = True
        assert search_ui.handle_view_input(
            lua.globals().test_mod, melk_view, lua.globals().input_service
        ) is True
        assert search_ui.is_writing(melk_view) is True
        melk_input.content.hotspot.is_hover = False
        assert search_ui.handle_view_input(
            lua.globals().test_mod, melk_view, lua.globals().input_service
        ) is True
        assert search_ui.is_writing(melk_view) is False
        lua.globals().mouse_left = False

    # Changing input mode while the field remains active reconciles ownership:
    # controller navigation locks the grid; returning to cursor mode releases
    # only the lock Better Inventory acquired.
    assert search_ui.focus(view) is True
    lua.execute("controller_active = true")
    search_ui.update(lua.globals().test_mod, lua.globals().features, view, 4.6)
    assert lua.globals().grid_input_disabled is True
    lua.execute("controller_active = false")
    search_ui.update(lua.globals().test_mod, lua.globals().features, view, 4.7)
    assert lua.globals().grid_input_disabled is False
    assert search_ui.defocus(view) is True

    # Search owns only an enabled grid. Native discard/options flows that had
    # already disabled the grid retain that state across focus and defocus.
    lua.globals().grid_input_disabled = True
    assert search_ui.focus(view) is True
    assert search_ui.defocus(view) is True
    assert lua.globals().grid_input_disabled is True
    lua.globals().grid_input_disabled = False

    # Ctrl+Shift+R keeps the current Darktide view and widget alive while DMF
    # reloads this module and creates a new search runtime. A generation token,
    # rather than the surviving boolean, must deliver the visible query once to
    # that new runtime. Subsequent frames in the same generation stay idle.
    input_widget.content.input_text = "health & toughness"
    reload_set_calls_before = lua.globals().set_calls
    reloaded_search_ui = lua.execute(
        MODULE_PATH.read_text(encoding="utf-8"), name=str(MODULE_PATH)
    )
    reloaded_search_ui.update(lua.globals().test_mod, lua.globals().features, view, 4.8)
    assert lua.globals().set_calls == reload_set_calls_before + 1
    assert lua.globals().last_query == "health & toughness"
    reloaded_search_ui.update(lua.globals().test_mod, lua.globals().features, view, 4.9)
    assert lua.globals().set_calls == reload_set_calls_before + 1

    # The visibility sentinel is retained with the owned entry so a module hot
    # reload while focused can restore the old closure rather than strand the
    # native legend invisibly.
    assert reloaded_search_ui.focus(view) is True
    assert lua.globals().legend_entry.is_visible is False
    hot_focused_search_ui = lua.execute(
        MODULE_PATH.read_text(encoding="utf-8"), name=str(MODULE_PATH)
    )
    hot_focused_search_ui.release(view)
    assert lua.globals().legend_entry.input_action == "back"
    assert lua.globals().legend_entry.is_visible is True
    assert lua.globals().legend_entry.visibility_function() is True

    # A hot reload from the retired action-nilling build migrates its surviving
    # ownership record before acquiring safe visibility ownership.
    lua.globals().legacy_focus_view = view
    lua.execute(
        r'''
        legend_entry.input_action = nil
        legend_entry.extra_input_actions = nil
        legacy_focus_view._better_inventory_search_legend_input_owned = {{
            entry = legend_entry,
            input_action = "back",
            extra_input_actions = {keyboard = {"escape"}},
        }}
        legacy_focus_view._widgets_by_name.better_inventory_search_input.content.is_writing = true
        '''
    )
    hot_focused_search_ui.update(
        lua.globals().test_mod, lua.globals().features, view, 4.95
    )
    assert lua.globals().legend_entry.input_action == "back"
    assert lua.globals().legend_entry.extra_input_actions.keyboard[1] == "escape"
    assert lua.globals().legend_entry.is_visible is False
    assert hot_focused_search_ui.defocus(view) is True
    hot_focused_search_ui.update(
        lua.globals().test_mod, lua.globals().features, view, 4.96
    )
    assert lua.globals().legend_entry.is_visible is True

    # The master Mod Options switch immediately hides and defocuses an
    # already-created field. The integration test separately proves that all
    # cached search state and ranking/filtering activity are released.
    lua.globals().settings.enable_inventory_search = False
    search_ui.update(lua.globals().test_mod, lua.globals().features, view, 5)
    assert input_widget.visible is False
    assert search_ui.is_writing(view) is False
    assert lua.globals().release_calls == 1

    search_ui.release(view)
    assert view._better_inventory_search_widget_initialized is None
    assert view._better_inventory_search_last_text is None
    assert view._better_inventory_search_legend_input_owned is None

    # Nexus request (L10nheart): while typing, O must not cycle the sort option and
    # Z/C must not switch tabs; everything is handed back afterwards.
    lua.globals().settings.enable_inventory_search = True
    typed_view = lua.execute(
        r'''
        return {
            __class_name = "InventoryWeaponsView",
            _using_cursor_navigation = true,
            _item_grid = {_sort_button_input = "hotkey_item_sort"},
            _tab_menu_element = {_is_handling_navigation_input = true},
            _parent = {_elements = {tab_bar = {_is_handling_navigation_input = true}}},
            _widgets_by_name = {
                better_inventory_search_input = {content = {input_text = "", hotspot = {}}},
            },
        }
        '''
    )
    hotkeys = lua.eval(
        "function(view) return tostring(view._item_grid._sort_button_input), view._tab_menu_element._is_handling_navigation_input, view._parent._elements.tab_bar._is_handling_navigation_input end"
    )
    assert search_ui.is_typing() is False
    assert search_ui.focus(typed_view) is True
    assert search_ui.is_typing() is True
    assert hotkeys(typed_view) == ("false", False, False)
    # A sort button set up again mid-typing is blocked again on the next update.
    typed_view._item_grid._sort_button_input = "hotkey_item_sort"
    search_ui.update(lua.globals().test_mod, lua.globals().features, typed_view, 6)
    assert hotkeys(typed_view) == ("false", False, False)
    search_ui.defocus(typed_view)
    search_ui.update(lua.globals().test_mod, lua.globals().features, typed_view, 7)
    assert search_ui.is_typing() is False
    assert hotkeys(typed_view) == ("hotkey_item_sort", True, True)
    # Closing the view while typing hands them back too, and never leaves other
    # mods' keybinds blocked.
    assert search_ui.focus(typed_view) is True
    search_ui.release(typed_view)
    assert search_ui.is_typing() is False
    assert hotkeys(typed_view) == ("hotkey_item_sort", True, True)

    print("BetterInventory search UI tests passed.")


if __name__ == "__main__":
    main()
