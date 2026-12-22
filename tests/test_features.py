from pathlib import Path

from coverage_support import InstrumentedLuaRuntime as LuaRuntime


PROJECT_ROOT = Path(__file__).resolve().parents[1]
FEATURES_PATH = (
    PROJECT_ROOT
    / "scripts"
    / "mods"
    / "BetterInventory"
    / "BetterInventory_features.lua"
)
POLICY_PATH = (
    PROJECT_ROOT
    / "scripts"
    / "mods"
    / "BetterInventory"
    / "BetterInventory_discard_policy.lua"
)
CURIO_VALUES_PATH = (
    PROJECT_ROOT
    / "scripts"
    / "mods"
    / "BetterInventory"
    / "BetterInventory_curio_values.lua"
)
ARBITER_PATH = (
    PROJECT_ROOT
    / "scripts"
    / "mods"
    / "BetterInventory"
    / "BetterInventory_operation_arbiter.lua"
)
TRANSACTION_PATH = (
    PROJECT_ROOT
    / "scripts"
    / "mods"
    / "BetterInventory"
    / "BetterInventory_discard_transaction.lua"
)
AUTOMATIC_PATH = (
    PROJECT_ROOT
    / "scripts"
    / "mods"
    / "BetterInventory"
    / "BetterInventory_discard_automatic.lua"
)
FEATURE_DOMAINS_PATH = (
    PROJECT_ROOT
    / "scripts"
    / "mods"
    / "BetterInventory"
    / "BetterInventory_feature_domains.lua"
)
FEATURE_COMPOSITION_PATH = (
    PROJECT_ROOT
    / "scripts"
    / "mods"
    / "BetterInventory"
    / "BetterInventory_feature_composition.lua"
)
FEATURE_SORTING_PATH = (
    PROJECT_ROOT
    / "scripts"
    / "mods"
    / "BetterInventory"
    / "BetterInventory_feature_sorting.lua"
)
PANEL_DEFINITIONS_PATH = (
    PROJECT_ROOT
    / "scripts"
    / "mods"
    / "BetterInventory"
    / "BetterInventory_panel_definitions.lua"
)
PANEL_RUNTIME_PATH = (
    PROJECT_ROOT
    / "scripts"
    / "mods"
    / "BetterInventory"
    / "BetterInventory_panel_runtime.lua"
)
ARMOURY_PANEL_PATH = (
    PROJECT_ROOT
    / "scripts"
    / "mods"
    / "BetterInventory"
    / "BetterInventory_armoury_panel.lua"
)
FEATURE_LANTERN_PATH = (
    PROJECT_ROOT
    / "scripts"
    / "mods"
    / "BetterInventory"
    / "BetterInventory_feature_lantern.lua"
)
FEATURE_SORT_OPTIONS_PATH = (
    PROJECT_ROOT
    / "scripts"
    / "mods"
    / "BetterInventory"
    / "BetterInventory_feature_sort_options.lua"
)
FEATURE_PANEL_STATE_PATH = (
    PROJECT_ROOT
    / "scripts"
    / "mods"
    / "BetterInventory"
    / "BetterInventory_feature_panel_state.lua"
)
FEATURE_DISCARD_SUMMARY_PATH = (
    PROJECT_ROOT
    / "scripts"
    / "mods"
    / "BetterInventory"
    / "BetterInventory_feature_discard_summary.lua"
)


