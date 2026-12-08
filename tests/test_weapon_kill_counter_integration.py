from pathlib import Path

from coverage_support import InstrumentedLuaRuntime as LuaRuntime


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = (
    PROJECT_ROOT
    / "scripts"
    / "mods"
    / "BetterInventory"
    / "BetterInventory_wkc_integration.lua"
)
EDITOR_PATH = MODULE_PATH.with_name("BetterInventory_item_customization_editor.lua")
RUNTIME_PATH = MODULE_PATH.with_name("BetterInventory_runtime.lua")


def main() -> None:
    lua = LuaRuntime(unpack_returned_tuples=True)
    mod, wkc = lua.execute(
        r"""
        local settings = {
            debug_weapon_kill_counter_kills = 0,
            show_pattern_mark = false,
            weapon_kill_counter_show_zero_kills = true,
			weapon_kill_counter_show_zero_kills_in_stores = true,
        }
        package.preload["scripts/utilities/items"] = function()
            return {
                is_weapon = function(item_type)
                    return item_type == "WEAPON"
                end,
            }
        end
        local mod = {
            settings = settings,
            get = function(self, setting_id)
                return self.settings[setting_id]
            end,
            hook_safe = function(self, class_name, method_name, callback)
                self.hooked_class_name = class_name
                self.hooked_method_name = method_name
                self.hooked_callback = callback
            end,
        }
        local wkc = {
            _stats = {
                weapons = {
                    combat_axe = {kills = 77},
                },
            },
            settings = {wkc_card_kills = true},
            card = {
                on = true,
                icon_on = true,
                x = -244,
                y = 10,
                layer = 0,
                icon_size = 34,
                gap = 0,
                font_size = 24,
                text_w = 58,
                font_type = "proxima_nova_bold",
                color = {a = 255, r = 210, g = 220, b = 230},
                icon_color = {a = 255, r = 190, g = 200, b = 210},
            },
            get = function(self, setting_id)
                return self.settings[setting_id]
            end,
            _layout_geom = function()
                return {card = wkc_test_mod.card}
            end,
            _overlay_kills_for_item = function(item)
                local stat = wkc_test_mod._stats.weapons[item.template_name]

                return stat and stat.kills or nil
            end,
            _abbrev_num = function(value)
                return value == 1000 and "1k" or tostring(value)
            end,
            _card_offsets = function(configuration)
                return configuration.x, configuration.y
            end,
            _overlay_icon_material = function()
                return "test/wkc/icon"
            end,
        }

        return mod, wkc
        """
    )
    lua.globals()["wkc_test_mod"] = wkc
    lua.execute(
        r"""
        function get_mod(name)
            if name == "wkc" then
                return wkc_test_mod
            end

            return nil
        end
        """
    )
    integration = lua.execute(
        MODULE_PATH.read_text(encoding="utf-8"), name=str(MODULE_PATH)
    )

    weapon_content = lua.table_from(
        {
            "better_inventory_is_weapon": True,
            "item": lua.table_from({"template_name": "combat_axe"}),
        }
    )
    curio_content = lua.table_from(
        {
            "better_inventory_is_weapon": False,
            "item": lua.table_from({"template_name": "combat_axe"}),
        }
    )

    assert integration.resolve_kills(mod, weapon_content) == 77
    assert integration.resolve_kills(mod, curio_content) is None

    unused_weapon_content = lua.table_from(
        {
            "better_inventory_is_weapon": True,
            "item": lua.table_from(
                {"template_name": "unused_sword", "item_type": "WEAPON"}
            ),
        }
    )
    assert integration.resolve_kills(mod, unused_weapon_content) == 0
    mod.settings.weapon_kill_counter_show_zero_kills = False
    assert integration.resolve_kills(mod, unused_weapon_content) is None
    mod.settings.weapon_kill_counter_show_zero_kills = True

    # These geometry cases describe cards without a rarity rating row.
    mod.settings.weapon_rarity_rating_mode = "off"
    # Three-column Inventory/Hadron cards keep the row below the weapon title,
    # but use legible type and an icon large enough to match WKC's visual weight.
    grid = integration.profile(mod, 210, 12, lua.table_from({}), 3)
    assert grid.compact is True
    assert grid.native is False
    assert grid.top == 34
    assert grid.icon_size == 19
    assert grid.font_size == 18
    assert grid.left == 9
    assert grid.text_left == 31
    assert grid.layer == 16
    assert integration.compact_card_height_padding(mod, lua.table_from({}), 3) == 7
    assert integration.compact_card_height_padding(mod, lua.table_from({}), 2) == 0
    assert integration.compact_card_height_padding(
        mod, lua.table_from({"native_single_column": True}), 3
    ) == 0

    single = integration.profile(
        mod,
        420,
        15,
        lua.table_from({"native_single_column": True, "card_height": 140}),
        1,
    )
    assert single.compact is False
    assert single.native is True
    assert single.icon_size == 34
    assert single.font_size == 24
    assert single.left == -303
    assert single.text_left == -245
    assert single.text_width == 58
    assert single.top == 6
    assert single.horizontal_alignment == "right"
    assert single.vertical_alignment == "center"
    assert single.layer == 0

    overview_config = lua.table_from(
        {"native_single_column": True, "character_overview": True}
    )
    # Unset (first load) follows the data.lua default, overview_vertical (+20).
    assert integration.profile(mod, 420, 15, overview_config, 1).left == -282
    mod.settings.character_overview_weapon_rarity_rating_mode = "off"
    overview = integration.profile(mod, 420, 15, overview_config, 1)
    assert overview.native is True
    assert overview.icon_size == 34
    assert overview.font_size == 24
    assert overview.left == -302
    assert overview.text_left == -244
    assert overview.top == 10
    assert overview.horizontal_alignment == "right"
    assert overview.vertical_alignment == "center"
    assert overview.layer == 0

    # The optional native pattern row moves the counter downward rather than
    # allowing the title, pattern, and kill counter to overlap.
    mod.settings.show_pattern_mark = True
    assert integration.profile(mod, 210, 12, lua.table_from({}), 3).top == 54
    mod.settings.show_pattern_mark = False

    # New horizontal rarity profiles own the optional rows above WKC. The
    # default 13 px rating font uses a compact 15 px advance. Persisted values
    # from the removed vertical experiment safely resolve to the Full row.
    mod.settings.weapon_rarity_rating_mode = "compact_horizontal"
    assert integration.profile(mod, 210, 12, lua.table_from({}), 3).top == 45
    mod.settings.weapon_rarity_rating_mode = "full_horizontal"
    assert integration.profile(mod, 210, 12, lua.table_from({}), 3).top == 45
    mod.settings.show_pattern_mark = True
    assert integration.profile(mod, 210, 12, lua.table_from({}), 3).top == 65
    mod.settings.show_pattern_mark = False
    mod.settings.weapon_rarity_rating_mode = "vertical"
    assert integration.profile(mod, 210, 12, lua.table_from({}), 3).top == 45
    mod.settings.weapon_rarity_rating_mode = "off"

    pass_template = lua.execute(
        r"""
        return {
            {pass_type = "text", style_id = "unrelated", style = {}},
            {pass_type = "text", style_id = "wkc_kills", style = {}},
            {pass_type = "text", style_id = "wkc_kills", style = {}},
            {pass_type = "texture", style_id = "wkc_kills_icon", style = {}},
        }
        """
    )
    assert integration.configure_passes(
        mod, pass_template, 210, 12, lua.table_from({}), 3
    ) is True
    assert len(pass_template) == 4

    def refresh(template, content):
        for index in range(1, len(template) + 1):
            if template[index].pass_type == "logic":
                template[index].value(None, None, None, content)

    def visibility(template, render_pass, content):
        refresh(template, content)
        return render_pass.visibility_function(content)

    text_pass = next(
        pass_template[index]
        for index in range(1, len(pass_template) + 1)
        if pass_template[index].style_id == "wkc_kills"
    )
    icon_pass = next(
        pass_template[index]
        for index in range(1, len(pass_template) + 1)
        if pass_template[index].style_id == "wkc_kills_icon"
    )
    assert text_pass.style.font_size == 18
    assert text_pass.style.offset[2] == 34
    assert text_pass.style.horizontal_alignment == "left"
    assert text_pass.style.vertical_alignment == "top"
    assert icon_pass.style.size[1] == 19
    assert icon_pass.style.offset[2] == 34
    assert icon_pass.value == "test/wkc/icon"
    assert visibility(pass_template, text_pass, weapon_content) is True
    assert visibility(pass_template, icon_pass, weapon_content) is True
    assert visibility(pass_template, text_pass, unused_weapon_content) is True
    assert visibility(pass_template, icon_pass, unused_weapon_content) is True

    refresh(pass_template, weapon_content)
    refresh(pass_template, weapon_content)
    assert weapon_content.wkc_kills == "77"
    assert weapon_content.wkc_kills_icon == "test/wkc/icon"
    refresh(pass_template, unused_weapon_content)
    refresh(pass_template, unused_weapon_content)
    assert unused_weapon_content.wkc_kills == "0"
    assert unused_weapon_content.wkc_kills_icon == "test/wkc/icon"

    mod.settings.weapon_kill_counter_show_zero_kills = False
    assert visibility(pass_template, text_pass, unused_weapon_content) is False
    assert visibility(pass_template, icon_pass, unused_weapon_content) is False
    mod.settings.weapon_kill_counter_show_zero_kills = True

    # Store grids may independently extend the parent zero-kill presentation.
    # Positive counts remain visible regardless of that child setting.
    store_template = lua.table_from([])
    assert integration.configure_passes(
        mod,
        store_template,
        210,
        12,
        lua.table_from({"store_item": True}),
        3,
    ) is True
    store_text_pass = next(
        store_template[index]
        for index in range(1, len(store_template) + 1)
        if store_template[index].style_id == "wkc_kills"
    )
    store_icon_pass = next(
        store_template[index]
        for index in range(1, len(store_template) + 1)
        if store_template[index].style_id == "wkc_kills_icon"
    )
    assert visibility(store_template, store_text_pass, weapon_content) is True
    assert visibility(store_template, store_icon_pass, weapon_content) is True
    assert visibility(store_template, store_text_pass, unused_weapon_content) is True
    assert visibility(store_template, store_icon_pass, unused_weapon_content) is True
    refresh(store_template, unused_weapon_content)
    refresh(store_template, unused_weapon_content)
    assert unused_weapon_content.wkc_kills == "0"
    assert unused_weapon_content.wkc_kills_icon == "test/wkc/icon"

    mod.settings.weapon_kill_counter_show_zero_kills_in_stores = False
    assert visibility(store_template, store_text_pass, weapon_content) is True
    assert visibility(store_template, store_icon_pass, weapon_content) is True
    assert visibility(store_template, store_text_pass, unused_weapon_content) is False
    assert visibility(store_template, store_icon_pass, unused_weapon_content) is False
    mod.settings.weapon_kill_counter_show_zero_kills_in_stores = True
    mod.settings.weapon_kill_counter_show_zero_kills = False
    assert visibility(store_template, store_text_pass, unused_weapon_content) is False
    assert visibility(store_template, store_icon_pass, unused_weapon_content) is False
    mod.settings.weapon_kill_counter_show_zero_kills = True

    # Brunt's native two-column cards bypass BetterInventory's custom grid
    # profile. Cap WKC's raw 22/20 px listing pair after grid construction and
    # again after WKC's own change functions refresh their configured sizes.
    brunt_grid = lua.execute(
        r"""
        local widget = {
            passes = {
                {
                    style_id = "wkc_kills",
					visibility_function = function()
						return false
					end,
                    change_function = function(content, style)
                        content.text_refreshes = (content.text_refreshes or 0) + 1
                        style.font_size = 24
                        style.horizontal_alignment = "right"
                        style.vertical_alignment = "center"
                        style.offset[1] = -210
                        style.offset[2] = 10
                    end,
                },
                {
                    style_id = "wkc_kills_icon",
					visibility_function = function()
						return false
					end,
                    change_function = function(content, style)
                        content.icon_refreshes = (content.icon_refreshes or 0) + 1
                        style.size[1] = 34
                        style.size[2] = 34
                        style.horizontal_alignment = "right"
                        style.vertical_alignment = "center"
                        style.offset[1] = -248
                        style.offset[2] = 10
                    end,
                },
            },
			content = {
				size = {292, 56},
				better_inventory_is_weapon = true,
				item = {template_name = "unused_sword", item_type = "WEAPON"},
			},
            style = {
                wkc_kills = {font_size = 20, size = {34, 30}, offset = {-210, 10, 12}},
                wkc_kills_icon = {size = {22, 22}, offset = {-248, 10, 12}},
            },
        }

        return {
            _all_grid_widgets = {widget},
            _grid_widgets = {widget},
        }
        """
    )
    assert integration.cap_brunt_listing_overlay_sizes(brunt_grid, mod) == 2
    brunt_widget = brunt_grid._all_grid_widgets[1]
    assert brunt_widget.style.wkc_kills.font_size == 14
    assert brunt_widget.style.wkc_kills_icon.size[1] == 16
    assert brunt_widget.style.wkc_kills_icon.size[2] == 16
    assert brunt_widget.style.wkc_kills.horizontal_alignment == "left"
    assert brunt_widget.style.wkc_kills.vertical_alignment == "top"
    assert brunt_widget.style.wkc_kills.offset[1] == 28
    assert brunt_widget.style.wkc_kills.offset[2] == 37
    assert brunt_widget.style.wkc_kills.size[2] == 17
    assert brunt_widget.style.wkc_kills_icon.horizontal_alignment == "left"
    assert brunt_widget.style.wkc_kills_icon.vertical_alignment == "top"
    assert brunt_widget.style.wkc_kills_icon.offset[1] == 10
    assert brunt_widget.style.wkc_kills_icon.offset[2] == 37
    assert brunt_widget.dirty is True
    assert brunt_widget.passes[1].visibility_function(brunt_widget.content) is True
    assert brunt_widget.passes[2].visibility_function(brunt_widget.content) is True
    brunt_widget.passes[1].change_function(
        brunt_widget.content, brunt_widget.style.wkc_kills
    )
    brunt_widget.passes[2].change_function(
        brunt_widget.content, brunt_widget.style.wkc_kills_icon
    )
    assert brunt_widget.content.text_refreshes == 1
    assert brunt_widget.content.icon_refreshes == 1
    assert brunt_widget.content.wkc_kills == "0"
    assert brunt_widget.content.wkc_kills_icon == "test/wkc/icon"
    assert brunt_widget.style.wkc_kills.font_size == 14
    assert brunt_widget.style.wkc_kills_icon.size[1] == 16
    assert brunt_widget.style.wkc_kills.offset[1] == 28
    assert brunt_widget.style.wkc_kills.offset[2] == 37
    assert brunt_widget.style.wkc_kills_icon.offset[1] == 10
    assert brunt_widget.style.wkc_kills_icon.offset[2] == 37
    assert integration.cap_brunt_listing_overlay_sizes(brunt_grid, mod) == 0

    mod.settings.weapon_kill_counter_show_zero_kills_in_stores = False
    assert brunt_widget.passes[1].visibility_function(brunt_widget.content) is False
    assert brunt_widget.passes[2].visibility_function(brunt_widget.content) is False
    mod.settings.weapon_kill_counter_show_zero_kills_in_stores = True

    assert integration.install_brunt_listing_hook(mod) is True
    assert integration.install_brunt_listing_hook(mod) is False
    assert mod.hooked_class_name == "ViewElementGrid"
    assert mod.hooked_method_name == "_on_present_grid_layout_changed"
    brunt_grid._parent = lua.table_from({"__class_name": "CreditsGoodsVendorView"})
    brunt_widget.style.wkc_kills.font_size = 30
    brunt_widget.style.wkc_kills_icon.size[1] = 30
    mod.hooked_callback(brunt_grid)
    assert brunt_widget.style.wkc_kills.font_size == 14
    assert brunt_widget.style.wkc_kills_icon.size[1] == 16
    assert "Layout.install_brunt_wkc_listing_hook(mod)" in RUNTIME_PATH.read_text(
        encoding="utf-8"
    )

    # WKC injects listing passes into every native item pass template. Weapon
    # information can consequently inherit multiple card counters on its stat
    # rows. Remove all three misplaced pairs while preserving WKC's dedicated
    # detail counter widget and leave a sentinel that blocks runtime reattach.
    weapon_stats = lua.execute(
        r"""
        local detail = {
            name = "wkc_detail_kills",
            passes = {{style_id = "text"}, {style_id = "wkc_icon"}},
            content = {text = "77"},
            style = {},
        }
        local rows = {}

        for index = 1, 3 do
            rows[index] = {
                name = "modifier_row_" .. tostring(index),
                passes = {
                    {style_id = "unrelated", value_id = "unrelated"},
                    {style_id = "wkc_kills", value_id = "wkc_kills"},
                    {style_id = "wkc_kills_icon", value_id = "wkc_kills_icon"},
                },
                content = {item = {template_name = "combat_axe"}, wkc_kills = "77"},
                style = {wkc_kills = {}, wkc_kills_icon = {}},
            }
        end

        return {
            _widgets = {rows[1], rows[2], rows[3], detail},
            _widgets_by_name = {
                modifier_row_1 = rows[1],
                modifier_row_2 = rows[2],
                modifier_row_3 = rows[3],
                wkc_detail_kills = detail,
            },
        }
        """
    )
    assert integration.remove_weapon_stats_listing_overlays(weapon_stats) == 6
    for index in range(1, 4):
        row = weapon_stats._widgets[index]
        assert len(row.passes) == 1
        assert row.passes[1].style_id == "unrelated"
        assert row.content.wkc_kills == ""
        assert row.style.wkc_kills is None
        assert row.style.wkc_kills_icon is None
        assert row.dirty is True
    detail = weapon_stats._widgets_by_name.wkc_detail_kills
    assert len(detail.passes) == 2
    assert detail.content.text == "77"
    assert integration.remove_weapon_stats_listing_overlays(weapon_stats) == 0
    editor_source = EDITOR_PATH.read_text(encoding="utf-8")
    assert 'mod:hook_safe("ViewElementWeaponStats", "_on_present_grid_layout_changed"' in editor_source
    assert "layout.remove_weapon_stats_wkc_listing_overlays(weapon_stats)" in editor_source

    # Native single-column and Character Overview cards retain WKC's own
    # right/centre anchoring, 34 px icon, 24 px type, and configurable offsets.
    native_template = lua.table_from([])
    assert integration.configure_passes(
        mod,
        native_template,
        420,
        15,
        lua.table_from({"native_single_column": True, "card_height": 140}),
        1,
    ) is True
    native_text_pass = next(
        native_template[index]
        for index in range(1, len(native_template) + 1)
        if native_template[index].style_id == "wkc_kills"
    )
    native_icon_pass = next(
        native_template[index]
        for index in range(1, len(native_template) + 1)
        if native_template[index].style_id == "wkc_kills_icon"
    )
    assert native_text_pass.style.horizontal_alignment == "right"
    assert native_text_pass.style.vertical_alignment == "center"
    assert native_text_pass.style.font_size == 24
    assert native_text_pass.style.offset[1] == -245
    assert native_text_pass.style.offset[2] == 6
    assert native_text_pass.style.size[1] == 58
    assert native_icon_pass.style.horizontal_alignment == "right"
    assert native_icon_pass.style.vertical_alignment == "center"
    assert native_icon_pass.style.size[1] == 34
    assert native_icon_pass.style.offset[1] == -303
    assert native_icon_pass.style.offset[2] == 6

    # The debug fixture changes only presentation. WKC itself abbreviates 1000
    # as 1k, and its persistent statistics remain byte-for-byte equivalent.
    original_kills = wkc._stats.weapons.combat_axe.kills
    mod.settings.debug_weapon_kill_counter_kills = 1000
    assert integration.resolve_kills(mod, weapon_content) == 1000
    refresh(pass_template, weapon_content)
    assert weapon_content.wkc_kills == "1k"
    assert wkc._stats.weapons.combat_axe.kills == original_kills == 77

    # WKC owns the feature toggle. BetterInventory fails closed when the mod is
    # absent, its card overlay is disabled, or the content is not a weapon.
    wkc.card.icon_on = False
    assert visibility(pass_template, icon_pass, weapon_content) is False
    assert visibility(pass_template, text_pass, weapon_content) is True
    wkc.card.on = False
    assert visibility(pass_template, text_pass, weapon_content) is False
    wkc.card.on = True
    wkc.settings.wkc_card_kills = False
    assert integration.resolve_kills(mod, weapon_content) is None
    assert integration.compact_card_height_padding(mod, lua.table_from({}), 3) == 0
    wkc.settings.wkc_card_kills = True
    # A disabled WKC (DMF toggle) reports no kills; BI must not show its own zero.
    lua.execute("wkc_test_mod.is_enabled = function() return false end")
    assert integration.resolve_kills(mod, weapon_content) is None
    assert integration.resolve_kills(mod, unused_weapon_content) is None
    assert visibility(pass_template, text_pass, weapon_content) is False
    assert visibility(pass_template, text_pass, unused_weapon_content) is False

    late_template = lua.table_from([])
    assert integration.configure_passes(
        mod, late_template, 210, 12, lua.table_from({}), 3
    ) is True
    assert len(late_template) == 3
    wkc.is_enabled = None
    assert visibility(late_template, late_template[3], weapon_content) is True

    config = lua.table_from({"native_single_column": True, "character_overview": True})
    mod.settings.character_overview_weapon_rarity_rating_mode = "off"
    baseline = integration.profile(mod, 420, 15, config, 1)
    mod.settings.character_overview_weapon_rarity_rating_mode = "overview_vertical"
    shifted = integration.profile(mod, 420, 15, config, 1)
    assert shifted.left == baseline.left + 20
    assert shifted.text_left == baseline.text_left + 20
    assert shifted.top == baseline.top
    lua.globals().measured_template = late_template
    lua.globals().measured_content = weapon_content
    mod.settings.debug_weapon_kill_counter_kills = 0
    wkc.card.icon_on = True
    lua.execute("""
        local original_geometry = wkc_test_mod._layout_geom
        local original_kills = wkc_test_mod._overlay_kills_for_item
        local geometry_reads, kill_reads = 0, 0
        wkc_test_mod._layout_gen = 1
        wkc_test_mod._layout_geom = function()
            geometry_reads=geometry_reads+1
            return original_geometry()
        end
        wkc_test_mod._overlay_kills_for_item = function(item)
            kill_reads=kill_reads+1
            return original_kills(item)
        end
        for i=1,120 do
            measured_template[1].value(nil, nil, nil, measured_content)
            assert(measured_template[2].visibility_function(measured_content))
            assert(measured_template[3].visibility_function(measured_content))
        end
        assert(geometry_reads == 1 and kill_reads == 120)
        wkc_test_mod._stats.weapons.combat_axe.kills = 1000
        wkc_test_mod._layout_gen = 2
        wkc_test_mod.card.icon_on = false
        measured_template[1].value(nil, nil, nil, measured_content)
        assert(geometry_reads == 2 and kill_reads == 121)
        assert(measured_content.wkc_kills == "1k")
        assert(not measured_template[2].visibility_function(measured_content))
        assert(measured_template[3].visibility_function(measured_content))
        -- Reloading WKC replaces its provider, but can repeat the generation.
        wkc_test_mod._layout_geom = function()
            return {card={on=true, icon_on=true}}
        end
        measured_template[1].value(nil, nil, nil, measured_content)
        assert(measured_template[2].visibility_function(measured_content))
    """)
    lua.globals()["test_integration"] = integration
    lua.globals()["test_mod"] = mod
    # P2/P3: steady frames must not repeat material, formatting or zero-kill
    # resolution work, and every cache must follow its inputs.
    lua.execute("""
        local content = measured_content
        local material_reads, abbrev_reads, instance_reads, kill_reads = 0, 0, 0, 0
        local material = "test/wkc/icon_a"
        local original_kills = wkc_test_mod._overlay_kills_for_item
        wkc_test_mod._overlay_icon_material = function() material_reads = material_reads + 1 return material, 0.5 end
        wkc_test_mod._overlay_per_instance_for_item = function() instance_reads = instance_reads + 1 return true end
        wkc_test_mod._abbrev_num = function(value) abbrev_reads = abbrev_reads + 1 return value == 1000 and "1k" or tostring(value) end
        wkc_test_mod._overlay_kills_for_item = function(item) kill_reads = kill_reads + 1 return original_kills(item) end
        wkc_test_mod._layout_gen = 10
        wkc_test_mod._stats.weapons.combat_axe.kills = 2000
        local function frame() measured_template[1].value(nil, nil, nil, content) end
        for _ = 1, 120 do frame() end
        assert(material_reads == 1 and instance_reads == 1, "material resolved " .. material_reads .. "/" .. instance_reads)
        assert(abbrev_reads == 1, "kills formatted " .. abbrev_reads)
        assert(kill_reads == 120)
        assert(content.wkc_kills == "2000" and content.wkc_kills_icon == "test/wkc/icon_a" and content.better_inventory_wkc_icon_scale == 0.5)
        -- Kills change: re-formatted once, then steady again.
        wkc_test_mod._stats.weapons.combat_axe.kills = 77
        for _ = 1, 20 do frame() end
        assert(abbrev_reads == 2 and content.wkc_kills == "77")
        -- Something else overwriting the text is repaired on the next frame.
        content.wkc_kills = ""
        frame()
        assert(content.wkc_kills == "77" and abbrev_reads == 2)
        -- A new WKC layout generation re-resolves the material.
        material = "test/wkc/icon_b"
        frame()
        assert(material_reads == 1 and content.wkc_kills_icon == "test/wkc/icon_a")
        wkc_test_mod._layout_gen = 11
        frame()
        assert(material_reads == 2 and content.wkc_kills_icon == "test/wkc/icon_b")
        -- A different item re-resolves.
        content.item = {template_name = "combat_axe"}
        frame()
        assert(material_reads == 3 and instance_reads == 3)
        -- WKC's per-instance toggle does not bump _layout_gen; the icon must still follow it.
        local per_instance_setting = false
        wkc_test_mod._per_instance = function() return per_instance_setting end
        frame() frame()
        assert(material_reads == 3, "an unchanged per-instance flag keeps the cache")
        per_instance_setting = true
        frame()
        assert(material_reads == 4, "per-instance toggle re-resolved the icon")
        frame()
        assert(material_reads == 4)
        wkc_test_mod._per_instance = nil
        -- Without a generation nothing is cached (configuration may mutate in place).
        wkc_test_mod._layout_gen = nil
        local before = material_reads
        frame() frame()
        assert(material_reads == before + 2)
        wkc_test_mod._layout_gen = 11
        wkc_test_mod._overlay_kills_for_item = original_kills

        -- Brunt listing wrappers: the visibility function resolves zero kills once
        -- and the change function reuses that result instead of resolving again.
        local function brunt_widget(template_name, natively_visible)
            return {
                passes = {
                    {style_id = "wkc_kills", visibility_function = function() return natively_visible end, change_function = function() end},
                    {style_id = "wkc_kills_icon", visibility_function = function() return natively_visible end, change_function = function() end},
                },
                content = {size = {292, 56}, better_inventory_is_weapon = true, wkc_kills = "", item = {template_name = template_name, item_type = "WEAPON"}},
                style = {
                    wkc_kills = {font_size = 20, size = {34, 30}, offset = {-210, 10, 12}},
                    wkc_kills_icon = {size = {22, 22}, offset = {-248, 10, 12}},
                },
            }
        end
        local zero_widget, visible_widget = brunt_widget("unused_sword", false), brunt_widget("combat_axe", true)
        visible_widget.content.wkc_kills = "77"
        wkc_test_mod._stats.weapons.combat_axe.kills = 77
        local grid = {_all_grid_widgets = {zero_widget, visible_widget}}
        assert(test_integration.cap_brunt_listing_overlay_sizes(grid, test_mod) == 4)
        kill_reads, material_reads = 0, 0
        wkc_test_mod._overlay_kills_for_item = function(item) kill_reads = kill_reads + 1 return original_kills(item) end
        local function brunt_frame(widget)
            for _, pass in ipairs(widget.passes) do
                local style = widget.style[pass.style_id]
                if pass.visibility_function(widget.content, style) then pass.change_function(widget.content, style) end
            end
        end
        for _ = 1, 60 do brunt_frame(zero_widget) end
        -- Offer kills are cached per item: one lookup for 60 frames of both passes.
        assert(kill_reads == 1, "zero card resolved " .. kill_reads)
        assert(material_reads == 1, "zero card material " .. material_reads)
        assert(zero_widget.content.wkc_kills == "0" and zero_widget.content.wkc_kills_icon == "test/wkc/icon_b")
        kill_reads = 0
        for _ = 1, 60 do brunt_frame(visible_widget) end
        assert(kill_reads == 0, "visible card resolved " .. kill_reads)
        assert(visible_widget.content.wkc_kills == "77")
        -- Output still follows the setting.
        test_mod.settings.weapon_kill_counter_show_zero_kills_in_stores = false
        zero_widget.content.wkc_kills = ""
        for _, pass in ipairs(zero_widget.passes) do assert(not pass.visibility_function(zero_widget.content, zero_widget.style[pass.style_id])) end
        test_mod.settings.weapon_kill_counter_show_zero_kills_in_stores = true
        for _, pass in ipairs(zero_widget.passes) do assert(pass.visibility_function(zero_widget.content, zero_widget.style[pass.style_id])) end
        -- A different item on the widget invalidates the cached zero.
        zero_widget.content.item = {template_name = "combat_axe", item_type = "WEAPON"}
        for _, pass in ipairs(zero_widget.passes) do assert(not pass.visibility_function(zero_widget.content, zero_widget.style[pass.style_id])) end
        -- WKC toggled in DMF while the same card lives: the cached zero follows it.
        zero_widget.content.item = {template_name = "unused_sword", item_type = "WEAPON"}
        local wkc_on = false
        wkc_test_mod.is_enabled = function() return wkc_on end
        local function zero_shown(expected, message)
            for _, pass in ipairs(zero_widget.passes) do
                assert(pass.visibility_function(zero_widget.content, zero_widget.style[pass.style_id]) == expected, message)
            end
        end
        zero_shown(false, "disabled WKC shows no zero")
        wkc_on = true
        zero_shown(true, "enabling WKC did not recompute the zero")
        zero_widget.content.wkc_kills = ""
        brunt_frame(zero_widget)
        assert(zero_widget.content.wkc_kills == "0")
        wkc_on = false
        zero_shown(false, "disabling WKC kept the cached zero")
        wkc_test_mod.is_enabled = nil
        wkc_test_mod._overlay_kills_for_item = original_kills
    """)

    # Perf: the logic pass runs on every card every frame. Curio cards and users
    # without WKC must do no lookups at all; WKC registering after configure
    # still lights up weapons, and the WKC mod reference is resolved once.
    lua.execute(
        """
        local source, path = ...
        local registered = nil
        local lookups, setting_reads = 0, 0
        function get_mod(name)
            lookups = lookups + 1
            return name == "wkc" and registered or nil
        end
        local fresh = assert((loadstring or load)(source, path))()
        local counting_mod = {get = function(self, id) setting_reads = setting_reads + 1 return test_mod.settings[id] end}
        local template = {}
        assert(fresh.configure_passes(counting_mod, template, 210, 12, {}, 3))
        local logic = template[1]
        assert(logic.pass_type == "logic")
        local weapon = {better_inventory_is_weapon = true, item = {template_name = "combat_axe"}}
        local curio = {better_inventory_is_weapon = false, item = {template_name = "combat_axe"}}
        lookups, setting_reads = 0, 0
        for _ = 1, 30 do logic.value(nil, nil, nil, curio) end
        assert(lookups == 0 and setting_reads == 0, "curio frames did lookups " .. lookups .. "/" .. setting_reads)
        assert(curio.wkc_kills == "" and curio.better_inventory_wkc_text_visible == false)
        for _ = 1, 30 do logic.value(nil, nil, nil, weapon) end
        assert(setting_reads == 0, "absent WKC read settings " .. setting_reads)
        assert(weapon.wkc_kills == "" and weapon.better_inventory_wkc_text_visible == false)
        registered = wkc_test_mod
        wkc_test_mod._stats.weapons.combat_axe.kills = 77
        lookups = 0
        for _ = 1, 30 do logic.value(nil, nil, nil, weapon) end
        assert(lookups == 1, "WKC reference resolved " .. lookups .. " times")
        assert(weapon.wkc_kills == "77" and weapon.better_inventory_wkc_text_visible == true)
        assert(template[2].visibility_function(weapon) and template[3].visibility_function(weapon))
        for _ = 1, 30 do logic.value(nil, nil, nil, curio) end
        assert(curio.better_inventory_wkc_text_visible == false and curio.better_inventory_wkc_icon_visible == false)
        """,
        MODULE_PATH.read_text(encoding="utf-8"),
        "@" + str(MODULE_PATH),
    )
    print("BetterInventory Weapon Kill Counter integration tests passed.")


if __name__ == "__main__":
    main()
