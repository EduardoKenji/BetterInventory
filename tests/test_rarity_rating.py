from pathlib import Path

from coverage_support import InstrumentedLuaRuntime as LuaRuntime


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = (
    PROJECT_ROOT
    / "scripts"
    / "mods"
    / "BetterInventory"
    / "BetterInventory_rarity_rating.lua"
)


def pass_by_style_id(pass_template, style_id):
    return next(
        pass_template[index]
        for index in range(1, len(pass_template) + 1)
        if pass_template[index].style_id == style_id
    )


def main() -> None:
    lua = LuaRuntime(unpack_returned_tuples=True)
    mod, items = lua.execute(
        r"""
        local function clone(value)
            if type(value) ~= "table" then
                return value
            end

            local result = {}

            for key, nested in pairs(value) do
                result[clone(key)] = clone(nested)
            end

            return result
        end

        table.clone = clone

        local items = {
            rarity_display_name = function(item)
                return item.display_rarity
            end,
            rarity_color = function(item)
                return item.color
            end,
        }

        package.preload["scripts/utilities/items"] = function()
            return items
        end

        local mod = {
            settings = {
                weapon_rarity_rating_mode = "off",
                curio_rarity_rating_mode = "off",
				weapon_rarity_rating_use_card_background_color = false,
				curio_rarity_rating_use_card_background_color = false,
				weapon_rarity_rating_opacity = 100,
				curio_rarity_rating_opacity = 100,
                secondary_text_font_size = 13,
                show_pattern_mark = false,
            },
            get = function(self, setting_id)
                return self.settings[setting_id]
            end,
        }

        return mod, items
        """
    )
    rating = lua.execute(MODULE_PATH.read_text(encoding="utf-8"), name=str(MODULE_PATH))
    base_style = lua.table_from(
        {
            "font_type": "proxima_nova_bold",
            "text_color": lua.table_from([255, 255, 255, 255]),
        }
    )

    assert rating.mode(mod, lua.table_from({})) == "off"
    assert rating.horizontal_rows(mod, lua.table_from({})) == 0

    mod.settings.weapon_rarity_rating_mode = "compact_horizontal"
    compact_passes = lua.table_from([])
    rating.add_passes(mod, compact_passes, 230, 114, 12, base_style, lua.table_from({}))
    assert len(compact_passes) == 1
    compact_pass = pass_by_style_id(
        compact_passes, "better_inventory_weapon_rarity_rating"
    )
    assert compact_pass.change_function is not None
    assert tuple(compact_pass.style.offset[index] for index in range(1, 4)) == (12, 27, 11)
    assert rating.horizontal_rows(mod, lua.table_from({})) == 1
    assert rating.horizontal_rows(
        mod, lua.table_from({"slot_kind": "curio"})
    ) == 0

    compact_widget = lua.table_from(
        {
            "content": lua.table_from({}),
            "style": lua.table_from(
                {
                    compact_pass.style_id: compact_pass.style,
                    "background_gradient": lua.table_from(
                        {"color": lua.table_from([72, 255, 94, 132])}
                    ),
                }
            ),
        }
    )
    transcendent = lua.table_from(
        {
            "rarity": 5,
            "display_rarity": "Transcendent",
            "color": lua.table_from([255, 240, 120, 20]),
        }
    )
    rating.populate(mod, compact_widget, transcendent, True)
    assert compact_widget.content.better_inventory_weapon_rarity_rating == "T ★★★★★", repr(
        compact_widget.content.better_inventory_weapon_rarity_rating
    )
    assert tuple(compact_pass.style.text_color[index] for index in range(1, 5)) == (
        255,
        240,
        120,
        20,
    )
    assert compact_pass.visibility_function(compact_widget.content) is True
    assert tuple(
        compact_widget.style.background_gradient.color[index]
        for index in range(1, 5)
    ) == (72, 255, 94, 132)
    mod.settings.weapon_rarity_rating_use_card_background_color = True
    rating.populate(mod, compact_widget, transcendent, "weapon")
    assert tuple(compact_pass.style.text_color[index] for index in range(1, 5)) == (
        255,
        255,
        94,
        132,
    )
    assert tuple(
        compact_widget.style.background_gradient.color[index]
        for index in range(1, 5)
    ) == (72, 255, 94, 132)
    mod.settings.weapon_rarity_rating_opacity = 40
    rating.populate(mod, compact_widget, transcendent, "weapon")
    assert compact_pass.style.text_color[1] == 102
    assert compact_widget.style.background_gradient.color[1] == 72
    mod.settings.weapon_rarity_rating_opacity = 100
    mod.settings.weapon_rarity_rating_use_card_background_color = False

    transcendent.display_rarity = "{#color(240,120,20)}Transcendent{#reset()}"
    rating.populate(mod, compact_widget, transcendent, True)
    assert compact_widget.content.better_inventory_weapon_rarity_rating.startswith("T ")
    assert "{" not in compact_widget.content.better_inventory_weapon_rarity_rating
    assert rating._test.rarity_name(transcendent) == "Transcendent"
    transcendent.display_rarity = "Transcendent"
    # Darktide 1.14.0: rarity 0 (and nil) resolve to a fully transparent colour.
    for no_rarity in (0, None):
        uncoloured = lua.table_from({"rarity": no_rarity, "color": lua.table_from([0, 0, 0, 0])})
        assert tuple(rating._test.rarity_color(uncoloured)[index] for index in range(1, 5)) == (255, 255, 255, 255)
    assert rating._test.rarity_color(transcendent)[2] == 240

    # Reconfiguring a reused blueprint replaces owned passes instead of growing
    # the template, and horizontal modes remain weapon-only.
    rating.add_passes(mod, compact_passes, 230, 114, 12, base_style, lua.table_from({}))
    assert len(compact_passes) == 1
    rating.populate(mod, compact_widget, transcendent, False)
    assert compact_widget.content.better_inventory_rarity_rating_visible is False

    mod.settings.weapon_rarity_rating_mode = "full_horizontal"
    full_passes = lua.table_from([])
    rating.add_passes(mod, full_passes, 230, 154, 12, base_style, lua.table_from({}))
    assert len(full_passes) == 1
    assert rating.horizontal_rows(mod, lua.table_from({})) == 1
    assert pass_by_style_id(
        full_passes, "better_inventory_weapon_rarity_rating"
    ).style.offset[2] == 27
    full_widget = lua.table_from(
        {
            "content": lua.table_from({}),
            "style": lua.table_from(
                {full_passes[1].style_id: full_passes[1].style}
            ),
        }
    )
    rating.populate(mod, full_widget, transcendent, "weapon")
    assert full_widget.content.better_inventory_weapon_rarity_rating == (
        "Transcendent ★★★★★"
    )

    mod.settings.show_pattern_mark = True
    patterned_passes = lua.table_from([])
    rating.add_passes(mod, patterned_passes, 230, 174, 12, base_style, lua.table_from({}))
    assert pass_by_style_id(
        patterned_passes, "better_inventory_weapon_rarity_rating"
    ).style.offset[2] == 47
    mod.settings.show_pattern_mark = False

    # Curios use an independent profile and a pass anchored between their title
    # and primary line. Mixed grids retain both passes without duplicating rows.
    mod.settings.weapon_rarity_rating_mode = "off"
    mod.settings.curio_rarity_rating_mode = "full_horizontal"
    curio_passes = lua.table_from([])
    curio_configuration = lua.table_from(
        {"slot_kind": "curio", "curio_rating_top": 53}
    )
    rating.add_passes(
        mod, curio_passes, 230, 154, 12, base_style, curio_configuration
    )
    assert len(curio_passes) == 1
    curio_pass = pass_by_style_id(
        curio_passes, "better_inventory_curio_rarity_rating"
    )
    assert curio_pass.style.offset[2] == 53
    assert rating.horizontal_rows(mod, curio_configuration, "curio") == 1
    curio_widget = lua.table_from(
        {
            "content": lua.table_from({}),
            "style": lua.table_from({curio_pass.style_id: curio_pass.style}),
        }
    )
    rating.populate(mod, curio_widget, transcendent, "curio")
    assert curio_widget.content.better_inventory_curio_rarity_rating == (
        "Transcendent ★★★★★"
    )
    curio_widget.style.background_gradient = lua.table_from(
        {"color": lua.table_from([64, 80, 160, 240])}
    )
    mod.settings.curio_rarity_rating_use_card_background_color = True
    rating.populate(mod, curio_widget, transcendent, "curio")
    assert tuple(curio_pass.style.text_color[index] for index in range(1, 5)) == (
        255,
        80,
        160,
        240,
    )
    mod.settings.curio_rarity_rating_opacity = 25
    rating.populate(mod, curio_widget, transcendent, "curio")
    assert curio_pass.style.text_color[1] == 64
    assert curio_widget.style.background_gradient.color[1] == 64
    mod.settings.curio_rarity_rating_opacity = 100
    mod.settings.curio_rarity_rating_use_card_background_color = False

    mod.settings.weapon_rarity_rating_mode = "compact_horizontal"
    mixed_passes = lua.table_from([])
    rating.add_passes(mod, mixed_passes, 230, 154, 12, base_style, lua.table_from({}))
    assert len(mixed_passes) == 2
    assert rating.horizontal_rows(mod, lua.table_from({})) == 1

    # Melk mixes weapons and Curios in one shared blueprint. Its first item may
    # still infer a weapon slot kind, but both rating passes must be retained.
    mod.settings.weapon_rarity_rating_mode = "full_horizontal"
    mod.settings.curio_rarity_rating_mode = "full_horizontal"
    melk_mixed_configuration = lua.table_from(
        {"slot_kind": "weapon", "mixed_item_grid": True}
    )
    melk_mixed_passes = lua.table_from([])
    rating.add_passes(
        mod,
        melk_mixed_passes,
        230,
        154,
        12,
        base_style,
        melk_mixed_configuration,
    )
    assert len(melk_mixed_passes) == 2
    pass_by_style_id(
        melk_mixed_passes, "better_inventory_weapon_rarity_rating"
    )
    pass_by_style_id(
        melk_mixed_passes, "better_inventory_curio_rarity_rating"
    )
    assert rating.horizontal_rows(mod, melk_mixed_configuration) == 1

    weapon_only_passes = lua.table_from([])
    rating.add_passes(
        mod,
        weapon_only_passes,
        230,
        154,
        12,
        base_style,
        lua.table_from({"slot_kind": "weapon"}),
    )
    assert len(weapon_only_passes) == 1
    pass_by_style_id(
        weapon_only_passes, "better_inventory_weapon_rarity_rating"
    )

    mod.settings.weapon_rarity_rating_mode = "vertical"
    mod.settings.curio_rarity_rating_mode = "off"
    assert rating.mode(mod, lua.table_from({})) == "full_horizontal"

    legacy_passes = lua.table_from([])
    rating.add_passes(mod, legacy_passes, 230, 114, 12, base_style, lua.table_from({}))
    assert len(legacy_passes) == 1
    legacy_pass = pass_by_style_id(
        legacy_passes, "better_inventory_weapon_rarity_rating"
    )
    assert legacy_pass.change_function is not None

    legacy_widget = lua.table_from(
        {
            "content": lua.table_from({}),
            "style": lua.table_from(
                {legacy_pass.style_id: legacy_pass.style}
            ),
        }
    )
    sainted = lua.table_from(
        {
            "rarity": 5,
            "display_rarity": "Sainted",
            "color": lua.table_from([255, 220, 30, 15]),
            "custom_tier": True,
        }
    )
    provider = lua.execute(
        "return {matches = function(item) return item.custom_tier == true end}"
    )
    rating.set_custom_tier_provider(provider)
    rating.populate(mod, legacy_widget, sainted, True)
    assert legacy_widget.content.better_inventory_weapon_rarity_rating == (
        "Sainted ★★★★★★"
    )
    assert rating._test.effective_rarity(transcendent) == 5
    assert rating._test.effective_rarity(sainted) == 6

    chinese = lua.table_from(
        {
            "rarity": 3,
            "display_rarity": "精制",
            "color": lua.table_from([255, 30, 120, 220]),
        }
    )
    mod.settings.weapon_rarity_rating_mode = "compact_horizontal"
    rating.populate(mod, legacy_widget, chinese, True)
    assert legacy_widget.content.better_inventory_weapon_rarity_rating == "精 ★★★"
    assert rating._test.first_utf8_character("圣化") == "圣"

    mod.settings.weapon_rarity_rating_mode = "off"
    mod.settings.curio_rarity_rating_mode = "vertical"
    assert rating.item_mode(mod, "curio", lua.table_from({})) == "full_horizontal"

    mod.settings.weapon_rarity_rating_mode = "invalid"
    mod.settings.curio_rarity_rating_mode = "invalid"
    assert rating.mode(mod, lua.table_from({})) == "off"

    for kind, widget, text_pass in (("weapon", compact_widget, compact_pass), ("curio", curio_widget, curio_pass)):
        mod.settings[kind + "_rarity_rating_mode"] = "compact_horizontal"
        mod.settings[kind + "_rarity_rating_use_card_background_color"] = True
        mod.settings[kind + "_rarity_rating_opacity"] = 25
        rating.populate(mod, widget, transcendent, kind)
        widget.style.background_gradient = lua.table_from({"color": lua.table_from([0, 10, 200, 30])})
        for _ in range(3):
            text_pass.change_function(widget.content, text_pass.style)
            assert tuple(text_pass.style.text_color[i] for i in range(1, 5)) == (64, 10, 200, 30)
        widget.style.background_gradient.color[3] = 40
        text_pass.change_function(widget.content, text_pass.style)
        assert text_pass.style.hover_color[3] == 40
        mod.settings[kind + "_rarity_rating_use_card_background_color"] = False
        rating.populate(mod, widget, transcendent, kind)
        before = tuple(text_pass.style.text_color[i] for i in range(1, 5))
        widget.style.background_gradient.color[2] = 99
        text_pass.change_function(widget.content, text_pass.style)
        assert tuple(text_pass.style.text_color[i] for i in range(1, 5)) == before
        assert widget.content.better_inventory_rarity_background_styles is None

    # Unset settings (first load) resolve to the data.lua defaults.
    for key in list(mod.settings.keys()):
        mod.settings[key] = None
    overview = lua.table_from({"character_overview": True})
    assert rating.mode(mod, lua.table_from({})) == "full_horizontal"
    assert rating.item_mode(mod, "curio", lua.table_from({})) == "full_horizontal"
    assert rating.item_mode(mod, "weapon", overview) == "overview_vertical"
    assert rating.item_mode(mod, "curio", overview) == "full_horizontal"
    rating.populate(mod, compact_widget, transcendent, "weapon")
    assert compact_widget.content.better_inventory_rarity_background_styles is not None
    rating.populate(mod, curio_widget, transcendent, "curio")
    assert curio_widget.content.better_inventory_rarity_background_styles is not None
    print("BetterInventory rarity-rating behavior tests passed.")


if __name__ == "__main__":
    main()