def main() -> None:
    panel_runtime_source = PANEL_RUNTIME_PATH.read_text(encoding="utf-8")
    assert "pairs({ item_grid, view._weapon_options_element, view._discard_items_element })" not in panel_runtime_source

    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute(
        r"""
        function table.clone(value)
            if type(value) ~= "table" then
                return value
            end

            local copy = {}

            for key, child in pairs(value) do
                copy[table.clone(key)] = table.clone(child)
            end

            return setmetatable(copy, getmetatable(value))
        end

        Color = setmetatable({}, {
            __index = function()
                return function(alpha)
                    return {alpha or 255, 200, 210, 190}
                end
            end,
        })
		function math.clamp(value, minimum, maximum)
			return math.max(minimum, math.min(maximum, value))
		end
		function Localize(value)
			return value
		end

		preview_stats_change_count = 0
		TestItems = {
			favorites = {},
			expertise_level = function(item)
				if item.unreadable then
					error("legacy item has no readable expertise data")
				end

				-- Match Darktide's real two-value API: the second result reports
				-- whether the item carried a baseItemLevel value.
				return tostring(item.expertise or item.level or 0), true
			end,
			max_expertise_level = function()
				return 500
			end,
			preview_stats_change = function(item, expertise_increase, stats)
				preview_stats_change_count = preview_stats_change_count + 1
				local result = {}

				for index = 1, #stats do
					local stat = stats[index]
					local projected_value = item.projected_values and item.projected_values[index] or math.floor((stat.fraction or 0) * 100 + 0.5)

					result[stat.display_name] = {
						value = projected_value,
					}
				end

				return result
			end,
			is_weapon = function(item_type)
				return item_type == "WEAPON_MELEE" or item_type == "WEAPON_RANGED"
			end,
            is_item_id_favorited = function(gear_id)
                return TestItems.favorites[gear_id] == true
            end,
			total_stats_value = function(item)
				return item.total_stats
			end,
        }
		TestRaritySettings = {}
		for index = 1, 5 do
			TestRaritySettings[index] = {
				color = {255, 100 + index, 110 + index, 120 + index},
				display_name = "rarity_" .. index,
			}
		end
		TestMasterItems = {
			get_item = function(trait_id)
				return {
					trait = trait_id,
				}
			end,
		}
		TestBuffTemplates = {
			gadget_innate_health_increase = {
				lerped_stat_buffs = {
					max_health_modifier = {min = 0.15, max = 0.21},
				},
				localization_info = {max_health_modifier = "percentage"},
			},
			gadget_innate_toughness_increase = {
				lerped_stat_buffs = {
					toughness_bonus = {min = 0.10, max = 0.17},
				},
				localization_info = {toughness_bonus = "percentage"},
			},
		}
		TestProfileUtils = {
			presets = {},
			get_active_profile_preset_id = function()
				return "active_profile"
			end,
			get_profile_presets = function()
				return TestProfileUtils.presets
			end,
		}
        TestUIWidget = {
            create_definition = function(pass_template, scenegraph_id, content)
                content.hotspot = content.hotspot or {}

                return {
                    pass_template = pass_template,
                    scenegraph_id = scenegraph_id,
                    content = content,
                }
            end,
        }
        TestSoundEvents = {
            default_mouse_hover = "hover",
            default_click = "click",
        }
		captured_popup = nil
		captured_popup_count = 0
		captured_popup_id = nil
		next_popup_id = 0
		captured_discard_ids = nil
		captured_notification = nil
		Managers = {
			ui = {
				_active_popups = {},
				view_active = function(self, view_name)
					return view_name == "inventory_background_view" and automatic_inventory_open == true
				end,
				active_popups = function(self)
					return self._active_popups
				end,
			},
			event = {
				trigger = function(self, event_name, payload, secondary_payload)
					if event_name == "event_show_ui_popup" then
						captured_popup = payload
						captured_popup_count = captured_popup_count + 1
						next_popup_id = next_popup_id + 1
						captured_popup_id = next_popup_id
						Managers.ui._active_popups[#Managers.ui._active_popups + 1] = {id = captured_popup_id}

						if secondary_payload then
							secondary_payload(captured_popup_id)
						end
					elseif event_name == "event_remove_ui_popup" then
						for index = #Managers.ui._active_popups, 1, -1 do
							if Managers.ui._active_popups[index].id == payload then
								table.remove(Managers.ui._active_popups, index)
							end
						end
					elseif event_name == "event_discard_items" then
						captured_discard_ids = payload
						if manual_delete_promise then
							manual_bridge_ok, manual_bridge_result = pcall(TestFeatures.observe_manual_discard_settlement, manual_delete_promise)
							manual_bridge_active = TestFeatures.manual_discard_settlement_active()
						end
					elseif event_name == "event_add_notification_message" and payload == "custom" then
						captured_notification = secondary_payload
					end
				end,
			},
		}
        function require(path)
            if path == "scripts/utilities/items" then
                return TestItems
			elseif path == "scripts/backend/master_items" then
				return TestMasterItems
			elseif path == "scripts/utilities/profile_utils" then
				return TestProfileUtils
			elseif path == "scripts/settings/item/rarity_settings" then
				return TestRaritySettings
			elseif path == "scripts/settings/buff/buff_templates" then
				return TestBuffTemplates
			elseif path == "scripts/mods/BetterInventory/BetterInventory_curio_values" then
				return TestCurioValues
            elseif path == "scripts/managers/ui/ui_widget" then
                return TestUIWidget
            elseif path == "scripts/settings/ui/ui_sound_events" then
                return TestSoundEvents
            end

            error("Unexpected test require: " .. tostring(path))
        end

        TestModLoader = {
            io_dofile = function(self, path)
                if string.find(path, "BetterInventory_operation_arbiter", 1, true) then
                    return TestOperationArbiter
                end

                if string.find(path, "BetterInventory_feature_domains", 1, true) then
                    return TestFeatureDomains
                end

                if string.find(path, "BetterInventory_feature_composition", 1, true) then
                    return TestFeatureComposition
                end

                if string.find(path, "BetterInventory_feature_sorting", 1, true) then
                    return TestFeatureSorting
                end

                if string.find(path, "BetterInventory_panel_definitions", 1, true) then
                    return TestPanelDefinitions
                end

                if string.find(path, "BetterInventory_panel_runtime", 1, true) then
                    return TestPanelRuntime
                end

                if string.find(path, "BetterInventory_armoury_panel", 1, true) then
                    return TestArmouryPanel
                end

                if string.find(path, "BetterInventory_feature_lantern", 1, true) then
                    return TestFeatureLantern
                end

                if string.find(path, "BetterInventory_feature_sort_options", 1, true) then
                    return TestFeatureSortOptions
                end

                if string.find(path, "BetterInventory_feature_panel_state", 1, true) then
                    return TestFeaturePanelState
                end

                if string.find(path, "BetterInventory_feature_discard_summary", 1, true) then
                    return TestFeatureDiscardSummary
                end

                if string.find(path, "BetterInventory_discard_policy", 1, true) then
                    return TestDiscardPolicy
                end

                if string.find(path, "BetterInventory_discard_transaction", 1, true) then
                    return TestDiscardTransaction
                end

                if string.find(path, "BetterInventory_discard_automatic", 1, true) then
                    return TestAutomaticDiscard
                end

                return TestCurioValues
            end,
        }
        function get_mod()
            return TestModLoader
        end

        test_mod = {
            settings = {
                prioritize_equipped_favorites = true,
				show_inventory_options_widget = true,
            },
            get = function(self, setting_id)
                return self.settings[setting_id]
            end,
            set = function(self, setting_id, value)
                self.settings[setting_id] = value
            end,
            localize = function(self, localization_id)
                return localization_id
            end,
        }
        test_layout = {
            slot_kind = function(view)
                return view.slot_kind
            end,
        }
        """
    )
    curio_values = lua.execute(
        CURIO_VALUES_PATH.read_text(encoding="utf-8"), name=str(CURIO_VALUES_PATH)
    )
    lua.globals().TestCurioValues = curio_values
    feature_lantern = lua.execute(
        FEATURE_LANTERN_PATH.read_text(encoding="utf-8"), name=str(FEATURE_LANTERN_PATH)
    )
    lua.globals().TestFeatureLantern = feature_lantern
    feature_sort_options = lua.execute(
        FEATURE_SORT_OPTIONS_PATH.read_text(encoding="utf-8"), name=str(FEATURE_SORT_OPTIONS_PATH)
    )
    lua.globals().TestFeatureSortOptions = feature_sort_options
    feature_panel_state = lua.execute(
        FEATURE_PANEL_STATE_PATH.read_text(encoding="utf-8"), name=str(FEATURE_PANEL_STATE_PATH)
    )
    lua.globals().TestFeaturePanelState = feature_panel_state
    feature_discard_summary = lua.execute(
        FEATURE_DISCARD_SUMMARY_PATH.read_text(encoding="utf-8"), name=str(FEATURE_DISCARD_SUMMARY_PATH)
    )
    lua.globals().TestFeatureDiscardSummary = feature_discard_summary
    operation_arbiter = lua.execute(
        ARBITER_PATH.read_text(encoding="utf-8"), name=str(ARBITER_PATH)
    )
    lua.globals().TestOperationArbiter = operation_arbiter
    transaction = lua.execute(
        TRANSACTION_PATH.read_text(encoding="utf-8"), name=str(TRANSACTION_PATH)
    )
    lua.globals().TestDiscardTransaction = transaction
    automatic = lua.execute(
        AUTOMATIC_PATH.read_text(encoding="utf-8"), name=str(AUTOMATIC_PATH)
    )
    lua.globals().TestAutomaticDiscard = automatic
    feature_domains = lua.execute(
        FEATURE_DOMAINS_PATH.read_text(encoding="utf-8"), name=str(FEATURE_DOMAINS_PATH)
    )
    lua.globals().TestFeatureDomains = feature_domains
    feature_composition = lua.execute(
        FEATURE_COMPOSITION_PATH.read_text(encoding="utf-8"),
        name=str(FEATURE_COMPOSITION_PATH),
    )
    lua.globals().TestFeatureComposition = feature_composition
    feature_sorting = lua.execute(
        FEATURE_SORTING_PATH.read_text(encoding="utf-8"),
        name=str(FEATURE_SORTING_PATH),
    )
    lua.globals().TestFeatureSorting = feature_sorting
    panel_definitions = lua.execute(
        PANEL_DEFINITIONS_PATH.read_text(encoding="utf-8"),
        name=str(PANEL_DEFINITIONS_PATH),
    )
    lua.globals().TestPanelDefinitions = panel_definitions
    panel_runtime = lua.execute(
        PANEL_RUNTIME_PATH.read_text(encoding="utf-8"),
        name=str(PANEL_RUNTIME_PATH),
    )
    lua.globals().TestPanelRuntime = panel_runtime
    armoury_panel = lua.execute(
        ARMOURY_PANEL_PATH.read_text(encoding="utf-8"),
        name=str(ARMOURY_PANEL_PATH),
    )
    lua.globals().TestArmouryPanel = armoury_panel
    policy = lua.execute(
        POLICY_PATH.read_text(encoding="utf-8"), name=str(POLICY_PATH)
    )
    lua.globals().TestDiscardPolicy = policy
    # BetterInventory.lua owns the single FeatureDomains instance (it holds the
    # marker state) and publishes it on the mod; Features must reuse it instead
    # of loading a second copy. This throwaway load runs before the real one.
    published_domains = lua.eval(
        "(function() local copy = {} for key, value in pairs(TestFeatureDomains) do copy[key] = value end return copy end)()"
    )
    lua.globals().TestModLoader._feature_domains = published_domains
    shared_features = lua.execute(
        FEATURES_PATH.read_text(encoding="utf-8"), name=str(FEATURES_PATH)
    )
    assert lua.eval("rawequal")(shared_features._domains, published_domains)
    lua.globals().TestModLoader._feature_domains = None
    features = lua.execute(
        FEATURES_PATH.read_text(encoding="utf-8"), name=str(FEATURES_PATH)
    )
    lua.globals().TestFeatures = features
    assert lua.eval("rawequal")(features._domains, lua.globals().TestFeatureDomains)
    lua.execute(
        r"""
        TestCurioProfileSelection = {}
        TestCurioProfiles = {
            {
                character_id = "character-ogryn",
                character_name = "Dudualdo",
                class_name = "Ogryn",
            },
            {
                character_id = "character-psyker",
                character_name = "Psyops",
                class_name = "Psyker",
            },
        }
        TestCurioProvider = {
            known_profiles = function()
                return TestCurioProfiles
            end,
            request_profile_discovery = function()
                TestCurioDiscoveryRequested = true
            end,
            profile_revision = function()
                return 1
            end,
            character_is_enabled = function(_, character_id)
                return TestCurioProfileSelection[character_id] ~= false
            end,
            set_character_enabled = function(_, character_id, enabled)
                TestCurioProfileSelection[character_id] = enabled
            end,
            on_setting_changed = function(_, setting_id)
                TestCurioSettingChanged = setting_id
            end,
        }
        TestFeatures.set_curio_acquisition_provider(TestCurioProvider)
        """
    )
    globals_ = lua.globals()
    mod = globals_.test_mod
    layout = globals_.test_layout

    # Character Overview can expose a strict scenegraph without the optional
    # inventory window/canvas nodes. The composition probe must treat those
    # nodes as absent instead of reproducing Darktide's strict-table crash.
    strict_scenegraph_view = lua.execute(
        r"""
        local scenegraph = setmetatable({
            canvas = {size = {1920, 1080}},
        }, {
            __index = function(_, field_name)
                error('Table does not have field_name "' .. tostring(field_name) .. '" defined.')
            end,
        })

        return {
            _ui_scenegraph = scenegraph,
            _context = {},
        }
        """
    )
    assert features.composition_inputs_changed(strict_scenegraph_view, "melee") is True
    assert strict_scenegraph_view._better_inventory_composition_window_x is None
    assert strict_scenegraph_view._better_inventory_composition_canvas_width == 1920
    strict_scenegraph_view._ui_scenegraph.canvas.size[1] = 1600
    assert features.composition_inputs_changed(strict_scenegraph_view, "melee", True) is False
    assert strict_scenegraph_view._better_inventory_composition_canvas_width == 1920
    assert features.composition_inputs_changed(strict_scenegraph_view, "melee") is True
    assert strict_scenegraph_view._better_inventory_composition_canvas_width == 1600
    strict_scenegraph_view._selected_slot = "slot_secondary"
    assert features.composition_inputs_changed(strict_scenegraph_view, "melee", True) is True

    definitions = lua.table_from(
        {
            "scenegraph_definition": lua.table_from({}),
            "widget_definitions": lua.table_from({}),
            "grid_settings": lua.table_from(
                {"grid_size": lua.table_from([620, 860])}
            ),
            "weapon_stats_grid_settings": lua.table_from(
                {
                    "edge_padding": 12,
                    "grid_size": lua.table_from([518, 920]),
                    "mask_size": lua.table_from([570, 920]),
                }
            ),
        }
    )
    view = lua.execute(
        r"""
        return {
            __class_name = "InventoryWeaponsView",
            slot_kind = "curio",
        }
        """
    )
    adjusted = features.add_inventory_sort_toggle_definition(mod, layout, definitions, view)
    toggle_id = "better_inventory_sort_priority"
    sort_label_id = "better_inventory_sort_label"
    assert adjusted.scenegraph_definition[toggle_id].parent == "weapon_stats_pivot"
    assert adjusted.scenegraph_definition[sort_label_id].position[2] == 500
    assert adjusted.scenegraph_definition[toggle_id].position[1] == 15
    assert adjusted.scenegraph_definition[toggle_id].position[2] == 528
    assert (
        adjusted.widget_definitions[sort_label_id].content.label
        == "inventory_sorting_inventory_label"
    )
    assert (
        adjusted.widget_definitions[toggle_id].content.label
        == "prioritize_equipped_favorites_inventory_label"
    )

    view._ui_scenegraph = adjusted.scenegraph_definition
    view._set_scenegraph_position = lua.eval(
        """
        function(self, scenegraph_id, x, y)
            local position = self._ui_scenegraph[scenegraph_id].position

            position[1] = x
            position[2] = y
            self.position_set_with_view_api = true
            self._update_scenegraph = true
        end
        """
    )
    view._weapon_stats = lua.table_from(
        {
            "_menu_settings": lua.table_from(
                {"grid_size": lua.table_from([530, 920])}
            ),
            "_ui_scenegraph": lua.table_from(
                {
                    "grid_background_pivot": lua.table_from(
                        {"position": lua.table_from([0, 13, 0])}
                    ),
                    "grid_background": lua.table_from(
                        {
                            "position": lua.table_from([0, 0, 0]),
                            "size": lua.table_from([530, 430]),
                        }
                    ),
                    "grid_divider_bottom": lua.table_from(
                        {
                            "position": lua.table_from([0, 16, 0]),
                            "size": lua.table_from([530, 36]),
                        }
                    ),
                    "grid_divider_bottom_weapon": lua.table_from(
                        {
                            "position": lua.table_from([0, 0, 0]),
                            "size": lua.table_from([530, 36]),
                        }
                    )
                }
            ),
            "grid_length": lua.eval("function() return 475 end"),
        }
    )
    features.update_inventory_sort_toggle(mod, layout, view)
    assert adjusted.scenegraph_definition[sort_label_id].position[1] == 0
    assert adjusted.scenegraph_definition[sort_label_id].position[2] == 474
    assert adjusted.scenegraph_definition[toggle_id].position[1] == 15
    assert adjusted.scenegraph_definition[toggle_id].position[2] == 502
    assert view.position_set_with_view_api is True
    assert view._update_scenegraph is True

    melee_view = lua.execute(
        r"""
        return {
            __class_name = "InventoryWeaponsView",
            slot_kind = "slot_primary",
        }
        """
    )
    melee_definitions = features.add_inventory_sort_toggle_definition(
        mod, layout, definitions, melee_view
    )
    assert (
        melee_definitions.scenegraph_definition[toggle_id].parent
        == "weapon_compare_stats_pivot"
    )
    melee_view._ui_scenegraph = melee_definitions.scenegraph_definition
    melee_view._weapon_options_element = lua.table_from(
        {
            "_menu_settings": lua.table_from(
                {"grid_size": lua.table_from([420, 270])}
            )
        }
    )
    features.update_inventory_sort_toggle(mod, layout, melee_view)
    assert melee_definitions.scenegraph_definition[sort_label_id].position[1] == 20
    assert melee_definitions.scenegraph_definition[sort_label_id].position[2] == 285
    assert melee_definitions.scenegraph_definition[toggle_id].position[1] == 35
    assert melee_definitions.scenegraph_definition[toggle_id].position[2] == 313

    ranged_view = lua.execute(
        r"""
        return {
            __class_name = "InventoryWeaponsView",
            slot_kind = "slot_secondary",
        }
        """
    )
    ranged_definitions = features.add_inventory_sort_toggle_definition(
        mod, layout, definitions, ranged_view
    )
    assert (
        ranged_definitions.scenegraph_definition[toggle_id].parent
        == "weapon_compare_stats_pivot"
    )

    controller_view, controller_input = lua.execute(
        r"""
        local selected_index = 1
        local item_grid = {
            input_disabled = function() return false end,
            selected_grid_index = function() return selected_index end,
            widgets = function()
                return {
                    {content = {row = 1, column = 1, hotspot = {}}},
                    {content = {row = 1, column = 2, hotspot = {}}},
                    {content = {row = 1, column = 3, hotspot = {}}},
                    {content = {row = 2, column = 1, hotspot = {}}},
                }
            end,
            set_selected_index = function(_, index)
                selected_index = index
            end,
        }
        local view = {
            _using_cursor_navigation = false,
            _selected_options = false,
            _item_grid = item_grid,
            _weapon_options_element = {
                visible = function() return true end,
                input_disabled = function() return true end,
            },
        }
        local input = {
            get = function(_, action)
                return action == "navigate_right_continuous"
            end,
        }

        return view, input
        """
    )
    assert (
        features.capture_inventory_controller_navigation(
            controller_view, controller_input
        )
        is True
    )
    # The grid moves during ViewElementGrid.update; the later parent handler
    # consumes the decision captured from the pre-move position.
    controller_view._item_grid.set_selected_index(None, 2)
    assert features.consume_inventory_controller_grid_navigation(controller_view) is True
    assert features.consume_inventory_controller_grid_navigation(controller_view) is False
    controller_view._item_grid.set_selected_index(None, 3)
    assert (
        features.capture_inventory_controller_navigation(
            controller_view, controller_input
        )
        is False
    )
    controller_view._item_grid.set_selected_index(None, 1)
    controller_view._using_cursor_navigation = True
    assert (
        features.capture_inventory_controller_navigation(
            controller_view, controller_input
        )
        is False
    )

    # A stale pre-v2.3.0 saved value must not disable the native panel.
    mod.settings.enable_inventory_options_panel_prototype = False
    mod.settings.show_inventory_options_widget = True
    mod.settings.inventory_options_controller_focus_keybind = (
        "navigate_secondary_right_pressed"
    )
    panel_focus_view, panel_focus_input = lua.execute(
        r"""
        local actions = {}

        local function element(disabled, selected)
            return {
                disabled = disabled,
                selected = selected,
                disable_input = function(self, value)
                    self.disabled = value
                end,
                input_disabled = function(self)
                    return self.disabled
                end,
                _grid = {},
                select_grid_index = function(self, value)
                    self.selected = value
                end,
                selected_grid_index = function(self)
                    return self.selected
                end,
            }
        end

        local panel = element(true, nil)
        local entry = {
            control_id = "test_stepper",
            controller_targets = {"decrease_hotspot", "increase_hotspot"},
        }
        local widget = {
            content = {
                entry = entry,
                hotspot = {},
                decrease_hotspot = {},
                increase_hotspot = {},
            },
        }

        panel._visible = true
        panel._grid = panel._grid or {}
        panel.select_first_index = function(self)
            self.selected = 1
        end
        panel.selected_grid_widget = function(self)
            return self.selected and widget or nil
        end

        local view = {
            __class_name = "InventoryWeaponsView",
            slot_kind = "slot_primary",
            _using_cursor_navigation = false,
            _better_inventory_options_panel = panel,
            _better_inventory_options_panel_visible = true,
            _better_inventory_options_panel_widgets = {
                test_stepper = widget,
            },
            _item_grid = element(false, 3),
            _weapon_options_element = element(false, 2),
            _discard_items_element = element(true, nil),
        }
        local input = {
            actions = actions,
            get = function(self, action)
                return self.actions[action] == true
            end,
        }

        return view, input
        """
    )
    panel_focus_input.actions["navigate_secondary_right_pressed"] = True
    assert (
        features.capture_inventory_options_panel_controller_focus(
            mod, layout, panel_focus_view, panel_focus_input
        )
        is True
    )
    panel_focus_input.actions["navigate_secondary_right_pressed"] = False
    assert panel_focus_view._item_grid.disabled is True
    assert panel_focus_view._weapon_options_element.disabled is True
    assert panel_focus_view._discard_items_element.disabled is True
    assert panel_focus_view._item_grid.selected is None
    assert panel_focus_view._better_inventory_options_panel.selected == 1
    assert panel_focus_view._better_inventory_options_panel.disabled is False
    assert features.inventory_options_panel_controller_focused(panel_focus_view) is True

    panel_focus_input.actions["navigate_right_continuous"] = True
    assert (
        features.update_inventory_options_panel_controller_selection(
            panel_focus_view, panel_focus_input
        )
        is True
    )
    stepper_widget = panel_focus_view._better_inventory_options_panel_widgets[
        "test_stepper"
    ]
    assert stepper_widget.content.decrease_hotspot.is_selected is not True
    assert stepper_widget.content.increase_hotspot.is_selected is True
    panel_focus_input.actions["navigate_right_continuous"] = False

    # A panel rebuild drops the grid selection; focus returns to the same row, not row 1.
    focus_panel = panel_focus_view._better_inventory_options_panel
    focus_panel._grid_widgets = lua.eval(
        '{{content = {entry = {control_id = "first_row"}}}}'
    )
    focus_panel._grid_widgets[2] = stepper_widget
    focus_panel.selected = 2
    assert features.capture_inventory_options_panel_controller_focus(mod, layout, panel_focus_view, panel_focus_input) is True
    focus_panel.selected = None
    assert features.capture_inventory_options_panel_controller_focus(mod, layout, panel_focus_view, panel_focus_input) is True
    assert focus_panel.selected == 2

    panel_focus_input.actions["navigate_secondary_right_pressed"] = True
    assert (
        features.capture_inventory_options_panel_controller_focus(
            mod, layout, panel_focus_view, panel_focus_input
        )
        is False
    )
    assert panel_focus_view._item_grid.disabled is False
    assert panel_focus_view._item_grid.selected == 3
    assert panel_focus_view._weapon_options_element.disabled is False
    assert panel_focus_view._weapon_options_element.selected == 2
    assert panel_focus_view._discard_items_element.disabled is True
    assert features.inventory_options_panel_controller_focused(panel_focus_view) is False
    panel_focus_input.actions["navigate_secondary_right_pressed"] = False

    sortable_view = lua.execute(
        r"""
        return {
            __class_name = "InventoryWeaponsView",
            slot_kind = "curio",
            is_item_equipped_in_any_slot = function(self, item)
                return item.equipped == true
            end,
            _sort_options = {
                {
                    sort_function = function(left, right)
                        return left.item.rating > right.item.rating
                    end,
                },
            },
        }
        """
    )
    globals_.TestItems.favorites.favorite = True
    features.configure_inventory_sort_options(mod, layout, sortable_view)
    first_priority_cache = sortable_view._better_inventory_sort_priority_cache
    features.configure_inventory_sort_options(mod, layout, sortable_view)
    assert lua.eval("function(left, right) return rawequal(left, right) end")(
        first_priority_cache, sortable_view._better_inventory_sort_priority_cache
    ) is True

    # Search rank is the stable outer partition for live-shaped {item=...}
    # entries. Rebinding after an ItemSorting-style comparator replacement must
    # preserve that partition while adopting the replacement as its tie-breaker.
    features.search_rank = lua.eval(
        "function(_, entry) return entry and entry.item and entry.item.search_rank or 0 end"
    )
    sortable_view._better_inventory_search_rank_active = True
    search_promoted = lua.execute(
        r"""
        local view = ...
        local entries = {
            {item = {gear_id = "native-first", rating = 500, search_rank = 0}},
            {item = {gear_id = "shovel-match", rating = 1, search_rank = 1}},
        }
        table.sort(entries, view._sort_options[1].sort_function)
        return entries[1].item.gear_id, entries[2].item.gear_id
        """,
        sortable_view,
    )
    assert search_promoted == ("shovel-match", "native-first")

    original_native_for_search = sortable_view._sort_options[1]._better_inventory_original_sort
    sortable_view._sort_options[1].sort_function = lua.eval(
        "function(left, right) return left.item.rating < right.item.rating end"
    )
    features.configure_inventory_sort_options(mod, layout, sortable_view)
    rebound_search_promoted = lua.execute(
        r"""
        local view = ...
        local entries = {
            {item = {gear_id = "replacement-native", rating = 1, search_rank = 0}},
            {item = {gear_id = "uncanny-match", rating = 500, search_rank = 1}},
        }
        table.sort(entries, view._sort_options[1].sort_function)
        return entries[1].item.gear_id, entries[2].item.gear_id
        """,
        sortable_view,
    )
    assert rebound_search_promoted == ("uncanny-match", "replacement-native")
    features.restore_sort_options(sortable_view)
    sortable_view._sort_options[1].sort_function = original_native_for_search
    features.configure_inventory_sort_options(mod, layout, sortable_view)
    features.search_rank = None
    sortable_view._better_inventory_search_rank_active = None

    sorted_ids = lua.execute(
        r"""
        local view, ordinary, favorite, equipped = ...
        local entries = {ordinary, favorite, equipped}

        table.sort(entries, view._sort_options[1].sort_function)

        return entries[1].item.gear_id, entries[2].item.gear_id, entries[3].item.gear_id
        """,
        sortable_view,
        lua.table_from(
            {"item": lua.table_from({"gear_id": "ordinary", "rating": 100, "slots": lua.table_from(["slot_attachment_1"])})}
        ),
        lua.table_from(
            {"item": lua.table_from({"gear_id": "favorite", "rating": 10, "slots": lua.table_from(["slot_attachment_1"])})}
        ),
        lua.table_from(
            {
                "item": lua.table_from(
                    {"gear_id": "equipped", "rating": 1, "equipped": True, "slots": lua.table_from(["slot_attachment_1"])}
                )
            }
        ),
    )
    assert sorted_ids == ("equipped", "favorite", "ordinary")

    # Sort priority is a compatibility boundary. A partial view or item
    # utility failure must degrade to native ordering rather than abort sort.
    original_equipped_query = sortable_view.is_item_equipped_in_any_slot
    sortable_view.is_item_equipped_in_any_slot = lua.eval(
        "function() error('simulated equipped-query failure') end"
    )
    failure_safe_sort = lua.execute(
        "local view, high, low = ...; return view._sort_options[1].sort_function(high, low)",
        sortable_view,
        lua.table_from({"item": lua.table_from({"gear_id": "high", "rating": 100, "slots": lua.table_from(["slot_attachment_1"])})}),
        lua.table_from({"item": lua.table_from({"gear_id": "low", "rating": 1, "slots": lua.table_from(["slot_attachment_1"])})}),
    )
    assert failure_safe_sort is True
    sortable_view.is_item_equipped_in_any_slot = original_equipped_query

    original_favorite_query = globals_.TestItems.is_item_id_favorited
    globals_.TestItems.is_item_id_favorited = lua.eval(
        "function() error('simulated favorite-query failure') end"
    )
    failure_safe_favorite_sort = lua.execute(
        "local view, high, low = ...; return view._sort_options[1].sort_function(high, low)",
        sortable_view,
        lua.table_from({"item": lua.table_from({"gear_id": "high", "rating": 100})}),
        lua.table_from({"item": lua.table_from({"gear_id": "low", "rating": 1})}),
    )
    assert failure_safe_favorite_sort is True
    globals_.TestItems.is_item_id_favorited = original_favorite_query

    # A malformed/partially protected pair must still produce a deterministic
    # strict ordering. Fail-closed priority contributes zero; native ordering
    # remains the only tie-breaker and cannot make both directions true.
    antisymmetric_result = lua.execute(
        "local view, high, low = ...; local compare = view._sort_options[1].sort_function; return compare(high, low), compare(low, high)",
        sortable_view,
        lua.table_from({"item": lua.table_from({"gear_id": "high", "rating": 100, "slots": lua.table_from(["slot_attachment_1"])})}),
        lua.table_from({"item": lua.table_from({"gear_id": "low", "rating": 1, "slots": lua.table_from(["slot_attachment_1"])})}),
    )
    assert antisymmetric_result == (True, False)

    mod.settings.prioritize_perfect_roll_weapons = True
    perfect_sort_ids = lua.execute(
        r"""
        local view, ordinary, perfect_60, perfect_61, perfect_62, favorite, equipped = ...
        local entries = {ordinary, perfect_60, perfect_61, perfect_62, favorite, equipped}

        table.sort(entries, view._sort_options[1].sort_function)

        return entries[1].item.gear_id, entries[2].item.gear_id, entries[3].item.gear_id,
            entries[4].item.gear_id, entries[5].item.gear_id, entries[6].item.gear_id
        """,
        sortable_view,
        lua.table_from(
            {"item": lua.table_from({"gear_id": "ordinary_weapon", "item_type": "WEAPON_MELEE", "rating": 100})}
        ),
        lua.table_from(
            {
                "item": lua.table_from(
                    {
                        "gear_id": "perfect_60",
                        "item_type": "WEAPON_MELEE",
                        "rating": 1,
                        "total_stats": 380,
                        "base_stats": lua.table_from(
                            [
                                lua.table_from({"value": 0.8}),
                                lua.table_from({"value": 0.8}),
                                lua.table_from({"value": 0.8}),
                                lua.table_from({"value": 0.8}),
                                lua.table_from({"value": 0.6}),
                            ]
                        ),
                    }
                )
            }
        ),
        lua.table_from(
            {
                "item": lua.table_from(
                    {
                        "gear_id": "perfect_61",
                        "item_type": "WEAPON_MELEE",
                        "rating": 2,
                        "total_stats": 380,
                        "base_stats": lua.table_from(
                            [
                                lua.table_from({"value": 0.7975}),
                                lua.table_from({"value": 0.7975}),
                                lua.table_from({"value": 0.7975}),
                                lua.table_from({"value": 0.7975}),
                                lua.table_from({"value": 0.61}),
                            ]
                        ),
                    }
                )
            }
        ),
        lua.table_from(
            {
                "item": lua.table_from(
                    {
                        "gear_id": "perfect_62",
                        "item_type": "WEAPON_RANGED",
                        "rating": 3,
                        "total_stats": 380,
                        "base_stats": lua.table_from(
                            [
                                lua.table_from({"value": 0.795}),
                                lua.table_from({"value": 0.795}),
                                lua.table_from({"value": 0.795}),
                                lua.table_from({"value": 0.795}),
                                lua.table_from({"value": 0.62}),
                            ]
                        ),
                    }
                )
            }
        ),
        lua.table_from(
            {"item": lua.table_from({"gear_id": "favorite", "item_type": "WEAPON_MELEE", "rating": 0})}
        ),
        lua.table_from(
            {
                "item": lua.table_from(
                    {
                        "gear_id": "equipped_weapon",
                        "item_type": "WEAPON_MELEE",
                        "rating": 0,
                        "equipped": True,
                        "slots": lua.table_from(["slot_primary"]),
                    }
                )
            }
        ),
    )
    assert perfect_sort_ids == (
        "equipped_weapon",
        "favorite",
        "perfect_62",
        "perfect_61",
        "perfect_60",
        "ordinary_weapon",
    )

    # Unset (first load) prioritizes perfect rolls, like the data.lua default.
    mod.settings.prioritize_perfect_roll_weapons = None
    unset_perfect_first = lua.execute(
        "local view, ordinary, perfect = ...; return view._sort_options[1].sort_function(perfect, ordinary)",
        sortable_view,
        lua.table_from(
            {"item": lua.table_from({"gear_id": "ordinary_weapon", "item_type": "WEAPON_MELEE", "rating": 100})}
        ),
        lua.table_from(
            {
                "item": lua.table_from(
                    {
                        "gear_id": "perfect_60",
                        "item_type": "WEAPON_MELEE",
                        "rating": 1,
                        "total_stats": 380,
                        "base_stats": lua.table_from(
                            [lua.table_from({"value": value}) for value in (0.8, 0.8, 0.8, 0.8, 0.6)]
                        ),
                    }
                )
            }
        ),
    )
    assert unset_perfect_first is True
    mod.settings.prioritize_perfect_roll_weapons = True

    # Comparator-side integration calls scale linearly with inventory size.
    # table.sort compares entries O(n log n) times, but each entry's protected
    # equipped/favorite/perfect-roll priority is resolved once per generation.
    large_sort_counts = lua.execute(
        r"""
        local view, items = ...
        local original_favorite = TestItems.is_item_id_favorited
        local favorite_calls = 0
        local equipped_calls = 0
        local original_equipped = view.is_item_equipped_in_any_slot
        TestItems.is_item_id_favorited = function(gear_id)
            favorite_calls = favorite_calls + 1
            return original_favorite(gear_id)
        end
        view.is_item_equipped_in_any_slot = function(self, item, slots)
            equipped_calls = equipped_calls + 1
            return original_equipped(self, item, slots)
        end

        local entries = {}
        for index = 1, 200 do
            entries[index] = {
                item = {
                    gear_id = "large_" .. tostring(index),
                    rating = 201 - index,
                    slots = {"slot_primary"},
                },
            }
        end
        table.sort(entries, view._sort_options[1].sort_function)
        TestItems.is_item_id_favorited = original_favorite
        view.is_item_equipped_in_any_slot = original_equipped

        return favorite_calls, equipped_calls
        """,
        sortable_view,
        globals_.TestItems,
    )
    assert large_sort_counts[0] <= 200
    assert large_sort_counts[1] <= 200

    armoury_view = lua.execute(
        r"""
        return {
            __class_name = "CreditsVendorView",
            _optional_store_service = nil,
            _sort_options = {
                {
                    sort_function = function(left, right)
                        return left.item.rating > right.item.rating
                    end,
                },
            },
        }
        """
    )
    features.configure_armoury_sort_options(mod, armoury_view)
    armoury_sort_ids = lua.execute(
        r"""
        local view, ordinary, perfect, favorite = ...
        local entries = {ordinary, perfect, favorite}

        table.sort(entries, view._sort_options[1].sort_function)

        return entries[1].item.gear_id, entries[2].item.gear_id, entries[3].item.gear_id
        """,
        armoury_view,
        lua.table_from({"item": lua.table_from({"gear_id": "armoury_ordinary", "item_type": "WEAPON_MELEE", "rating": 100})}),
        lua.table_from(
            {
                "item": lua.table_from(
                    {
                        "gear_id": "armoury_perfect",
                        "item_type": "WEAPON_MELEE",
                        "rating": 1,
                        "total_stats": 380,
                        "base_stats": lua.table_from(
                            [
                                lua.table_from({"value": 0.8}),
                                lua.table_from({"value": 0.8}),
                                lua.table_from({"value": 0.8}),
                                lua.table_from({"value": 0.8}),
                                lua.table_from({"value": 0.6}),
                            ]
                        ),
                    }
                )
            }
        ),
        lua.table_from({"item": lua.table_from({"gear_id": "favorite", "item_type": "WEAPON_MELEE", "rating": 0})}),
    )
    assert armoury_sort_ids == ("favorite", "armoury_perfect", "armoury_ordinary")

    globals_.armoury_view = armoury_view
    lua.execute(
        r"""
        TestArmouryPanel = {
            disable_input = function(self, disabled)
                self.input_disabled = disabled
            end,
            present_grid_layout = function(self, entries, blueprints)
                self.entries = entries
                self.blueprints = blueprints
				self.present_calls = (self.present_calls or 0) + 1
            end,
            _grid = {},
            select_first_index = function(self)
                self.selected_index = 1
            end,
            select_grid_index = function(self, index)
                self.selected_index = index
            end,
            selected_grid_index = function(self)
                return self.selected_index
            end,
            set_pivot_offset = function(self, x, y)
                self.pivot_x = x
                self.pivot_y = y
                self.pivot_set_calls = (self.pivot_set_calls or 0) + 1
            end,
            set_visibility = function(self, visible)
                self.visible = visible
                self._visible = visible
				self.visibility_calls = (self.visibility_calls or 0) + 1
            end,
            update_grid_height = function(self, grid_height, mask_height)
                self.grid_height = grid_height
                self.mask_height = mask_height
            end,
        }
        TestArmouryLegend = {
            add_entry = function(self, display_name, input_action, visibility_function, callback, alignment)
                self.display_name = display_name
                self.input_action = input_action
                self.visibility_function = visibility_function
                self.alignment = alignment

                return "store_focus_legend"
            end,
            remove_entry = function(self, id)
                self.removed_id = id
            end,
        }
        armoury_view._item_grid = {
            disabled = false,
            selected_index = 2,
            disable_input = function(self, disabled)
                self.disabled = disabled
            end,
            input_disabled = function(self)
                return self.disabled
            end,
            _grid = {},
            select_grid_index = function(self, index)
                self.selected_index = index
            end,
            selected_grid_index = function(self)
                return self.selected_index
            end,
            trigger_sort_index = function(self, index)
                self.triggered_sort_index = index
            end,
        }
        armoury_view._using_cursor_navigation = false
        armoury_view._parent = {
            _element = function(self, id)
                return id == "input_legend" and TestArmouryLegend or nil
            end,
        }
        armoury_view._add_element = function()
            return TestArmouryPanel
        end
        """
    )
    assert features.setup_armoury_native_sort_panel(mod, layout, armoury_view, lua.table_from({})) is True
    assert armoury_view._better_inventory_armoury_native_sort_panel.visible is True
    # The first frame is sized to its rows, not the 520 maximum.
    assert globals_.TestArmouryPanel.grid_height < 520
    assert globals_.TestArmouryPanel.pivot_x == 1450
    assert globals_.TestArmouryPanel.pivot_y == 100
    pivot_set_calls_after_setup = globals_.TestArmouryPanel.pivot_set_calls
    features.update_armoury_native_sort_panel(armoury_view)
    assert globals_.TestArmouryPanel.pivot_set_calls == pivot_set_calls_after_setup
    assert globals_.TestArmouryLegend.display_name == "better_inventory_toggle_panel_focus"
    assert globals_.TestArmouryLegend.input_action == "navigate_secondary_right_pressed"
    assert globals_.TestArmouryLegend.alignment == "right_alignment"
    assert globals_.TestArmouryLegend.visibility_function() is True

    armoury_focus_input = lua.execute(
        "return {actions = {}, get = function(self, action) return self.actions[action] == true end}"
    )
    armoury_focus_input.actions["navigate_secondary_right_pressed"] = True
    assert (
        features.capture_armoury_sort_panel_controller_focus(
            mod, armoury_view, armoury_focus_input
        )
        is True
    )
    assert armoury_view._item_grid.disabled is True
    assert armoury_view._item_grid.selected_index is None
    assert globals_.TestArmouryPanel.input_disabled is False
    assert globals_.TestArmouryPanel.selected_index == 1
    assert features.armoury_sort_panel_controller_focused(armoury_view) is True
    armoury_focus_input.actions["navigate_secondary_right_pressed"] = False
    armoury_view._optional_store_service = "get_all_characters_store_custom"
    assert (
        features.capture_armoury_sort_panel_controller_focus(
            mod, armoury_view, armoury_focus_input
        )
        is True
    )
    armoury_view._optional_store_service = None
    armoury_focus_input.actions["navigate_secondary_right_pressed"] = True
    assert (
        features.capture_armoury_sort_panel_controller_focus(
            mod, armoury_view, armoury_focus_input
        )
        is False
    )
    assert armoury_view._item_grid.disabled is False
    assert armoury_view._item_grid.selected_index == 2
    armoury_focus_input.actions["navigate_secondary_right_pressed"] = False

    # Native weapon/curio comparison occupies the panel's right-hand space.
    # Hide the existing panel without rebuilding it, then restore the same
    # element as soon as comparison closes.
    panel_present_calls = globals_.TestArmouryPanel.present_calls
    armoury_view._item_compare_toggled = True
    features.update_armoury_native_sort_panel(armoury_view)
    assert globals_.TestArmouryPanel.visible is False
    assert globals_.TestArmouryPanel.present_calls == panel_present_calls
    assert globals_.TestArmouryLegend.visibility_function() is False
    armoury_view._item_compare_toggled = False
    features.update_armoury_native_sort_panel(armoury_view)
    assert globals_.TestArmouryPanel.visible is True
    assert globals_.TestArmouryPanel.present_calls == panel_present_calls
    assert globals_.TestArmouryLegend.visibility_function() is True

    # Repeated Compare presses remain scalar visibility writes. Stress both
    # edges after warming the ordinary composition probe, then prove that the
    # same panel, row layout and controller legend survive without retained
    # Lua growth or a presentation rebuild.
    (
        toggle_memory_before,
        toggle_memory_after,
        toggle_same_panel,
        toggle_same_entries,
        toggle_same_legend,
        toggle_same_legend_id,
        toggle_present_calls,
    ) = lua.execute(
        r"""
		local features, view = ...
		local panel = view._better_inventory_armoury_native_sort_panel
		local entries = panel.entries
		local legend = view._better_inventory_armoury_controller_legend
		local legend_id = view._better_inventory_armoury_controller_legend_id

		for index = 1, 32 do
			view._item_compare_toggled = true
			features.update_armoury_native_sort_panel(view)
			view._item_compare_toggled = false
			features.update_armoury_native_sort_panel(view)
		end

		collectgarbage("collect")
		local memory_before = collectgarbage("count")

		for index = 1, 2000 do
			view._item_compare_toggled = true
			features.update_armoury_native_sort_panel(view)
			view._item_compare_toggled = false
			features.update_armoury_native_sort_panel(view)
		end

		collectgarbage("collect")

		return memory_before,
			collectgarbage("count"),
			panel == view._better_inventory_armoury_native_sort_panel,
			entries == panel.entries,
			legend == view._better_inventory_armoury_controller_legend,
			legend_id == view._better_inventory_armoury_controller_legend_id,
			panel.present_calls
		""",
        features,
        armoury_view,
    )
    assert toggle_same_panel is True
    assert toggle_same_entries is True
    assert toggle_same_legend is True
    assert toggle_same_legend_id is True
    assert toggle_present_calls == panel_present_calls
    assert toggle_memory_after <= toggle_memory_before + 4

    lua.execute(
        r"""
        armoury_view._ui_scenegraph = {canvas = {size = {2560, 1440}}}
        armoury_view._scenegraph_world_position = function()
            return {100, 50, 0}
        end
		armoury_view._weapon_stats = {
			scenegraph_world_position = function()
				return {900, 120, 0}
			end,
			_scenegraph_size = function()
				return 500, 600
			end,
		}
		armoury_view._context = {
			parent = {
				_scenegraph_world_position = function()
					return {1380, -65, 0}
				end,
				_scenegraph_size = function()
					return 540, 224
				end,
			},
		}
        """
    )
    features.update_armoury_native_sort_panel(armoury_view)
    assert globals_.TestArmouryPanel.pivot_x == 1424
    assert globals_.TestArmouryPanel.pivot_y == 175
    assert globals_.TestArmouryPanel.entries[1].initial_content.label == "inventory_sorting_inventory_label"
    assert globals_.TestArmouryPanel.entries[5].initial_content.label == "armoury_native_sorting_header"
    assert len(globals_.TestArmouryPanel.entries) == 6
    # Equipped and favorited items are separate priorities.
    assert globals_.TestArmouryPanel.entries[2].option_index == "priority_prioritize_equipped_favorites"
    assert globals_.TestArmouryPanel.entries[3].option_index == "priority_prioritize_favorites"
    # Unset settings (first load) show every priority on, like data.lua.
    assert globals_.TestArmouryPanel.entries[4].option_index == "priority_prioritize_perfect_roll_weapons"
    saved_perfect_priority = mod.settings.prioritize_perfect_roll_weapons
    mod.settings.prioritize_perfect_roll_weapons = None
    unset_priority_widget = lua.table_from({"content": lua.table_from({})})
    globals_.TestArmouryPanel.entries[4].refresh(unset_priority_widget)
    assert unset_priority_widget.content.checked is True
    mod.settings.prioritize_perfect_roll_weapons = saved_perfect_priority
    priority_passes = globals_.TestArmouryPanel.entries[2].pass_template
    assert priority_passes[2].style.offset[1] == 8
    assert priority_passes[3].style.offset[1] == 8
    assert priority_passes[4].style.offset[1] == 8
    assert priority_passes[5].style.offset[1] == 36

    option_widget = lua.table_from({"content": lua.table_from({})})
    option_blueprint = globals_.TestArmouryPanel.blueprints.better_inventory_armoury_native_sort
    option_blueprint.init(None, option_widget, globals_.TestArmouryPanel.entries[6])
    option_widget.content.hotspot.pressed_callback()
    assert armoury_view._item_grid.triggered_sort_index == 1

    native_header_widget = lua.table_from({"content": lua.table_from({})})
    header_blueprint = globals_.TestArmouryPanel.blueprints.better_inventory_armoury_native_sort
    header_blueprint.init(None, native_header_widget, globals_.TestArmouryPanel.entries[5])
    native_header_widget.content.hotspot.pressed_callback()
    features.update_armoury_native_sort_panel(armoury_view)
    assert len(globals_.TestArmouryPanel.entries) == 5
    assert globals_.TestArmouryPanel.entries[5].initial_content.label == "armoury_native_sorting_header"
    assert globals_.TestArmouryPanel.entries[5].initial_content.chevron == ">"

    header_widget = lua.table_from({"content": lua.table_from({})})
    header_blueprint.init(None, header_widget, globals_.TestArmouryPanel.entries[1])
    header_widget.content.hotspot.pressed_callback()
    assert armoury_view._better_inventory_armoury_native_sort_rebuild_pending is True
    features.update_armoury_native_sort_panel(armoury_view)
    assert len(globals_.TestArmouryPanel.entries) == 2
    assert globals_.TestArmouryPanel.entries[2].initial_content.label == "armoury_native_sorting_header"
    assert globals_.TestArmouryPanel.entries[2].initial_content.chevron == ">"

    # Disable must restore controller ownership and remove the live legend
    # action while the vendor view remains open.
    armoury_focus_input.actions["navigate_secondary_right_pressed"] = True
    assert features.capture_armoury_sort_panel_controller_focus(
        mod, armoury_view, armoury_focus_input
    ) is True
    armoury_focus_input.actions["navigate_secondary_right_pressed"] = False
    assert armoury_view._item_grid.disabled is True
    features.disable_inventory_views()
    assert armoury_view._item_grid.disabled is False
    assert armoury_view._item_grid.selected_index == 2
    assert globals_.TestArmouryPanel.visible is False
    assert globals_.TestArmouryLegend.removed_id == "store_focus_legend"
    assert armoury_view._better_inventory_armoury_controller_legend is None

    features.unregister_armoury_view(armoury_view)
    assert globals_.TestArmouryLegend.removed_id == "store_focus_legend"
    assert armoury_view._sort_options[1]._better_inventory_original_sort is None
    assert armoury_view._better_inventory_armoury_native_sort_panel is None
    assert armoury_view._better_inventory_armoury_native_sort_widgets is None
    assert armoury_view._better_inventory_armoury_sort_layout is None
    mod.settings.prioritize_perfect_roll_weapons = False

    mod.settings.prioritize_equipped_favorites = False
    rating_first = lua.execute(
        r"""
        local view, high, low = ...
        return view._sort_options[1].sort_function(high, low)
        """,
        sortable_view,
        lua.table_from({"item": lua.table_from({"gear_id": "high", "rating": 100})}),
        lua.table_from(
            {
                "item": lua.table_from(
                    {"gear_id": "low", "rating": 1, "equipped": True, "slots": lua.table_from(["slot_attachment_1"])}
                )
            }
        ),
    )
    assert rating_first is True

    mod.settings.prioritize_equipped_favorites = True
    sortable_view._widgets_by_name = lua.table_from(
        {toggle_id: adjusted.widget_definitions[toggle_id]}
    )
    melee_view._widgets_by_name = lua.table_from(
        {toggle_id: melee_definitions.widget_definitions[toggle_id]}
    )
    sortable_view._selected_sort_option_index = 1
    sortable_view._sort_grid_layout = lua.eval(
        "function(self, sort_function) self.resorted = sort_function ~= nil end"
    )
    melee_view._sort_options = sortable_view._sort_options
    melee_view._selected_sort_option_index = 1
    melee_view._sort_grid_layout = lua.eval(
        "function(self, sort_function) self.resorted = sort_function ~= nil end"
    )
    features.bind_inventory_sort_toggle(mod, layout, sortable_view)
    features.bind_inventory_sort_toggle(mod, layout, melee_view)
    sortable_view._widgets_by_name[toggle_id].content.hotspot.pressed_callback()
    assert mod.settings.prioritize_equipped_favorites is False
    assert sortable_view.resorted is not True and melee_view.resorted is not True
    assert sortable_view._better_inventory_resort_pending is True and melee_view._better_inventory_resort_pending is True
    assert features.flush_inventory_resort(mod, layout, sortable_view) is True and features.flush_inventory_resort(mod, layout, melee_view) is True
    assert sortable_view.resorted is True and melee_view.resorted is True

    # Panel toggles bypass on_setting_changed, so an active search must be told here.
    refreshed_settings = []
    previous_search_refresh = features.search_settings_changed
    features.search_settings_changed = lua.eval("function(f) return function(id) f(id) end end")(refreshed_settings.append)
    mod.settings.prioritize_equipped_favorites = True
    features.sync_inventory_sort_setting(mod, layout)
    features.search_settings_changed = previous_search_refresh
    assert refreshed_settings == ["prioritize_equipped_favorites"]
    assert sortable_view._widgets_by_name[toggle_id].content.checked is True
    assert melee_view._widgets_by_name[toggle_id].content.checked is True

    sortable_view.resorted = False
    sortable_view._discard_items_element = lua.table_from({})
    mod.settings.prioritize_equipped_favorites = False
    features.sync_inventory_sort_setting(mod, layout)
    assert sortable_view._widgets_by_name[toggle_id].content.checked is False
    assert features.flush_inventory_resort(mod, layout, sortable_view) is True and sortable_view.resorted is False

    sortable_view._discard_items_element = None
    features.resort_inventory(mod, layout, sortable_view)
    assert sortable_view.resorted is True

    # An equip/favorite callback may request several sorts during one native
    # grid traversal. Coalesce them, flush once after update, and quarantine a
    # compatibility hook that throws instead of crashing every later frame.
    deferred_view = lua.execute(
        r"""
        return {
            __class_name = "InventoryWeaponsView",
            slot_kind = "slot_primary",
            _selected_sort_option_index = 1,
            _sort_options = {{sort_function = function() return false end}},
            _sort_grid_layout = function(self)
                self.deferred_sort_count = (self.deferred_sort_count or 0) + 1
            end,
        }
        """
    )
    assert features.request_inventory_resort(deferred_view) is True
    assert features.request_inventory_resort(deferred_view) is True
    assert deferred_view.deferred_sort_count is None
    assert features.flush_inventory_resort(mod, layout, deferred_view) is True
    assert deferred_view.deferred_sort_count == 1

    # ItemSorting can replace the option table without refreshing Darktide's
    # selected-option pointer. Deferred resorts follow native indexed lookup.
    lua.execute(
        r"""
        local view = ...
        view.current_sort = function() return true end
        view.stale_sort = function() return false end
        view._sort_options = {{sort_function = view.current_sort}}
        view._selected_sort_option = {sort_function = view.stale_sort}
        view._sort_grid_layout = function(self, sort_function)
            self.used_current_sort = sort_function == self.current_sort
        end
        """,
        deferred_view,
    )
    assert features.request_inventory_resort(deferred_view) is True
    assert features.flush_inventory_resort(mod, layout, deferred_view) is True
    assert deferred_view.used_current_sort is True

    deferred_view._sort_grid_layout = lua.eval('function() error("foreign sort failure") end')
    quarantine_mod = lua.table_from({"warning": lua.eval("function() end")})
    assert features.request_inventory_resort(deferred_view) is True
    assert features.flush_inventory_resort(quarantine_mod, layout, deferred_view) is False
    assert deferred_view._better_inventory_resort_faulted is True
    assert features.request_inventory_resort(deferred_view) is False
    features.unregister_inventory_view(deferred_view)
    assert deferred_view._better_inventory_resort_faulted is None

    mod.settings.prioritize_equipped_favorites = True
    features.sync_inventory_sort_setting(mod, layout)

    mod.settings.quick_discard_rarity = 1
    mod.settings.quick_discard_max_item_level = 500
    mod.settings.quick_discard_include_melee = True
    mod.settings.quick_discard_include_ranged = True
    mod.settings.quick_discard_include_curios = True
    mod.settings.quick_discard_protect_perfect_weapons = True
    mod.settings.quick_discard_protect_above_equipped_level = True
    mod.settings.quick_discard_protect_high_level_curios = True
    mod.settings.quick_discard_curio_protection_level = 410
    mod.settings.quick_discard_show_type_breakdown = True
    mod.settings.quick_discard_show_summary_notification = True
    mod.settings.quick_discard_disable_no_eligible_notification = False
    mod.settings.quick_discard_mode = "manual"
    mod.settings.quick_discard_skip_automatic_confirmation = False
    quick_discard_view = lua.execute(
        r"""
        return {
            __class_name = "InventoryWeaponsView",
            slot_kind = "slot_primary",
            is_item_equipped_in_any_slot = function(self, item)
                return item.equipped == true
            end,
			_preview_player = {
				profile = function()
					return {
						loadout = {},
						loadout_item_ids = {},
					}
				end,
			},
            _offer_items_layout = {},
        }
        """
    )
    quick_discard_view._offer_items_layout = lua.table_from(
        [
            lua.table_from(
                {
                    "item": lua.table_from(
                        {
                            "gear_id": "eligible",
                            "item_type": "WEAPON_MELEE",
                            "level": 300,
                            "rarity": 1,
                            "total_stats": 300,
                            "base_stats": lua.table_from([1, 2, 3, 4, 5]),
                            "slots": lua.table_from(["slot_primary"]),
                        }
                    )
                }
            ),
            lua.table_from(
                {
                    "item": lua.table_from(
                        {
                            "gear_id": "perfect",
                            "item_type": "WEAPON_MELEE",
                            "level": 500,
                            "rarity": 1,
                            "total_stats": 380,
                            "base_stats": lua.table_from(
                                [
                                    lua.table_from({"value": 0.8}),
                                    lua.table_from({"value": 0.8}),
                                    lua.table_from({"value": 0.8}),
                                    lua.table_from({"value": 0.8}),
                                    lua.table_from({"value": 0.6}),
                                ]
                            ),
                            "slots": lua.table_from(["slot_primary"]),
                        }
                    )
                }
            ),
            lua.table_from(
                {
                    "item": lua.table_from(
                        {
                            "gear_id": "equipped_candidate",
                            "item_type": "WEAPON_MELEE",
                            "level": 250,
                            "rarity": 1,
                            "total_stats": 250,
                            "equipped": True,
                            "slots": lua.table_from(["slot_primary"]),
                        }
                    )
                }
            ),
            lua.table_from(
                {
                    "item": lua.table_from(
                        {
                            "gear_id": "inactive_preset_candidate",
                            "item_type": "WEAPON_MELEE",
                            "level": 300,
                            "rarity": 1,
                            "total_stats": 300,
                            "slots": lua.table_from(["slot_primary"]),
                        }
                    )
                }
            ),
            lua.table_from(
                {
                    "item": lua.table_from(
                        {
                            "gear_id": "higher_than_equipped",
                            "item_type": "WEAPON_MELEE",
                            "level": 350,
                            "rarity": 1,
                            "total_stats": 350,
                            "slots": lua.table_from(["slot_primary"]),
                        }
                    )
                }
            ),
        ]
    )
    globals_.TestProfileUtils.presets = lua.table_from(
        [
            lua.table_from(
                {
                    "loadout": lua.table_from(
                        {"slot_primary": "inactive_preset_candidate"}
                    )
                }
            )
        ]
    )
    candidates = features.quick_discard_candidates(mod, layout, quick_discard_view)
    assert len(candidates) == 1
    assert candidates[1].gear_id == "eligible"

    # Native get_profile_presets returns nil before save data loads; that is
    # unknown preset protection, so manual discard fails closed like automatic.
    saved_presets = globals_.TestProfileUtils.presets
    globals_.TestProfileUtils.presets = None
    assert len(features.quick_discard_candidates(mod, layout, quick_discard_view)) == 0
    globals_.TestProfileUtils.presets = saved_presets

    # A legacy equipped item whose level cannot be read must protect its entire
    # item category instead of crashing manual discard or weakening the ceiling.
    unreadable_equipped_view = lua.execute(
        r"""
        return {
            __class_name = "InventoryWeaponsView",
            slot_kind = "slot_secondary",
            is_item_equipped_in_any_slot = function()
                return false
            end,
            _preview_player = {
                profile = function()
                    return {
                        loadout = {
                            slot_secondary = "unreadable_equipped",
                        },
                        loadout_item_ids = {},
                    }
                end,
            },
            _offer_items_layout = {
                {
                    item = {
                        gear_id = "unreadable_equipped",
                        item_type = "WEAPON_RANGED",
                        rarity = 1,
                        unreadable = true,
                        slots = {"slot_secondary"},
                    },
                },
                {
                    item = {
                        gear_id = "would_be_candidate",
                        item_type = "WEAPON_RANGED",
                        level = 300,
                        rarity = 1,
                        total_stats = 300,
                        slots = {"slot_secondary"},
                    },
                },
            },
        }
        """
    )
    assert len(features.quick_discard_candidates(mod, layout, unreadable_equipped_view)) == 0

    mod.settings.quick_discard_protect_above_equipped_level = False
    unprotected_level_candidates = features.quick_discard_candidates(
        mod, layout, quick_discard_view
    )
    assert {unprotected_level_candidates[index].gear_id for index in range(1, len(unprotected_level_candidates) + 1)} == {
        "eligible",
        "higher_than_equipped",
    }
    mod.settings.quick_discard_protect_above_equipped_level = True
    assert features.is_perfect_roll_weapon(quick_discard_view._offer_items_layout[2].item) is True
    anomalous_perfect_roll = lua.table_from(
        {
            "item_type": "WEAPON_MELEE",
            "total_stats": 380,
            "base_stats": lua.table_from(
                [
                    lua.table_from({"value": 0.7975}),
                    lua.table_from({"value": 0.7975}),
                    lua.table_from({"value": 0.7975}),
                    lua.table_from({"value": 0.7975}),
                    lua.table_from({"value": 0.61}),
                ]
            ),
        }
    )
    assert features.is_perfect_roll_weapon(anomalous_perfect_roll) is True
    anomalous_62_perfect_roll = lua.table_from(
        {
            "item_type": "WEAPON_RANGED",
            "total_stats": 380,
            "base_stats": lua.table_from(
                [
                    lua.table_from({"value": 0.795}),
                    lua.table_from({"value": 0.795}),
                    lua.table_from({"value": 0.795}),
                    lua.table_from({"value": 0.795}),
                    lua.table_from({"value": 0.62}),
                ]
            ),
        }
    )
    assert features.is_perfect_roll_weapon(anomalous_62_perfect_roll) is True
    nonperfect_380_roll = lua.table_from(
        {
            "item_type": "WEAPON_MELEE",
            "total_stats": 380,
            "base_stats": lua.table_from(
                [
                    lua.table_from({"value": 0.79}),
                    lua.table_from({"value": 0.79}),
                    lua.table_from({"value": 0.79}),
                    lua.table_from({"value": 0.79}),
                    lua.table_from({"value": 0.64}),
                ]
            ),
        }
    )
    assert features.is_perfect_roll_weapon(nonperfect_380_roll) is False

    underpowered_perfect_roll = lua.table_from(
        {
            "item_type": "WEAPON_MELEE",
            "expertise": 330,
            "total_stats": 280,
            "projected_values": lua.table_from([80, 80, 80, 80, 60]),
            "base_stats": lua.table_from(
                [
                    lua.table_from({"name": "damage", "value": 0.6}),
                    lua.table_from({"name": "mobility", "value": 0.6}),
                    lua.table_from({"name": "finesse", "value": 0.6}),
                    lua.table_from({"name": "penetration", "value": 0.6}),
                    lua.table_from({"name": "defence", "value": 0.4}),
                ]
            ),
        }
    )
    assert features.is_perfect_roll_weapon(underpowered_perfect_roll) is True
    projected_calls = globals_.preview_stats_change_count
    assert features.is_perfect_roll_weapon(underpowered_perfect_roll) is True
    assert globals_.preview_stats_change_count == projected_calls

    underpowered_nonperfect_roll = lua.table_from(
        {
            "item_type": "WEAPON_RANGED",
            "expertise": 330,
            "total_stats": 280,
            "projected_values": lua.table_from([80, 80, 79, 79, 62]),
            "base_stats": underpowered_perfect_roll.base_stats,
        }
    )
    assert features.is_perfect_roll_weapon(underpowered_nonperfect_roll) is False

    mod.settings.quick_discard_keep_health_curios = False
    mod.settings.quick_discard_keep_toughness_curios = True
    mod.settings.quick_discard_keep_wound_curios = True
    mod.settings.quick_discard_keep_stamina_curios = True
    typed_curios = lua.table_from(
        [
            lua.table_from(
                {
                    "gear_id": "health_curio",
                    "item_type": "GADGET",
                    "level": 420,
                    "rarity": 1,
                    "traits": lua.table_from(
                        [
                            lua.table_from(
                                {
                                    "id": "gadget_innate_health_increase",
                                    "value": 1,
                                }
                            )
                        ]
                    ),
                }
            ),
            lua.table_from(
                {
                    "gear_id": "toughness_curio",
                    "item_type": "GADGET",
                    "level": 420,
                    "rarity": 1,
                    "traits": lua.table_from(
                        [
                            lua.table_from(
                                {
                                    "id": "gadget_innate_toughness_increase",
                                    "value": 1,
                                }
                            )
                        ]
                    ),
                }
            ),
            lua.table_from(
                {
                    "gear_id": "wound_curio",
                    "item_type": "GADGET",
                    "level": 420,
                    "rarity": 1,
                    "traits": lua.table_from(
                        [
                            lua.table_from(
                                {
                                    "id": "gadget_innate_max_wounds_increase",
                                    "value": 1,
                                }
                            )
                        ]
                    ),
                }
            ),
            lua.table_from(
                {
                    "gear_id": "stamina_curio",
                    "item_type": "GADGET",
                    "level": 420,
                    "rarity": 1,
                    "traits": lua.table_from(
                        [
                            lua.table_from(
                                {
                                    "id": "gadget_stamina_increase",
                                    "value": 1,
                                }
                            )
                        ]
                    ),
                }
            ),
            lua.table_from(
                {
                    "gear_id": "unknown_curio",
                    "item_type": "GADGET",
                    "level": 420,
                    "rarity": 1,
                    "traits": lua.table_from(
                        [lua.table_from({"id": "gadget_future_primary_blessing"})]
                    ),
                }
            ),
        ]
    )
    typed_curio_candidates = features.quick_discard_candidates_from_items(
        mod, typed_curios, lua.table_from({})
    )
    assert len(typed_curio_candidates) == 1
    assert typed_curio_candidates[1].gear_id == "health_curio"
    # A custom name/colour record is an explicit keep signal from the player.
    mod.settings.custom_item_name_and_colors = lua.table_from(
        {"health_curio": lua.table_from({"name": "Keep me"})}
    )
    assert len(features.quick_discard_candidates_from_items(mod, typed_curios, lua.table_from({}))) == 0
    mod.settings.custom_item_name_and_colors = None
    mod.settings.quick_discard_keep_health_curios = True

    # Curios matching the enabled buyer's acquisition rule remain protected even
    # if the broader high-level Curio discard protection is turned off. Otherwise
    # successive Morningstar passes could buy and then discard the same item type.
    mod.settings.quick_discard_protect_high_level_curios = False
    mod.settings.enable_automatic_curio_acquisition = True
    mod.settings.automatic_curio_min_item_level = 410
    mod.settings.automatic_curio_min_health = 21
    mod.settings.automatic_curio_min_toughness = 17
    mod.settings.automatic_curio_buy_health = True
    mod.settings.automatic_curio_buy_toughness = False
    buyer_protected_candidates = features.quick_discard_candidates_from_items(
        mod, typed_curios, lua.table_from({})
    )
    buyer_candidate_ids = {
        buyer_protected_candidates[index].gear_id
        for index in range(1, len(buyer_protected_candidates) + 1)
    }
    assert "health_curio" not in buyer_candidate_ids
    assert "toughness_curio" in buyer_candidate_ids
    typed_curios[1].traits[1].value = 0.75
    buyer_protected_candidates = features.quick_discard_candidates_from_items(
        mod, typed_curios, lua.table_from({})
    )
    buyer_candidate_ids = {
        buyer_protected_candidates[index].gear_id
        for index in range(1, len(buyer_protected_candidates) + 1)
    }
    assert "health_curio" in buyer_candidate_ids
    typed_curios[1].traits[1].value = 1
    mod.settings.enable_automatic_curio_acquisition = False
    mod.settings.automatic_curio_buy_toughness = True
    mod.settings.quick_discard_protect_high_level_curios = True

    # Health and Toughness roll thresholds are authoritative for their matching
    # primary type. Wound and Stamina Curios continue to use item level.
    mod.settings.quick_discard_curio_protection_level = 450
    mod.settings.quick_discard_protect_health_roll_curios = True
    mod.settings.quick_discard_curio_health_roll = 21
    mod.settings.quick_discard_protect_toughness_roll_curios = False
    roll_candidates = features.quick_discard_candidates_from_items(
        mod, typed_curios, lua.table_from({})
    )
    assert {
        roll_candidates[index].gear_id
        for index in range(1, len(roll_candidates) + 1)
    } == {"toughness_curio", "wound_curio", "stamina_curio"}
    mod.settings.quick_discard_protect_toughness_roll_curios = True
    mod.settings.quick_discard_curio_toughness_roll = 17
    roll_candidates = features.quick_discard_candidates_from_items(
        mod, typed_curios, lua.table_from({})
    )
    assert {
        roll_candidates[index].gear_id
        for index in range(1, len(roll_candidates) + 1)
    } == {"wound_curio", "stamina_curio"}
    typed_curios[1].traits[1].value = 0.75
    mod.settings.quick_discard_curio_protection_level = 410
    roll_candidates = features.quick_discard_candidates_from_items(
        mod, typed_curios, lua.table_from({})
    )
    assert len(roll_candidates) == 1
    assert roll_candidates[1].gear_id == "health_curio"
    typed_curios[1].traits[1].value = 1
    mod.settings.quick_discard_protect_health_roll_curios = False
    mod.settings.quick_discard_protect_toughness_roll_curios = False

    # P22: a scan reads each setting once instead of ~10 times per Curio, and
    # the next scan still sees a changed setting immediately.
    lua.execute(
        '''
        scan_curios = {}
        for index = 1, 120 do
            scan_curios[index] = {gear_id = "scan_curio_" .. index, item_type = "GADGET", level = 400, rarity = 1,
                traits = {{id = "gadget_innate_health_increase", value = 1}}}
        end
        scan_get_calls = 0
        scan_real_get = test_mod.get
        test_mod.get = function(self, setting_id) scan_get_calls = scan_get_calls + 1 return scan_real_get(self, setting_id) end
        '''
    )
    scan_candidates = features.quick_discard_candidates_from_items(mod, lua.globals().scan_curios, lua.table_from({}))
    assert len(scan_candidates) == 120
    assert lua.globals().scan_get_calls <= 30, lua.globals().scan_get_calls
    mod.settings.quick_discard_curio_protection_level = 300
    assert len(features.quick_discard_candidates_from_items(mod, lua.globals().scan_curios, lua.table_from({}))) == 0
    mod.settings.quick_discard_curio_protection_level = 410
    assert len(features.quick_discard_candidates_from_items(mod, lua.globals().scan_curios, lua.table_from({}))) == 120
    lua.execute("test_mod.get = scan_real_get")
    # The primary trait is resolved once per Curio even when both the buyer and
    # the high-level protection checks run.
    mod.settings.enable_automatic_curio_acquisition = True
    mod.settings.automatic_curio_min_item_level = 300
    mod.settings.automatic_curio_buy_health = False
    lua.execute(
        '''
        trait_resolve_calls = 0
        trait_real_resolve = TestCurioValues.resolve
        TestCurioValues.resolve = function(...) trait_resolve_calls = trait_resolve_calls + 1 return trait_real_resolve(...) end
        '''
    )
    assert len(features.quick_discard_candidates_from_items(mod, lua.globals().scan_curios, lua.table_from({}))) == 120
    lua.execute("TestCurioValues.resolve = trait_real_resolve")
    assert lua.globals().trait_resolve_calls == 120, lua.globals().trait_resolve_calls
    mod.settings.enable_automatic_curio_acquisition = False
    mod.settings.automatic_curio_buy_health = True

    features.request_quick_discard(mod, layout, quick_discard_view)
    assert quick_discard_view._better_inventory_discard_pending is True
    assert globals_.captured_popup.title_text_unlocalized == "quick_discard_confirmation_title"
    globals_.TestItems.favorites.eligible = True
    globals_.captured_popup.options[1].callback()
    assert quick_discard_view._better_inventory_discard_pending is False
    assert globals_.captured_discard_ids is None

    globals_.TestItems.favorites.eligible = False
    globals_.captured_notification = None
    features.request_quick_discard(mod, layout, quick_discard_view)
    globals_.captured_popup.options[1].callback()
    assert globals_.captured_discard_ids[1] == "eligible"
    # The native event does not expose its asynchronous backend result, so a
    # manual dispatch must not claim that deletion already succeeded.
    assert globals_.captured_notification is None

    # A missing popup dispatcher must fail closed and release the per-view lock.
    popup_trigger = globals_.Managers.event.trigger
    globals_.Managers.event.trigger = None
    features.request_quick_discard(mod, layout, quick_discard_view)
    assert quick_discard_view._better_inventory_discard_pending is False
    globals_.Managers.event.trigger = popup_trigger

    globals_.captured_notification = None
    mod.settings.quick_discard_show_summary_notification = False
    features.request_quick_discard(mod, layout, quick_discard_view)
    globals_.captured_popup.options[1].callback()
    assert globals_.captured_notification is None
    mod.settings.quick_discard_show_summary_notification = True

    quick_discard_view._parent = lua.table_from(
        {
            "_inventory_items": lua.table_from(
                {
                    "global_melee": lua.table_from(
                        {
                            "gear_id": "global_melee",
                            "item_type": "WEAPON_MELEE",
                            "level": 300,
                            "rarity": 1,
                            "total_stats": 300,
                            "slots": lua.table_from(["slot_primary"]),
                        }
                    ),
                    "global_ranged": lua.table_from(
                        {
                            "gear_id": "global_ranged",
                            "item_type": "WEAPON_RANGED",
                            "level": 300,
                            "rarity": 1,
                            "total_stats": 300,
                            "slots": lua.table_from(["slot_secondary"]),
                        }
                    ),
                    "global_curio": lua.table_from(
                        {
                            "gear_id": "global_curio",
                            "item_type": "GADGET",
                            "level": 300,
                            "rarity": 1,
                            "slots": lua.table_from(["slot_trinket_1"]),
                        }
                    ),
                }
            )
        }
    )
    global_candidates = features.quick_discard_candidates(mod, layout, quick_discard_view)
    assert len(global_candidates) == 3
    features.request_quick_discard(mod, layout, quick_discard_view)
    confirmation_description = globals_.captured_popup.description_text_unlocalized
    assert "quick_discard_summary_melee_singular" in confirmation_description
    assert "quick_discard_summary_ranged_singular" in confirmation_description
    assert "quick_discard_summary_curio_singular" in confirmation_description
    globals_.captured_popup.options[2].callback()
    mod.settings.quick_discard_show_type_breakdown = False
    features.request_quick_discard(mod, layout, quick_discard_view)
    assert (
        "quick_discard_summary_melee_singular"
        not in globals_.captured_popup.description_text_unlocalized
    )
    globals_.captured_popup.options[2].callback()
    mod.settings.quick_discard_show_type_breakdown = True

    mod.settings.enable_experimental_quick_discard = True
    experimental_definitions = features.add_inventory_sort_toggle_definition(
        mod, layout, definitions, quick_discard_view
    )
    curio_experimental_definitions = features.add_inventory_sort_toggle_definition(
        mod, layout, definitions, view
    )
    assert experimental_definitions.scenegraph_definition["better_inventory_quick_discard"] is not None
    assert experimental_definitions.scenegraph_definition["better_inventory_discard_protection"] is not None
    assert experimental_definitions.scenegraph_definition["better_inventory_discard_curio_protection"] is not None
    assert experimental_definitions.scenegraph_definition["better_inventory_discard_curio_level"] is not None
    assert experimental_definitions.scenegraph_definition["better_inventory_discard_label"] is not None
    assert experimental_definitions.scenegraph_definition["better_inventory_discard_max_level"] is not None
    assert experimental_definitions.scenegraph_definition["better_inventory_discard_melee"] is not None
    assert experimental_definitions.scenegraph_definition["better_inventory_discard_ranged"] is not None
    assert experimental_definitions.scenegraph_definition["better_inventory_discard_curio"] is not None
    assert experimental_definitions.scenegraph_definition["better_inventory_discard_mode"] is not None
    assert experimental_definitions.scenegraph_definition["better_inventory_discard_skip_confirmation"] is not None
    assert experimental_definitions.scenegraph_definition["better_inventory_quick_discard"].size[1] == 405
    assert curio_experimental_definitions.scenegraph_definition["better_inventory_quick_discard"].size[1] == 405
    assert curio_experimental_definitions.scenegraph_definition["better_inventory_discard_max_level"].size[1] == 405
    assert curio_experimental_definitions.scenegraph_definition["better_inventory_discard_label"].size[1] == 530
    assert (
        experimental_definitions.scenegraph_definition["better_inventory_quick_discard"].position[1]
        == experimental_definitions.scenegraph_definition[toggle_id].position[1]
    )
    assert (
        experimental_definitions.widget_definitions["better_inventory_discard_label"].content.label
        == "inventory_manual_discard_management_inventory_label"
    )
    quick_discard_passes = experimental_definitions.widget_definitions[
        "better_inventory_quick_discard"
    ].pass_template
    rarity_hotspot_pass = next(
        quick_discard_passes[index]
        for index in range(1, len(quick_discard_passes) + 1)
        if quick_discard_passes[index].content_id == "rarity_hotspot"
    )
    nested_visible_content = lua.eval("{parent = {visible = true}}")
    assert rarity_hotspot_pass.visibility_function(nested_visible_content) is True

    quick_discard_view._ui_scenegraph = experimental_definitions.scenegraph_definition
    quick_discard_view._widgets_by_name = experimental_definitions.widget_definitions
    quick_discard_view._weapon_options_element = lua.table_from(
        {"_menu_settings": lua.table_from({"grid_size": lua.table_from([420, 300])})}
    )
    features.bind_inventory_sort_toggle(mod, layout, quick_discard_view)
    assert (
        quick_discard_view._widgets_by_name[
            "better_inventory_discard_skip_confirmation"
        ].content.visible
        is False
    )
    quick_discard_view._widgets_by_name[
        "better_inventory_discard_mode"
    ].content.hotspot.pressed_callback()
    assert mod.settings.quick_discard_mode == "automatic"
    # Clicks only mark the view; its next update refreshes the controls.
    features.update_inventory_sort_toggle(mod, layout, quick_discard_view)
    assert (
        quick_discard_view._widgets_by_name[
            "better_inventory_discard_label"
        ].content.label
        == "inventory_automated_discard_management_inventory_label"
    )
    assert (
        quick_discard_view._widgets_by_name[
            "better_inventory_discard_skip_confirmation"
        ].content.visible
        is True
    )
    quick_discard_view._widgets_by_name[
        "better_inventory_discard_skip_confirmation"
    ].content.hotspot.pressed_callback()
    assert mod.settings.quick_discard_skip_automatic_confirmation is True
    quick_discard_view._widgets_by_name[
        "better_inventory_discard_max_level"
    ].content.decrease_hotspot.pressed_callback()
    assert mod.settings.quick_discard_max_item_level == 490
    features.update_inventory_sort_toggle(mod, layout, quick_discard_view)
    assert (
        quick_discard_view._widgets_by_name[
            "better_inventory_discard_max_level"
        ].content.value
        == "490"
    )
    quick_discard_view._widgets_by_name[
        "better_inventory_discard_ranged"
    ].content.hotspot.pressed_callback()
    assert mod.settings.quick_discard_include_ranged is False
    features.update_inventory_sort_toggle(mod, layout, quick_discard_view)
    assert (
        quick_discard_view._widgets_by_name[
            "better_inventory_discard_ranged"
        ].content.checked
        is False
    )
    curio_protection_widget = quick_discard_view._widgets_by_name[
        "better_inventory_discard_curio_protection"
    ]
    curio_level_widget = quick_discard_view._widgets_by_name[
        "better_inventory_discard_curio_level"
    ]
    assert curio_level_widget.content.visible is True
    curio_protection_widget.content.hotspot.pressed_callback()
    assert mod.settings.quick_discard_protect_high_level_curios is False
    features.update_inventory_sort_toggle(mod, layout, quick_discard_view)
    assert curio_level_widget.content.visible is False
    curio_protection_widget.content.hotspot.pressed_callback()
    assert mod.settings.quick_discard_protect_high_level_curios is True
    features.update_inventory_sort_toggle(mod, layout, quick_discard_view)
    assert curio_level_widget.content.visible is True
    # An unset level steps from its data.lua default (410), never from 0.
    saved_curio_level = mod.settings.quick_discard_curio_protection_level
    mod.settings.quick_discard_curio_protection_level = None
    curio_level_widget.content.increase_hotspot.pressed_callback()
    assert mod.settings.quick_discard_curio_protection_level == 420
    mod.settings.quick_discard_curio_protection_level = saved_curio_level

    quick_discard_view._better_inventory_grid_expansion = 80
    quick_discard_view._weapon_stats = view._weapon_stats
    quick_discard_view._discard_items_element = lua.table_from({})
    features.update_inventory_sort_toggle(mod, layout, quick_discard_view)
    assert quick_discard_view._widgets_by_name[sort_label_id].content.visible is True
    assert quick_discard_view._widgets_by_name[toggle_id].content.visible is True
    assert quick_discard_view._widgets_by_name["better_inventory_discard_label"].content.visible is False
    assert quick_discard_view._widgets_by_name["better_inventory_quick_discard"].content.visible is False
    assert quick_discard_view._widgets_by_name["better_inventory_discard_max_level"].content.visible is False
    assert quick_discard_view._ui_scenegraph[sort_label_id].position[1] == -646
    assert quick_discard_view._ui_scenegraph[sort_label_id].position[2] == 474
    assert quick_discard_view._ui_scenegraph[toggle_id].position[1] == -631
    assert quick_discard_view._ui_scenegraph[toggle_id].position[2] == 502

    quick_discard_view._discard_items_element = None
    features.update_inventory_sort_toggle(mod, layout, quick_discard_view)
    assert quick_discard_view._widgets_by_name["better_inventory_discard_label"].content.visible is True
    assert quick_discard_view._widgets_by_name["better_inventory_quick_discard"].content.visible is True
    assert quick_discard_view._ui_scenegraph[sort_label_id].position[1] == 20

    # The invariant scalable panel must retain legacy widgets only as an
    # initialization fallback, present synchronized controls in one managed
    # grid, collapse sections by rebuilding rows, and reduce to Sorting in
    # native discard mode. A stale saved prototype setting is ignored.
    mod.settings.enable_inventory_options_panel_prototype = False
    mod.settings.quick_discard_mode = "manual"
    mod.settings.quick_discard_skip_automatic_confirmation = True
    mod.settings.curio_information_width_percent = 90
    mod.settings.curio_preview_height_percent = 76
    mod.settings.inventory_options_panel_width = 445
    mod.settings.inventory_options_panel_max_height = 360
    mod.settings.inventory_options_panel_row_spacing = 8
    mod.settings.inventory_options_panel_padding_top = 4
    mod.settings.inventory_options_panel_padding_bottom = 4
    mod.settings.inventory_options_panel_padding_left = 10
    mod.settings.inventory_options_panel_padding_right = 10

    narrowed_curio_definitions = features.add_inventory_sort_toggle_definition(
        mod, layout, definitions, view
    )
    assert narrowed_curio_definitions.weapon_stats_grid_settings.grid_size[1] == 465
    assert narrowed_curio_definitions.weapon_stats_grid_settings.mask_size[1] == 517
    assert definitions.weapon_stats_grid_settings.grid_size[1] == 518

    # Reclaim only the oversized Curio preview header in this inventory view.
    curio_stats_grid, curio_stats_blueprints = lua.execute(
        r"""
        local parent = {__class_name = "InventoryWeaponsView"}
        local weapon_stats = {
            _parent = parent,
            _item = {item_type = "GADGET"},
        }

        parent._weapon_stats = weapon_stats

        return weapon_stats, {
            gadget_header = {
                size = {518, 250},
                pass_template = {
                    {style_id = "icon", style = {size = {466, 180}, offset = {0, 30, 3}}},
                    {style_id = "loading", style = {size = {80, 80}, offset = {0, 10, 3}}},
                    {style_id = "gradient_background", style = {size = {518, 125}, offset = {0, 0, 1}}},
                },
            },
            untouched = {marker = {}},
        }
        """
    )
    compact_curio_blueprints = features.compact_inventory_curio_stats_blueprints(
        mod, curio_stats_grid, curio_stats_blueprints
    )
    assert compact_curio_blueprints.gadget_header.size[2] == 190
    assert compact_curio_blueprints.gadget_header.pass_template[1].style.size[1] == 354
    assert compact_curio_blueprints.gadget_header.pass_template[1].style.size[2] == 137
    assert compact_curio_blueprints.gadget_header.pass_template[1].style.offset[2] == 23
    assert compact_curio_blueprints.gadget_header.pass_template[2].style.size[1] == 61
    assert compact_curio_blueprints.gadget_header.pass_template[2].style.size[2] == 61
    assert compact_curio_blueprints.gadget_header.pass_template[3].style.size[2] == 95
    assert curio_stats_blueprints.gadget_header.size[2] == 250
    same_lua_value = lua.eval("function(left, right) return left == right end")
    assert not same_lua_value(
        compact_curio_blueprints.gadget_header,
        curio_stats_blueprints.gadget_header,
    )
    assert same_lua_value(
        compact_curio_blueprints.untouched,
        curio_stats_blueprints.untouched,
    )

    malformed_curio_blueprints = lua.execute(
        "return {gadget_header = {pass_template = {{style_id = 'icon', style = {}}}}}"
    )
    unchanged_malformed = features.compact_inventory_curio_stats_blueprints(
        mod, curio_stats_grid, malformed_curio_blueprints
    )
    assert unchanged_malformed.gadget_header.size is None

    view._weapon_stats._pivot_offset = lua.table_from([680, 60])
    view._weapon_stats._scenegraph_size = lua.eval(
        "function(self, scenegraph_id) return 520, 700 end"
    )

    prototype_view = lua.execute(
        r"""
        local scenegraph, widgets, weapon_stats = ...

        return {
            __class_name = "InventoryWeaponsView",
            slot_kind = "slot_primary",
            _better_inventory_grid_expansion = 80,
            _ui_scenegraph = scenegraph,
            _widgets_by_name = widgets,
            _weapon_stats = weapon_stats,
            _weapon_options_element = {
				_pivot_offset = {1220, 60},
                _menu_settings = {
                    grid_size = {420, 300},
                },
            },
            _scenegraph_world_position = function(self, scenegraph_id)
				if scenegraph_id == "weapon_actions_pivot" then
					return {self.test_actions_x or 1200, 60, 3}
				end

				return {100, 60, 3}
            end,
            _add_element = function(self, class, reference_name, layer, settings)
                local panel = {
                    _parent = self,
                    _ui_scenegraph = {
                        grid_content_pivot = {
                            position = {0, 0, 0},
                        },
                    },
                    menu_settings = settings,
                    visible = false,
                }

                function panel:disable_input(disabled)
                    self.input_disabled = disabled
                end

                function panel:set_visibility(visible)
                    self.visible = visible
                end

                function panel:set_pivot_offset(x, y)
                    self.pivot_x = x
                    self.pivot_y = y
                end

                function panel:update_grid_height(grid_height, mask_height)
                    self.grid_height = grid_height
                    self.mask_height = mask_height
                end

				function panel:length_scrolled()
					return self.scroll_offset or 0
				end

				function panel:scroll_length()
					return self.total_scroll_length or 300
				end

				function panel:set_scrollbar_progress(progress, animate)
					self.restored_scroll_progress = progress
					self.restored_scroll_animated = animate
					self.scroll_offset = progress * self:scroll_length()
				end

                function panel:present_grid_layout(layout, blueprints, on_click, unused_1, unused_2, unused_3, on_presented)
                    self.layout = layout
					self.blueprints = blueprints
                    self.widgets = {}

                    for index = 1, #layout do
                        local entry = layout[index]
                        local content = {}
                        local style = {}

                        for pass_index = 1, #entry.pass_template do
                            local pass = entry.pass_template[pass_index]

                            if pass.content_id then
                                content[pass.content_id] = table.clone(pass.content or {})
                            end

                            if pass.style_id then
                                style[pass.style_id] = table.clone(pass.style or {})
                            end
                        end

                        local widget = {
                            content = content,
                            style = style,
                        }

                        blueprints[entry.widget_type].init(self, widget, entry)
                        self.widgets[entry.control_id] = widget
                    end

					if on_presented then
						on_presented()
					end
                end

                self.prototype_panel = panel

                return panel
            end,
            _remove_element = function(self)
                self.prototype_panel_removed = true
            end,
        }
        """,
        experimental_definitions.scenegraph_definition,
        experimental_definitions.widget_definitions,
        view._weapon_stats,
    )
    fake_view_element_grid = lua.table_from({})
    assert (
        features.setup_inventory_options_panel(
            mod, layout, prototype_view, fake_view_element_grid
        )
        is True
    )
    features.bind_inventory_sort_toggle(mod, layout, prototype_view)
    prototype_panel = prototype_view.prototype_panel
    assert prototype_panel.visible is True
    assert prototype_panel.input_disabled is False
    # Managed ViewElementGrid rows render through an off-screen resource target.
    # Sharing the parent renderer makes the terminal frame visible while leaving
    # that target blank when the inventory view already owns another masked grid.
    assert prototype_panel.menu_settings.use_parent_ui_renderer is None
    assert prototype_panel.menu_settings.grid_size[1] == 425
    assert prototype_panel.menu_settings.mask_size[1] == 445
    assert prototype_panel.menu_settings.edge_padding == 20
    assert prototype_panel.menu_settings.grid_spacing[2] == 8
    assert prototype_panel.menu_settings.top_padding == 4
    assert prototype_panel.menu_settings.bottom_chin == 4
    assert prototype_panel._ui_scenegraph.grid_content_pivot.position[1] == 10
    assert len(prototype_panel.layout) == 20
    assert prototype_panel.grid_height == 360
    # X follows the weapon-information right edge; Y independently follows the
    # bottom edge of Darktide's native Marks/Cosmetics/Inspect buttons.
    assert prototype_panel.pivot_x == 1220
    assert prototype_panel.pivot_y == 375
    prototype_view._weapon_stats._pivot_offset[1] = 760
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_panel.pivot_x == 1300
    prototype_view._weapon_options_element._pivot_offset[2] = 100
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_panel.pivot_x == 1300
    assert prototype_panel.pivot_y == 415
    # Moving only the native buttons horizontally must not detach Sorting from
    # the weapon-information right edge.
    prototype_view._weapon_options_element._pivot_offset[1] = 1800
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_panel.pivot_x == 1300
    prototype_view._weapon_stats._pivot_offset[1] = 680
    prototype_view._weapon_options_element._pivot_offset[1] = 1220
    prototype_view._weapon_options_element._pivot_offset[2] = 60
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_panel.pivot_x == 1220
    assert prototype_panel.pivot_y == 375

    # Before Darktide resolves the native element, fall back to the comparison
    # pivot it normally uses for the final visible placement.
    prototype_view._weapon_options_element._pivot_offset[1] = 0
    prototype_view._weapon_options_element._pivot_offset[2] = 0
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_panel.pivot_x == 120
    assert prototype_panel.pivot_y == 375
    prototype_view._weapon_options_element._pivot_offset[1] = 1220
    prototype_view._weapon_options_element._pivot_offset[2] = 60
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_view._widgets_by_name[sort_label_id].content.visible is False
    assert prototype_view._widgets_by_name[toggle_id].content.visible is False

    mod.settings.show_inventory_options_widget = False
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_panel.visible is False
    assert prototype_panel.input_disabled is True
    assert prototype_view._widgets_by_name[sort_label_id].content.visible is False
    assert prototype_view._widgets_by_name[toggle_id].content.visible is False
    mod.settings.show_inventory_options_widget = True
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_panel.visible is True
    assert prototype_panel.input_disabled is False

    assert prototype_panel.widgets["better_inventory_perfect_sort_priority"] is not None
    # The favorites toggle writes only its own setting.
    favorite_toggle = prototype_panel.widgets["better_inventory_favorite_sort_priority"]
    saved_equipped_priority = mod.settings.prioritize_equipped_favorites
    assert favorite_toggle.content.checked is True
    favorite_toggle.content.hotspot.pressed_callback()
    assert mod.settings.prioritize_favorites is False
    assert mod.settings.prioritize_equipped_favorites == saved_equipped_priority
    assert prototype_panel.widgets["better_inventory_favorite_sort_priority"].content.checked is False
    mod.settings.prioritize_favorites = None
    # Unset (first load) shows the perfect-roll priority on, like data.lua.
    saved_perfect_priority = mod.settings.prioritize_perfect_roll_weapons
    mod.settings.prioritize_perfect_roll_weapons = None
    features.sync_inventory_sort_setting(mod, layout)
    assert prototype_panel.widgets["better_inventory_perfect_sort_priority"].content.checked is True
    mod.settings.prioritize_perfect_roll_weapons = saved_perfect_priority
    features.sync_inventory_sort_setting(mod, layout)
    assert (
        prototype_panel.widgets[
            "better_inventory_discard_item_types_label"
        ].content.label
        == "quick_discard_inventory_item_types_label"
    )
    equipped_level_widget = prototype_panel.widgets[
        "better_inventory_discard_equipped_level_protection"
    ]
    assert equipped_level_widget.content.checked is True
    equipped_level_widget.content.hotspot.pressed_callback()
    assert mod.settings.quick_discard_protect_above_equipped_level is False
    assert equipped_level_widget.content.checked is False
    mod.settings.quick_discard_protect_above_equipped_level = True
    assert prototype_panel.widgets["better_inventory_discard_curio_types"] is not None
    multi_control_focus_passes = lua.eval(
        r"""
        function(layout, control_id)
            local full_row_focus = 0
            local child_focus = 0

            for index = 1, #layout do
                local entry = layout[index]

                if entry.control_id == control_id then
                    for pass_index = 1, #entry.pass_template do
                        local style_id = entry.pass_template[pass_index].style_id

                        if style_id == "better_inventory_controller_focus" then
                            full_row_focus = full_row_focus + 1
                        elseif type(style_id) == "string" and string.find(style_id, "better_inventory_controller_focus_", 1, true) == 1 then
                            child_focus = child_focus + 1
                        end
                    end
                end
            end

            return full_row_focus, child_focus
        end
        """
    )
    full_row_focus, child_focus = multi_control_focus_passes(
        prototype_panel.layout, "better_inventory_discard_types"
    )
    assert full_row_focus == 0
    assert child_focus == 3
    visible_child_focus = lua.eval(
        r"""
        function(layout, control_id, widget, selected_target)
            for _, target_id in ipairs({"melee_hotspot", "ranged_hotspot", "curio_hotspot"}) do
                widget.content[target_id].is_selected = target_id == selected_target
                widget.content[target_id].is_focused = false
            end

            local visible_count = 0
            local visible_x

            for index = 1, #layout do
                local entry = layout[index]

                if entry.control_id == control_id then
                    for pass_index = 1, #entry.pass_template do
                        local pass = entry.pass_template[pass_index]

                        if type(pass.style_id) == "string" and string.find(pass.style_id, "better_inventory_controller_focus_", 1, true) == 1 and pass.visibility_function(widget.content) then
                            visible_count = visible_count + 1
                            visible_x = pass.style.offset[1]
                        end
                    end
                end
            end

            return visible_count, visible_x
        end
        """
    )
    visible_count, visible_x = visible_child_focus(
        prototype_panel.layout,
        "better_inventory_discard_types",
        prototype_panel.widgets["better_inventory_discard_types"],
        "ranged_hotspot",
    )
    assert visible_count == 1
    assert visible_x > 0
    controller_focus_style = lua.eval(
        r"""
        function(layout, control_id, style_id)
            for index = 1, #layout do
                local entry = layout[index]

                if entry.control_id == control_id then
                    for pass_index = 1, #entry.pass_template do
                        local pass = entry.pass_template[pass_index]

                        if pass.style_id == style_id then
                            return pass.style
                        end
                    end
                end
            end
        end
        """
    )
    discard_focus_style = controller_focus_style(
        prototype_panel.layout,
        "better_inventory_quick_discard",
        "better_inventory_controller_focus_2",
    )
    assert discard_focus_style.horizontal_alignment == "right"
    assert discard_focus_style.size[1] == 140
    assert (
        prototype_panel.widgets[
            "better_inventory_discard_curio_types_label"
        ].content.label
        == "quick_discard_inventory_keep_curio_types_label"
    )
    mode_widget = prototype_panel.widgets["better_inventory_discard_mode"]
    assert "compact_selector_passes(geometry.content_width, 110)" in FEATURES_PATH.read_text(
        encoding="utf-8"
    )
    curio_type_widget = prototype_panel.widgets["better_inventory_discard_curio_types"]
    assert curio_type_widget.content.health_checked is True
    curio_type_widget.content.health_hotspot.pressed_callback()
    assert mod.settings.quick_discard_keep_health_curios is False
    assert curio_type_widget.content.health_checked is False
    mod.settings.quick_discard_keep_health_curios = True

    # Structural option clicks preserve the current managed-grid scroll offset.
    prototype_panel.scroll_offset = 144
    health_roll_protection_widget = prototype_panel.widgets[
        "better_inventory_discard_curio_health_protection"
    ]
    assert health_roll_protection_widget.content.checked is False
    health_roll_protection_widget.content.hotspot.pressed_callback()
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert mod.settings.quick_discard_protect_health_roll_curios is True
    assert prototype_panel.scroll_offset == 144
    assert prototype_panel.restored_scroll_progress == 0.48
    assert prototype_panel.widgets["better_inventory_discard_curio_health_roll"].content.value == "21%"
    health_roll_protection_widget = prototype_panel.widgets[
        "better_inventory_discard_curio_health_protection"
    ]
    health_roll_protection_widget.content.hotspot.pressed_callback()
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert mod.settings.quick_discard_protect_health_roll_curios is False
    assert prototype_panel.widgets["better_inventory_discard_curio_health_roll"] is None

    # Minimum-level protection owns only its numeric threshold row. Turning the
    # rule off removes that row, while the Curio-type filters remain available
    # for preconfiguration and the panel safely reflows on the next update.
    curio_protection_widget = prototype_panel.widgets[
        "better_inventory_discard_curio_protection"
    ]
    curio_protection_widget.content.hotspot.pressed_callback()
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert mod.settings.quick_discard_protect_high_level_curios is False
    assert len(prototype_panel.layout) == 19
    assert prototype_panel.widgets["better_inventory_discard_curio_level"] is None
    assert prototype_panel.widgets["better_inventory_discard_curio_types"] is not None
    curio_protection_widget = prototype_panel.widgets[
        "better_inventory_discard_curio_protection"
    ]
    curio_protection_widget.content.hotspot.pressed_callback()
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert mod.settings.quick_discard_protect_high_level_curios is True
    assert len(prototype_panel.layout) == 20
    assert prototype_panel.widgets["better_inventory_discard_curio_level"] is not None

    # The Automatic-only confirmation checkbox owns a dedicated panel row. Mode
    # changes defer structural rebuilding until the next safe view update.
    mode_widget.content.hotspot.pressed_callback()
    assert mod.settings.quick_discard_mode == "automatic"
    assert len(prototype_panel.layout) == 20
    # Row callbacks run inside the grid's draw loop, so no other row may rebuild
    # the now outdated panel either; that crashed the native draw.
    stale_type_widget = prototype_panel.widgets["better_inventory_discard_curio_types"]
    stale_type_widget.content.health_hotspot.pressed_callback()
    assert len(prototype_panel.layout) == 20
    stale_type_widget.content.health_hotspot.pressed_callback()
    assert mod.settings.quick_discard_keep_health_curios is True
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert len(prototype_panel.layout) == 21
    skip_widget = prototype_panel.widgets["better_inventory_discard_skip_confirmation"]
    assert skip_widget.content.checked is True
    skip_widget.content.hotspot.pressed_callback()
    assert mod.settings.quick_discard_skip_automatic_confirmation is False
    assert skip_widget.content.checked is False
    mode_widget = prototype_panel.widgets["better_inventory_discard_mode"]
    mode_widget.content.hotspot.pressed_callback()
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert mod.settings.quick_discard_mode == "manual"
    assert len(prototype_panel.layout) == 20
    assert prototype_panel.widgets["better_inventory_discard_skip_confirmation"] is None

    # Automatic Curio Buyer is always discoverable as a separate section. Its
    # destructive enable switch expands the synchronized filter rows only after
    # the user explicitly opts in.
    curio_buyer_enable = prototype_panel.widgets[
        "better_inventory_curio_buyer_enable"
    ]
    assert curio_buyer_enable.content.checked is False
    mod.settings.automatic_curio_target_mode = "classes"
    curio_buyer_enable.content.hotspot.pressed_callback()
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert mod.settings.enable_automatic_curio_acquisition is True
    assert len(prototype_panel.layout) == 34
    buyer_consecrate = prototype_panel.widgets["better_inventory_curio_buyer_consecrate"]
    assert buyer_consecrate.content.checked is True
    buyer_consecrate.content.hotspot.pressed_callback()
    assert mod.settings.automatic_curio_consecrate_transcendent is False
    buyer_consecrate.content.hotspot.pressed_callback()
    assert mod.settings.automatic_curio_consecrate_transcendent is True
    buyer_favorite = prototype_panel.widgets["better_inventory_curio_buyer_favorite"]
    assert buyer_favorite.content.checked is False
    buyer_favorite.content.hotspot.pressed_callback()
    assert mod.settings.automatic_curio_favorite_purchased_curios is True
    buyer_favorite.content.hotspot.pressed_callback()
    assert mod.settings.automatic_curio_favorite_purchased_curios is False
    assert prototype_panel.widgets["better_inventory_curio_buyer_min_level"] is not None
    buyer_owned_target = prototype_panel.widgets[
        "better_inventory_curio_buyer_owned_target"
    ]
    assert buyer_owned_target.content.value == "3"
    assert (
        buyer_owned_target.content.tooltip
        == "automatic_curio_owned_target_per_stat_tooltip"
    )
    assert buyer_owned_target.content.tooltip_hotspot is not None
    tooltip_pass = next(
        buyer_owned_target.content.entry.pass_template[index]
        for index in range(
            1, len(buyer_owned_target.content.entry.pass_template) + 1
        )
        if buyer_owned_target.content.entry.pass_template[index].style_id
        == "tooltip"
    )
    assert tooltip_pass.visibility_function(buyer_owned_target.content) is False
    buyer_owned_target.content.tooltip_hotspot.is_hover = True
    assert tooltip_pass.visibility_function(buyer_owned_target.content) is True
    buyer_owned_target.content.tooltip_hotspot.is_hover = False
    assert tooltip_pass.visibility_function(buyer_owned_target.content) is False
    assert len(buyer_owned_target.content.entry.controller_targets) == 2
    assert buyer_owned_target.content.entry.controller_targets[1] == "decrease_hotspot"
    assert buyer_owned_target.content.entry.controller_targets[2] == "increase_hotspot"
    buyer_owned_target.content.decrease_hotspot.pressed_callback()
    assert mod.settings.automatic_curio_owned_target_per_stat == 2
    buyer_owned_target.content.increase_hotspot.pressed_callback()
    assert mod.settings.automatic_curio_owned_target_per_stat == 3
    buyer_target_mode = prototype_panel.widgets[
        "better_inventory_curio_buyer_target_mode"
    ]
    assert buyer_target_mode.content.value == "automatic_curio_target_mode_classes  >"
    assert (
        buyer_target_mode.content.label
        == "automatic_curio_target_mode_inventory_suffix"
    )
    assert buyer_target_mode.style.value.offset[1] == 0
    assert buyer_target_mode.style.value.size[1] == 120
    assert buyer_target_mode.style.label.offset[1] == 128
    buyer_min_health = prototype_panel.widgets[
        "better_inventory_curio_buyer_min_health"
    ]
    buyer_min_toughness = prototype_panel.widgets[
        "better_inventory_curio_buyer_min_toughness"
    ]
    assert buyer_min_health.content.value == "21%"
    assert buyer_min_toughness.content.value == "17%"
    buyer_min_health.content.decrease_hotspot.pressed_callback()
    assert mod.settings.automatic_curio_min_health == 20
    buyer_min_health.content.entry.refresh(buyer_min_health)
    assert buyer_min_health.content.value == "20%"
    buyer_min_health.content.increase_hotspot.pressed_callback()
    assert mod.settings.automatic_curio_min_health == 21
    buyer_types = prototype_panel.widgets["better_inventory_curio_buyer_types"]
    assert buyer_types.content.health_checked is True
    assert buyer_types.content.toughness_checked is True
    assert buyer_types.content.stamina_checked is False
    assert buyer_types.content.wounds_checked is False
    buyer_types.content.health_hotspot.pressed_callback()
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert mod.settings.automatic_curio_buy_health is False
    assert len(prototype_panel.layout) == 33
    assert prototype_panel.widgets["better_inventory_curio_buyer_min_health"] is None
    assert prototype_panel.widgets["better_inventory_curio_buyer_min_toughness"] is not None
    buyer_types = prototype_panel.widgets["better_inventory_curio_buyer_types"]
    buyer_types.content.health_hotspot.pressed_callback()
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert mod.settings.automatic_curio_buy_health is True
    assert len(prototype_panel.layout) == 34
    buyer_types = prototype_panel.widgets["better_inventory_curio_buyer_types"]
    buyer_types.content.stamina_hotspot.pressed_callback()
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert mod.settings.automatic_curio_buy_stamina is True
    assert len(prototype_panel.layout) == 35
    buyer_min_stamina = prototype_panel.widgets[
        "better_inventory_curio_buyer_min_stamina"
    ]
    assert buyer_min_stamina.content.value == "3"
    buyer_types = prototype_panel.widgets["better_inventory_curio_buyer_types"]
    buyer_types.content.stamina_hotspot.pressed_callback()
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert mod.settings.automatic_curio_buy_stamina is False
    assert len(prototype_panel.layout) == 34
    assert prototype_panel.widgets["better_inventory_curio_buyer_classes_1"] is not None
    assert prototype_panel.widgets["better_inventory_curio_buyer_classes_2"] is not None
    assert prototype_panel.widgets["better_inventory_curio_buyer_classes_label"] is None
    class_control_ids = [
        prototype_panel.layout[index].control_id
        for index in range(1, len(prototype_panel.layout) + 1)
    ]
    assert class_control_ids.index("better_inventory_curio_buyer_target_mode") + 1 == class_control_ids.index(
        "better_inventory_curio_buyer_classes_1"
    )
    buyer_target_mode = prototype_panel.widgets[
        "better_inventory_curio_buyer_target_mode"
    ]
    buyer_target_mode.content.hotspot.pressed_callback()
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert mod.settings.automatic_curio_target_mode == "characters"
    assert globals_.TestCurioSettingChanged == "automatic_curio_target_mode"
    assert len(prototype_panel.layout) == 33
    assert prototype_panel.widgets["better_inventory_curio_buyer_classes_1"] is None
    buyer_characters = prototype_panel.widgets[
        "better_inventory_curio_buyer_characters_1"
    ]
    assert buyer_characters is not None
    assert prototype_panel.widgets["better_inventory_curio_buyer_characters_label"] is None
    character_control_ids = [
        prototype_panel.layout[index].control_id
        for index in range(1, len(prototype_panel.layout) + 1)
    ]
    assert character_control_ids.index("better_inventory_curio_buyer_target_mode") + 1 == character_control_ids.index(
        "better_inventory_curio_buyer_characters_1"
    )
    assert buyer_characters.content.character_1_label == "Dudualdo(Ogryn)"
    assert buyer_characters.content.character_2_label == "Psyops(Psyker)"
    assert buyer_characters.content.character_1_checked is True
    buyer_characters.content.character_1_hotspot.pressed_callback()
    assert globals_.TestCurioProfileSelection["character-ogryn"] is False
    assert buyer_characters.content.character_1_checked is False
    buyer_target_mode = prototype_panel.widgets[
        "better_inventory_curio_buyer_target_mode"
    ]
    buyer_target_mode.content.hotspot.pressed_callback()
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert mod.settings.automatic_curio_target_mode == "classes"
    assert len(prototype_panel.layout) == 34
    assert prototype_panel.widgets["better_inventory_curio_buyer_classes_1"] is not None
    # Unset (first load) is characters mode, like the data.lua default.
    mod.settings.automatic_curio_target_mode = None
    features.sync_inventory_sort_setting(mod, layout)
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_panel.widgets["better_inventory_curio_buyer_classes_1"] is None
    assert (
        prototype_panel.widgets["better_inventory_curio_buyer_target_mode"].content.value
        == "automatic_curio_target_mode_characters  >"
    )
    mod.settings.automatic_curio_target_mode = "classes"
    features.sync_inventory_sort_setting(mod, layout)
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    curio_buyer_enable = prototype_panel.widgets[
        "better_inventory_curio_buyer_enable"
    ]
    curio_buyer_enable.content.hotspot.pressed_callback()
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert mod.settings.enable_automatic_curio_acquisition is False
    assert len(prototype_panel.layout) == 20

    prototype_panel.widgets[
        "better_inventory_discard_header"
    ].content.hotspot.pressed_callback()
    # Collapse/expand only changes state during the grid's draw callback. The
    # structural rebuild is deferred to the following safe view update.
    assert len(prototype_panel.layout) == 20
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert len(prototype_panel.layout) == 7
    assert prototype_panel.grid_height == 355
    prototype_panel.widgets[
        "better_inventory_sort_header"
    ].content.hotspot.pressed_callback()
    assert len(prototype_panel.layout) == 7
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert len(prototype_panel.layout) == 4
    assert prototype_panel.grid_height == 217
    prototype_panel.widgets[
        "better_inventory_sort_header"
    ].content.hotspot.pressed_callback()
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert len(prototype_panel.layout) == 7

    prototype_view._discard_items_element = lua.execute(
        r"""
        return {
            scenegraph_world_position = function(self, id)
                return {1320, 60, 3}
            end,
            _scenegraph_size = function(self, id)
                return 500, 650
            end,
        }
        """
    )
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert len(prototype_panel.layout) == 4
    assert prototype_panel.widgets["better_inventory_discard_header"] is None
    assert prototype_panel.pivot_x == 1320
    assert prototype_panel.pivot_y == 725

    prototype_view._discard_items_element.scenegraph_world_position = lua.eval(
        "function(self, id) return {1280, 80, 3} end"
    )
    prototype_view._discard_items_element._scenegraph_size = lua.eval(
        "function(self, id) return 520, 620 end"
    )
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_panel.pivot_x == 1280
    assert prototype_panel.pivot_y == 715

    prototype_view._discard_items_element = None
    # Settle composition so the restore below cannot ride on a pending input change.
    features.update_inventory_sort_toggle(mod, layout, prototype_view)

    # Weapon Filter uses a separate right-side grid and hides only the native
    # weapon-options element. BetterInventory must hide both scalable and legacy
    # controls while that third-party panel is live, then restore its panel.
    prototype_view._filter_panel_element = lua.table_from({})
    prototype_view._show_filter_panel = True
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_panel.visible is False
    assert prototype_panel.input_disabled is True
    assert prototype_view._widgets_by_name[sort_label_id].content.visible is False
    assert prototype_view._widgets_by_name[toggle_id].content.visible is False
    prototype_view._show_filter_panel = False
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_panel.visible is True
    assert prototype_panel.input_disabled is False

    mod.settings.enable_inventory_options_panel_prototype = False
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_panel.visible is True
    assert prototype_panel.input_disabled is False
    assert prototype_view._widgets_by_name[sort_label_id].content.visible is False
    assert prototype_view._widgets_by_name[toggle_id].content.visible is False

    # Lantern's initialized widget belongs to the inventory view's renderer. The
    # integration must create an independent grid row and never reparent, offset,
    # or directly reuse Lantern's native pass instances (especially pass.data).
    lantern_mod, lantern_overlay, lantern_source_widget = lua.execute(
        r"""
        lantern_native_draw_count = 0
		lantern_enabled_calls = 0
		lantern_get_calls = 0
		lantern_preview_calls = 0
        local overlay = {
            draw_weapon_select = function()
                lantern_native_draw_count = lantern_native_draw_count + 1
            end,
        }
        local source_widget = {
            scenegraph_id = "screen",
            offset = {11, 22, 200},
            passes = {
                {pass_type = "rect", style_id = "background", value_id = "value_id_1", data = {native_renderer_data = true}},
                {pass_type = "text", style_id = "header", value_id = "header", data = {native_renderer_data = true}},
                {pass_type = "texture", style_id = "trait_1", value_id = "value_id_3", data = {native_renderer_data = true}},
            },
            content = {
                value_id_1 = {255, 8, 8, 8},
                header = "The Voice Says Yes",
                value_id_3 = "content/ui/materials/icons/traits/traits_container",
            },
            style = {
                background = {offset = {0, 0, 200}, size = {380, 180}, color = {245, 8, 8, 8}},
                header = {offset = {12, 10, 202}, size = {356, 30}, text_color = {180, 230, 230, 230}},
                trait_1 = {offset = {12, 45, 202}, size = {40, 40}, material_values = {icon = "trait_icon"}},
            },
        }
        local integration_mod = {
            enabled = true,
            _modules = {equipment_overlay = overlay},
            is_enabled = function(self)
				lantern_enabled_calls = lantern_enabled_calls + 1
                return self.enabled
            end,
            get = function(self, setting_id)
				lantern_get_calls = lantern_get_calls + 1
                return setting_id == "show_recommendations"
            end,
        }
        source_widget.style.background.runtime_cycle = source_widget.style.background

        return integration_mod, overlay, source_widget
        """
    )
    assert features.set_lantern_integration(mod, lantern_mod) is True
    lantern_wrapper = lantern_overlay.draw_weapon_select
    lantern_overlay.draw_weapon_select(prototype_view)
    assert globals_.lantern_native_draw_count == 1
    mod.settings.enable_lantern_inventory_section = True
    prototype_view._selected_slot = lua.table_from({"name": "slot_primary"})
    prototype_view.is_previewing_item = lua.eval(
        "function() lantern_preview_calls = lantern_preview_calls + 1; return true end"
    )
    prototype_view._lantern_weapon_panel = lua.table_from(
        {
            "widget": lantern_source_widget,
            "sig": "active_profile|slot_primary",
            "entry": lua.table_from({"recommendation": True}),
        }
    )
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_view._better_inventory_lantern_panel_hosted is True
    lantern_poll_counts = (
        globals_.lantern_enabled_calls,
        globals_.lantern_get_calls,
        globals_.lantern_preview_calls,
    )
    for _ in range(10):
        features.update_inventory_sort_toggle(mod, layout, prototype_view)
    # Only the cheap preview flag is read per frame; recommendation and setting
    # polls stay throttled.
    assert (
        globals_.lantern_enabled_calls,
        globals_.lantern_get_calls,
        globals_.lantern_preview_calls,
    ) == lantern_poll_counts[:2] + (lantern_poll_counts[2] + 10,)
    assert prototype_panel.layout[1].control_id == "better_inventory_lantern_section"
    lantern_entry = prototype_panel.layout[1]
    lantern_proxy = prototype_panel.widgets["better_inventory_lantern_section"]
    assert lantern_proxy.content.header == "The Voice Says Yes"
    assert lantern_entry.pass_template[1].data is None
    assert lantern_entry.pass_template[1].style.offset[3] == 0
    assert lantern_entry.pass_template[1].style.runtime_cycle is None
    assert lantern_entry.pass_template[2].style.offset[3] == 2
    assert lantern_source_widget.scenegraph_id == "screen"
    assert lantern_source_widget.offset[1] == 11
    assert lantern_source_widget.offset[2] == 22
    assert lantern_source_widget.offset[3] == 200
    lantern_overlay.draw_weapon_select(prototype_view)
    assert globals_.lantern_native_draw_count == 1
    lantern_source_widget.content.header = "Updated recommendation"
    prototype_panel.blueprints["better_inventory_lantern_section"].update(
        prototype_panel, lantern_proxy
    )
    assert lantern_proxy.content.header == "Updated recommendation"

    # Match Lantern's own native suppression rules while item comparison or
    # discard management owns the inventory view.
    prototype_view._item_compare_toggled = True
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_view._better_inventory_lantern_panel_hosted is False
    assert prototype_panel.widgets["better_inventory_lantern_section"] is None
    prototype_view._item_compare_toggled = False
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_view._better_inventory_lantern_panel_hosted is True

    prototype_view._discard_items_element = lua.table_from({})
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_view._better_inventory_lantern_panel_hosted is False
    assert prototype_panel.widgets["better_inventory_lantern_section"] is None
    prototype_view._discard_items_element = None
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_view._better_inventory_lantern_panel_hosted is True

    # A preview change is noticed on the next frame, not at the next periodic probe.
    hosted_preview = prototype_view.is_previewing_item
    prototype_view.is_previewing_item = lua.eval("function() return false end")
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_view._better_inventory_lantern_panel_hosted is False
    prototype_view.is_previewing_item = hosted_preview
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_view._better_inventory_lantern_panel_hosted is True

    # Runtime disabling Lantern must release the hosted proxy rather than leave
    # stale recommendation content behind.
    lantern_mod.enabled = False
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_view._better_inventory_lantern_panel_hosted is False
    assert prototype_panel.widgets["better_inventory_lantern_section"] is None
    assert features.lantern_recommendations_active() is False
    lantern_mod.enabled = True
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_view._better_inventory_lantern_panel_hosted is True
    assert features.lantern_recommendations_active() is True

    # Curio recommendations keep Lantern's existing standalone placement by
    # default; users can explicitly opt them into the hosted panel.
    mod.settings.keep_lantern_curio_panel_separate = True
    prototype_view._selected_slot.name = "slot_attachment_3"
    prototype_view._lantern_weapon_panel.sig = "active_profile|slot_attachment_3"
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_view._better_inventory_lantern_panel_hosted is False
    assert prototype_panel.widgets["better_inventory_lantern_section"] is None
    lantern_overlay.draw_weapon_select(prototype_view)
    assert globals_.lantern_native_draw_count == 2

    mod.settings.keep_lantern_curio_panel_separate = False
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_view._better_inventory_lantern_panel_hosted is True
    assert prototype_panel.widgets["better_inventory_lantern_section"] is not None

    mod.settings.enable_lantern_inventory_section = False
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_view._better_inventory_lantern_panel_hosted is False
    assert prototype_panel.widgets["better_inventory_lantern_section"] is None

    # Unset (first load) hosts the Lantern section, like the data.lua default.
    mod.settings.enable_lantern_inventory_section = None
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_view._better_inventory_lantern_panel_hosted is True
    mod.settings.enable_lantern_inventory_section = False
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_view._better_inventory_lantern_panel_hosted is False
    lantern_overlay.draw_weapon_select(prototype_view)
    assert globals_.lantern_native_draw_count == 3

    # Hot disable restores only BetterInventory's own wrapper. Re-enable binds
    # one fresh wrapper, while a later third-party replacement remains intact.
    features.shutdown_lantern_integration()
    assert lantern_overlay.draw_weapon_select != lantern_wrapper
    lantern_overlay.draw_weapon_select(prototype_view)
    assert globals_.lantern_native_draw_count == 4
    assert features.lantern_recommendations_active() is False
    assert features.set_lantern_integration(mod, lantern_mod) is True
    replacement_draw = lua.eval("function() lantern_native_draw_count = lantern_native_draw_count + 10 end")
    lantern_overlay.draw_weapon_select = replacement_draw
    features.shutdown_lantern_integration()
    lantern_overlay.draw_weapon_select(prototype_view)
    assert globals_.lantern_native_draw_count == 14

    # ItemSorting defines vanilla-style methods first and its own added methods
    # second. BetterInventory presents the complete two ranges as sibling
    # sections without replacing or invoking either mod's comparator functions.
    item_sorting_mod = lua.execute(
        r"""
        local function sort_definition(id, name)
            return {id = id, display_name = name, sort_function = function() return false end}
        end
        local definitions = {
            customized_vanilla_methods = {
                inventory = {
                    sort_definition("level_desc", "Rating high to low"),
                    sort_definition("level_asc", "Rating low to high"),
                    sort_definition("rarity_desc", "Rarity high to low"),
                    sort_definition("rarity_asc", "Rarity low to high"),
                    sort_definition("name_asc", "Name A-Z"),
                    sort_definition("name_desc", "Name Z-A"),
                },
                store = {
                    sort_definition("level_desc", "Rating high to low"),
                    sort_definition("level_asc", "Rating low to high"),
                    sort_definition("rarity_desc", "Rarity high to low"),
                    sort_definition("rarity_asc", "Rarity low to high"),
                    sort_definition("price_asc", "Price low to high"),
                    sort_definition("price_desc", "Price high to low"),
                    sort_definition("name_asc", "Name A-Z"),
                    sort_definition("name_desc", "Name Z-A"),
                },
            },
            modded_methods = {
                inventory = {
                    sort_definition("category", "Category"),
                    sort_definition("category_mark", "Category + Mark"),
                    sort_definition("base_level_desc", "Base Rating high to low"),
                    sort_definition("base_level_asc", "Base Rating low to high"),
                },
                store = {
                    sort_definition("category", "Category"),
                    sort_definition("category_mark", "Category + Mark"),
                    sort_definition("base_level_desc", "Base Rating high to low"),
                    sort_definition("base_level_asc", "Base Rating low to high"),
                },
            },
        }
        return {
            enabled = true,
            definitions = definitions,
            settings = {
                enable_vanilla_level_desc = true,
                enable_vanilla_rarity_desc = true,
                enable_vanilla_name_asc = true,
                custom_sort_category = true,
                custom_sort_category_mark = true,
                custom_sort_base_level_desc = true,
            },
            is_enabled = function(self)
                return self.enabled
            end,
            get = function(self, setting_id)
                return self.settings[setting_id]
            end,
            io_dofile = function(self)
                return self.definitions
            end,
        }
        """
    )
    assert features.set_item_sorting_integration(item_sorting_mod) is True
    prototype_view._sort_options = lua.table_from(
        [
            lua.table_from({"display_name": "Rating high to low", "sort_function": lua.eval("function() return false end")}),
            lua.table_from({"display_name": "Rarity high to low", "sort_function": lua.eval("function() return false end")}),
            lua.table_from({"display_name": "Name A-Z", "sort_function": lua.eval("function() return false end")}),
            lua.table_from({"display_name": "Category", "sort_function": lua.eval("function() return false end")}),
            lua.table_from({"display_name": "Base Rating high to low", "sort_function": lua.eval("function() return false end")}),
        ]
    )
    prototype_view._item_grid = lua.table_from(
        {"trigger_sort_index": lua.eval("function(self, index) self.triggered_sort_index = index end")}
    )
    assert features.preserve_item_sorting_native_options(prototype_view, "Name A-Z") is True
    assert len(prototype_view._sort_options) == 10
    assert prototype_view._selected_sort_option_index == 5
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_panel.layout[1].initial_content.label == "inventory_sorting_inventory_label"
    assert prototype_panel.layout[5].initial_content.label == "item_sorting_mod_header"
    assert prototype_panel.layout[6].initial_content.label == "Category"
    assert prototype_panel.layout[7].initial_content.label == "Category + Mark"
    assert prototype_panel.layout[8].initial_content.label == "Base Rating high to low"
    assert prototype_panel.layout[9].initial_content.label == "Base Rating low to high"
    prototype_panel.widgets["better_inventory_item_sorting_option_7"].content.hotspot.pressed_callback()
    assert prototype_view._item_grid.triggered_sort_index == 7

    prototype_view._discard_items_element = lua.execute(
        r"""
        return {
            scenegraph_world_position = function() return {1280, 80, 3} end,
            _scenegraph_size = function() return 520, 620 end,
        }
        """
    )
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_panel.layout[5].initial_content.label == "item_sorting_mod_header"
    assert prototype_panel.layout[10].initial_content.label == "armoury_native_sorting_header"
    assert prototype_panel.layout[11].initial_content.label == "Rating high to low"
    assert prototype_panel.layout[16].initial_content.label == "Name Z-A"
    prototype_panel.widgets[
        "better_inventory_item_sorting_option_1"
    ].content.hotspot.pressed_callback()
    assert prototype_view._item_grid.triggered_sort_index == 1
    prototype_panel.widgets[
        "better_inventory_native_sorting_header"
    ].content.hotspot.pressed_callback()
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert len(prototype_panel.layout) == 10
    prototype_view._discard_items_element = None
    features.update_inventory_sort_toggle(mod, layout, prototype_view)

    armoury_view._sort_options = lua.table_from(
        [
            lua.table_from({"display_name": "Rating high to low", "sort_function": lua.eval("function() return false end")}),
            lua.table_from({"display_name": "Rarity high to low", "sort_function": lua.eval("function() return false end")}),
            lua.table_from({"display_name": "Name A-Z", "sort_function": lua.eval("function() return false end")}),
            lua.table_from({"display_name": "Category", "sort_function": lua.eval("function() return false end")}),
            lua.table_from({"display_name": "Category + Mark", "sort_function": lua.eval("function() return false end")}),
        ]
    )
    assert features.preserve_item_sorting_native_options(armoury_view, "Name A-Z") is True
    assert len(armoury_view._sort_options) == 12
    assert armoury_view._selected_sort_option_index == 7
    assert features.setup_armoury_native_sort_panel(
        mod, layout, armoury_view, lua.table_from({})
    ) is True
    armoury_view._better_inventory_armoury_native_sort_collapsed.sorting = False
    armoury_view._better_inventory_armoury_native_sort_collapsed.native_sorting = False
    features.update_armoury_native_sort_panel(armoury_view)
    assert globals_.TestArmouryPanel.entries[5].initial_content.label == "item_sorting_mod_header"
    assert globals_.TestArmouryPanel.entries[6].initial_content.label == "Category"
    assert globals_.TestArmouryPanel.entries[7].initial_content.label == "Category + Mark"
    assert globals_.TestArmouryPanel.entries[8].initial_content.label == "Base Rating high to low"
    assert globals_.TestArmouryPanel.entries[9].initial_content.label == "Base Rating low to high"
    assert globals_.TestArmouryPanel.entries[10].initial_content.label == "armoury_native_sorting_header"
    assert globals_.TestArmouryPanel.entries[11].initial_content.label == "Rating high to low"
    assert globals_.TestArmouryPanel.entries[17].initial_content.label == "Name A-Z"
    assert 140 <= globals_.TestArmouryPanel.grid_height <= 520
    store_item_sorting_widget = lua.table_from({"content": lua.table_from({})})
    globals_.TestArmouryPanel.blueprints.better_inventory_armoury_native_sort.init(
        None, store_item_sorting_widget, globals_.TestArmouryPanel.entries[6]
    )
    store_item_sorting_widget.content.hotspot.pressed_callback()
    assert armoury_view._item_grid.triggered_sort_index == 9

    # BetterInventory exposes ItemSorting's complete documented method set even
    # when that mod's reduced defaults leave individual method toggles disabled.
    item_sorting_mod.settings.custom_sort_category = False
    item_sorting_mod.settings.custom_sort_category_mark = False
    features.preserve_item_sorting_native_options(armoury_view, "Name A-Z")
    features.update_armoury_native_sort_panel(armoury_view)
    assert globals_.TestArmouryPanel.entries[5].initial_content.label == "item_sorting_mod_header"
    assert globals_.TestArmouryPanel.entries[7].initial_content.label == "Category + Mark"
    assert len(globals_.TestArmouryPanel.entries) == 18

    # Per-choice visibility shares the native-button policy without renumbering rows.
    sort_ids = ("level_desc", "level_asc", "rarity_desc", "rarity_asc", "price_asc",
                "price_desc", "name_asc", "name_desc", "category", "category_mark",
                "base_level_desc", "base_level_asc")
    for sort_id in sort_ids:
        mod.settings["sort_option_" + sort_id] = sort_id in ("name_asc", "rarity_desc")
    features.sync_sort_option_visibility()
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    features.update_armoury_native_sort_panel(armoury_view)
    visible_sort_rows = [entry for entry in globals_.TestArmouryPanel.entries.values()
                         if isinstance(entry.option_index, (int, float))]
    assert [entry.option_index for entry in visible_sort_rows] == [3, 7]
    assert [entry.initial_content.label for entry in visible_sort_rows] == ["Rarity high to low", "Name A-Z"]
    assert all(entry.initial_content.label != "item_sorting_mod_header"
               for entry in prototype_panel.layout.values())
    assert all(entry.initial_content.label != "item_sorting_mod_header"
               for entry in globals_.TestArmouryPanel.entries.values())
    assert len(armoury_view._sort_options) == 12
    assert len(prototype_view._sort_options) == 10
    for sort_id in sort_ids:
        mod.settings["sort_option_" + sort_id] = True
    features.sync_sort_option_visibility()
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    features.update_armoury_native_sort_panel(armoury_view)
    assert len(globals_.TestArmouryPanel.entries) == 18
    assert prototype_panel.layout[5].initial_content.label == "item_sorting_mod_header"

    item_sorting_mod.enabled = False
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    features.update_armoury_native_sort_panel(armoury_view)
    assert all(
        prototype_panel.layout[index].initial_content.label != "item_sorting_mod_header"
        for index in range(1, len(prototype_panel.layout) + 1)
    )
    assert all(
        globals_.TestArmouryPanel.entries[index].initial_content.label
        != "item_sorting_mod_header"
        for index in range(1, len(globals_.TestArmouryPanel.entries) + 1)
    )
    prototype_view._sort_options = lua.table_from(
        [
            lua.table_from({"display_name": "Rating high to low", "sort_function": lua.eval("function() return false end")}),
            lua.table_from({"display_name": "Rarity high to low", "sort_function": lua.eval("function() return false end")}),
            lua.table_from({"display_name": "Name A-Z", "sort_function": lua.eval("function() return false end")}),
        ]
    )
    prototype_view._discard_items_element = lua.execute(
        "return {scenegraph_world_position = function() return {1280, 80, 3} end, _scenegraph_size = function() return 520, 620 end}"
    )
    prototype_view._better_inventory_options_panel_collapsed.native_sorting = False
    features.update_inventory_sort_toggle(mod, layout, prototype_view)
    assert prototype_panel.layout[5].initial_content.label == "armoury_native_sorting_header"
    assert prototype_panel.layout[6].initial_content.label == "Rating high to low"
    assert all(
        prototype_panel.layout[index].initial_content.label != "item_sorting_mod_header"
        for index in range(1, len(prototype_panel.layout) + 1)
    )
    prototype_view._discard_items_element = None
    features.update_inventory_sort_toggle(mod, layout, prototype_view)

    # Closing the inventory releases the panel-owned tooltip widget and every
    # registry that could otherwise retain it across repeated view sessions.
    assert features.release_inventory_options_panel(prototype_view) is True
    assert prototype_view.prototype_panel_removed is True
    assert prototype_view._better_inventory_options_panel is None
    assert prototype_view._better_inventory_options_panel_widgets is None

    automatic_inventory = lua.table_from(
        {
            "auto_eligible": lua.table_from(
                {
                    "gear_id": "auto_eligible",
                    "item_type": "WEAPON_MELEE",
                    "level": 300,
                    "rarity": 1,
                    "total_stats": 300,
                    "slots": lua.table_from(["slot_primary"]),
                }
            ),
            "auto_equipped": lua.table_from(
                {
                    "gear_id": "auto_equipped",
                    "item_type": "WEAPON_RANGED",
                    "level": 300,
                    "rarity": 1,
                    "total_stats": 300,
                    "slots": lua.table_from(["slot_secondary"]),
                }
            ),
            "auto_inactive_preset": lua.table_from(
                {
					"gear_id": "auto_inactive_preset",
					"item_type": "WEAPON_MELEE",
					"level": 300,
					"rarity": 1,
					"total_stats": 300,
					"slots": lua.table_from(["slot_primary"]),
				}
			),
            # A legacy/partially-materialized account item must fail closed
            # without preventing the rest of an automatic scan from running.
            "auto_unreadable": lua.table_from(
                {
                    "gear_id": "auto_unreadable",
                    "item_type": "WEAPON_MELEE",
                    "unreadable": True,
                    "rarity": 1,
                    "slots": lua.table_from(["slot_primary"]),
                }
            ),
            "auto_higher_than_equipped": lua.table_from(
                {
                    "gear_id": "auto_higher_than_equipped",
                    "item_type": "WEAPON_MELEE",
                    "level": 350,
                    "rarity": 1,
                    "total_stats": 350,
                    "slots": lua.table_from(["slot_primary"]),
                }
            ),
        }
    )
    globals_.TestProfileUtils.presets = lua.table_from(
        [
            lua.table_from(
                {
                    "loadout": lua.table_from(
                        {"slot_primary": "auto_inactive_preset"}
                    )
                }
            )
        ]
    )
    lua.execute(
        r"""
        local inventory = ...

        local function resolved(value)
            local promise = {}

            promise.next = function(self, callback)
                local result = callback(value)

                if type(result) == "table" and type(result.next) == "function" then
                    return result
                end

                return resolved(result)
            end
            promise.catch = function(self)
                return self
            end

            return promise
        end

        automatic_fetch_count = 0
        automatic_cache_invalidation_count = 0
        automatic_add_mission_reward_on_invalidation = true
        automatic_defer_delete = false
        automatic_defer_fetch = false
        automatic_fetch_cancel_count = 0
        automatic_pending_fetch = nil
        automatic_deleted_ids = nil
		automatic_pending_delete = nil
		manual_delete_promise = nil
        automatic_game_mode_name = "hub"
        automatic_progression_fetching = true
        local profile = {
            loadout = {
                slot_secondary = {gear_id = "auto_equipped"},
            },
            loadout_item_ids = {
                slot_secondary = "auto_equipped",
            },
        }
        local player = {
            character_id = function()
                return "character-1"
            end,
            profile = function()
                return profile
            end,
        }

        Managers.state = {
            game_mode = {
                game_mode_name = function()
                    return automatic_game_mode_name
                end,
            },
        }
        Managers.player = {
            local_player = function()
                return player
            end,
        }
        Managers.progression = {
            is_fetching_session_report = function()
                return automatic_progression_fetching
            end,
        }
        Managers.save = {
            character_data = function(self, character_id)
                return {
                    favorite_items = TestItems.favorites,
                }
            end,
        }
        Managers.data_service = {
            gear = {
                invalidate_gear_cache = function()
                    automatic_cache_invalidation_count = automatic_cache_invalidation_count + 1

                    if automatic_add_mission_reward_on_invalidation then
                        inventory.auto_mission_reward = {
                            gear_id = "auto_mission_reward",
                            item_type = "WEAPON_MELEE",
                            level = 300,
                            rarity = 1,
                            total_stats = 300,
                            slots = {"slot_primary"},
                        }
                    end
                end,
                fetch_inventory = function()
                    automatic_fetch_count = automatic_fetch_count + 1

					if automatic_defer_fetch then
						local promise = {success_callbacks = {}, error_callbacks = {}}
						promise.next = function(self, callback)
							self.success_callbacks[#self.success_callbacks + 1] = callback
							return self
						end
						promise.catch = function(self, callback)
							self.error_callbacks[#self.error_callbacks + 1] = callback
							return self
						end
						promise.cancel = function()
							automatic_fetch_cancel_count = automatic_fetch_cancel_count + 1
						end
						automatic_pending_fetch = promise

						return promise
					end

                    return resolved(inventory)
                end,
                delete_gear_batch = function(self, gear_ids)
                    automatic_deleted_ids = gear_ids

                    local result = {}

					for index = 1, #gear_ids do
						result[index] = {
							gearId = gear_ids[index],
							rewards = {},
						}
					end

					if automatic_defer_delete then
						local promise = {}

						promise.next = function(self, callback)
							self.success_callback = callback

							return self
						end
						promise.catch = function(self, callback)
							self.error_callback = callback

							return self
						end
						promise.result = result
						automatic_pending_delete = promise

						return promise
					end

					return resolved(result)
                end,
            },
        }

		complete_automatic_delete = function()
			local pending = automatic_pending_delete
			automatic_pending_delete = nil

			if pending and pending.success_callback then
				pending.success_callback(pending.result)
			end
		end
		fail_automatic_delete = function()
			local pending = automatic_pending_delete
			automatic_pending_delete = nil

			if pending and pending.error_callback then
				pending.error_callback("simulated delete failure")
			end
		end
        """,
        automatic_inventory,
    )

    # Exercise the canonical arbiter; a missing safety dependency fails closed.
    assert lua.eval("function(t) return pcall(t.new, nil) end")(globals_.TestDiscardTransaction)[0] is False
    arbiter_source = (PROJECT_ROOT / "scripts/mods/BetterInventory/BetterInventory_operation_arbiter.lua")
    canonical_arbiter = lua.execute(arbiter_source.read_text(encoding="utf-8"), name=str(arbiter_source))
    fallback_transaction = globals_.TestDiscardTransaction.new(canonical_arbiter)
    fallback_view = lua.table_from({})
    fallback_token = fallback_transaction.acquire(
        fallback_transaction, "manual", fallback_view
    )
    assert fallback_token == 1
    assert fallback_transaction.active_owner(fallback_transaction) == "manual"
    assert fallback_transaction.active_view(fallback_transaction) is not None
    assert fallback_transaction.is_current(
        fallback_transaction, "manual", fallback_token
    ) is True
    assert fallback_transaction.set_popup(
        fallback_transaction, "manual", fallback_token, 901
    ) is True
    assert fallback_transaction.current_popup(fallback_transaction) == 901
    assert fallback_transaction.set_popup(
        fallback_transaction, "automatic", fallback_token, 902
    ) is False
    assert fallback_transaction.clear_popup(
        fallback_transaction, "manual", fallback_token
    ) is True
    assert fallback_transaction.detach_view(
        fallback_transaction, fallback_view
    ) is True
    assert fallback_transaction.active_view(fallback_transaction) is None
    assert fallback_view._better_inventory_discard_pending is False
    fallback_promise = lua.execute(
        "return { next = function(self, callback) self.success_callback = callback return self end, "
        "catch = function(self, callback) self.error_callback = callback return self end }"
    )
    assert fallback_transaction.observe_manual_settlement(
        fallback_transaction, fallback_promise
    ) is True
    assert fallback_transaction.manual_settlement_active(fallback_transaction) is True
    globals_.TestFallbackPromise = fallback_promise
    lua.execute("TestFallbackPromise.success_callback({})")
    assert fallback_transaction.manual_settlement_active(fallback_transaction) is False
    assert fallback_transaction.release(
        fallback_transaction, "manual", fallback_token
    ) is False

    globals_.captured_popup = None
    globals_.captured_popup_count = 0
    globals_.automatic_deleted_ids = None
    mod.settings.quick_discard_mode = "automatic"
    mod.settings.quick_discard_skip_automatic_confirmation = False
    features.begin_morningstar_auto_discard(mod)
    features.update_morningstar_auto_discard(mod, 5)
    assert globals_.automatic_fetch_count == 0
    assert globals_.automatic_cache_invalidation_count == 0
    globals_.automatic_progression_fetching = False

    # Auto Crafter ownership pauses the scheduled pass without consuming it or
    # touching inventory. The same pass resumes after ownership is released.
    features.update_morningstar_auto_discard(mod, 30, True)
    assert globals_.automatic_fetch_count == 0
    assert globals_.automatic_cache_invalidation_count == 0
    assert features.morningstar_auto_discard_is_busy(mod) is True
    # An open inventory can hold equips that are not saved to the profile yet,
    # so the pass waits instead of judging items by the saved loadout. Closing it
    # only starts the save, so the delay starts again instead of continuing.
    features.update_morningstar_auto_discard(mod, 4.5)
    globals_.automatic_inventory_open = True
    features.update_morningstar_auto_discard(mod, 30)
    assert globals_.automatic_fetch_count == 0
    globals_.automatic_inventory_open = False
    features.update_morningstar_auto_discard(mod, 4.9)
    assert globals_.captured_popup is None
    features.update_morningstar_auto_discard(mod, 0.1)
    assert (
        globals_.captured_popup.title_text_unlocalized
        == "quick_discard_automatic_confirmation_title"
    )
    assert globals_.automatic_fetch_count == 1
    assert globals_.automatic_cache_invalidation_count == 1

    # Manual and automatic confirmations share one transaction lock.
    features.request_quick_discard(mod, layout, quick_discard_view)
    assert globals_.captured_popup_count == 1
    assert quick_discard_view._better_inventory_discard_pending is False

    # A repeated GameplayStateRun enter signal or a transient game-mode gap
    # must not queue another confirmation while the first one is unanswered.
    features.begin_morningstar_auto_discard(mod)
    features.update_morningstar_auto_discard(mod, 30)
    globals_.automatic_game_mode_name = "mission"
    features.update_morningstar_auto_discard(mod, 0.1)
    globals_.automatic_game_mode_name = "hub"
    features.update_morningstar_auto_discard(mod, 30)
    assert globals_.captured_popup_count == 1
    assert globals_.automatic_fetch_count == 1

    globals_.captured_notification = None
    # Answering Yes with the inventory open refuses at the final check.
    globals_.automatic_inventory_open = True
    globals_.captured_popup.options[1].callback()
    assert globals_.automatic_deleted_ids is None
    globals_.automatic_inventory_open = False
    features.begin_morningstar_auto_discard(mod)
    features.update_morningstar_auto_discard(mod, 5)
    globals_.captured_popup.options[1].callback()
    assert globals_.automatic_fetch_count == 4, globals_.automatic_fetch_count
    assert len(globals_.automatic_deleted_ids) == 2
    assert {
        globals_.automatic_deleted_ids[1],
        globals_.automatic_deleted_ids[2],
    } == {"auto_eligible", "auto_mission_reward"}
    assert globals_.captured_notification.line_1 == "quick_discard_notification_title"
    assert "- 2 rarity_1 quick_discard_notification_items" in globals_.captured_notification.line_2
    features.update_morningstar_auto_discard(mod, 30)
    assert globals_.automatic_fetch_count == 4

    globals_.captured_popup = None
    globals_.automatic_deleted_ids = None
    mod.settings.quick_discard_skip_automatic_confirmation = True
    features.begin_morningstar_auto_discard(mod)
    features.update_morningstar_auto_discard(mod, 5)
    assert globals_.captured_popup is None
    assert globals_.automatic_fetch_count == 6
    assert len(globals_.automatic_deleted_ids) == 2
    features.cancel_morningstar_auto_discard()

    # Re-arming or requesting a manual discard cannot overlap an in-flight
    # automatic backend deletion. The transaction releases only on completion.
    globals_.automatic_defer_delete = True
    globals_.captured_popup = None
    globals_.automatic_deleted_ids = None
    fetch_count_before_deferred_delete = globals_.automatic_fetch_count
    popup_count_before_deferred_delete = globals_.captured_popup_count
    features.begin_morningstar_auto_discard(mod)
    features.update_morningstar_auto_discard(mod, 5)
    assert globals_.automatic_pending_delete is not None
    assert globals_.automatic_fetch_count == fetch_count_before_deferred_delete + 2
    features.begin_morningstar_auto_discard(mod)
    features.update_morningstar_auto_discard(mod, 30)
    features.request_quick_discard(mod, layout, quick_discard_view)
    assert globals_.automatic_fetch_count == fetch_count_before_deferred_delete + 2
    assert globals_.captured_popup_count == popup_count_before_deferred_delete
    assert features.morningstar_auto_discard_is_busy(mod) is True
    deferred, defer_reason = features.defer_morningstar_auto_discard_for_account_operation(mod)
    assert deferred is False
    assert "mutation request in flight" in defer_reason

    # Canceling the scheduler or switching modes must not release arbitration
    # while the destructive backend request is still in flight. A new manual
    # request remains blocked until the backend finalizer runs.
    features.cancel_morningstar_auto_discard()
    mod.settings.quick_discard_mode = "manual"
    assert features.morningstar_auto_discard_is_busy(mod) is True
    features.request_quick_discard(mod, layout, quick_discard_view)
    assert globals_.captured_popup_count == popup_count_before_deferred_delete
    globals_.complete_automatic_delete()
    assert features.morningstar_auto_discard_is_busy(mod) is False

    # Rejection must clear both the transaction and the mutation-pipeline flag;
    # otherwise every later inventory writer is blocked for the session.
    mod.settings.quick_discard_mode = "automatic"
    features.begin_morningstar_auto_discard(mod)
    features.update_morningstar_auto_discard(mod, 5)
    assert globals_.automatic_pending_delete is not None
    globals_.fail_automatic_delete()
    assert features.morningstar_auto_discard_is_busy(mod) is False
    # Auto Crafter must not re-arm this visit's finished pass: a second one would
    # delete the weapons the run bought and kept.
    fetch_count_before_run = globals_.automatic_fetch_count
    assert features.defer_morningstar_auto_discard_for_account_operation(mod) is True
    assert features.morningstar_auto_discard_is_busy(mod) is False
    features.update_morningstar_auto_discard(mod, 30)
    assert globals_.automatic_fetch_count == fetch_count_before_run
    mod.settings.quick_discard_mode = "automatic"
    globals_.automatic_defer_delete = False
    features.cancel_morningstar_auto_discard()

    # Manual native deletion keeps the shared destructive token until the
    # bridged GearService promise settles. This models the event hook without
    # dispatching a second deletion request.
    lua.execute(
        r"""
        function arm_manual_delete()
            manual_delete_promise = {
                next = function(self, callback)
                    self.success_callback = callback
                    return self
                end,
                catch = function(self, callback)
                    self.error_callback = callback
                    return self
                end,
            }
        end
        manual_bridge_ok = true
        manual_bridge_result = nil
        manual_bridge_active = false
        arm_manual_delete()
        function complete_manual_delete()
            local pending = manual_delete_promise
            manual_delete_promise = nil
            if pending and pending.success_callback then
                pending.success_callback({})
            end
        end
        """
    )
    mod.settings.quick_discard_mode = "manual"
    globals_.captured_popup = None
    features.request_quick_discard(mod, layout, quick_discard_view)
    assert globals_.captured_popup is not None
    manual_delete_popup_id = globals_.captured_popup_id
    globals_.captured_popup.options[1].callback()
    assert globals_.manual_bridge_ok is True
    assert globals_.manual_bridge_result is True, globals_.manual_bridge_result
    assert globals_.manual_bridge_active is True
    assert features.manual_discard_settlement_active() is True

    # close_on_pressed removes the confirmation before GearService settles.
    # Per-frame popup reconciliation must not release destructive ownership in
    # that window or a second manual/automatic operation could overlap it.
    globals_.Managers.event.trigger(
        globals_.Managers.event, "event_remove_ui_popup", manual_delete_popup_id
    )
    features.reconcile_discard_transaction()
    assert features.manual_discard_settlement_active() is True
    popup_count_during_manual_delete = globals_.captured_popup_count
    features.request_quick_discard(mod, layout, quick_discard_view)
    assert globals_.captured_popup_count == popup_count_during_manual_delete
    globals_.complete_manual_delete()
    assert features.manual_discard_settlement_active() is False
    globals_.arm_manual_delete()
    features.request_quick_discard(mod, layout, quick_discard_view)
    globals_.captured_popup.options[1].callback()
    assert features.manual_discard_settlement_active() is True
    assert features.discard_view() is not None
    features.unregister_inventory_view(quick_discard_view)
    assert features.discard_view() is None
    assert quick_discard_view._better_inventory_discard_pending is False
    assert features.manual_discard_settlement_active() is True
    globals_.complete_manual_delete()
    assert features.discard_owner() is None
    mod.settings.quick_discard_mode = "automatic"

    # Missing save/favorite protection data fails closed and retries without
    # ever presenting or deleting the unprotected candidate set.
    saved_character_data = globals_.Managers.save.character_data
    globals_.Managers.save.character_data = lua.eval("function() return nil end")
    globals_.captured_popup = None
    globals_.automatic_deleted_ids = None
    features.begin_morningstar_auto_discard(mod)
    features.update_morningstar_auto_discard(mod, 5)
    assert globals_.captured_popup is None
    assert globals_.automatic_deleted_ids is None
    globals_.Managers.save.character_data = saved_character_data
    features.cancel_morningstar_auto_discard()

    # Protection data is checked again after confirmation, immediately before
    # deletion. Losing it at that boundary aborts and releases the transaction.
    mod.settings.quick_discard_skip_automatic_confirmation = False
    globals_.captured_popup = None
    globals_.automatic_deleted_ids = None
    features.begin_morningstar_auto_discard(mod)
    features.update_morningstar_auto_discard(mod, 5)
    automatic_revalidation_popup = globals_.captured_popup
    globals_.Managers.save.character_data = lua.eval("function() return nil end")
    automatic_revalidation_popup.options[1].callback()
    assert globals_.automatic_deleted_ids is None
    globals_.Managers.save.character_data = saved_character_data
    features.request_quick_discard(mod, layout, quick_discard_view)
    assert globals_.captured_popup.title_text_unlocalized == "quick_discard_confirmation_title"
    globals_.captured_popup.options[2].callback()

    # Removing the native popup without invoking an option callback must also
    # release the shared transaction. A later request must be allowed through.
    features.request_quick_discard(mod, layout, quick_discard_view)
    orphaned_popup = globals_.captured_popup
    orphaned_popup_id = globals_.captured_popup_id
    globals_.Managers.event.trigger(
        globals_.Managers.event, "event_remove_ui_popup", orphaned_popup_id
    )
    features.reconcile_discard_transaction()
    assert quick_discard_view._better_inventory_discard_pending is False
    orphaned_popup.options[1].callback()
    manual_popup_count = globals_.captured_popup_count
    features.request_quick_discard(mod, layout, quick_discard_view)
    assert globals_.captured_popup_count == manual_popup_count + 1
    globals_.captured_popup.options[2].callback()

    # Leaving the inventory while the manual confirmation is open must release
    # its transaction. A stale popup callback must not affect a later request.
    features.request_quick_discard(mod, layout, quick_discard_view)
    stale_manual_popup = globals_.captured_popup
    manual_popup_count = globals_.captured_popup_count
    features.unregister_inventory_view(quick_discard_view)
    features.request_quick_discard(mod, layout, quick_discard_view)
    assert globals_.captured_popup_count == manual_popup_count + 1
    stale_manual_popup.options[1].callback()
    globals_.captured_popup.options[2].callback()
    features.cancel_morningstar_auto_discard()

    # The live-manager fallback must arm Automatic mode even when a hot reload
    # or unusual transition ordering misses the GameplayStateRun enter event.
    globals_.captured_popup = None
    globals_.automatic_game_mode_name = "hub_singleplay"
    mod.settings.quick_discard_skip_automatic_confirmation = False
    fallback_fetch_count = globals_.automatic_fetch_count
    features.update_morningstar_auto_discard(mod, 4.9)
    assert globals_.captured_popup is None
    features.update_morningstar_auto_discard(mod, 0.1)
    assert (
        globals_.captured_popup.title_text_unlocalized
        == "quick_discard_automatic_confirmation_title"
    )
    assert globals_.automatic_fetch_count == fallback_fetch_count + 1
    assert features.discard_owner() == "automatic"
    assert features.defer_morningstar_auto_discard_for_account_operation(mod) is True
    assert features.discard_owner() is None
    assert features.morningstar_auto_discard_has_started() is False
    # The pass is deferred, not lost, and must stay dormant while Auto Crafter
    # owns account mutation.
    features.update_morningstar_auto_discard(mod, 30, True)
    assert globals_.automatic_fetch_count == fallback_fetch_count + 1
    features.cancel_morningstar_auto_discard()

    # Cancelling (or timing out) the accepted pass while its final revalidation
    # GET is pending must release the automatic lease: the cancelled promise
    # never settles, so no continuation would release it later.
    for settle_pending_revalidation in ("cancel", "timeout"):
        globals_.captured_popup = None
        globals_.automatic_deleted_ids = None
        features.begin_morningstar_auto_discard(mod)
        features.update_morningstar_auto_discard(mod, 5)
        globals_.automatic_defer_fetch = True
        globals_.captured_popup.options[1].callback()
        assert features.automatic_discard_read_request_count() == 1
        assert features.discard_owner() == "automatic"
        if settle_pending_revalidation == "cancel":
            features.cancel_morningstar_auto_discard()
        else:
            features.update_morningstar_auto_discard(mod, 45)
        assert features.automatic_discard_read_request_count() == 0
        assert features.discard_owner() is None
        assert features.morningstar_auto_discard_is_busy(mod) is False
        assert globals_.automatic_deleted_ids is None
        globals_.automatic_defer_fetch = False
        # Even if cancel were ineffective, a late GET callback must not DELETE
        # without the lease it just lost.
        lua.eval(
            "function(items) for _, callback in ipairs(automatic_pending_fetch.success_callbacks) do callback(items) end end"
        )(automatic_inventory)
        assert globals_.automatic_deleted_ids is None
        assert features.discard_owner() is None
        features.cancel_morningstar_auto_discard()

    # Backend logout cancels an in-flight automatic DELETE, so its callbacks
    # never run; the logout reset must clear the pipeline and its lease.
    globals_.automatic_defer_delete = True
    globals_.captured_popup = None
    globals_.automatic_deleted_ids = None
    features.begin_morningstar_auto_discard(mod)
    features.update_morningstar_auto_discard(mod, 5)
    globals_.captured_popup.options[1].callback()
    assert globals_.automatic_pending_delete is not None
    assert features.morningstar_auto_discard_is_busy(mod) is True
    globals_.TestOperationArbiter.on_backend_logout()
    assert features.discard_owner() is None
    assert features.morningstar_auto_discard_is_busy(mod) is False
    assert features.defer_morningstar_auto_discard_for_account_operation(mod) is True
    globals_.automatic_pending_delete = None
    globals_.automatic_defer_delete = False
    features.cancel_morningstar_auto_discard()

    # The same holds for a manual native DELETE in flight.
    lua.execute("arm_manual_delete()")
    mod.settings.quick_discard_mode = "manual"
    globals_.captured_popup = None
    features.request_quick_discard(mod, layout, quick_discard_view)
    globals_.captured_popup.options[1].callback()
    assert features.manual_discard_settlement_active() is True
    globals_.TestOperationArbiter.on_backend_logout()
    assert features.manual_discard_settlement_active() is False
    assert features.discard_owner() is None
    # Logout closes every view; the inventory reopened after login starts clean.
    quick_discard_view._better_inventory_discard_pending = False
    manual_popup_count = globals_.captured_popup_count
    features.request_quick_discard(mod, layout, quick_discard_view)
    assert globals_.captured_popup_count == manual_popup_count + 1
    globals_.captured_popup.options[2].callback()
    mod.settings.quick_discard_mode = "automatic"

    # Automatic mode uses a non-blocking notification when the completed scan
    # has no eligible candidates, regardless of confirmation behavior.
    globals_.automatic_add_mission_reward_on_invalidation = False
    automatic_inventory["auto_eligible"] = None
    automatic_inventory["auto_mission_reward"] = None
    globals_.captured_popup = None
    globals_.captured_notification = None
    no_candidates_fetch_count = globals_.automatic_fetch_count
    features.update_morningstar_auto_discard(mod, 5)
    assert globals_.automatic_fetch_count == no_candidates_fetch_count + 1
    assert globals_.captured_popup is None
    assert (
        globals_.captured_notification.line_1
        == "quick_discard_automatic_nothing_notification_title"
    )
    assert (
        globals_.captured_notification.line_2
        == "quick_discard_automatic_nothing_notification_description"
    )
    features.cancel_morningstar_auto_discard()

    # The opt-out suppresses only the empty automatic-pass notification.
    mod.settings.quick_discard_disable_no_eligible_notification = True
    globals_.captured_notification = None
    features.begin_morningstar_auto_discard(mod)
    features.update_morningstar_auto_discard(mod, 5)
    assert globals_.captured_notification is None
    features.cancel_morningstar_auto_discard()
    mod.settings.quick_discard_disable_no_eligible_notification = False

    # A read promise that never settles is cancelled and retired after a
    # bounded timeout instead of retaining the backend inventory graph forever.
    globals_.automatic_defer_fetch = True
    cancel_count_before_timeout = globals_.automatic_fetch_cancel_count
    features.begin_morningstar_auto_discard(mod)
    features.update_morningstar_auto_discard(mod, 5)
    assert features.automatic_discard_read_request_count() == 1
    features.update_morningstar_auto_discard(mod, 44.9)
    assert features.automatic_discard_read_request_count() == 1
    features.update_morningstar_auto_discard(mod, 0.1)
    assert features.automatic_discard_read_request_count() == 0
    assert globals_.automatic_fetch_cancel_count == cancel_count_before_timeout + 1
    globals_.automatic_defer_fetch = False
    features.cancel_morningstar_auto_discard()

    # Settled Automatic Discard sleeps outside Automatic mode, while changing
    # the setting wakes it immediately.
    mod.settings.quick_discard_mode = "manual"
    assert features.morningstar_auto_discard_needs_update(mod) is False
    mod.settings.quick_discard_mode = "automatic"
    globals_.automatic_game_mode_name = "mission"
    assert features.morningstar_auto_discard_needs_update(mod) is False
    globals_.automatic_game_mode_name = "hub"
    assert features.morningstar_auto_discard_needs_update(mod) is True

    features.unregister_inventory_view(melee_view)
    mod.settings.prioritize_equipped_favorites = False
    features.sync_inventory_sort_setting(mod, layout)
    assert sortable_view._widgets_by_name[toggle_id].content.checked is False
    assert melee_view._widgets_by_name[toggle_id].content.checked is True

    features.configure_inventory_sort_options(mod, layout, sortable_view)
    features.bind_inventory_sort_toggle(mod, layout, sortable_view)
    wrapped_sort = sortable_view._sort_options[1].sort_function
    native_sort = sortable_view._sort_options[1]._better_inventory_original_sort
    same_lua_function = lua.eval("function(left, right) return left == right end")
    features.unregister_inventory_view(sortable_view)
    assert same_lua_function(sortable_view._sort_options[1].sort_function, native_sort)
    assert sortable_view._sort_options[1]._better_inventory_original_sort is None
    assert sortable_view._sort_options[1]._better_inventory_wrapped_sort is None
    features.configure_inventory_sort_options(mod, layout, sortable_view)
    assert not same_lua_function(sortable_view._sort_options[1].sort_function, wrapped_sort)

    # A GlobalStore/vendor comparator must be tracked even when no optional
    # native sorting panel was created. Disable restores it, and enable-style
    # rebinding installs one fresh wrapper.
    global_store_sort_view = lua.execute(
        r'''
        return {
            __class_name = "CreditsVendorView",
            _optional_store_service = "get_all_characters_store_custom",
            _sort_options = {
                {
                    sort_function = function(left, right)
                        return left.item.rating > right.item.rating
                    end,
                },
            },
        }
        '''
    )
    features.configure_global_store_sort_options(mod, global_store_sort_view)
    global_store_native_sort = global_store_sort_view._sort_options[1]._better_inventory_original_sort
    features.disable_inventory_views()
    assert same_lua_function(
        global_store_sort_view._sort_options[1].sort_function,
        global_store_native_sort,
    )
    features.rebind_sort_options(mod, layout)
    global_store_wrapped_sort = global_store_sort_view._sort_options[1].sort_function
    assert not same_lua_function(global_store_wrapped_sort, global_store_native_sort)

    external_global_store_sort = lua.eval(
        "function(left, right) return left.item.gear_id < right.item.gear_id end"
    )
    global_store_sort_view._sort_options[1].sort_function = external_global_store_sort
    features.rebind_sort_options(mod, layout)
    assert not same_lua_function(
        global_store_sort_view._sort_options[1].sort_function,
        external_global_store_sort,
    )
    features.restore_sort_options(global_store_sort_view)
    assert same_lua_function(
        global_store_sort_view._sort_options[1].sort_function,
        external_global_store_sort,
    )
    features.unregister_armoury_view(global_store_sort_view)

    # Legacy quick-discard labels must end in the ASCII "  >" arrow, not
    # re-encoded mojibake (the legacy fallback path is not executable here).
    features_source = FEATURES_PATH.read_text(encoding="utf-8")
    assert features_source.isascii()
    assert features_source.count('"  >"') >= 6


if __name__ == "__main__":
    main()
