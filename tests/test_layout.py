from pathlib import Path

from coverage_support import InstrumentedLuaRuntime as LuaRuntime
from localization_support import load_localization


PROJECT_ROOT = Path(__file__).resolve().parents[1]
LAYOUT_PATH = PROJECT_ROOT / "scripts" / "mods" / "BetterInventory" / "BetterInventory_layout.lua"
LAYOUT_CONTENT_PATH = PROJECT_ROOT / "scripts" / "mods" / "BetterInventory" / "BetterInventory_layout_content.lua"
LAYOUT_CARDS_PATH = PROJECT_ROOT / "scripts" / "mods" / "BetterInventory" / "BetterInventory_layout_cards.lua"
WKC_INTEGRATION_PATH = PROJECT_ROOT / "scripts" / "mods" / "BetterInventory" / "BetterInventory_wkc_integration.lua"
RARITY_RATING_PATH = PROJECT_ROOT / "scripts" / "mods" / "BetterInventory" / "BetterInventory_rarity_rating.lua"
LAYOUT_GEOMETRY_PATH = PROJECT_ROOT / "scripts" / "mods" / "BetterInventory" / "BetterInventory_layout_geometry.lua"
LAYOUT_BLUEPRINTS_PATH = PROJECT_ROOT / "scripts" / "mods" / "BetterInventory" / "BetterInventory_layout_blueprints.lua"
IMAGE_LAYOUT_PATH = PROJECT_ROOT / "scripts" / "mods" / "BetterInventory" / "BetterInventory_image_layout.lua"
MATERIAL_SAFETY_PATH = PROJECT_ROOT / "scripts" / "mods" / "BetterInventory" / "BetterInventory_material_safety.lua"
LOCALIZATION_PATH = PROJECT_ROOT / "scripts" / "mods" / "BetterInventory" / "BetterInventory_localization.lua"


def main() -> None:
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

        function callback(fn, ...)
            local bound = {...}
            local bound_count = select("#", ...)

            return function(...)
                local arguments = {}
                local call_count = select("#", ...)

                for i = 1, bound_count do
                    arguments[#arguments + 1] = bound[i]
                end

                for i = 1, call_count do
                    arguments[#arguments + 1] = select(i, ...)
                end

                local unpack_values = table.unpack or unpack

				return fn(unpack_values(arguments, 1, bound_count + call_count))
            end
        end

		test_application_time = 0
		test_application_time_calls = 0
		Application = {
			time_since_launch = function()
				test_application_time_calls = test_application_time_calls + 1
				return test_application_time
			end,
		}

		TestText = {}
		TestItems = {}
		TestMasterItems = {}
		TestWeaponTemplate = {}
		weapon_stats_require_count = 0
		weapon_template_lookup_count = 0
		TestModifierDisplayNames = {
			"loc_stats_display_damage_stat",
			"loc_stats_display_warp_resist_stat",
			"loc_stats_display_cleave_damage_stat",
			"loc_stats_display_defense_stat",
			"loc_stats_display_finesse_stat",
		}
		TestRankSettings = {
			[0] = { display_name = "n/a" },
			[1] = { display_name = "I" },
			[2] = { display_name = "II" },
			[3] = { display_name = "III" },
			[4] = { display_name = "IV" },
		}
		TestTraitDescriptions = {
			gadget_innate_health_increase = "+19% Max Health",
			gadget_innate_toughness_increase = "+16% Toughness",
			gadget_innate_max_wounds_increase = "+1 Wound(s)",
			gadget_stamina_increase = "+2 Max Stamina",
			gadget_health_increase = "+5% Maximum Health",
			gadget_cooldown_reduction = "+4% Combat Ability Regeneration",
			gadget_stamina_regeneration = "+12% Stamina Regeneration",
			gadget_sprint_cost_reduction = "+15% Sprint Efficiency",
			gadget_block_cost_reduction = "+12% Block Efficiency",
			gadget_corruption_resistance = "+15% Corruption Resistance",
			gadget_flame_resistance = "+20% Bomber Resistance",
			gadget_damage_reduction_vs_gunners = "+20% Damage Resistance (Gunners)",
			gadget_permanent_damage_resistance = "+20% Corruption Resistance (Grimoires)",
			gadget_mission_reward_gear_instead_of_weapon_increase = "+15% chance of Curio as Mission Reward (instead of Weapon)",
			gadget_toughness_regen_delay = "+30% Toughness Regeneration Speed",
			gadget_mission_credits_increase = "+8% Ordo Dockets (Mission Rewards)",
			gadget_revive_speed_increase = "+10% Revive Speed (Ally)",
			gadget_mission_xp_increase = "+10% Experience",
			weapon_trait_melee_common_wield_increased_unarmored_damage = "+25% Damage (Unarmoured Enemies)",
			weapon_trait_melee_common_wield_increased_armored_damage = "+25% Damage (Flak Armoured Enemies)",
			weapon_trait_melee_common_wield_increased_resistant_damage = "+25% Damage (Unyielding Enemies)",
			weapon_trait_melee_common_wield_increased_berserker_damage = "+25% Damage (Maniacs)",
			weapon_trait_melee_common_wield_increased_super_armor_damage = "+25% Damage (Carapace Armoured Enemies)",
			weapon_trait_melee_common_wield_increased_disgustingly_resilient_damage = "+25% Damage (Infested Enemies)",
			weapon_trait_increase_crit_chance = "+5% Melee Critical Hit Chance",
			weapon_trait_increase_crit_damage = "+10% Melee Critical Hit Damage",
			weapon_trait_increase_stamina = "+2 Stamina (Weapon is Active)",
			weapon_trait_increase_damage_hordes = "+10% Melee Damage (Groaners, Poxwalkers)",
			weapon_trait_increase_damage_elites = "+10% Melee Damage (Elites)",
			weapon_trait_increase_damage_specials = "+10% Increased Melee Damage (Specialists)",
			weapon_trait_increase_weakspot_damage = "+10% Melee Weak Spot Damage",
			weapon_trait_increase_damage = "+4% Melee Damage (Weapon is Active)",
			weapon_trait_increase_finesse = "+4% Melee Finesse (Weapon is Active)",
			weapon_trait_increase_power = "+4% Melee Power (Weapon is Active)",
			weapon_trait_increase_impact = "+8% Melee Impact",
			weapon_trait_reduced_block_cost = "+20% Block Efficiency",
			weapon_trait_reduce_sprint_cost = "+15% Sprint Efficiency",
			weapon_trait_ranged_common_wield_increased_unarmored_damage = "+25% Damage (Unarmoured Enemies)",
			weapon_trait_ranged_common_wield_increased_armored_damage = "+25% Damage (Flak Armoured Enemies)",
			weapon_trait_ranged_common_wield_increased_resistant_damage = "+25% Damage (Unyielding Enemies)",
			weapon_trait_ranged_common_wield_increased_berserker_damage = "+25% Damage (Maniacs)",
			weapon_trait_ranged_common_wield_increased_super_armor_damage = "+25% Damage (Carapace Armoured Enemies)",
			weapon_trait_ranged_common_wield_increased_disgustingly_resilient_damage = "+25% Damage (Infested Enemies)",
			weapon_trait_ranged_increase_crit_chance = "Increase Ranged Critical Strike Chance by +5%",
			weapon_trait_ranged_increase_crit_damage = "+10% Ranged Critical Hit Damage",
			weapon_trait_ranged_increase_stamina = "+2 Stamina (Weapon is Active)",
			weapon_trait_ranged_increase_weakspot_damage = "+10% Ranged Weak Spot Damage",
			weapon_trait_ranged_increase_damage = "+4% Ranged Damage (Weapon is Active)",
			weapon_trait_ranged_increase_finesse = "+4% Ranged Finesse (Weapon is Active)",
			weapon_trait_ranged_increase_power = "+4% Ranged Power (Weapon is Active)",
			weapon_trait_ranged_increase_damage_elites = "+10% Ranged Damage (Elites)",
			weapon_trait_ranged_increase_damage_hordes = "+10% Ranged Damage (Groaners, Poxwalkers)",
			weapon_trait_ranged_increase_damage_specials = "+10% Increased Ranged Damage (Specialists)",
			weapon_trait_ranged_increased_reload_speed = "+10% Reload Speed",
		}
		TestTraitByMasterId = {
			["content/items/traits/test_health"] = "gadget_innate_health_increase",
			["content/items/traits/test_toughness"] = "gadget_innate_toughness_increase",
			["content/items/traits/test_wounds"] = "gadget_innate_max_wounds_increase",
			["content/items/traits/test_stamina"] = "gadget_stamina_increase",
			["content/items/perks/test_health"] = "gadget_health_increase",
			["content/items/perks/test_ability_regen"] = "gadget_cooldown_reduction",
			["content/items/perks/test_stamina_regeneration"] = "gadget_stamina_regeneration",
			["content/items/perks/test_sprint_efficiency"] = "gadget_sprint_cost_reduction",
			["content/items/perks/test_block_efficiency"] = "gadget_block_cost_reduction",
			["content/items/perks/test_corruption_resistance"] = "gadget_corruption_resistance",
			["content/items/perks/test_gunners"] = "gadget_damage_reduction_vs_gunners",
			["content/items/perks/test_grimoires"] = "gadget_permanent_damage_resistance",
			["content/items/perks/test_curio_reward"] = "gadget_mission_reward_gear_instead_of_weapon_increase",
			["content/items/perks/test_toughness_regen"] = "gadget_toughness_regen_delay",
			["content/items/perks/test_ordo_dockets"] = "gadget_mission_credits_increase",
			["content/items/perks/test_revive_speed"] = "gadget_revive_speed_increase",
			["content/items/perks/test_experience"] = "gadget_mission_xp_increase",
			["content/items/perks/test_weapon_flak"] = "weapon_trait_melee_common_wield_increased_armored_damage",
			["content/items/perks/test_weapon_maniacs"] = "weapon_trait_melee_common_wield_increased_berserker_damage",
			["content/items/perks/test_weapon_crit_chance"] = "weapon_trait_increase_crit_chance",
			["content/items/perks/test_weapon_crit_damage"] = "weapon_trait_increase_crit_damage",
			["content/items/perks/test_weapon_horde"] = "weapon_trait_increase_damage_hordes",
			["content/items/perks/test_weapon_elites"] = "weapon_trait_increase_damage_elites",
			["content/items/perks/test_weapon_specialists"] = "weapon_trait_increase_damage_specials",
			["content/items/perks/test_weapon_weakspot"] = "weapon_trait_increase_weakspot_damage",
		}

		function TestText.text_width(ui_renderer, text, style, optional_size, use_max_extents)
			return #text * style.font_size * 0.6
		end

		function TestText.crop_text_width(ui_renderer, text, style, maximum_width)
			local suffix = "..."
			local character_width = style.font_size * 0.6
			local maximum_characters = math.max(0, math.floor(maximum_width / character_width) - #suffix)

			return string.sub(text, 1, maximum_characters) .. suffix
		end

		function TestText.word_wrap(ui_renderer, text, style, maximum_width)
			local maximum_characters = math.max(1, math.floor(maximum_width / (style.font_size * 0.6)))
			local rows = {}
			local row = ""

			for word in string.gmatch(text, "%S+") do
				local candidate = row == "" and word or row .. " " .. word

				if #candidate > maximum_characters and row ~= "" then
					rows[#rows + 1] = row
					row = word
				else
					row = candidate
				end
			end

			if row ~= "" then
				rows[#rows + 1] = row
			end

			return rows
		end

		function TestText.text_height(ui_renderer, text, style, optional_size, use_max_extents)
			return #TestText.word_wrap(ui_renderer, text, style, optional_size[1]) * style.font_size
		end

		function TestItems.weapon_lore_mark_name(item)
			return item and item.test_mark or "n/a"
		end

		function TestItems.weapon_lore_pattern_name(item)
			return item and item.test_pattern or "n/a"
		end

		is_weapon_error_count = 0

		function TestItems.is_weapon(item_type)
			if item_type == "TEST_WEAPON_ERROR" then
				is_weapon_error_count = is_weapon_error_count + 1
				error("unsupported weapon item type")
			end

			return item_type == "WEAPON_MELEE" or item_type == "WEAPON_RANGED"
		end

		expertise_level_count = 0

		function TestItems.expertise_level(item, no_symbol)
			expertise_level_count = expertise_level_count + 1

			if item and item.test_expertise_error then
				error("unsupported expertise record")
			end

			if item and type(item.base_stats) ~= "table" then
				local display_names = item.modifier_display_names or TestModifierDisplayNames
				local stat_count = type(item.projected_values) == "table" and #item.projected_values or #display_names

				item.base_stats = {}
				item.test_weapon_base_stats = item.test_weapon_base_stats or {}

				for index = 1, stat_count do
					local name = "test_stat_" .. tostring(index)

					item.base_stats[index] = { name = name, value = 0.2 }
					item.test_weapon_base_stats[name] = {
						display_name = display_names[index] or "loc_stats_display_future_" .. tostring(index) .. "_stat",
					}
				end
			end

			local value = tostring(item and item.expertise or 460)

			return no_symbol and value or "POWER " .. value, true
		end

		function TestItems.max_expertise_level()
			return 500
		end

		preview_stats_change_count = 0

		function TestItems.preview_stats_change(item, expertise_increase, stats)
			preview_stats_change_count = preview_stats_change_count + 1
			local projected = {}

			for index = 1, #stats do
				local stat = stats[index]
				local value = item.projected_values and item.projected_values[index] or math.floor((stat.fraction or 0) * 100 + 0.5)

				projected[stat.display_name] = {
					fraction = value / 100,
				}
			end

			return projected
		end

		function TestWeaponTemplate.weapon_template_from_item(item)
			weapon_template_lookup_count = weapon_template_lookup_count + 1

			if item and item.test_weapon_template_error then
				error("unsupported full weapon template")
			end

			return item and {
				base_stats = item.test_weapon_base_stats,
			} or nil
		end

		function TestItems.display_name(item)
			return item and (item.display_name or item.name) or "n/a"
		end

		function TestItems.trait_description(item, rarity, value)
			local trait_id = item.trait or item.name

			return TestTraitDescriptions[trait_id] or string.format("%s rank %s", trait_id, tostring(rarity))
		end

		function TestItems.trait_textures(item, rarity)
			return item.icon, "frame/rank_" .. tostring(rarity)
		end

		function TestItems.perk_textures(item, rarity)
			return "perk/rank_" .. tostring(rarity)
		end

		function TestItems.rarity_color(item)
			return item and item.test_rarity_color or { 255, 145, 70, 40 }
		end

		function TestItems.rarity_display_name(item)
			return item and item.test_rarity_name or "Transcendent"
		end

		master_item_lookup_count = 0

		function TestMasterItems.get_item(item_id)
			master_item_lookup_count = master_item_lookup_count + 1
			return {
				display_name = item_id == "blessing_one" and "Surgical" or item_id == "blessing_two" and "Weight of Fire" or item_id == "blessing_long" and "Rending Shockwave" or item_id == "blessing_very_long" and "Overload Voltage Overload Voltage" or item_id,
				name = item_id,
				trait = TestTraitByMasterId[item_id] or item_id,
				icon = "icon/" .. item_id,
			}
		end

		function require(path)
			if path == "scripts/utilities/ui/text" then
				return TestText
			end

			if path == "scripts/utilities/items" then
				return TestItems
			end

			if path == "scripts/backend/master_items" then
				return TestMasterItems
			end

			if path == "scripts/settings/item/rank_settings" then
				return TestRankSettings
			end

			if path == "scripts/utilities/weapon/weapon_template" then
				return TestWeaponTemplate
			end

			if path == "scripts/utilities/weapon_stats" then
				weapon_stats_require_count = weapon_stats_require_count + 1
				error("inventory cards must not load the full WeaponStats calculator")
			end

			error("Unexpected test require: " .. tostring(path))
		end

		test_name_it_mod = nil

		function get_mod(name)
			if name == "BetterInventory" then
				return test_mod
			end

			if name == "name_it" then
				return test_name_it_mod
			end
		end

			test_mod = {
			settings = {
				columns = 3,
				three_column_weapon_name_font_size = 14,
				enable_grid_layout = true,
				enable_quick_look_card_single_column_integration = true,
				enable_quick_look_card_grid_integration = true,
				character_overview_show_only_dump_stat = false,
				character_overview_blessing_name_mode = "two_lines",
				character_overview_dump_stat_horizontal_offset = 0,
				character_overview_dump_stat_font_scale_percent = 100,
				character_overview_dump_stat_color_r = 255,
				character_overview_dump_stat_color_g = 94,
				character_overview_dump_stat_color_b = 132,
				quick_look_card_single_column_font_size = 14,
				quick_look_card_single_column_label_value_gap = 1,
				quick_look_card_single_column_horizontal_position = 79,
				quick_look_card_single_column_vertical_position = 93,
				quick_look_card_grid_stat_position = "above_power",
				quick_look_card_grid_font_size = 13,
				quick_look_card_grid_bottom_padding = 26,
				weapon_modifier_lowest_color_r = 255,
				weapon_modifier_lowest_color_g = 94,
				weapon_modifier_lowest_color_b = 132,
				weapon_modifier_lowest_color_opacity = 80,
				expand_inventory_window = true,
				weapon_extra_width_column_threshold = "four_plus",
				five_column_weapon_extra_width = 80,
				expand_curio_inventory_window = true,
				curio_target_card_width = 190,
				enable_armoury_requisition_grid = true,
				global_store_character_photo_size_percent = 110,
				global_store_price_row_padding = 10,
				global_store_character_info_gap = 5,
				global_store_character_class_icon_size = 16,
				global_store_character_name_font_size = 16,
				global_store_compact_character_names = true,
				global_store_single_column_modifier_horizontal_position = 55,
				global_store_single_column_modifier_vertical_position = 100,
				brighten_armoury_item_levels = true,
				expand_armoury_requisition_window = true,
				armoury_requisition_target_card_width = 230,
				debug_expand_armoury_requisition_window_30_percent = false,
				debug_armoury_requisition_window_increase_percent = 30,
				debug_adjust_inventory_window_width = false,
				debug_inventory_window_width_adjustment_percent = 30,
				debug_adjust_global_store_window_width = false,
				debug_global_store_window_width_adjustment_percent = 30,
                grid_spacing = 10,
                card_height = 110,
				automatic_card_height = true,
                icon_darkness = 25,
				append_mark_to_name = true,
				force_weapon_name_single_line = false,
                show_pattern_mark = false,
				weapon_rarity_rating_mode = "off",
				curio_rarity_rating_mode = "off",
				show_rarity_tag = true,
				weapon_blessing_display_mode = "icons",
				blessing_text_item_level_separation = "four_plus",
				auto_fit_long_blessing_names = true,
				truncate_long_blessing_names = false,
				blessing_icon_size = 34,
				weapon_blessing_text_vertical_spacing = 2,
				weapon_blessing_text_bottom_padding = 4,
				weapon_blessing_text_color_r = 144,
				weapon_blessing_text_color_g = 213,
				weapon_blessing_text_color_b = 255,
				weapon_blessing_text_opacity = 100,
				show_weapon_perks = false,
				weapon_perk_compression = "compression",
				show_weapon_perk_rank_symbols = false,
				weapon_perk_rank_icon_size = 18,
				single_column_weapon_name_font_size = 20,
				single_column_blessing_icons_on_right = true,
				weapon_perk_vertical_spacing = 2,
				weapon_perk_blessing_spacing = 5,
				remove_weapon_perk_plus_signs = false,
				weapon_perk_text_color_r = 190,
				weapon_perk_text_color_g = 210,
				weapon_perk_text_color_b = 180,
				weapon_perk_text_opacity = 100,
				blessing_icon_spacing = 3,
				highlight_equipped_items = "soft_glow",
				equipped_highlight_glow_intensity = 100,
				equipped_highlight_animated_border_width = 2,
				equipped_highlight_solid_border_width = 2,
				equipped_highlight_color_r = 255,
				equipped_highlight_color_g = 255,
				equipped_highlight_color_b = 255,
				new_item_highlight_mode = "animated_dashes",
				new_item_acknowledge_mode = "select",
				new_item_highlight_glow_intensity = 100,
				new_item_highlight_animated_border_width = 3,
				new_item_highlight_solid_border_width = 2,
				new_item_highlight_color_r = 250,
				new_item_highlight_color_g = 189,
				new_item_highlight_color_b = 73,
                compact_favorite_marker = true,
				myfavorites_show_favorite_letter = false,
				favorite_marker_position = "above_rating",
				curio_display_profile = "primary",
				curio_name_format = "original",
				curio_generated_name_respect_custom_names = true,
				show_curio_item_level = true,
				show_weapon_item_level = true,
				curio_primary_stat_font_size = 16,
				curio_secondary_stat_font_size = 13,
				curio_primary_secondary_spacing = 5,
				curio_secondary_color_mode = "category",
				curio_secondary_text_color_r = 220,
				curio_secondary_text_color_g = 230,
				curio_secondary_text_color_b = 210,
				show_curio_quality = false,
				curio_stat_compression = "heavy",
				simplify_curio_primary_stat_text = true,
				remove_curio_stat_plus_signs = false,
				name_it_force_curio_name_in_detailed_mode = true,
				custom_item_override_weapon_information_color = true,
				custom_item_override_weapon_rarity_keyword_color = true,
				custom_item_override_weapon_information_name_color = true,
				curio_health_color_r = 235,
				curio_health_color_g = 85,
				curio_health_color_b = 85,
				curio_toughness_color_r = 105,
				curio_toughness_color_g = 200,
				curio_toughness_color_b = 235,
				curio_wound_color_r = 190,
				curio_wound_color_g = 105,
				curio_wound_color_b = 230,
				curio_stamina_color_r = 235,
				curio_stamina_color_g = 205,
				curio_stamina_color_b = 80,
				curio_enemy_resistance_color_r = 255,
				curio_enemy_resistance_color_g = 94,
				curio_enemy_resistance_color_b = 132,
				curio_corruption_resistance_color_r = 190,
				curio_corruption_resistance_color_g = 105,
				curio_corruption_resistance_color_b = 230,
				curio_ability_regeneration_color_r = 105,
				curio_ability_regeneration_color_g = 210,
				curio_ability_regeneration_color_b = 120,
				curio_mission_rewards_color_r = 250,
				curio_mission_rewards_color_g = 189,
				curio_mission_rewards_color_b = 142,
				curio_revive_speed_color_r = 220,
				curio_revive_speed_color_g = 230,
				curio_revive_speed_color_b = 210,
                item_name_font_size = 16,
                secondary_text_font_size = 13,
				expertise_font_size = 20,
				show_item_level_icon = true,
				minimum_item_name_font_size = 12,
                enable_melee_inventory = true,
                enable_ranged_inventory = false,
                enable_curio_inventory = true,
            }
        }

        function test_mod:get(setting_id)
            return self.settings[setting_id]
        end

		function test_mod:localize(localization_id)
			local values = {
				automatic_curio_health = "Health",
				automatic_curio_stamina = "Stamina",
				automatic_curio_toughness = "Toughness",
				automatic_curio_wounds = "Wound",
				curio_resistance_gunners = "Gunners Resistance",
				curio_resistance_grimoires = "Grimoire Resistance",
				curio_reward_chance = "Curio as Reward",
				curio_toughness_regeneration = "Toughness Regen",
				curio_ordo_dockets = "Ordo Dockets",
				curio_revive_speed = "Revive Speed",
				curio_dr_gunners = "Gunners DR",
				curio_dr_grimoires = "Grim Corruption DR",
				curio_heavy_ability_regen = "Ability Regen",
				curio_heavy_toughness_regen = "Tough Regen",
				curio_heavy_corruption_dr = "Corruption DR",
				curio_heavy_block = "Block",
				curio_heavy_sprint = "Sprint",
				curio_heavy_stamina_regen = "Stamina Regen",
				curio_name_health_heavy = "HP",
				curio_name_toughness_heavy = "TN",
				curio_name_wounds_heavy = "WND",
				curio_name_stamina_heavy = "STM",
				curio_experience = "Experience",
				curio_heavy_experience = "XP",
				weapon_perk_flak_damage = "Flak Damage",
				weapon_perk_flak_damage_heavy = "Flak Dmg",
				weapon_perk_maniacs_damage = "Maniacs Damage",
				weapon_perk_maniacs_damage_heavy = "Maniac Dmg",
				weapon_perk_melee_crit_chance = "Melee Crit Chance",
				weapon_perk_melee_crit_chance_heavy = "Melee Crit",
				weapon_perk_melee_crit_damage = "Melee Crit Dmg",
				weapon_perk_melee_crit_damage_heavy = "Crit Dmg",
				weapon_perk_horde_melee_damage = "Horde Melee Dmg",
				weapon_perk_horde_melee_damage_heavy = "Horde Dmg",
				weapon_perk_elites_melee_damage = "Elites Melee Dmg",
				weapon_perk_elites_melee_damage_heavy = "Elite Dmg",
				weapon_perk_specialist_melee_damage = "Specialist Melee Dmg",
				weapon_perk_specialist_melee_damage_heavy = "Spec Dmg",
				weapon_perk_melee_weakspot_damage = "Melee Weakspot Dmg",
				weapon_perk_melee_weakspot_damage_heavy = "Weakspot Dmg",
				weapon_perk_unarmoured_damage = "Unarmoured Damage",
				weapon_perk_unarmoured_damage_heavy = "Unarmoured Dmg",
				weapon_perk_unyielding_damage = "Unyielding Damage",
				weapon_perk_unyielding_damage_heavy = "Unyielding Dmg",
				weapon_perk_carapace_damage = "Carapace Damage",
				weapon_perk_carapace_damage_heavy = "Carapace Dmg",
				weapon_perk_infested_damage = "Infested Damage",
				weapon_perk_infested_damage_heavy = "Infested Dmg",
				weapon_perk_stamina = "Stamina",
				weapon_perk_melee_damage = "Melee Damage",
				weapon_perk_melee_damage_heavy = "Melee Dmg",
				weapon_perk_ranged_damage = "Ranged Damage",
				weapon_perk_ranged_damage_heavy = "Ranged Dmg",
				weapon_perk_melee_finesse = "Melee Finesse",
				weapon_perk_ranged_finesse = "Ranged Finesse",
				weapon_perk_finesse_heavy = "Finesse",
				weapon_perk_melee_power = "Melee Power",
				weapon_perk_ranged_power = "Ranged Power",
				weapon_perk_power_heavy = "Power",
				weapon_perk_melee_impact = "Melee Impact",
				weapon_perk_impact_heavy = "Impact",
				weapon_perk_block_efficiency = "Block Efficiency",
				weapon_perk_block_heavy = "Block",
				weapon_perk_sprint_efficiency = "Sprint Efficiency",
				weapon_perk_sprint_heavy = "Sprint",
				weapon_perk_reload_speed = "Reload Speed",
				weapon_perk_reload_heavy = "Reload",
				weapon_perk_ranged_crit_chance = "Ranged Crit Chance",
				weapon_perk_ranged_crit_chance_heavy = "Ranged Crit",
				weapon_perk_ranged_crit_damage = "Ranged Crit Dmg",
				weapon_perk_ranged_crit_damage_heavy = "Crit Dmg",
				weapon_perk_horde_ranged_damage = "Horde Ranged Dmg",
				weapon_perk_horde_ranged_damage_heavy = "Horde Dmg",
				weapon_perk_elites_ranged_damage = "Elites Ranged Dmg",
				weapon_perk_elites_ranged_damage_heavy = "Elite Dmg",
				weapon_perk_specialist_ranged_damage = "Specialist Ranged Dmg",
				weapon_perk_specialist_ranged_damage_heavy = "Spec Dmg",
				weapon_perk_ranged_weakspot_damage = "Ranged Weakspot Dmg",
				weapon_perk_ranged_weakspot_damage_heavy = "Weakspot Dmg",
			}

			return values[localization_id] or localization_id
		end

		function test_mod:io_dofile(path)
			if path == "BetterInventory/scripts/mods/BetterInventory/BetterInventory_layout_content" then
				return TestLayoutContent
			end

			if path == "BetterInventory/scripts/mods/BetterInventory/BetterInventory_wkc_integration" then
				return TestWkcIntegration
			end

			if path == "BetterInventory/scripts/mods/BetterInventory/BetterInventory_rarity_rating" then
				return TestRarityRating
			end

			if path == "BetterInventory/scripts/mods/BetterInventory/BetterInventory_layout_cards" then
				return TestLayoutCards
			end

			if path == "BetterInventory/scripts/mods/BetterInventory/BetterInventory_layout_geometry" then
				return TestLayoutGeometry
			end

			if path == "BetterInventory/scripts/mods/BetterInventory/BetterInventory_layout_blueprints" then
				return TestLayoutBlueprints
			end

			if path == "BetterInventory/scripts/mods/BetterInventory/BetterInventory_image_layout" then
				return TestImageLayout
			end

			if path == "BetterInventory/scripts/mods/BetterInventory/BetterInventory_material_safety" then
				return TestMaterialSafety
			end

			error("Unexpected test io_dofile: " .. tostring(path))
		end

		sentinel_load = function() end
		sentinel_unload = function() end
		sentinel_destroy = function() end
		sentinel_priority = function() end
		sentinel_update_calls = 0
		sentinel_update = function()
			sentinel_update_calls = sentinel_update_calls + 1
		end
		sentinel_init = function(parent, widget, element, callback_name, secondary_callback_name, ui_renderer)
			widget.content.element = element
			widget.content.display_name = element.test_display_name
			widget.content.sub_display_name = element.test_sub_display_name
			widget.content.item_level = "POWER 460"
		end
		sentinel_update_data = function(parent, widget, element)
			widget.content.element = element
			widget.content.display_name = element.test_display_name
			widget.content.sub_display_name = element.test_sub_display_name
			widget.content.item_level = "POWER 460"
		end
        test_blueprint = {
			size = { 586, 110 },
			init = sentinel_init,
			update_data = sentinel_update_data,
			load_icon = sentinel_load,
			unload_icon = sentinel_unload,
			destroy = sentinel_destroy,
			update_item_icon_priority = sentinel_priority,
			update = sentinel_update,
            pass_template = {
                {
                    style_id = "icon",
                    style = { material_values = {}, size = { 586, 110 } },
                },
                { style_id = "loading", style = {} },
                { style_id = "display_name", style = {} },
                { style_id = "sub_display_name", style = {} },
                { style_id = "rarity_name", style = {} },
                { style_id = "item_level", style = {} },
				{ style_id = "wallet_icon", style = {} },
				{ style_id = "price_text", style = {} },
				{ style_id = "owned_text", style = {} },
				{ style_id = "portrait", style = {} },
				{ style_id = "character_info_text", style = {} },
                { style_id = "rarity_tag", style = {} },
                { style_id = "equipped_icon", style = {} },
                {
                    style_id = "favorite_icon",
                    value = "Favorite",
                    value_id = "favorite_icon",
                    style = {},
                    visibility_function = function(content, style)
                        if not content or not content.favorite then
                            return false
                        end
                        style.text_color = { 255, 50, 245, 50 }
                        content.favorite_icon = "favorite glyph Favorite"
                        return true
                    end,
                },
                {
                    style_id = "myfav_hotspot",
                    style = {
                        horizontal_alignment = "left",
                        vertical_alignment = "bottom",
                        offset = { 15, -5, 16 },
                        size = { 120, 24 },
                    },
                },
                {
                    style_id = "myfav_extra_icon",
                    style = {
                        horizontal_alignment = "right",
                        vertical_alignment = "center",
                        offset = { 0, 0, 20 },
                        size = { 32, 32 },
                    },
                },
                { style_id = "salvage_icon", style = {} },
                { style_id = "salvage_circle", style = {} },
                { style_id = "inner_shadow", style = { size = {} } },
                { style_id = "inner_highlight", style = { size = {} } },
                { style_id = "required_level_background", style = { offset = {} } },
                { style_id = "required_level", style = { offset = {} } },
                { style_id = "warning_message_background", style = { offset = {} } },
                { style_id = "warning_message", style = { offset = {} } },
                {
                    value = "content/ui/materials/symbols/new_item_indicator",
                    style = {},
                },
				{ style_id = "background", style = {} },
				{ style_id = "background_gradient", style = { size = {} } },
				{ style_id = "button_gradient", style = {} },
            },
        }
		raw_test_blueprint = table.clone(test_blueprint)
        """
    )

    lua.globals().TestLayoutContent = lua.execute(
        LAYOUT_CONTENT_PATH.read_text(encoding="utf-8"), name=str(LAYOUT_CONTENT_PATH)
    )
    lua.globals().TestWkcIntegration = lua.execute(
        WKC_INTEGRATION_PATH.read_text(encoding="utf-8"), name=str(WKC_INTEGRATION_PATH)
    )
    lua.globals().TestRarityRating = lua.execute(
        RARITY_RATING_PATH.read_text(encoding="utf-8"), name=str(RARITY_RATING_PATH)
    )
    lua.globals().TestLayoutCards = lua.execute(
        LAYOUT_CARDS_PATH.read_text(encoding="utf-8"), name=str(LAYOUT_CARDS_PATH)
    )
    # DMF io_dofile evaluates extracted modules independently. Cards must be
    # usable before the Layout facade loads; relying on facade-side injection
    # crashed Armoury/GlobalStore card setup with a nil columns_provider.
    assert (
        lua.globals().TestLayoutCards.grid_weapon_name_font_size(
            lua.globals().test_mod,
            lua.table_from({"store_item": True, "maximum_columns": 3}),
        )
        == 14
    )
    lua.globals().TestLayoutGeometry = lua.execute(
        LAYOUT_GEOMETRY_PATH.read_text(encoding="utf-8"), name=str(LAYOUT_GEOMETRY_PATH)
    )
    lua.globals().TestImageLayout = lua.execute(
        IMAGE_LAYOUT_PATH.read_text(encoding="utf-8"), name=str(IMAGE_LAYOUT_PATH)
    )
    lua.globals().TestMaterialSafety = lua.execute(
        MATERIAL_SAFETY_PATH.read_text(encoding="utf-8"), name=str(MATERIAL_SAFETY_PATH)
    )
    lua.globals().TestLayoutBlueprints = lua.execute(
        LAYOUT_BLUEPRINTS_PATH.read_text(encoding="utf-8"), name=str(LAYOUT_BLUEPRINTS_PATH)
    )
    layout = lua.execute(
        LAYOUT_PATH.read_text(encoding="utf-8"), name=str(LAYOUT_PATH)
    )
    globals_ = lua.globals()
    mod = globals_.test_mod
    blueprint = globals_.test_blueprint

    def blueprint_pass(target_blueprint, style_id):
        for index in range(1, len(target_blueprint.pass_template) + 1):
            candidate = target_blueprint.pass_template[index]

            if candidate.style_id == style_id:
                return candidate

        raise AssertionError(f"Missing pass: {style_id}")

    def blueprint_passes_with_prefix(target_blueprint, style_prefix):
        return [
            target_blueprint.pass_template[index]
            for index in range(1, len(target_blueprint.pass_template) + 1)
            if str(target_blueprint.pass_template[index].style_id or "").startswith(
                style_prefix
            )
        ]

    def blueprint_pass_by_value(target_blueprint, value):
        for index in range(1, len(target_blueprint.pass_template) + 1):
            candidate = target_blueprint.pass_template[index]

            if candidate.value == value:
                return candidate

        raise AssertionError(f"Missing pass value: {value}")

    item_size = layout.item_size(mod, 640)
    assert (item_size[1], item_size[2]) == (206, 110)
    assert layout.card_height(mod) == 110

    # Corrupted/stale DMF values and a changed grid-width contract fail back to
    # bounded defaults instead of reaching math.floor/min with strings.
    mod.settings.columns = "invalid"
    mod.settings.grid_spacing = "invalid"
    mod.settings.card_height = "invalid"
    mod.settings.automatic_card_height = False
    guarded_item_size = layout.item_size(mod, "invalid")
    assert (guarded_item_size[1], guarded_item_size[2]) == (113, 110)
    mod.settings.columns = 3
    mod.settings.grid_spacing = 10
    mod.settings.card_height = 110
    mod.settings.automatic_card_height = True

    mod.settings.curio_display_profile = "detailed"
    mod.settings.curio_primary_stat_font_size = 20
    mod.settings.curio_secondary_stat_font_size = 20
    assert layout.card_height(mod) == 164
    mod.settings.automatic_card_height = False
    mod.settings.card_height = 175
    assert layout.card_height(mod) == 164
    mod.settings.automatic_card_height = True
    mod.settings.card_height = 110
    mod.settings.curio_display_profile = "primary"
    mod.settings.curio_primary_stat_font_size = 16
    mod.settings.curio_secondary_stat_font_size = 13

    store_configuration = lua.table_from(
        {"maximum_columns": 3, "store_item": True}
    )
    global_store_configuration = lua.table_from(
        {"maximum_columns": 5, "store_item": True, "global_store": True}
    )
    assert layout.card_height(mod, store_configuration) == 114
    assert layout.card_height(mod, global_store_configuration) == 144
    mod.settings.blessing_icon_size = 48
    assert layout.card_height(mod, store_configuration) == 128
    mod.settings.blessing_icon_size = 34
    mod.settings.curio_display_profile = "detailed"
    assert layout.card_height(mod, store_configuration) == 173
    mod.settings.curio_display_profile = "primary"

    mod.settings.show_weapon_perks = True
    assert layout.card_height(mod, store_configuration) == 153
    mod.settings.show_weapon_perk_rank_symbols = True
    mod.settings.weapon_perk_rank_icon_size = 32
    assert layout.card_height(mod, store_configuration) == 185
    mod.settings.weapon_perk_rank_icon_size = 18
    mod.settings.show_weapon_perk_rank_symbols = False
    mod.settings.show_weapon_perks = False

    assert layout.grid_expansion(mod, 596) == 0
    assert layout.armoury_grid_expansion(mod, 596) == 114

    # Persisted experimental vertical values degrade to Full without widening
    # inventory or vendor frames.
    mod.settings.weapon_rarity_rating_mode = "vertical"
    assert layout.grid_expansion(mod, 596) == 0
    assert layout.grid_expansion(mod, 596, "curio") == 0
    assert layout.armoury_grid_expansion(mod, 596) == 114
    mod.settings.weapon_rarity_rating_mode = "off"

    # The independent Curio profile also avoids horizontal geometry changes.
    mod.settings.curio_rarity_rating_mode = "vertical"
    assert layout.grid_expansion(mod, 596, "curio") == 0
    assert layout.grid_expansion(mod, 596, "slot_primary") == 0
    assert layout.armoury_grid_expansion(mod, 596, None, "curio") == 114
    mod.settings.curio_rarity_rating_mode = "off"
    mod.settings.curio_display_profile = "detailed"
    mod.settings.curio_primary_stat_font_size = 20
    mod.settings.curio_secondary_stat_font_size = 20
    base_curio_height = layout.card_height(
        mod, lua.table_from({"maximum_columns": 3, "slot_kind": "curio"})
    )
    mod.settings.curio_rarity_rating_mode = "full_horizontal"
    curio_rating_configuration = lua.table_from(
        {"maximum_columns": 3, "slot_kind": "curio"}
    )
    assert layout.card_height(mod, curio_rating_configuration) == base_curio_height + 22
    mod.settings.curio_rarity_rating_mode = "off"
    mod.settings.curio_display_profile = "primary"
    mod.settings.curio_primary_stat_font_size = 16
    mod.settings.curio_secondary_stat_font_size = 13

    armoury_definitions = lua.table_from(
        {
            "grid_settings": lua.table_from(
                {
                    "grid_size": lua.table_from([596, 860]),
                    "mask_size": lua.table_from([680, 860]),
                }
            ),
            "scenegraph_definition": lua.table_from(
                {
                    "item_grid_pivot": lua.table_from(
                        {"size": lua.table_from([640, 860])}
                    ),
                    "purchase_button": lua.table_from(
                        {"position": lua.table_from([857, -90, 1])}
                    ),
                }
            ),
        }
    )
    armoury_base_definitions = lua.table_from(
        {
            "scenegraph_definition": lua.table_from(
                {
                    "weapon_stats_pivot": lua.table_from(
                        {"position": lua.table_from([-1140, 80, 3])}
                    ),
                    "weapon_compare_stats_pivot": lua.table_from(
                        {"position": lua.table_from([-594, 80, 3])}
                    ),
                }
            )
        }
    )
    expanded_armoury, armoury_expansion = layout.expanded_armoury_view_definitions(
        mod, armoury_definitions, armoury_base_definitions
    )
    assert armoury_expansion == 114
    assert armoury_definitions.grid_settings.grid_size[1] == 596
    assert expanded_armoury.grid_settings.grid_size[1] == 710
    assert expanded_armoury.grid_settings.mask_size[1] == 794
    assert expanded_armoury.scenegraph_definition.item_grid_pivot.size[1] == 754
    assert expanded_armoury.scenegraph_definition.weapon_stats_pivot.position[1] == -1026
    assert (
        expanded_armoury.scenegraph_definition.weapon_compare_stats_pivot.position[1]
        == -480
    )
    assert expanded_armoury.scenegraph_definition.purchase_button.position[1] == 971
    assert tuple(
        layout.item_size(mod, 710, 3, store_configuration)[index]
        for index in (1, 2)
    ) == (230, 114)

    mod.settings.debug_expand_armoury_requisition_window_30_percent = True
    debug_armoury, debug_expansion = layout.expanded_armoury_view_definitions(
        mod, armoury_definitions, armoury_base_definitions
    )
    assert debug_expansion == 327
    assert debug_armoury.grid_settings.grid_size[1] == 923
    assert debug_armoury.grid_settings.mask_size[1] == 1007
    assert debug_armoury.scenegraph_definition.item_grid_pivot.size[1] == 967
    assert debug_armoury.scenegraph_definition.weapon_stats_pivot.position[1] == -813
    assert debug_armoury.scenegraph_definition.purchase_button.position[1] == 1184
    assert tuple(
        layout.item_size(mod, 923, 3, store_configuration)[index]
        for index in (1, 2)
    ) == (301, 114)

    mod.settings.debug_armoury_requisition_window_increase_percent = 10
    narrow_debug_armoury, narrow_debug_expansion = layout.expanded_armoury_view_definitions(
        mod, armoury_definitions, armoury_base_definitions
    )
    assert narrow_debug_expansion == 185
    assert narrow_debug_armoury.grid_settings.grid_size[1] == 781
    assert tuple(
        layout.item_size(mod, 781, 3, store_configuration)[index]
        for index in (1, 2)
    ) == (253, 114)

    mod.settings.debug_armoury_requisition_window_increase_percent = 100
    maximum_debug_armoury, maximum_debug_expansion = layout.expanded_armoury_view_definitions(
        mod, armoury_definitions, armoury_base_definitions
    )
    assert maximum_debug_expansion == 824
    assert maximum_debug_armoury.grid_settings.grid_size[1] == 1420
    assert tuple(
        layout.item_size(mod, 1420, 3, store_configuration)[index]
        for index in (1, 2)
    ) == (466, 114)

    mod.settings.debug_armoury_requisition_window_increase_percent = 30

    global_store_armoury, global_store_expansion = layout.expanded_armoury_view_definitions(
        mod,
        armoury_definitions,
        armoury_base_definitions,
        "enable_global_store_grid",
    )
    assert global_store_expansion == 114
    assert global_store_armoury.grid_settings.grid_size[1] == 710

    melk_limited, melk_limited_expansion = layout.expanded_armoury_view_definitions(
        mod,
        armoury_definitions,
        armoury_base_definitions,
        "enable_melk_limited_grid",
    )
    assert melk_limited_expansion == 114
    assert melk_limited.grid_settings.grid_size[1] == 710

    melk_multi, melk_multi_expansion = layout.expanded_armoury_view_definitions(
        mod,
        armoury_definitions,
        armoury_base_definitions,
        "enable_melk_multi_operative_grid",
    )
    assert melk_multi_expansion == 114
    assert melk_multi.grid_settings.grid_size[1] == 710

    mod.settings.enable_melk_limited_grid = False
    disabled_melk, disabled_melk_expansion = layout.expanded_armoury_view_definitions(
        mod,
        armoury_definitions,
        armoury_base_definitions,
        "enable_melk_limited_grid",
    )
    assert disabled_melk_expansion == 0
    assert disabled_melk.grid_settings.grid_size[1] == 596
    mod.settings.enable_melk_limited_grid = True

    mod.settings.debug_adjust_global_store_window_width = True
    debug_global_store, debug_global_store_expansion = layout.expanded_global_store_view_definitions(
        mod, armoury_definitions, armoury_base_definitions
    )
    assert debug_global_store_expansion == 327
    assert debug_global_store.grid_settings.grid_size[1] == 923
    assert debug_global_store.scenegraph_definition.weapon_stats_pivot.position[1] == -813
    assert tuple(
        layout.item_size(mod, 923, 3, store_configuration)[index]
        for index in (1, 2)
    ) == (301, 114)

    mod.settings.debug_global_store_window_width_adjustment_percent = -25
    shrunken_global_store, shrunken_global_store_expansion = layout.expanded_global_store_view_definitions(
        mod, armoury_definitions, armoury_base_definitions
    )
    assert shrunken_global_store_expansion == -63
    assert shrunken_global_store.grid_settings.grid_size[1] == 533
    assert shrunken_global_store.scenegraph_definition.weapon_stats_pivot.position[1] == -1203
    assert tuple(
        layout.item_size(mod, 533, 3, store_configuration)[index]
        for index in (1, 2)
    ) == (171, 114)
    mod.settings.debug_adjust_global_store_window_width = False
    mod.settings.debug_global_store_window_width_adjustment_percent = 30
    mod.settings.debug_expand_armoury_requisition_window_30_percent = False

    mod.settings.expand_armoury_requisition_window = False
    assert layout.armoury_grid_expansion(mod, 596) == 0
    mod.settings.expand_armoury_requisition_window = True
    mod.settings.columns = 2
    assert layout.armoury_grid_expansion(mod, 596) == 0
    mod.settings.columns = 3

    mod.settings.enable_grid_layout = True
    mod.settings.melee_columns = 5
    mod.settings.ranged_columns = 4
    mod.settings.curio_columns = 5
    assert layout.columns(mod, 5, "melee") == 5
    assert layout.columns(mod, 5, "ranged") == 4
    assert layout.columns(mod, 5, "curio") == 5
    assert layout.columns(mod, 5, "slot_primary") == 5
    assert layout.columns(mod, 5, "slot_secondary") == 4
    assert layout.columns(mod, 3, "melee") == 3
    store_ranged_layout = lua.table_from(
        [lua.table_from({"item": lua.table_from({"slots": lua.table_from(["slot_secondary"])})})]
    )
    store_curio_layout = lua.table_from(
        [lua.table_from({"item": lua.table_from({"slots": lua.table_from(["slot_attachment_1"])})})]
    )
    assert layout.store_slot_kind(lua.table_from({}), store_ranged_layout) == "slot_secondary"
    assert layout.store_slot_kind(lua.table_from({}), store_curio_layout) == "curio"
    assert tuple(layout.item_size(mod, 596, 3)[index] for index in (1, 2)) == (
        192,
        110,
    )
    assert layout.grid_expansion(mod, 596, "melee") == 124
    assert layout.grid_expansion(mod, 596, "curio") == 394
    mod.settings.melee_columns = 3
    mod.settings.ranged_columns = 3
    mod.settings.curio_columns = 3
    mod.settings.melee_columns = None
    mod.settings.ranged_columns = None
    mod.settings.curio_columns = None
    mod.settings.columns = 5

    view_definitions = lua.table_from(
        {
            "grid_settings": lua.table_from(
                {
                    "grid_size": lua.table_from([596, 860]),
                    "mask_size": lua.table_from([680, 860]),
                }
            ),
            "scenegraph_definition": lua.table_from(
                {
                    "canvas": lua.table_from(
                        {"size": lua.table_from([1920, 1080])}
                    ),
                    "weapon_stats_pivot": lua.table_from(
                        {
                            "horizontal_alignment": "right",
                            "position": lua.table_from([-1140, 60, 3]),
                        }
                    ),
                    "weapon_actions_pivot": lua.table_from(
                        {
                            "horizontal_alignment": "right",
                            "position": lua.table_from([-560, 40, 3]),
                        }
                    ),
                    "equip_button": lua.table_from(
                        {"position": lua.table_from([857, -90, 1])}
                    ),
                }
            ),
        }
    )
    expanded_definitions, expansion = layout.expanded_view_definitions(
        mod, view_definitions
    )

    assert expansion == 124
    assert view_definitions.grid_settings.grid_size[1] == 596
    assert expanded_definitions.grid_settings.grid_size[1] == 720
    assert expanded_definitions.grid_settings.mask_size[1] == 804
    assert expanded_definitions.scenegraph_definition.weapon_stats_pivot.position[1] == -1016
    assert expanded_definitions.scenegraph_definition.weapon_actions_pivot.position[1] == -436
    assert expanded_definitions.scenegraph_definition.equip_button.position[1] == 981
    assert tuple(layout.item_size(mod, 720)[index] for index in (1, 2)) == (136, 110)

    mod.settings.debug_adjust_inventory_window_width = True
    debug_inventory_definitions, debug_inventory_expansion = layout.expanded_view_definitions(
        mod, view_definitions
    )
    assert debug_inventory_expansion == 340
    assert debug_inventory_definitions.grid_settings.grid_size[1] == 936
    assert debug_inventory_definitions.scenegraph_definition.weapon_stats_pivot.position[1] == -800
    assert debug_inventory_definitions.scenegraph_definition.weapon_actions_pivot.position[1] == -220
    assert tuple(layout.item_size(mod, 936)[index] for index in (1, 2)) == (179, 110)

    mod.settings.debug_inventory_window_width_adjustment_percent = -25
    shrunken_inventory_definitions, shrunken_inventory_expansion = layout.expanded_view_definitions(
        mod, view_definitions
    )
    assert shrunken_inventory_expansion == -56
    assert shrunken_inventory_definitions.grid_settings.grid_size[1] == 540
    assert shrunken_inventory_definitions.scenegraph_definition.weapon_stats_pivot.position[1] == -1196
    assert shrunken_inventory_definitions.scenegraph_definition.weapon_actions_pivot.position[1] == -616
    assert tuple(layout.item_size(mod, 540)[index] for index in (1, 2)) == (100, 110)
    mod.settings.debug_adjust_inventory_window_width = False
    mod.settings.debug_inventory_window_width_adjustment_percent = 30

    mod.settings.five_column_weapon_extra_width = 0
    assert layout.grid_expansion(mod, 596) == 44
    mod.settings.five_column_weapon_extra_width = 80

    mod.settings.columns = 4
    assert layout.grid_expansion(mod, 596) == 80
    four_column_definitions, four_column_expansion = layout.expanded_view_definitions(
        mod, view_definitions
    )
    assert four_column_expansion == 80
    assert four_column_definitions.grid_settings.grid_size[1] == 676
    assert tuple(
        layout.item_size(mod, 676)[index] for index in (1, 2)
    ) == (161, 110)
    mod.settings.weapon_extra_width_column_threshold = "five_only"
    assert layout.grid_expansion(mod, 596) == 0
    mod.settings.weapon_extra_width_column_threshold = "four_plus"
    mod.settings.columns = 5

    curio_view = lua.table_from(
        {"_selected_slot": lua.table_from({"name": "slot_attachment_1"})}
    )
    curio_definitions, curio_expansion = layout.expanded_view_definitions(
        mod, view_definitions, curio_view
    )
    assert curio_expansion == 394
    assert curio_definitions.grid_settings.grid_size[1] == 990
    assert tuple(layout.item_size(mod, 990)[index] for index in (1, 2)) == (190, 110)

    mod.settings.grid_spacing = 40
    mod.settings.curio_target_card_width = 220

    extreme_weapon_definitions, extreme_weapon_expansion = (
        layout.expanded_view_definitions(mod, view_definitions)
    )
    assert extreme_weapon_expansion == 124
    assert extreme_weapon_definitions.grid_settings.grid_size[1] == 720
    assert tuple(
        layout.item_size(mod, 720)[index] for index in (1, 2)
    ) == (112, 110)
    assert (
        1920
        + extreme_weapon_definitions.scenegraph_definition.weapon_actions_pivot.position[1]
        + 420
    ) == 1904

    extreme_curio_definitions, extreme_curio_expansion = (
        layout.expanded_view_definitions(mod, view_definitions, curio_view)
    )
    assert extreme_curio_expansion == 594
    assert extreme_curio_definitions.grid_settings.grid_size[1] == 1190
    assert tuple(
        layout.item_size(mod, 1190)[index] for index in (1, 2)
    ) == (206, 110)
    assert (
        1920
        + extreme_curio_definitions.scenegraph_definition.weapon_stats_pivot.position[1]
        + 530
    ) == 1904
    assert mod.settings.grid_spacing == 40
    assert mod.settings.curio_target_card_width == 220

    mod.settings.grid_spacing = 10
    mod.settings.curio_target_card_width = 190

    mod.settings.expand_curio_inventory_window = False
    assert layout.grid_expansion(mod, 596, "curio") == 44
    mod.settings.expand_curio_inventory_window = True

    mod.settings.expand_inventory_window = False
    assert layout.grid_expansion(mod, 596) == 0
    assert tuple(layout.item_size(mod, 596)[index] for index in (1, 2)) == (111, 110)

    mod.settings.columns = 3
    mod.settings.expand_inventory_window = True

    mod.settings.columns = 5
    vendor_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    vendor_size = layout.configure_item_blueprint(
        mod, vendor_blueprint, 596, store_configuration
    )
    assert (vendor_size[1], vendor_size[2]) == (192, 114)
    assert blueprint_pass(vendor_blueprint, "wallet_icon").style.horizontal_alignment == "left"
    assert blueprint_pass(vendor_blueprint, "price_text").style.font_size == 16
    assert blueprint_pass(vendor_blueprint, "price_text").style.offset[1] == 39
    assert blueprint_pass(vendor_blueprint, "owned_text").style.offset[1] == 12
    assert blueprint_pass(vendor_blueprint, "better_inventory_blessing_1").style.offset[2] == -37

    # Native Melk keeps blessing rows clear of its footer while lowering the
    # rating and dump-stat labels inside that footer. Armoury geometry is unchanged.
    mod.settings.weapon_blessing_display_mode = "ranked_text"
    melk_configuration = lua.table_from(
        {"maximum_columns": 3, "store_item": True, "melk_limited": True}
    )
    melk_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, melk_blueprint, 596, melk_configuration)
    armoury_text_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, armoury_text_blueprint, 596, store_configuration)
    assert blueprint_pass(melk_blueprint, "better_inventory_blessing_text_2").style.offset[2] == (
        blueprint_pass(armoury_text_blueprint, "better_inventory_blessing_text_2").style.offset[2] - 5
    )
    assert blueprint_pass(melk_blueprint, "item_level").style.offset[2] == -2
    assert blueprint_pass(melk_blueprint, "better_inventory_quick_look_card_dump_stat").style.offset[2] == -23
    assert blueprint_pass(armoury_text_blueprint, "item_level").style.offset[2] == -5
    assert blueprint_pass(armoury_text_blueprint, "better_inventory_quick_look_card_dump_stat").style.offset[2] == -26
    mod.settings.weapon_blessing_display_mode = "icons"
    same_lua_value = lua.eval("function(left, right) return left == right end")
    assert same_lua_value(vendor_blueprint.load_icon, globals_.sentinel_load)
    assert same_lua_value(vendor_blueprint.unload_icon, globals_.sentinel_unload)
    assert same_lua_value(vendor_blueprint.destroy, globals_.sentinel_destroy)
    assert same_lua_value(
        vendor_blueprint.update_item_icon_priority, globals_.sentinel_priority
    )
    assert not same_lua_value(vendor_blueprint.update, globals_.sentinel_update)
    vendor_update_calls = globals_.sentinel_update_calls
    vendor_blueprint.update(None, lua.table_from({}))
    assert globals_.sentinel_update_calls == vendor_update_calls + 1

    # Vendor views must remain capped at three columns even if an older
    # profile still carries the retired global five-column value. Dedicated
    # Melee/Ranged/Curios settings are intentionally not consulted here.
    mod.settings.melee_columns = 5
    mod.settings.ranged_columns = 5
    mod.settings.curio_columns = 5
    global_store_capped_configuration = lua.table_from(
        {"maximum_columns": 3, "store_item": True, "global_store": True}
    )
    capped_global_store_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    capped_global_store_size = layout.configure_item_blueprint(
        mod, capped_global_store_blueprint, 596, global_store_capped_configuration
    )
    assert (capped_global_store_size[1], capped_global_store_size[2]) == (192, 144)

    mod.settings.columns = 2
    mod.settings.ranged_columns = 3
    mod.settings.curio_columns = 4
    ranged_store_configuration = lua.table_from(
        {"maximum_columns": 3, "store_item": True, "slot_kind": "slot_secondary"}
    )
    curio_store_configuration = lua.table_from(
        {"maximum_columns": 3, "store_item": True, "slot_kind": "curio"}
    )
    assert tuple(
        layout.item_size(mod, 596, 3, ranged_store_configuration)[index]
        for index in (1, 2)
    ) == (192, 114)
    assert tuple(
        layout.item_size(mod, 596, 3, curio_store_configuration)[index]
        for index in (1, 2)
    ) == (192, 114)
    mod.settings.columns = 5

    global_store_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    global_store_size = layout.configure_item_blueprint(
        mod, global_store_blueprint, 596, global_store_configuration
    )
    assert (global_store_size[1], global_store_size[2]) == (111, 144)
    assert blueprint_pass(global_store_blueprint, "wallet_icon").style.horizontal_alignment == "left"
    assert blueprint_pass(global_store_blueprint, "price_text").style.horizontal_alignment == "left"
    assert blueprint_pass(global_store_blueprint, "price_text").style.offset[1] == 39
    global_store_level = blueprint_pass(global_store_blueprint, "item_level").style
    assert global_store_level.vertical_alignment == "bottom"
    assert global_store_level.offset[2] == -40
    assert blueprint_pass(global_store_blueprint, "icon").style.size[2] == 114
    assert blueprint_pass(global_store_blueprint, "portrait").style.size[1] == 33
    assert blueprint_pass(global_store_blueprint, "portrait").style.offset[2] == -2
    assert blueprint_pass(global_store_blueprint, "character_info_text").style.font_size == 16
    assert blueprint_pass(global_store_blueprint, "character_info_text").style.offset[1] == 70
    assert blueprint_pass(global_store_blueprint, "character_info_text").style.offset[2] == -7
    assert blueprint_pass(global_store_blueprint, "character_info_text").style.size[1] == 29
    assert blueprint_pass(global_store_blueprint, "character_info_text").style.text_fit_with is True
    global_store_class_icon = blueprint_pass(global_store_blueprint, "character_class_icon_text").style
    assert global_store_class_icon.font_size == 16
    assert global_store_class_icon.size[1] == 20
    assert global_store_class_icon.offset[1] == 50
    assert global_store_class_icon.offset[2] == -7

    mod.settings.global_store_character_class_icon_size = 20
    mod.settings.global_store_character_name_font_size = 11
    resized_character_info_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    resized_character_info_size = layout.configure_item_blueprint(
        mod, resized_character_info_blueprint, 596, global_store_configuration
    )
    assert (resized_character_info_size[1], resized_character_info_size[2]) == (111, 144)
    resized_class_icon = blueprint_pass(resized_character_info_blueprint, "character_class_icon_text").style
    resized_character_name = blueprint_pass(resized_character_info_blueprint, "character_info_text").style
    assert resized_class_icon.font_size == 20
    assert resized_class_icon.size[1] == 24
    assert resized_class_icon.offset[1] == 50
    assert resized_character_name.font_size == 11
    assert resized_character_name.offset[1] == 74
    mod.settings.global_store_character_class_icon_size = 16
    mod.settings.global_store_character_name_font_size = 16

    mod.settings.global_store_compact_character_names = False
    no_compact_character_names_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, no_compact_character_names_blueprint, 596, global_store_configuration)
    assert blueprint_pass(no_compact_character_names_blueprint, "character_info_text").style.text_fit_with is False
    assert blueprint_pass(no_compact_character_names_blueprint, "character_info_text").style.size[1] == 40
    mod.settings.global_store_compact_character_names = True

    mod.settings.global_store_character_photo_size_percent = 50
    assert layout.card_height(mod, global_store_configuration) == 144
    reduced_photo_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    reduced_photo_size = layout.configure_item_blueprint(
        mod, reduced_photo_blueprint, 596, global_store_configuration
    )
    assert (reduced_photo_size[1], reduced_photo_size[2]) == (111, 144)
    assert blueprint_pass(reduced_photo_blueprint, "icon").style.size[2] == 114
    assert blueprint_pass(reduced_photo_blueprint, "portrait").style.size[1] == 15
    assert blueprint_pass(reduced_photo_blueprint, "price_text").style.offset[2] == -40
    mod.settings.global_store_character_photo_size_percent = 110

    mod.settings.global_store_character_photo_size_percent = 125
    enlarged_photo_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    enlarged_photo_size = layout.configure_item_blueprint(
        mod, enlarged_photo_blueprint, 596, global_store_configuration
    )
    assert (enlarged_photo_size[1], enlarged_photo_size[2]) == (111, 144)
    assert blueprint_pass(enlarged_photo_blueprint, "icon").style.size[2] == 114
    enlarged_portrait = blueprint_pass(enlarged_photo_blueprint, "portrait").style
    assert enlarged_portrait.size[1] == 38
    assert enlarged_portrait.offset[1] == 12
    assert enlarged_portrait.offset[2] == -2
    assert blueprint_pass(enlarged_photo_blueprint, "character_info_text").style.offset[1] == 75
    assert blueprint_pass(enlarged_photo_blueprint, "price_text").style.offset[2] == -40
    mod.settings.global_store_character_photo_size_percent = 110

    mod.settings.global_store_price_row_padding = 20
    assert layout.card_height(mod, global_store_configuration) == 154
    padded_price_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    padded_price_size = layout.configure_item_blueprint(
        mod, padded_price_blueprint, 596, global_store_configuration
    )
    assert (padded_price_size[1], padded_price_size[2]) == (111, 154)
    assert blueprint_pass(padded_price_blueprint, "icon").style.size[2] == 114
    assert blueprint_pass(padded_price_blueprint, "price_text").style.offset[2] == -50
    mod.settings.global_store_price_row_padding = 10

    mod.settings.global_store_character_info_gap = 24
    wider_info_gap_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, wider_info_gap_blueprint, 596, global_store_configuration)
    assert blueprint_pass(wider_info_gap_blueprint, "character_info_text").style.offset[1] == 89
    mod.settings.global_store_character_info_gap = 5

    mod.settings.columns = 2
    two_column_global_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    two_column_global_size = layout.configure_item_blueprint(
        mod, two_column_global_blueprint, 596, global_store_configuration
    )
    assert (two_column_global_size[1], two_column_global_size[2]) == (293, 144)
    assert blueprint_pass(two_column_global_blueprint, "icon").style.size[2] == 114
    assert blueprint_pass(two_column_global_blueprint, "item_level").style.offset[2] == -40
    assert blueprint_pass(two_column_global_blueprint, "price_text").style.offset[2] == -40
    assert blueprint_pass(two_column_global_blueprint, "better_inventory_quick_look_card_dump_stat").style.offset[2] == -66
    assert blueprint_pass(two_column_global_blueprint, "portrait").style.size[1] == 33
    assert blueprint_pass(two_column_global_blueprint, "portrait").style.offset[2] == -2
    assert blueprint_pass(two_column_global_blueprint, "character_class_icon_text").style.offset[1] == 50
    assert blueprint_pass(two_column_global_blueprint, "character_info_text").style.offset[1] == 70
    assert blueprint_pass(two_column_global_blueprint, "character_info_text").style.text_fit_with is False
    mod.settings.columns = 5

    mod.settings.show_weapon_perks = True
    vendor_perk_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    vendor_perk_size = layout.configure_item_blueprint(
        mod, vendor_perk_blueprint, 596, store_configuration
    )
    assert (vendor_perk_size[1], vendor_perk_size[2]) == (192, 153)
    assert (
        blueprint_pass(
            vendor_perk_blueprint, "better_inventory_weapon_perk_1"
        ).style.offset[2]
        == -98
    )
    assert (
        blueprint_pass(
            vendor_perk_blueprint, "better_inventory_weapon_perk_2"
        ).style.offset[2]
        == -79
    )
    mod.settings.show_weapon_perks = False

    mod.settings.curio_display_profile = "detailed"
    vendor_curio_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    vendor_curio_size = layout.configure_item_blueprint(
        mod, vendor_curio_blueprint, 596, store_configuration
    )
    assert (vendor_curio_size[1], vendor_curio_size[2]) == (192, 173)
    first_vendor_curio_line = blueprint_pass(
        vendor_curio_blueprint, "better_inventory_curio_stat_1"
    ).style
    second_vendor_curio_line = blueprint_pass(
        vendor_curio_blueprint, "better_inventory_curio_stat_2"
    ).style
    fourth_vendor_curio_line = blueprint_pass(
        vendor_curio_blueprint, "better_inventory_curio_stat_4"
    ).style
    assert first_vendor_curio_line.font_size == 16
    assert second_vendor_curio_line.font_size == 13
    assert second_vendor_curio_line.offset[2] == 73
    assert fourth_vendor_curio_line.offset[2] + fourth_vendor_curio_line.size[2] == 127
    assert fourth_vendor_curio_line.offset[2] + fourth_vendor_curio_line.size[2] < (
        vendor_curio_size[2] - 34
    )

    mod.settings.curio_primary_stat_font_size = 18
    mod.settings.curio_secondary_stat_font_size = 10
    mod.settings.curio_primary_secondary_spacing = 9
    custom_curio_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    custom_curio_size = layout.configure_item_blueprint(
        mod, custom_curio_blueprint, 596, store_configuration
    )
    assert (custom_curio_size[1], custom_curio_size[2]) == (192, 170)
    assert (
        blueprint_pass(
            custom_curio_blueprint, "better_inventory_curio_stat_1"
        ).style.font_size
        == 18
    )
    assert (
        blueprint_pass(
            custom_curio_blueprint, "better_inventory_curio_stat_2"
        ).style.font_size
        == 10
    )
    assert (
        blueprint_pass(
            custom_curio_blueprint, "better_inventory_curio_stat_2"
        ).style.offset[2]
        == 79
    )
    mod.settings.curio_primary_stat_font_size = 16
    mod.settings.curio_secondary_stat_font_size = 13
    mod.settings.curio_primary_secondary_spacing = 5
    mod.settings.curio_display_profile = "primary"
    mod.settings.columns = 3

    mod.settings.enable_grid_layout = False
    assert layout.grid_expansion(mod, 596) == 0
    native_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    native_size = layout.configure_item_blueprint(mod, native_blueprint, 596)
    assert (native_size[1], native_size[2]) == (586, 110)
    assert blueprint_pass(native_blueprint, "display_name").style.font_size == 20
    native_icon_size = blueprint_pass(native_blueprint, "icon").style.size
    assert (native_icon_size[1], native_icon_size[2]) == (586, 110)
    assert (
        blueprint_pass(native_blueprint, "better_inventory_curio_stat_1").style.font_size
        == 16
    )

    # Armoury mirror mode uses the same detailed native card content while
    # retaining the store footer reservation for its wallet and price passes.
    armoury_native_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    armoury_native_configuration = lua.table_from(
        {"native_single_column": True, "store_item": True}
    )
    armoury_native_size = layout.configure_item_blueprint(
        mod, armoury_native_blueprint, 596, armoury_native_configuration
    )
    assert armoury_native_size[2] >= native_size[2]
    assert armoury_native_size[2] == 146
    armoury_native_level = blueprint_pass(armoury_native_blueprint, "item_level").style
    assert armoury_native_level.offset[3] == 12
    assert armoury_native_level.offset[2] == -36
    armoury_native_stat = blueprint_pass(
        armoury_native_blueprint, "better_inventory_weapon_modifier_title_1"
    ).style
    assert armoury_native_stat.offset[3] == 12
    assert armoury_native_stat.offset[2] < armoury_native_size[2] - 34 - 8

    # Built-in modifier passes must exist and populate maximum-potential values
    # even when Quick Look Card contributes no blueprint passes at all.
    native_modifier_styles = {
        "display_name": blueprint_pass(native_blueprint, "display_name").style,
    }
    for index in range(1, 6):
        for prefix in (
            "better_inventory_weapon_modifier_title_",
            "better_inventory_weapon_modifier_value_",
        ):
            style_id = f"{prefix}{index}"
            native_modifier_styles[style_id] = blueprint_pass(
                native_blueprint, style_id
            ).style
    native_modifier_widget = lua.table_from(
        {"content": lua.table_from({}), "style": lua.table_from(native_modifier_styles)}
    )
    native_modifier_element = lua.table_from(
        {
            "test_display_name": "Force Sword",
            "test_sub_display_name": "Mk VI",
            "item": lua.table_from(
                {
                    "item_type": "WEAPON_MELEE",
                    "expertise": 260,
                    "projected_values": lua.table_from([80, 60, 80, 80, 80]),
                }
            ),
        }
    )
    native_blueprint.init(
        None,
        native_modifier_widget,
        native_modifier_element,
        None,
        None,
        lua.table_from({}),
        None,
        native_blueprint,
    )
    assert tuple(
        native_modifier_widget.content[
            f"better_inventory_weapon_modifier_title_{index}"
        ]
        for index in range(1, 6)
    ) == ("DMG", "FIN", "CLVD", "DEF", "WRES")
    assert tuple(
        native_modifier_widget.content[
            f"better_inventory_weapon_modifier_value_{index}"
        ]
        for index in range(1, 6)
    ) == ("80", "80", "80", "80", "60")

    # The native weapon blueprint has already traversed the hooked family-name
    # path before BetterInventory formats the card. Reuse that decorated result
    # so GodRolls does not perform a second full WeaponStats projection.
    lua.execute(
        r'''
        godroll_family_calls = 0
        Localize = function(localization_id) return localization_id end
        TestItems.weapon_lore_family_name = function(item)
            godroll_family_calls = godroll_family_calls + 1

            return "{#color(255,215,0)}★ " .. item.weapon_family_display_name.loc_id .. "{#reset()}"
        end
        '''
    )
    godroll_name = "{#color(255,215,0)}★ Force Sword{#reset()}"
    godroll_item = lua.table_from(
        {
            "item_type": "WEAPON_MELEE",
            "test_mark": "n/a",
            "weapon_family_display_name": lua.table_from({"loc_id": "Force Sword"}),
        }
    )
    godroll_element = lua.table_from(
        {
            "item": godroll_item,
            "test_display_name": godroll_name,
            "test_sub_display_name": "Mk VI",
        }
    )
    godroll_widget = lua.table_from(
        {
            "content": lua.table_from({}),
            "style": lua.table_from(
                {
                    "display_name": blueprint_pass(native_blueprint, "display_name").style,
                }
            ),
        }
    )
    native_blueprint.init(
        None,
        godroll_widget,
        godroll_element,
        None,
        None,
        lua.table_from({}),
        None,
        native_blueprint,
    )
    assert globals_.godroll_family_calls == 0
    assert godroll_widget.content.display_name == godroll_name
    assert godroll_widget.content.better_inventory_native_family_name == godroll_name

    # Recycled grid widgets must replace, then clear, the identity-bound cache.
    # A stale decorated name must never cross from one item into another.
    second_godroll_name = godroll_name.replace("Force Sword", "Power Sword")
    second_godroll_item = lua.table_from(
        {
            "item_type": "WEAPON_MELEE",
            "test_mark": "n/a",
            "weapon_family_display_name": lua.table_from({"loc_id": "Power Sword"}),
        }
    )
    native_blueprint.update_data(
        None,
        godroll_widget,
        lua.table_from(
            {
                "item": second_godroll_item,
                "test_display_name": second_godroll_name,
                "test_sub_display_name": "Mk III",
            }
        ),
    )
    assert globals_.godroll_family_calls == 0
    assert godroll_widget.content.display_name == second_godroll_name
    assert same_lua_value(
        godroll_widget.content.better_inventory_native_family_item,
        second_godroll_item,
    )
    assert godroll_widget.content.better_inventory_native_family_name == second_godroll_name
    native_blueprint.update_data(
        None,
        godroll_widget,
        lua.table_from(
            {
                "item": lua.table_from({"item_type": "GADGET"}),
                "test_display_name": "Curio",
                "test_sub_display_name": "",
            }
        ),
    )
    assert godroll_widget.content.better_inventory_native_family_item is None
    assert godroll_widget.content.better_inventory_native_family_name is None
    lua.execute("Localize = nil; TestItems.weapon_lore_family_name = nil")

    # Slab Shield exposes a large, action-heavy weapon template. Inventory
    # cards need only its five base-stat identities; loading Darktide's full
    # WeaponStats calculator here can stall or crash the whole melee grid.
    slab_shield_element = lua.eval(
        """
        {
            test_display_name = "Battle Maul & Slab Shield",
            test_sub_display_name = "Orox Mk III",
            item = {
                item_type = "WEAPON_MELEE",
                weapon_template = "ogryn_powermaul_slabshield_p1_m1",
                expertise = 300,
                projected_values = { 61, 62, 63, 64, 65 },
                base_stats = {
                    { name = "ogryn_powermaul_slabshield_dps_stat", value = 0.21 },
                    { name = "ogryn_powermaul_slabshield_armor_pierce_stat", value = 0.22 },
                    { name = "ogryn_powermaul_slabshield_control_stat", value = 0.23 },
                    { name = "ogryn_powermaul_slabshield_cleave_damage_stat", value = 0.24 },
                    { name = "ogryn_powermaul_slabshield_defence_stat", value = 0.25 }
                },
                test_weapon_base_stats = {
                    ogryn_powermaul_slabshield_dps_stat = { display_name = "loc_stats_display_damage_stat" },
                    ogryn_powermaul_slabshield_armor_pierce_stat = { display_name = "loc_stats_display_ap_stat" },
                    ogryn_powermaul_slabshield_control_stat = { display_name = "loc_stats_display_control_stat_melee" },
                    ogryn_powermaul_slabshield_cleave_damage_stat = { display_name = "loc_stats_display_cleave_damage_stat" },
                    ogryn_powermaul_slabshield_defence_stat = { display_name = "loc_stats_display_defense_stat" }
                }
            }
        }
        """
    )
    slab_shield_widget = lua.table_from(
        {"content": lua.table_from({}), "style": lua.table_from(native_modifier_styles)}
    )
    native_blueprint.init(
        None,
        slab_shield_widget,
        slab_shield_element,
        None,
        None,
        lua.table_from({}),
        None,
        native_blueprint,
    )
    assert tuple(
        slab_shield_widget.content[
            f"better_inventory_weapon_modifier_title_{index}"
        ]
        for index in range(1, 6)
    ) == ("DMG", "DEF", "CC", "CLVD", "PEN")
    assert tuple(
        slab_shield_widget.content[
            f"better_inventory_weapon_modifier_value_{index}"
        ]
        for index in range(1, 6)
    ) == ("61", "65", "63", "64", "62")
    assert globals_.weapon_stats_require_count == 0

    # Compound-shield inventories retain Darktide's native weapon-image
    # lifecycle and avoid the unstable dense preview path by capping the view
    # to three columns before ItemGridViewBase initializes. The fetched layout
    # repeats the check for an unequipped shield.
    mod.settings.enable_grid_layout = True
    mod.settings.melee_columns = 5
    mod.settings.ranged_columns = 5
    assert layout.columns(mod, None, "melee") == 5

    # A compound shield must cap the effective view before any dense-grid
    # blueprint work begins. The fetched layout repeats the check so an
    # unequipped shield receives the same protection.
    shield_view = lua.eval('{ _selected_slot = { name = "slot_primary" } }')
    shield_context = lua.table_from(
        {
            "preview_profile_equipped_items": lua.table_from(
                {"slot_primary": slab_shield_element.item}
            )
        }
    )
    assert (
        layout.equipped_compound_shield_requires_cap(
            mod, shield_view, shield_context
        )
        is True
    )
    wrapped_shield_context = lua.eval(
        """
        {
            preview_profile_equipped_items = {
                slot_primary = { item = { weapon_template = "ogryn_powermaul_slabshield_p1_m1" } }
            }
        }
        """
    )
    assert (
        layout.equipped_compound_shield_requires_cap(
            mod, shield_view, wrapped_shield_context
        )
        is True
    )
    shield_layout = lua.table_from([slab_shield_element])
    safe_columns, shield_cap = layout.safe_inventory_maximum_columns(
        mod, None, "melee", shield_layout, False
    )
    assert (safe_columns, shield_cap) == (3, True)
    prearmed_columns, prearmed_cap = layout.safe_inventory_maximum_columns(
        mod, None, "melee", lua.table_from([]), True
    )
    assert (prearmed_columns, prearmed_cap) == (3, True)
    ordinary_columns, ordinary_cap = layout.safe_inventory_maximum_columns(
        mod,
        None,
        "melee",
        lua.table_from(
            [lua.table_from({"item": lua.table_from({"name": "combatsword_p1_m1"})})]
        ),
        False,
    )
    assert ordinary_columns is None and ordinary_cap is False

    current_shield_items = (
        lua.table_from({"name": "powermaul_shield_p1_m1"}),
        lua.table_from({"weapon_template": "powermaul_shield_p1_m2"}),
        lua.eval(
            '{ gear = { masterDataInstance = { id = "content/items/weapons/player/ranged/shotpistol_shield_p1_m1" } } }'
        ),
        lua.table_from({"weapon_template": "future_shield_p1_m1"}),
    )
    for shield_item in current_shield_items:
        assert layout.is_compound_shield_weapon(shield_item) is True
        family_columns, family_cap = layout.safe_inventory_maximum_columns(
            mod,
            None,
            "melee",
            lua.table_from([lua.table_from({"item": shield_item})]),
            False,
        )
        assert (family_columns, family_cap) == (3, True)

    ordinary_weapon = lua.table_from({"weapon_template": "combatsword_p1_m1"})
    assert layout.is_compound_shield_weapon(ordinary_weapon) is False

    external_columns, external_cap = layout.safe_inventory_maximum_columns(
        mod,
        None,
        "melee",
        lua.table_from(
            [
                lua.table_from(
                    {"item": current_shield_items[0], "is_external": True}
                )
            ]
        ),
        False,
    )
    assert external_columns is None and external_cap is False

    bounded_columns, bounded_cap = layout.safe_inventory_maximum_columns(
        mod, 3, "melee", shield_layout, False
    )
    assert bounded_columns == 3 and bounded_cap is False

    mod.settings.melee_columns = 3
    assert (
        layout.equipped_compound_shield_requires_cap(
            mod, shield_view, shield_context
        )
        is False
    )
    mod.settings.melee_columns = 3
    mod.settings.enable_grid_layout = False

    # Nonstandard or future weapon records fail soft per card: sparse numeric
    # keys remain ordered, malformed stats are skipped, and a template lookup
    # failure leaves modifier rows empty without blocking the inventory grid.
    sparse_item = lua.eval(
        """
        {
            item_type = "WEAPON_RANGED",
            expertise = 300,
            projected_values = { 70, 71, 72, 73 },
            base_stats = {
                [2] = { name = "second", value = 0.2 },
                [4] = { name = "fourth", value = 0.4 },
                [7] = { name = "missing_definition", value = 0.7 },
                [9] = { name = "ninth", value = 0.9 }
            },
            test_weapon_base_stats = {
                second = { display_name = "loc_stats_display_damage_stat" },
                fourth = { display_name = "loc_stats_display_mobility_stat" },
                ninth = { display_name = "loc_stats_display_finesse_stat" }
            }
        }
        """
    )
    sparse_stats = layout.direct_weapon_comparing_stats(sparse_item)
    assert len(sparse_stats) == 3
    assert tuple(sparse_stats[index].name for index in range(1, 4)) == (
        "second",
        "fourth",
        "ninth",
    )
    failing_template_item = lua.eval(
        """
        {
            item_type = "WEAPON_MELEE",
            expertise = 300,
            projected_values = { 80, 80, 80, 80, 60 },
            base_stats = { { name = "damage", value = 0.8 } },
            test_weapon_template_error = true
        }
        """
    )
    failed_lookup_count = globals_.weapon_template_lookup_count
    assert layout.projected_weapon_modifier_records(mod, failing_template_item) is False
    assert layout.projected_weapon_modifier_records(mod, failing_template_item) is False
    assert globals_.weapon_template_lookup_count == failed_lookup_count + 1
    # DMF io_dofile does not cache: Cards/Blueprints load their own content
    # instance, which must share the cache that Layout.clear_runtime_caches clears.
    second_content = lua.execute(
        LAYOUT_CONTENT_PATH.read_text(encoding="utf-8"), name=str(LAYOUT_CONTENT_PATH)
    )
    assert second_content.projected_weapon_modifier_records(mod, failing_template_item) is False
    assert globals_.weapon_template_lookup_count == failed_lookup_count + 1
    layout.clear_runtime_caches()
    assert second_content.projected_weapon_modifier_records(mod, failing_template_item) is False
    assert globals_.weapon_template_lookup_count == failed_lookup_count + 2

    failing_expertise_item = lua.eval(
        """
        {
            item_type = "WEAPON_MELEE",
            test_expertise_error = true,
            base_stats = { { name = "damage", value = 0.8 } },
            test_weapon_base_stats = {
                damage = { display_name = "loc_stats_display_damage_stat" }
            }
        }
        """
    )
    failed_expertise_count = globals_.expertise_level_count
    assert layout.projected_weapon_modifier_records(mod, failing_expertise_item) is False
    assert layout.projected_weapon_modifier_records(mod, failing_expertise_item) is False
    assert globals_.expertise_level_count == failed_expertise_count + 1

    # Ammo stays compact in every managed blueprint, including views that use
    # the shared native single-column formatter (inventory, vendors, Hadron,
    # GlobalStore, and character overview).
    ammo_modifier_element = lua.eval(
        """
        {
            test_display_name = "Ammo Weapon",
            test_sub_display_name = "Mk I",
            item = {
                item_type = "WEAPON_RANGED",
                expertise = 260,
                projected_values = { 60, 80, 80, 80, 80 },
                modifier_display_names = {
                    "loc_stats_display_ammo_stat",
                    "loc_stats_display_warp_resist_stat",
                    "loc_stats_display_cleave_damage_stat",
                    "loc_stats_display_defense_stat",
                    "loc_stats_display_finesse_stat"
                }
            }
        }
        """
    )
    ammo_modifier_widget = lua.table_from(
        {"content": lua.table_from({}), "style": lua.table_from(native_modifier_styles)}
    )
    native_blueprint.init(
        None,
        ammo_modifier_widget,
        ammo_modifier_element,
        None,
        None,
        lua.table_from({}),
        None,
        native_blueprint,
    )
    assert ammo_modifier_widget.content.better_inventory_weapon_modifier_title_1 == "AMM"

    standalone_low_title_pass = blueprint_pass(
        native_blueprint, "better_inventory_weapon_modifier_title_5"
    )
    standalone_low_title_pass.change_function(
        native_modifier_widget.content,
        standalone_low_title_pass.style,
    )
    assert tuple(
        standalone_low_title_pass.style.text_color[index] for index in range(1, 5)
    ) == (204, 255, 94, 132)

    mod.settings.weapon_modifier_lowest_color_r = 12
    mod.settings.weapon_modifier_lowest_color_g = 34
    mod.settings.weapon_modifier_lowest_color_b = 56
    mod.settings.weapon_modifier_lowest_color_opacity = 50
    custom_color_native_blueprint = lua.eval("table.clone")(
        globals_.raw_test_blueprint
    )
    layout.configure_item_blueprint(mod, custom_color_native_blueprint, 596)
    custom_color_title_pass = blueprint_pass(
        custom_color_native_blueprint, "better_inventory_weapon_modifier_title_1"
    )
    custom_color_title_pass.change_function(
        lua.table_from({"better_inventory_weapon_modifier_lowest_index": 1}),
        custom_color_title_pass.style,
    )
    assert tuple(
        custom_color_title_pass.style.text_color[index] for index in range(1, 5)
    ) == (128, 12, 34, 56)
    mod.settings.weapon_modifier_lowest_color_r = 255
    mod.settings.weapon_modifier_lowest_color_g = 94
    mod.settings.weapon_modifier_lowest_color_b = 132
    mod.settings.weapon_modifier_lowest_color_opacity = 80

    # Unknown future modifier IDs receive bounded deterministic fallbacks, and
    # colliding four-character labels are disambiguated within the same weapon.
    future_modifier_element = lua.eval(
        """
        {
            test_display_name = "Future Weapon",
            test_sub_display_name = "Mk I",
            item = {
                item_type = "WEAPON_MELEE",
                expertise = 260,
                projected_values = { 60, 60, 80, 80, 80 },
                modifier_display_names = {
                    "loc_stats_display_alpha_stat",
                    "loc_stats_display_alpha2_stat",
                    "loc_stats_display_gamma_stat",
                    "loc_stats_display_delta_stat",
                    "loc_stats_display_epsilon_stat"
                }
            }
        }
        """
    )
    future_modifier_widget = lua.table_from(
        {"content": lua.table_from({}), "style": lua.table_from(native_modifier_styles)}
    )
    native_blueprint.init(
        None,
        future_modifier_widget,
        future_modifier_element,
        None,
        None,
        lua.table_from({}),
        None,
        native_blueprint,
    )
    first_future_label = (
        future_modifier_widget.content.better_inventory_weapon_modifier_title_1
    )
    tied_future_label = (
        future_modifier_widget.content.better_inventory_weapon_modifier_title_5
    )
    assert first_future_label == "ALPH"
    assert tied_future_label == "ALP2"
    assert len(first_future_label) <= 4 and len(tied_future_label) <= 4
    native_equipped_highlight = blueprint_pass(
        native_blueprint, "better_inventory_equipped_highlight"
    )
    assert native_equipped_highlight.visibility_function(
        lua.table_from({"equipped": True})
    ) is True
    native_grid = lua.table_from(
        {"_menu_settings": lua.table_from({"grid_spacing": lua.table_from([4, 4])})}
    )
    layout.configure_grid(mod, native_grid)
    assert (
        native_grid._menu_settings.grid_spacing[1],
        native_grid._menu_settings.grid_spacing[2],
    ) == (4, 4)

    # Native single-column cards must reserve a real vertical region for all
    # four default perk/blessing rows instead of laying them over the name.
    mod.settings.weapon_blessing_display_mode = "ranked_text"
    mod.settings.show_weapon_perks = True
    mod.settings.show_weapon_perk_rank_symbols = True
    native_detailed_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    native_detailed_size = layout.configure_item_blueprint(
        mod, native_detailed_blueprint, 596
    )
    assert (native_detailed_size[1], native_detailed_size[2]) == (586, 146)
    native_detailed_icon_size = blueprint_pass(
        native_detailed_blueprint, "icon"
    ).style.size
    assert (native_detailed_icon_size[1], native_detailed_icon_size[2]) == (586, 110)
    for style_id in (
        "background",
        "background_gradient",
        "button_gradient",
        "inner_shadow",
        "inner_highlight",
        "item_level",
        "rarity_tag",
    ):
        assert blueprint_pass(native_detailed_blueprint, style_id).style.size[2] == 146
    native_first_perk = blueprint_pass(
        native_detailed_blueprint, "better_inventory_weapon_perk_1"
    ).style
    assert native_detailed_size[2] + native_first_perk.offset[2] >= 60

    # The native weapon-name control grows card geometry by the same delta, so
    # larger names never consume the perk/blessing rows below them.
    mod.settings.single_column_weapon_name_font_size = 22
    large_name_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    large_name_size = layout.configure_item_blueprint(mod, large_name_blueprint, 596)
    assert (large_name_size[1], large_name_size[2]) == (586, 148)
    assert blueprint_pass(large_name_blueprint, "display_name").style.font_size == 22
    mod.settings.single_column_weapon_name_font_size = 20

    # In native mode BetterInventory keeps only Quick Look Card's five modifier
    # stats, then renders its own perks, blessings and primary item power.
    qlc_native_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    qlc_native_pass = lua.table_from(
        {
            "style_id": "qlc_stats_title_1",
            "style": lua.table_from({}),
            # Models Quick Look Card being installed while its own modifier
            # toggle (or the whole mod) is disabled.
            "visibility_function": lua.eval("function() return false end"),
        }
    )
    qlc_native_blueprint.pass_template[len(qlc_native_blueprint.pass_template) + 1] = (
        qlc_native_pass
    )
    for hidden_style_id in (
        "qlc_baseLevel",
        "qlc_trait_level_1",
        "qlc_weapon_perk_title_1",
    ):
        qlc_native_blueprint.pass_template[
            len(qlc_native_blueprint.pass_template) + 1
        ] = lua.table_from(
            {
                "style_id": hidden_style_id,
                "style": lua.table_from({}),
                "visibility_function": lua.eval("function() return true end"),
            }
        )
    qlc_native_size = layout.configure_item_blueprint(mod, qlc_native_blueprint, 596)
    assert (qlc_native_size[1], qlc_native_size[2]) == (586, 146)
    qlc_stat_style = blueprint_pass(
        qlc_native_blueprint, "qlc_stats_title_1"
    ).style
    qlc_value_style = blueprint_pass(
        qlc_native_blueprint, "better_inventory_weapon_modifier_value_1"
    ).style
    assert blueprint_pass(
        qlc_native_blueprint, "qlc_stats_title_1"
    ).visibility_function() is False
    assert blueprint_pass(
        qlc_native_blueprint, "qlc_stats_title_1"
    ).visibility_function(
        lua.table_from({"better_inventory_weapon_modifier_title_1": "DMG"})
    ) is True
    assert (
        blueprint_pass(qlc_native_blueprint, "qlc_stats_title_1").value_id
        == "better_inventory_weapon_modifier_title_1"
    )
    assert not any(
        qlc_native_blueprint.pass_template[index].style_id
        == "better_inventory_weapon_modifier_title_1"
        for index in range(1, len(qlc_native_blueprint.pass_template) + 1)
    )
    assert (qlc_stat_style.offset[1], qlc_stat_style.offset[2]) == (277, 102)
    assert (qlc_stat_style.size[1], qlc_stat_style.size[2]) == (42, 17)
    assert qlc_value_style.offset[1] - qlc_stat_style.offset[1] >= qlc_stat_style.size[1] + 1
    for index in range(1, 6):
        title_style = (
            qlc_stat_style
            if index == 1
            else blueprint_pass(
                qlc_native_blueprint,
                f"better_inventory_weapon_modifier_title_{index}",
            ).style
        )
        value_style = blueprint_pass(
            qlc_native_blueprint,
            f"better_inventory_weapon_modifier_value_{index}",
        ).style
        assert value_style.offset[1] - title_style.offset[1] >= title_style.size[1] + 1

    mod.settings.quick_look_card_single_column_label_value_gap = 0
    tight_gap_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, tight_gap_blueprint, 596)
    tight_title_style = blueprint_pass(
        tight_gap_blueprint, "better_inventory_weapon_modifier_title_2"
    ).style
    tight_value_style = blueprint_pass(
        tight_gap_blueprint, "better_inventory_weapon_modifier_value_2"
    ).style
    assert tight_value_style.offset[1] - tight_title_style.offset[1] == tight_title_style.size[1]
    mod.settings.quick_look_card_single_column_label_value_gap = 1
    assert qlc_stat_style.font_size == 14
    assert qlc_stat_style.vertical_alignment == "top"
    assert qlc_stat_style.drop_shadow is True
    for hidden_style_id in (
        "qlc_baseLevel",
        "qlc_trait_level_1",
        "qlc_weapon_perk_title_1",
    ):
        assert blueprint_pass(
            qlc_native_blueprint, hidden_style_id
        ).visibility_function() is False
    assert blueprint_pass(
        qlc_native_blueprint, "better_inventory_weapon_perk_1"
    ) is not None
    assert blueprint_pass(
        qlc_native_blueprint, "better_inventory_blessing_text_1"
    ) is not None
    qlc_perk_style = blueprint_pass(
        qlc_native_blueprint, "better_inventory_weapon_perk_1"
    ).style
    qlc_blessing_style = blueprint_pass(
        qlc_native_blueprint, "better_inventory_blessing_text_1"
    ).style
    assert qlc_perk_style.offset[1] + qlc_perk_style.size[1] == 260
    assert qlc_blessing_style.offset[1] + qlc_blessing_style.size[1] == 138
    assert blueprint_pass(
        qlc_native_blueprint, "better_inventory_blessing_1"
    ).style.offset[1] == 146
    assert blueprint_pass(
        qlc_native_blueprint, "better_inventory_blessing_2"
    ).style.offset[1] == 183

    # Position percentages operate over the stat block's available travel area;
    # 0/100 therefore anchor it to the left/bottom edges at any card height.
    mod.settings.quick_look_card_single_column_font_size = 16
    mod.settings.quick_look_card_single_column_horizontal_position = 0
    mod.settings.quick_look_card_single_column_vertical_position = 100
    qlc_moved_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    qlc_moved_blueprint.pass_template[len(qlc_moved_blueprint.pass_template) + 1] = (
        lua.eval("table.clone")(qlc_native_pass)
    )
    layout.configure_item_blueprint(mod, qlc_moved_blueprint, 596)
    qlc_moved_style = blueprint_pass(qlc_moved_blueprint, "qlc_stats_title_1").style
    assert (qlc_moved_style.offset[1], qlc_moved_style.offset[2]) == (0, 106)
    assert (qlc_moved_style.size[1], qlc_moved_style.size[2]) == (48, 19)
    assert qlc_moved_style.font_size == 16
    mod.settings.quick_look_card_single_column_font_size = 14
    mod.settings.quick_look_card_single_column_horizontal_position = 79
    mod.settings.quick_look_card_single_column_vertical_position = 93

    # Disabling native integration restores Quick Look Card's own compact card
    # instead of applying BetterInventory's detail rows over it.
    mod.settings.enable_quick_look_card_single_column_integration = False
    qlc_unmanaged_native_blueprint = lua.eval("table.clone")(
        globals_.raw_test_blueprint
    )
    qlc_unmanaged_native_blueprint.pass_template[
        len(qlc_unmanaged_native_blueprint.pass_template) + 1
    ] = lua.eval("table.clone")(qlc_native_pass)
    qlc_unmanaged_native_size = layout.configure_item_blueprint(
        mod, qlc_unmanaged_native_blueprint, 596
    )
    assert (qlc_unmanaged_native_size[1], qlc_unmanaged_native_size[2]) == (586, 110)
    assert blueprint_pass(
        qlc_unmanaged_native_blueprint, "qlc_stats_title_1"
    ).visibility_function() is False
    assert not any(
        qlc_unmanaged_native_blueprint.pass_template[index].style_id
        == "better_inventory_weapon_perk_1"
        for index in range(
            1, len(qlc_unmanaged_native_blueprint.pass_template) + 1
        )
    )
    standalone_disabled_native_blueprint = lua.eval("table.clone")(
        globals_.raw_test_blueprint
    )
    layout.configure_item_blueprint(mod, standalone_disabled_native_blueprint, 596)
    assert not any(
        standalone_disabled_native_blueprint.pass_template[index].style_id
        == "better_inventory_weapon_modifier_title_1"
        for index in range(
            1, len(standalone_disabled_native_blueprint.pass_template) + 1
        )
    )
    mod.settings.enable_quick_look_card_single_column_integration = True

    mod.settings.weapon_blessing_display_mode = "icons"
    mod.settings.show_weapon_perks = False
    mod.settings.show_weapon_perk_rank_symbols = False
    mod.settings.enable_grid_layout = True

    standalone_grid_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, standalone_grid_blueprint, 596)
    standalone_dump_pass = blueprint_pass(
        standalone_grid_blueprint, "better_inventory_quick_look_card_dump_stat"
    )
    standalone_dump_content = lua.eval(
        """
        {
            element = {
                item = {
                    item_type = "WEAPON_MELEE",
                    expertise = 260,
                    projected_values = { 80, 60, 80, 80, 80 }
                }
            }
        }
        """
    )
    assert standalone_dump_pass.visibility_function(standalone_dump_content) is True
    assert (
        standalone_dump_content.better_inventory_quick_look_card_dump_stat
        == "WRES 60"
    )

    qlc_grid_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    qlc_grid_blueprint.pass_template[len(qlc_grid_blueprint.pass_template) + 1] = (
        lua.eval("table.clone")(qlc_native_pass)
    )
    layout.configure_item_blueprint(mod, qlc_grid_blueprint, 596)
    assert blueprint_pass(
        qlc_grid_blueprint, "qlc_stats_title_1"
    ).visibility_function() is False
    qlc_dump_pass = blueprint_pass(
        qlc_grid_blueprint, "better_inventory_quick_look_card_dump_stat"
    )
    assert qlc_dump_pass is not None
    assert qlc_dump_pass.style.font_size == 13
    assert qlc_dump_pass.style.horizontal_alignment == "right"
    assert qlc_dump_pass.style.vertical_alignment == "bottom"
    assert (qlc_dump_pass.style.offset[1], qlc_dump_pass.style.offset[2]) == (
        -8,
        -26,
    )
    assert tuple(qlc_dump_pass.style.text_color[index] for index in range(1, 5)) == (
        204,
        255,
        94,
        132,
    )

    mod.settings.weapon_modifier_lowest_color_r = 12
    mod.settings.weapon_modifier_lowest_color_g = 34
    mod.settings.weapon_modifier_lowest_color_b = 56
    mod.settings.weapon_modifier_lowest_color_opacity = 50
    custom_color_grid_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, custom_color_grid_blueprint, 596)
    custom_color_dump_pass = blueprint_pass(
        custom_color_grid_blueprint, "better_inventory_quick_look_card_dump_stat"
    )
    assert tuple(
        custom_color_dump_pass.style.text_color[index] for index in range(1, 5)
    ) == (128, 12, 34, 56)
    mod.settings.weapon_modifier_lowest_color_r = 255
    mod.settings.weapon_modifier_lowest_color_g = 94
    mod.settings.weapon_modifier_lowest_color_b = 132
    mod.settings.weapon_modifier_lowest_color_opacity = 80

    mod.settings.quick_look_card_grid_bottom_padding = 32
    qlc_lower_padding_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    qlc_lower_padding_blueprint.pass_template[
        len(qlc_lower_padding_blueprint.pass_template) + 1
    ] = lua.eval("table.clone")(qlc_native_pass)
    layout.configure_item_blueprint(mod, qlc_lower_padding_blueprint, 596)
    assert blueprint_pass(
        qlc_lower_padding_blueprint, "better_inventory_quick_look_card_dump_stat"
    ).style.offset[2] == -32
    mod.settings.quick_look_card_grid_bottom_padding = 26

    qlc_dump_content = lua.eval(
        """
        {
            element = {
                item = {
                    item_type = "WEAPON_MELEE",
                    expertise = 260,
                    projected_values = { 80, 60, 80, 80, 80 }
                }
            },
            qlc_stats_title_1 = "DMG",
            qlc_stats_value_1 = "21+",
            qlc_stats_title_2 = "FIN",
            qlc_stats_value_2 = "0+",
            qlc_stats_title_3 = "CLVD",
            qlc_stats_value_3 = "32+",
            qlc_stats_title_4 = "DEF",
            qlc_stats_value_4 = "19+",
            qlc_stats_title_5 = "WRES",
            qlc_stats_value_5 = "11+"
        }
        """
    )
    projected_calls = globals_.preview_stats_change_count
    assert qlc_dump_pass.visibility_function(qlc_dump_content) is True
    assert qlc_dump_content.better_inventory_quick_look_card_dump_stat == "WRES 60"
    assert globals_.preview_stats_change_count == projected_calls + 1
    assert qlc_dump_pass.visibility_function(qlc_dump_content) is True
    assert globals_.preview_stats_change_count == projected_calls + 1

    # Unexpected future item-type failures are contained by the draw-time
    # visibility boundary and remembered by the widget instead of retried on
    # every frame.
    qlc_error_content = lua.eval(
        """
        {
            element = { item = { item_type = "TEST_WEAPON_ERROR" } },
            qlc_stats_title_1 = "DMG",
            qlc_stats_value_1 = "60"
        }
        """
    )
    weapon_error_calls = globals_.is_weapon_error_count
    assert qlc_dump_pass.visibility_function(qlc_error_content) is False
    assert qlc_error_content.better_inventory_quick_look_card_dump_stat == ""
    assert qlc_dump_pass.visibility_function(qlc_error_content) is False
    assert globals_.is_weapon_error_count == weapon_error_calls + 1

    # Quick Look Card may provide raw English titles. Its AMMO title must pass
    # through the same shared compaction before BetterInventory renders it.
    qlc_ammo_content = lua.eval(
        """
        {
            element = {
                item = {
                    item_type = "WEAPON_RANGED",
                    expertise = 260,
                    projected_values = { 50, 80, 80, 80, 80 },
                    modifier_display_names = {
                        "loc_stats_display_ammo_stat",
                        "loc_stats_display_warp_resist_stat",
                        "loc_stats_display_cleave_damage_stat",
                        "loc_stats_display_defense_stat",
                        "loc_stats_display_finesse_stat"
                    }
                }
            },
            qlc_stats_title_1 = "AMMO",
            qlc_stats_value_1 = "50",
            qlc_stats_title_2 = "WRES",
            qlc_stats_value_2 = "80",
            qlc_stats_title_3 = "CLVD",
            qlc_stats_value_3 = "80",
            qlc_stats_title_4 = "DEF",
            qlc_stats_value_4 = "80",
            qlc_stats_title_5 = "FIN",
            qlc_stats_value_5 = "80"
        }
        """
    )
    assert qlc_dump_pass.visibility_function(qlc_ammo_content) is True
    assert qlc_ammo_content.better_inventory_quick_look_card_dump_stat == "AMM 50"

    qlc_equal_content = lua.eval(
        """
        {
            element = {
                item = {
                    item_type = "WEAPON_RANGED",
                    expertise = 320,
                    projected_values = { 80, 80, 80, 80, 80 }
                }
            },
            qlc_stats_title_1 = "DMG", qlc_stats_value_1 = "80",
            qlc_stats_title_2 = "FIN", qlc_stats_value_2 = "80",
            qlc_stats_title_3 = "CLVD", qlc_stats_value_3 = "80",
            qlc_stats_title_4 = "DEF", qlc_stats_value_4 = "80",
            qlc_stats_title_5 = "WRES", qlc_stats_value_5 = "80"
        }
        """
    )
    assert qlc_dump_pass.visibility_function(qlc_equal_content) is False
    assert qlc_equal_content.better_inventory_quick_look_card_dump_stat == ""

    mod.settings.quick_look_card_grid_stat_position = "name_right"
    mod.settings.quick_look_card_grid_font_size = 14
    qlc_name_right_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    qlc_name_right_blueprint.pass_template[
        len(qlc_name_right_blueprint.pass_template) + 1
    ] = lua.eval("table.clone")(qlc_native_pass)
    layout.configure_item_blueprint(mod, qlc_name_right_blueprint, 596)
    qlc_name_right_pass = blueprint_pass(
        qlc_name_right_blueprint, "better_inventory_quick_look_card_dump_stat"
    )
    assert qlc_name_right_pass.style.horizontal_alignment == "right"
    assert qlc_name_right_pass.style.vertical_alignment == "top"
    assert qlc_name_right_pass.style.offset[1] == -36
    assert qlc_name_right_pass.style.font_size == 14
    assert qlc_name_right_pass.visibility_function(qlc_dump_content) is True
    assert qlc_dump_content.better_inventory_quick_look_card_dump_stat == "(WRES 60)"

    mod.settings.quick_look_card_grid_stat_position = "name_left"
    qlc_name_left_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    qlc_name_left_blueprint.pass_template[
        len(qlc_name_left_blueprint.pass_template) + 1
    ] = lua.eval("table.clone")(qlc_native_pass)
    layout.configure_item_blueprint(mod, qlc_name_left_blueprint, 596)
    qlc_name_left_pass = blueprint_pass(
        qlc_name_left_blueprint, "better_inventory_quick_look_card_dump_stat"
    )
    assert qlc_name_left_pass.style.horizontal_alignment == "left"
    assert qlc_name_left_pass.style.offset[1] == 12
    assert blueprint_pass(qlc_name_left_blueprint, "display_name").style.offset[1] > 12

    # Name-side modes fall back above the power when four/five-column cards
    # cannot retain the minimum readable weapon-name width.
    mod.settings.columns = 5
    qlc_narrow_name_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    qlc_narrow_name_blueprint.pass_template[
        len(qlc_narrow_name_blueprint.pass_template) + 1
    ] = lua.eval("table.clone")(qlc_native_pass)
    layout.configure_item_blueprint(mod, qlc_narrow_name_blueprint, 596)
    qlc_narrow_name_pass = blueprint_pass(
        qlc_narrow_name_blueprint, "better_inventory_quick_look_card_dump_stat"
    )
    assert qlc_narrow_name_pass.style.horizontal_alignment == "right"
    assert qlc_narrow_name_pass.style.vertical_alignment == "bottom"
    assert (qlc_narrow_name_pass.style.offset[1], qlc_narrow_name_pass.style.offset[2]) == (
        -8,
        -26,
    )
    assert blueprint_pass(qlc_narrow_name_blueprint, "display_name").style.offset[1] == 12
    mod.settings.columns = 3

    mod.settings.enable_quick_look_card_grid_integration = False
    qlc_disabled_grid_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    qlc_disabled_grid_blueprint.pass_template[
        len(qlc_disabled_grid_blueprint.pass_template) + 1
    ] = lua.eval("table.clone")(qlc_native_pass)
    layout.configure_item_blueprint(mod, qlc_disabled_grid_blueprint, 596)
    assert not any(
        qlc_disabled_grid_blueprint.pass_template[index].style_id
        == "better_inventory_quick_look_card_dump_stat"
        for index in range(1, len(qlc_disabled_grid_blueprint.pass_template) + 1)
    )
    assert blueprint_pass(
        qlc_disabled_grid_blueprint, "qlc_stats_title_1"
    ).visibility_function() is False
    mod.settings.enable_quick_look_card_grid_integration = True
    mod.settings.quick_look_card_grid_stat_position = "above_power"
    mod.settings.quick_look_card_grid_font_size = 13

    assert layout.is_enabled_for_view(mod, lua.table_from({"_selected_slot": lua.table_from({"name": "slot_primary"})}))
    assert not layout.is_enabled_for_view(mod, lua.table_from({"_selected_slot": lua.table_from({"name": "slot_secondary"})}))
    assert layout.is_enabled_for_view(mod, lua.table_from({"_selected_slot": lua.table_from({"name": "slot_attachment_2"})}))
    assert not layout.is_enabled_for_view(mod, lua.table_from({"_selected_slot": lua.table_from({"name": "slot_gear_head"})}))

    layout.configure_item_blueprint(mod, blueprint, 640)

    assert (blueprint.size[1], blueprint.size[2]) == (206, 110)
    assert lua.eval("test_blueprint.load_icon == sentinel_load")
    assert lua.eval("test_blueprint.unload_icon == sentinel_unload")
    assert lua.eval("test_blueprint.destroy == sentinel_destroy")
    assert lua.eval("test_blueprint.update_item_icon_priority == sentinel_priority")
    assert not lua.eval("test_blueprint.update == sentinel_update")

    icon_pass = blueprint.pass_template[1]
    assert (icon_pass.style.size[1], icon_pass.style.size[2]) == (206, 110)
    assert tuple(icon_pass.style.color[index] for index in range(1, 5)) == (255, 191, 191, 191)

    rarity_name_pass = blueprint.pass_template[5]
    assert rarity_name_pass.visibility_function() is False

    pattern_name_pass = blueprint.pass_template[4]
    weapon_content = lua.table_from(
        {
            "element": lua.table_from(
                {"item": lua.table_from({"item_type": "WEAPON_MELEE"})}
            )
        }
    )
    curio_content = lua.table_from(
        {
            "element": lua.table_from(
                {"item": lua.table_from({"item_type": "GADGET"})}
            )
        }
    )
    assert pattern_name_pass.visibility_function(weapon_content) is False
    assert pattern_name_pass.visibility_function(curio_content) is False

    favorite_pass = blueprint_pass(blueprint, "favorite_icon")
    assert favorite_pass.style.horizontal_alignment == "right"
    assert favorite_pass.style.vertical_alignment == "top"
    assert (favorite_pass.style.offset[1], favorite_pass.style.offset[2]) == (-8, 7)
    assert favorite_pass.style.word_wrap is False

    myfavorites_hotspot = blueprint_pass(blueprint, "myfav_hotspot")
    assert myfavorites_hotspot.style.horizontal_alignment == "right"
    assert myfavorites_hotspot.style.vertical_alignment == "top"
    assert tuple(myfavorites_hotspot.style.offset[index] for index in range(1, 4)) == (-8, 7, 17)
    assert tuple(myfavorites_hotspot.style.size[index] for index in range(1, 3)) == (30, 28)
    myfavorites_extra_icon = blueprint_pass(blueprint, "myfav_extra_icon")
    assert tuple(myfavorites_extra_icon.style.offset[index] for index in range(1, 4)) == (0, 0, 20)

    myfavorites_content = lua.table_from({"favorite": True})
    assert favorite_pass.visibility_function(myfavorites_content, favorite_pass.style) is True
    assert myfavorites_content.favorite_icon == favorite_pass.value
    assert tuple(favorite_pass.style.text_color[index] for index in range(1, 5)) == (255, 50, 245, 50)

    mod.settings.myfavorites_show_favorite_letter = True
    letter_favorite_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, letter_favorite_blueprint, 640)
    letter_favorite_pass = blueprint_pass(letter_favorite_blueprint, "favorite_icon")
    letter_favorite_content = lua.table_from({"favorite": True})
    assert letter_favorite_pass.visibility_function(
        letter_favorite_content, letter_favorite_pass.style
    ) is True
    assert letter_favorite_content.favorite_icon.endswith("\nF")
    assert letter_favorite_pass.style.size[2] == 48
    assert blueprint_pass(
        letter_favorite_blueprint, "myfav_hotspot"
    ).style.size[2] == 48
    mod.settings.myfavorites_show_favorite_letter = False

    # Enhanced Character Selection can expose item blueprints before their
    # favorite pass receives an explicit size. With compact markers disabled,
    # preserve MyFavorites' own hotspot dimensions instead of indexing nil.
    mod.settings.compact_favorite_marker = False
    sizeless_favorite_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    assert blueprint_pass(sizeless_favorite_blueprint, "favorite_icon").style.size is None
    layout.configure_item_blueprint(mod, sizeless_favorite_blueprint, 640)
    sizeless_myfavorites_hotspot = blueprint_pass(
        sizeless_favorite_blueprint, "myfav_hotspot"
    )
    assert tuple(
        sizeless_myfavorites_hotspot.style.size[index] for index in range(1, 3)
    ) == (120, 24)
    assert tuple(
        sizeless_myfavorites_hotspot.style.offset[index] for index in range(1, 4)
    ) == (-8, 7, 17)
    mod.settings.compact_favorite_marker = True

    runtime_myfavorites_hotspot_style = lua.eval("table.clone")(
        myfavorites_hotspot.style
    )
    equipped_content = lua.table_from(
        {
            "equipped": True,
            "better_inventory_myfavorites_hotspot_style": runtime_myfavorites_hotspot_style,
        }
    )
    favorite_pass.change_function(equipped_content, favorite_pass.style, None, 0)
    assert favorite_pass.style.offset[2] == 33
    assert myfavorites_hotspot.style.offset[2] == 7
    assert runtime_myfavorites_hotspot_style.offset[2] == 33
    assert myfavorites_hotspot.style.offset[2] == 7

    # Equipped Icon+ extends the equipped-icon visibility pass for items in
    # inactive loadouts. BetterInventory must honor that result when placing
    # the favorite marker, while leaving normal unequipped cards unchanged.
    equipped_icon_pass = blueprint_pass(blueprint, "equipped_icon")
    equipped_icon_pass.visibility_function = lua.eval(
        "function(content) return content and content.inactive_loadout_equipped == true end"
    )
    inactive_equipped_content = lua.table_from(
        {
            "equipped": False,
            "inactive_loadout_equipped": True,
            "better_inventory_equipped_icon_visible": True,
            "better_inventory_myfavorites_hotspot_style": runtime_myfavorites_hotspot_style,
        }
    )
    favorite_pass.change_function(
        inactive_equipped_content,
        favorite_pass.style,
        None,
        0,
    )
    assert favorite_pass.style.offset[2] == 33
    assert runtime_myfavorites_hotspot_style.offset[2] == 33
    inactive_unequipped_content = lua.table_from(
        {
            "equipped": False,
            "inactive_loadout_equipped": False,
            "better_inventory_equipped_icon_visible": False,
            "better_inventory_myfavorites_hotspot_style": runtime_myfavorites_hotspot_style,
        }
    )
    favorite_pass.change_function(
        inactive_unequipped_content,
        favorite_pass.style,
        None,
        0,
    )
    assert favorite_pass.style.offset[2] == 7
    assert runtime_myfavorites_hotspot_style.offset[2] == 7

    # A compatibility callback must fail closed if a third-party pass throws
    # (or if Darktide invokes the change callback without item content).
    equipped_icon_pass.visibility_function = lua.eval(
        "function(content) error('simulated Equipped Icon+ failure') end"
    )
    favorite_pass.change_function(None, favorite_pass.style, None, 0)
    assert favorite_pass.style.offset[2] == 7
    assert runtime_myfavorites_hotspot_style.offset[2] == 7

    equipped_highlight = blueprint_pass(
        blueprint, "better_inventory_equipped_highlight"
    )
    assert equipped_highlight.value == "content/ui/materials/frames/dropshadow_medium"
    assert (
        equipped_highlight.style.size[1],
        equipped_highlight.style.size[2],
    ) == (206, 110)
    assert (
        equipped_highlight.style.size_addition[1],
        equipped_highlight.style.size_addition[2],
    ) == (16, 16)
    assert tuple(equipped_highlight.style.color[index] for index in range(1, 5)) == (
        255,
        255,
        255,
        255,
    )
    assert equipped_highlight.visibility_function(
        lua.table_from({"equipped": True})
    ) is True
    assert equipped_highlight.visibility_function(
        lua.table_from({"equipped": False})
    ) is False

    mod.settings.equipped_highlight_glow_intensity = 40
    dim_glow_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, dim_glow_blueprint, 640)
    assert tuple(
        blueprint_pass(
            dim_glow_blueprint, "better_inventory_equipped_highlight"
        ).style.color[index]
        for index in range(1, 5)
    ) == (102, 255, 255, 255)
    mod.settings.equipped_highlight_glow_intensity = 100

    mod.settings.highlight_equipped_items = "animated_dashes"
    mod.settings.equipped_highlight_color_r = 250
    mod.settings.equipped_highlight_color_g = 189
    mod.settings.equipped_highlight_color_b = 73
    # Active setting changes rebuild view composition. Existing blueprints keep
    # their captured hot-path value; rebuilt blueprints see the new setting.
    assert equipped_highlight.visibility_function(
        lua.table_from({"equipped": True})
    ) is True
    dashed_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, dashed_blueprint, 640)
    dashed_highlight = blueprint_pass(
        dashed_blueprint, "better_inventory_equipped_highlight"
    )
    assert dashed_highlight.value == (
        "content/ui/materials/frames/frame_tile_2px"
    )
    assert tuple(
        dashed_highlight.style.size_addition[index] for index in range(1, 3)
    ) == (4, 4)
    assert tuple(dashed_highlight.style.color[index] for index in range(1, 5)) == (
        255,
        250,
        189,
        73,
    )
    assert dashed_highlight.style.offset[3] == 8
    assert dashed_highlight.change_function is None
    assert dashed_highlight.visibility_function(
        lua.table_from({"equipped": True})
    ) is True
    dashed_passes = blueprint_passes_with_prefix(
        dashed_blueprint, "better_inventory_equipped_highlight"
    )
    assert len(dashed_passes) == 2
    assert tuple(
        dashed_passes[1].style.size_addition[index] for index in range(1, 3)
    ) == (6, 6)
    assert all(
        candidate.value == "content/ui/materials/frames/frame_tile_2px"
        and candidate.change_function is None
        for candidate in dashed_passes
    )

    mod.settings.highlight_equipped_items = "pulsing_dashes"
    pulsing_equipped_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, pulsing_equipped_blueprint, 640)
    pulsing_equipped_passes = blueprint_passes_with_prefix(
        pulsing_equipped_blueprint, "better_inventory_equipped_highlight"
    )
    assert len(pulsing_equipped_passes) == 2
    assert all(candidate.change_function is not None for candidate in pulsing_equipped_passes)

    # Darktide can expose engine globals through the environment metatable.
    # A raw _G lookup therefore misses Application and leaves alpha at 15%.
    cards_source = LAYOUT_CARDS_PATH.read_text(encoding="utf-8")
    animation_source = cards_source.split("local PULSING_DASH_ANGULAR_SPEED", 1)[1].split(
        "local function clear_highlight_passes", 1
    )[0]
    metatable_lua = LuaRuntime(unpack_returned_tuples=True)
    metatable_lua.execute(
        """
        test_application_time = 2
        local engine_application = {
            time_since_launch = function()
                return test_application_time
            end,
        }
        setmetatable(_G, {
            __index = function(_, key)
                if key == "Application" then
                    return engine_application
                end
            end,
        })
        """
    )
    assert metatable_lua.eval('rawget(_G, "Application")') is None
    metatable_animation = metatable_lua.execute(
        "local PULSING_DASH_ANGULAR_SPEED" + animation_source
        + "\nreturn { update = update_highlight_animation, apply = apply_pulsing_dash_alpha }"
    )
    metatable_style = metatable_lua.table_from(
        {"color": metatable_lua.table_from([38, 105, 210, 120])}
    )
    metatable_mod = metatable_lua.table()
    metatable_animation.update(metatable_mod)
    metatable_animation.apply(metatable_mod, metatable_style)
    assert metatable_style.color[1] == 255

    equipped_content = lua.table_from({"equipped": True})
    # Existing card callbacks must read persistent mod-owned state. This models
    # a module hot reload where a newly loaded updater changes the shared alpha
    # while widgets still own callbacks created by the previous module load.
    mod._better_inventory_pulsing_dash_alpha = 201
    pulsing_equipped_passes[0].change_function(
        equipped_content, pulsing_equipped_passes[0].style
    )
    assert pulsing_equipped_passes[0].style.color[1] == 201
    globals_.test_application_time = 0
    layout.update_highlight_animation(mod)
    equipped_clock_calls = globals_.test_application_time_calls
    for candidate in pulsing_equipped_passes:
        candidate.change_function(equipped_content, candidate.style)
        assert candidate.style.color[1] == 38
    assert globals_.test_application_time_calls == equipped_clock_calls
    globals_.test_application_time = 1
    layout.update_highlight_animation(mod)
    pulsing_equipped_passes[0].change_function(
        equipped_content, pulsing_equipped_passes[0].style
    )
    assert pulsing_equipped_passes[0].style.color[1] in (146, 147)
    globals_.test_application_time = 2
    layout.update_highlight_animation(mod)
    for candidate in pulsing_equipped_passes:
        candidate.change_function(equipped_content, candidate.style)
        assert candidate.style.color[1] == 255
    globals_.test_application_time = 4
    layout.update_highlight_animation(mod)
    pulsing_equipped_passes[0].change_function(
        equipped_content, pulsing_equipped_passes[0].style
    )
    assert pulsing_equipped_passes[0].style.color[1] == 38
    mod.settings.highlight_equipped_items = "animated_dashes"

    mod.settings.equipped_highlight_animated_border_width = 5
    thick_dashed_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, thick_dashed_blueprint, 640)
    thick_dashed_passes = blueprint_passes_with_prefix(
        thick_dashed_blueprint, "better_inventory_equipped_highlight"
    )
    assert len(thick_dashed_passes) == 5
    assert tuple(
        thick_dashed_passes[-1].style.size_addition[index]
        for index in range(1, 3)
    ) == (12, 12)
    mod.settings.equipped_highlight_animated_border_width = 2

    mod.settings.highlight_equipped_items = "solid_border"
    solid_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, solid_blueprint, 640)
    solid_highlight = blueprint_pass(
        solid_blueprint, "better_inventory_equipped_highlight"
    )
    assert solid_highlight.value == "content/ui/materials/frames/frame_tile_2px"
    assert solid_highlight.change_function is None

    mod.settings.equipped_highlight_solid_border_width = 1
    thin_solid_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, thin_solid_blueprint, 640)
    thin_solid_passes = blueprint_passes_with_prefix(
        thin_solid_blueprint, "better_inventory_equipped_highlight"
    )
    assert len(thin_solid_passes) == 1
    assert thin_solid_passes[0].value == "content/ui/materials/frames/frame_tile_2px"

    mod.settings.equipped_highlight_solid_border_width = 5
    thick_solid_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, thick_solid_blueprint, 640)
    thick_solid_passes = blueprint_passes_with_prefix(
        thick_solid_blueprint, "better_inventory_equipped_highlight"
    )
    assert len(thick_solid_passes) == 4
    assert all(
        candidate.value == "content/ui/materials/frames/frame_tile_2px"
        and candidate.change_function is None
        for candidate in thick_solid_passes
    )
    assert tuple(
        thick_solid_passes[-1].style.size_addition[index]
        for index in range(1, 3)
    ) == (10, 10)

    # Chained integrations may present the same blueprint again. Recomposition
    # replaces this mod's bounded passes instead of accumulating retained layers.
    mod.settings.equipped_highlight_solid_border_width = 1
    layout.configure_item_blueprint(mod, thick_solid_blueprint, 640)
    recomposed_highlight_passes = blueprint_passes_with_prefix(
        thick_solid_blueprint, "better_inventory_equipped_highlight"
    )
    assert len(recomposed_highlight_passes) == 1
    assert recomposed_highlight_passes[0].value == (
        "content/ui/materials/frames/frame_tile_2px"
    )
    mod.settings.equipped_highlight_solid_border_width = 2

    mod.settings.highlight_equipped_items = "off"
    highlight_disabled_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, highlight_disabled_blueprint, 640)
    assert blueprint_passes_with_prefix(
        highlight_disabled_blueprint, "better_inventory_equipped_highlight"
    ) == []

    # Retired checkbox values remain safe during migration/hot reload.
    mod.settings.highlight_equipped_items = True
    legacy_enabled_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, legacy_enabled_blueprint, 640)
    assert blueprint_pass(
        legacy_enabled_blueprint, "better_inventory_equipped_highlight"
    ).value == "content/ui/materials/frames/frame_tile_2px"
    mod.settings.highlight_equipped_items = False
    legacy_disabled_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, legacy_disabled_blueprint, 640)
    assert blueprint_passes_with_prefix(
        legacy_disabled_blueprint, "better_inventory_equipped_highlight"
    ) == []
    mod.settings.highlight_equipped_items = "soft_glow"

    new_item_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, new_item_blueprint, 640)
    new_item_highlights = blueprint_passes_with_prefix(
        new_item_blueprint, "better_inventory_new_item_highlight"
    )
    assert len(new_item_highlights) == 3
    assert all(
        candidate.value == "content/ui/materials/frames/frame_tile_2px"
        for candidate in new_item_highlights
    )
    assert tuple(
        new_item_highlights[-1].style.size_addition[index]
        for index in range(1, 3)
    ) == (8, 8)
    assert tuple(
        new_item_highlights[0].style.color[index] for index in range(1, 5)
    ) == (255, 250, 189, 73)

    # Unset colour channels fall back to the data.lua green, not the gold
    # copied from the equipped highlight.
    for channel in "rgb":
        setattr(mod.settings, f"new_item_highlight_color_{channel}", None)
    default_color_new_item_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, default_color_new_item_blueprint, 640)
    assert tuple(
        blueprint_passes_with_prefix(
            default_color_new_item_blueprint, "better_inventory_new_item_highlight"
        )[0].style.color[index]
        for index in range(1, 5)
    ) == (255, 105, 210, 120)
    mod.settings.new_item_highlight_color_r = 250
    mod.settings.new_item_highlight_color_g = 189
    mod.settings.new_item_highlight_color_b = 73
    native_new_item_pass = blueprint_pass_by_value(
        new_item_blueprint, "content/ui/materials/symbols/new_item_indicator"
    )
    assert native_new_item_pass.visibility_function(lua.table_from({})) is False
    assert native_new_item_pass.change_function is None

    globals_.new_item_acknowledgements = 0
    globals_.last_acknowledged_gear_id = None
    remove_new_marker_callback = lua.eval(
        """
        function(item)
            new_item_acknowledgements = new_item_acknowledgements + 1
            last_acknowledged_gear_id = item.gear_id
        end
        """
    )
    new_item_element = lua.table_from(
        {
            "new_item_marker": True,
            "item": lua.table_from({"gear_id": "new-weapon"}),
            "remove_new_marker_callback": remove_new_marker_callback,
        }
    )
    new_item_content = lua.table_from(
        {
            "element": new_item_element,
            "hotspot": lua.table_from({"is_hover": True, "is_selected": False}),
        }
    )
    assert new_item_highlights[0].visibility_function(new_item_content) is True
    new_item_highlights[0].change_function(new_item_content, new_item_highlights[0].style)
    assert new_item_element.new_item_marker is True
    assert globals_.new_item_acknowledgements == 0
    new_item_content.hotspot.is_selected = True
    new_item_highlights[0].change_function(new_item_content, new_item_highlights[0].style)
    assert new_item_element.new_item_marker is None
    assert globals_.new_item_acknowledgements == 1
    assert globals_.last_acknowledged_gear_id == "new-weapon"
    new_item_highlights[0].change_function(new_item_content, new_item_highlights[0].style)
    assert globals_.new_item_acknowledgements == 1

    mod.settings.new_item_acknowledge_mode = "hover"
    hover_new_item_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, hover_new_item_blueprint, 640)
    hover_highlight = blueprint_pass(
        hover_new_item_blueprint, "better_inventory_new_item_highlight"
    )
    hover_element = lua.table_from(
        {
            "new_item_marker": True,
            "real_item": lua.table_from({"gear_id": "hovered-weapon"}),
            "remove_new_marker_callback": remove_new_marker_callback,
        }
    )
    hover_content = lua.table_from(
        {
            "element": hover_element,
            "hotspot": lua.table_from({"is_hover": True, "is_selected": False}),
        }
    )
    hover_highlight.change_function(hover_content, hover_highlight.style)
    assert hover_element.new_item_marker is None
    assert globals_.new_item_acknowledgements == 2
    assert globals_.last_acknowledged_gear_id == "hovered-weapon"

    mod.settings.new_item_highlight_mode = "pulsing_dashes"
    mod.settings.new_item_acknowledge_mode = "select"
    pulsing_new_item_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, pulsing_new_item_blueprint, 640)
    pulsing_new_item_passes = blueprint_passes_with_prefix(
        pulsing_new_item_blueprint, "better_inventory_new_item_highlight"
    )
    assert len(pulsing_new_item_passes) == 3
    assert all(candidate.change_function is not None for candidate in pulsing_new_item_passes)
    pulsing_element = lua.table_from(
        {
            "new_item_marker": True,
            "item": lua.table_from({"gear_id": "pulsing-new-weapon"}),
            "remove_new_marker_callback": remove_new_marker_callback,
        }
    )
    pulsing_content = lua.table_from(
        {
            "element": pulsing_element,
            "hotspot": lua.table_from({"is_hover": True, "is_selected": False}),
        }
    )
    globals_.test_application_time = 0
    layout.update_highlight_animation(mod)
    new_item_clock_calls = globals_.test_application_time_calls
    for candidate in pulsing_new_item_passes:
        candidate.change_function(pulsing_content, candidate.style)
        assert candidate.style.color[1] == 38
    assert globals_.test_application_time_calls == new_item_clock_calls
    assert pulsing_element.new_item_marker is True
    assert globals_.new_item_acknowledgements == 2
    globals_.test_application_time = 2
    layout.update_highlight_animation(mod)
    for candidate in pulsing_new_item_passes:
        candidate.change_function(pulsing_content, candidate.style)
        assert candidate.style.color[1] == 255
    pulsing_content.hotspot.is_selected = True
    pulsing_new_item_passes[0].change_function(
        pulsing_content, pulsing_new_item_passes[0].style
    )
    assert pulsing_element.new_item_marker is None
    assert globals_.new_item_acknowledgements == 3
    assert globals_.last_acknowledged_gear_id == "pulsing-new-weapon"

    mod.settings.new_item_highlight_mode = "native"
    mod.settings.new_item_acknowledge_mode = "select"
    # Recompose the same blueprint to prove owned enhanced layers are replaced.
    native_new_item_blueprint = new_item_blueprint
    layout.configure_item_blueprint(mod, native_new_item_blueprint, 640)
    assert blueprint_passes_with_prefix(
        native_new_item_blueprint, "better_inventory_new_item_highlight"
    ) == []
    native_new_item_pass = blueprint_pass_by_value(
        native_new_item_blueprint, "content/ui/materials/symbols/new_item_indicator"
    )
    native_element = lua.table_from(
        {
            "new_item_marker": True,
            "item": lua.table_from({"gear_id": "native-weapon"}),
            "remove_new_marker_callback": remove_new_marker_callback,
        }
    )
    native_content = lua.table_from(
        {
            "element": native_element,
            "hotspot": lua.table_from({"is_hover": True, "is_selected": False}),
        }
    )
    assert native_new_item_pass.visibility_function(native_content) is True
    native_new_item_pass.change_function(native_content, native_new_item_pass.style)
    assert native_element.new_item_marker is True
    native_content.hotspot.is_selected = True
    native_new_item_pass.change_function(native_content, native_new_item_pass.style)
    assert native_element.new_item_marker is None
    assert tuple(native_new_item_pass.style.size[index] for index in range(1, 3)) == (
        62,
        62,
    )

    mod.settings.new_item_highlight_mode = "soft_glow"
    mod.settings.new_item_highlight_glow_intensity = 40
    mod.settings.new_item_highlight_color_r = 12
    mod.settings.new_item_highlight_color_g = 34
    mod.settings.new_item_highlight_color_b = 56
    soft_new_item_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, soft_new_item_blueprint, 640)
    soft_new_item_highlight = blueprint_pass(
        soft_new_item_blueprint, "better_inventory_new_item_highlight"
    )
    assert soft_new_item_highlight.value == (
        "content/ui/materials/frames/dropshadow_medium"
    )
    assert tuple(
        soft_new_item_highlight.style.color[index] for index in range(1, 5)
    ) == (102, 12, 34, 56)

    mod.settings.new_item_highlight_mode = "solid_border"
    mod.settings.new_item_highlight_solid_border_width = 5
    solid_new_item_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, solid_new_item_blueprint, 640)
    solid_new_item_highlights = blueprint_passes_with_prefix(
        solid_new_item_blueprint, "better_inventory_new_item_highlight"
    )
    assert len(solid_new_item_highlights) == 4
    assert all(
        candidate.value == "content/ui/materials/frames/frame_tile_2px"
        for candidate in solid_new_item_highlights
    )

    # A failing optional callback is contained and cannot escape a draw pass.
    failing_element = lua.table_from(
        {
            "new_item_marker": True,
            "item": lua.table_from({"gear_id": "failing-callback"}),
            "remove_new_marker_callback": lua.eval(
                "function() error('simulated remove callback failure') end"
            ),
        }
    )
    failing_content = lua.table_from(
        {
            "element": failing_element,
            "hotspot": lua.table_from({"is_selected": True}),
        }
    )
    solid_new_item_highlights[0].change_function(
        failing_content, solid_new_item_highlights[0].style
    )
    assert failing_element.new_item_marker is None

    mod.settings.new_item_highlight_mode = "animated_dashes"
    mod.settings.new_item_acknowledge_mode = "select"
    mod.settings.new_item_highlight_glow_intensity = 100
    mod.settings.new_item_highlight_solid_border_width = 2
    mod.settings.new_item_highlight_color_r = 250
    mod.settings.new_item_highlight_color_g = 189
    mod.settings.new_item_highlight_color_b = 73

    name_style = blueprint.pass_template[3].style
    name_widget = lua.table_from(
        {
            "content": lua.table_from({}),
            "style": lua.table_from({"display_name": name_style}),
        }
    )
    name_element = lua.table_from(
        {"test_display_name": "A Very Long Weapon Name That Cannot Fit"}
    )

    blueprint.init(None, name_widget, name_element, None, None, lua.table_from({}), None, blueprint)

    assert name_widget.style.display_name.word_wrap is False
    assert name_widget.style.display_name.font_size == 12
    assert name_widget.content.display_name.endswith("...")
    assert name_widget.content.better_inventory_full_display_name == name_element.test_display_name

    short_name_element = lua.table_from({"test_display_name": "Short Name"})
    test_grid = lua.table_from({"_ui_resource_renderer": lua.table_from({})})
    blueprint.update_data(test_grid, name_widget, short_name_element)

    assert name_widget.style.display_name.font_size == 16
    assert name_widget.content.display_name == "Short Name"

    mod.settings.columns = 4
    four_column_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, four_column_blueprint, 640)
    assert blueprint_pass(four_column_blueprint, "display_name").style.font_size == 16
    armoury_three_column_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, armoury_three_column_blueprint, 640, store_configuration)
    assert blueprint_pass(armoury_three_column_blueprint, "display_name").style.font_size == 14
    armoury_item_level_style = blueprint_pass(armoury_three_column_blueprint, "item_level").style
    assert tuple(armoury_item_level_style.text_color[index] for index in range(1, 5)) == (255, 220, 230, 210)
    assert armoury_item_level_style.offset[3] == 11
    mod.settings.brighten_armoury_item_levels = False
    dim_armoury_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, dim_armoury_blueprint, 640, store_configuration)
    assert blueprint_pass(dim_armoury_blueprint, "item_level").style.text_color is None
    assert blueprint_pass(dim_armoury_blueprint, "item_level").style.offset[3] == 9
    mod.settings.brighten_armoury_item_levels = True
    mod.settings.columns = 3

    narrow_weapon_widget = lua.table_from(
        {
            "content": lua.table_from({}),
            "style": lua.table_from(
                {
                    "display_name": lua.table_from(
                        {
                            "font_size": 16,
                            "size": lua.table_from([72, 25]),
                        }
                    )
                }
            ),
        }
    )
    narrow_weapon_element = lua.table_from(
        {
            "test_display_name": "Combat Blade",
            "test_sub_display_name": "Catachan • Mk VI",
            "item": lua.table_from(
                {
                    "item_type": "WEAPON_MELEE",
                    "test_mark": "Mk VI",
                    "test_pattern": "Catachan",
					"traits": lua.table_from(
						[
							lua.table_from({"id": "blessing_one", "rarity": 3, "value": 0.5}),
							lua.table_from({"id": "blessing_two", "rarity": 4, "value": 0.8}),
						]
					),
                }
            ),
        }
    )

    blueprint.init(
        None,
        narrow_weapon_widget,
        narrow_weapon_element,
        None,
        None,
        lua.table_from({}),
        None,
        blueprint,
    )

    assert narrow_weapon_widget.content.better_inventory_full_display_name == "Combat Blade Mk VI"
    assert narrow_weapon_widget.content.display_name.endswith(" Mk VI")
    assert narrow_weapon_widget.content.sub_display_name == "Catachan"

    first_blessing_pass = blueprint_pass(blueprint, "better_inventory_blessing_1")
    second_blessing_pass = blueprint_pass(blueprint, "better_inventory_blessing_2")

    assert first_blessing_pass.visibility_function(narrow_weapon_widget.content)
    assert second_blessing_pass.visibility_function(narrow_weapon_widget.content)

    first_blessing_pass.change_function(
        narrow_weapon_widget.content, first_blessing_pass.style
    )
    second_blessing_pass.change_function(
        narrow_weapon_widget.content, second_blessing_pass.style
    )

    assert first_blessing_pass.style.material_values.icon == "icon/blessing_one"
    assert first_blessing_pass.style.material_values.frame == "frame/rank_3"
    assert second_blessing_pass.style.material_values.icon == "icon/blessing_two"
    assert second_blessing_pass.style.material_values.frame == "frame/rank_4"
    assert (
        second_blessing_pass.style.offset[1] - first_blessing_pass.style.offset[1]
        == first_blessing_pass.style.size[1] + 3
    )
    assert (first_blessing_pass.style.size[1], first_blessing_pass.style.size[2]) == (34, 34)

    mod.settings.blessing_icon_size = 42
    large_blessing_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, large_blessing_blueprint, 640)
    large_blessing_pass = blueprint_pass(large_blessing_blueprint, "better_inventory_blessing_1")
    assert (large_blessing_pass.style.size[1], large_blessing_pass.style.size[2]) == (42, 42)
    mod.settings.blessing_icon_size = 34

    mod.settings.weapon_blessing_display_mode = "text"
    mod.settings.columns = 5
    text_blessing_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, text_blessing_blueprint, 640)
    text_blessing_styles = {
        "display_name": blueprint_pass(text_blessing_blueprint, "display_name").style,
    }
    for index in range(1, 3):
        style_id = f"better_inventory_blessing_text_{index}"
        text_blessing_styles[style_id] = blueprint_pass(
            text_blessing_blueprint, style_id
        ).style
    text_blessing_widget = lua.table_from(
        {"content": lua.table_from({}), "style": lua.table_from(text_blessing_styles)}
    )
    text_blessing_blueprint.init(
        None,
        text_blessing_widget,
        narrow_weapon_element,
        None,
        None,
        lua.table_from({}),
        None,
        text_blessing_blueprint,
    )
    assert text_blessing_widget.content.better_inventory_blessing_text_1 == "III Surgical"
    assert text_blessing_widget.content.better_inventory_blessing_text_2 == "IV Weight of Fire"
    assert text_blessing_widget.content.better_inventory_full_blessing_text_1 == "III Surgical"
    assert text_blessing_widget.content.better_inventory_full_blessing_text_2 == "IV Weight of Fire"
    first_text_style = text_blessing_styles["better_inventory_blessing_text_1"]
    second_text_style = text_blessing_styles["better_inventory_blessing_text_2"]
    assert tuple(first_text_style.text_color[index] for index in range(1, 5)) == (
        255,
        144,
        213,
        255,
    )
    assert first_text_style.size[1] == 100
    assert second_text_style.offset[2] == -34
    assert first_text_style.offset[2] == -53
    mod.settings.show_weapon_perks = True
    assert layout.card_height(mod) == 152
    mod.settings.show_weapon_perks = False
    mod.settings.columns = 3
    compact_text_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, compact_text_blueprint, 640)
    compact_text_style = blueprint_pass(
        compact_text_blueprint, "better_inventory_blessing_text_2"
    ).style
    assert compact_text_style.size[1] == 144
    assert compact_text_style.offset[2] == -4

    mod.settings.columns = 4
    four_column_text_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, four_column_text_blueprint, 640)
    four_column_text_style = blueprint_pass(
        four_column_text_blueprint, "better_inventory_blessing_text_2"
    ).style
    assert four_column_text_style.size[1] == 132
    assert four_column_text_style.offset[2] == -34

    mod.settings.weapon_blessing_text_vertical_spacing = 6
    mod.settings.weapon_blessing_text_color_r = 12
    mod.settings.weapon_blessing_text_color_g = 34
    mod.settings.weapon_blessing_text_color_b = 56
    spaced_blessing_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    spaced_blessing_size = layout.configure_item_blueprint(
        mod, spaced_blessing_blueprint, 640
    )
    spaced_blessing_1 = blueprint_pass(
        spaced_blessing_blueprint, "better_inventory_blessing_text_1"
    ).style
    spaced_blessing_2 = blueprint_pass(
        spaced_blessing_blueprint, "better_inventory_blessing_text_2"
    ).style
    assert spaced_blessing_2.offset[2] - spaced_blessing_1.offset[2] == 23
    assert tuple(spaced_blessing_1.text_color[index] for index in range(1, 5)) == (
        255,
        12,
        34,
        56,
    )
    assert spaced_blessing_size[2] == 117
    mod.settings.weapon_blessing_text_vertical_spacing = 2
    mod.settings.weapon_blessing_text_color_r = 144
    mod.settings.weapon_blessing_text_color_g = 213
    mod.settings.weapon_blessing_text_color_b = 255

    mod.settings.weapon_blessing_text_opacity = 50
    translucent_blessing_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, translucent_blessing_blueprint, 640)
    translucent_blessing_style = blueprint_pass(
        translucent_blessing_blueprint, "better_inventory_blessing_text_1"
    ).style
    assert tuple(
        translucent_blessing_style.text_color[index] for index in range(1, 5)
    ) == (128, 144, 213, 255)
    mod.settings.weapon_blessing_text_opacity = 100

    # Unset opacity falls back to the data.lua default (80%), not 100%.
    mod.settings.weapon_blessing_text_opacity = None
    default_opacity_blessing_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, default_opacity_blessing_blueprint, 640)
    assert (
        blueprint_pass(
            default_opacity_blessing_blueprint, "better_inventory_blessing_text_1"
        ).style.text_color[1]
        == 204
    )
    mod.settings.weapon_blessing_text_opacity = 100

    mod.settings.weapon_blessing_text_bottom_padding = 6
    padded_blessing_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    padded_blessing_size = layout.configure_item_blueprint(
        mod, padded_blessing_blueprint, 640
    )
    padded_blessing_1 = blueprint_pass(
        padded_blessing_blueprint, "better_inventory_blessing_text_1"
    ).style
    padded_blessing_2 = blueprint_pass(
        padded_blessing_blueprint, "better_inventory_blessing_text_2"
    ).style
    assert padded_blessing_1.offset[2] == first_text_style.offset[2] - 2
    assert padded_blessing_2.offset[2] == second_text_style.offset[2] - 2
    assert padded_blessing_size[2] == 115
    mod.settings.weapon_blessing_text_bottom_padding = 4

    mod.settings.weapon_blessing_display_mode = "ranked_text"
    mod.settings.weapon_perk_rank_icon_size = 18
    ranked_text_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, ranked_text_blueprint, 640)
    assert not any(
        ranked_text_blueprint.pass_template[index].style_id
        == "better_inventory_blessing_1"
        for index in range(1, len(ranked_text_blueprint.pass_template) + 1)
    )
    ranked_text_styles = {
        "display_name": blueprint_pass(ranked_text_blueprint, "display_name").style,
    }
    for index in range(1, 3):
        style_id = f"better_inventory_blessing_text_{index}"
        ranked_text_styles[style_id] = blueprint_pass(
            ranked_text_blueprint, style_id
        ).style
    ranked_text_widget = lua.table_from(
        {"content": lua.table_from({}), "style": lua.table_from(ranked_text_styles)}
    )
    ranked_text_blueprint.init(
        None,
        ranked_text_widget,
        narrow_weapon_element,
        None,
        None,
        lua.table_from({}),
        None,
        ranked_text_blueprint,
    )
    assert ranked_text_widget.content.better_inventory_blessing_text_1 == "Surgical"
    assert ranked_text_widget.content.better_inventory_blessing_text_2 == "Weight of Fire"
    assert ranked_text_widget.content.better_inventory_blessing_rank_1 == "perk/rank_3"
    assert ranked_text_widget.content.better_inventory_blessing_rank_2 == "perk/rank_4"
    first_rank_pass = blueprint_pass(ranked_text_blueprint, "better_inventory_blessing_rank_1")
    first_rank_text = blueprint_pass(ranked_text_blueprint, "better_inventory_blessing_text_1")
    assert first_rank_pass.visibility_function(ranked_text_widget.content)
    assert (first_rank_pass.style.size[1], first_rank_pass.style.size[2]) == (18, 18)
    assert first_rank_text.style.offset[1] == first_rank_pass.style.offset[1] + 21
    assert first_rank_text.style.size[1] == four_column_text_style.size[1] - 21
    assert layout.card_height(mod) == 117

    # Native ranked-text cards keep tier symbols before each name and render the
    # two full framed blessing icons side by side in the reserved right area.
    mod.settings.enable_grid_layout = False
    mod.settings.single_column_blessing_icons_on_right = True
    right_icon_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, right_icon_blueprint, 596)
    right_icon_styles = {
        "display_name": blueprint_pass(right_icon_blueprint, "display_name").style,
    }
    for index in range(1, 3):
        for prefix in (
            "better_inventory_blessing_text_",
            "better_inventory_blessing_rank_",
        ):
            style_id = f"{prefix}{index}"
            right_icon_styles[style_id] = blueprint_pass(
                right_icon_blueprint, style_id
            ).style
    right_icon_widget = lua.table_from(
        {"content": lua.table_from({}), "style": lua.table_from(right_icon_styles)}
    )
    right_icon_blueprint.init(
        None,
        right_icon_widget,
        narrow_weapon_element,
        None,
        None,
        lua.table_from({}),
        None,
        right_icon_blueprint,
    )
    for index in range(1, 3):
        text_style = right_icon_styles[f"better_inventory_blessing_text_{index}"]
        rank_style = right_icon_styles[f"better_inventory_blessing_rank_{index}"]
        assert text_style.offset[1] == rank_style.offset[1] + rank_style.size[1] + 3

        icon_pass = blueprint_pass(
            right_icon_blueprint, f"better_inventory_blessing_{index}"
        )
        assert icon_pass.visibility_function(right_icon_widget.content)
        icon_pass.change_function(right_icon_widget.content, icon_pass.style)
        expected_name = "one" if index == 1 else "two"
        assert icon_pass.style.material_values.icon == f"icon/blessing_{expected_name}"
        assert icon_pass.style.material_values.frame == f"frame/rank_{index + 2}"
        assert tuple(icon_pass.style.size[position] for position in range(1, 3)) == (
            34,
            34,
        )

    first_side_icon = blueprint_pass(
        right_icon_blueprint, "better_inventory_blessing_1"
    ).style
    second_side_icon = blueprint_pass(
        right_icon_blueprint, "better_inventory_blessing_2"
    ).style
    assert first_side_icon.offset[1] == 146
    assert second_side_icon.offset[1] == 183
    assert first_side_icon.offset[2] == second_side_icon.offset[2] == -4
    assert second_side_icon.offset[1] + second_side_icon.size[1] <= 260

    mod.settings.single_column_blessing_icons_on_right = False
    no_side_icon_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, no_side_icon_blueprint, 596)
    assert not any(
        no_side_icon_blueprint.pass_template[index].style_id
        == "better_inventory_blessing_1"
        for index in range(1, len(no_side_icon_blueprint.pass_template) + 1)
    )
    assert blueprint_pass(
        no_side_icon_blueprint, "better_inventory_blessing_rank_1"
    ) is not None
    mod.settings.single_column_blessing_icons_on_right = True
    mod.settings.enable_grid_layout = True

    long_blessing_element = lua.eval("table.clone")(narrow_weapon_element)
    long_blessing_element.item.traits[2].id = "blessing_long"
    mod.settings.columns = 3
    mod.settings.auto_fit_long_blessing_names = True
    mod.settings.truncate_long_blessing_names = False
    auto_fit_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, auto_fit_blueprint, 640)
    auto_fit_styles = {
        "display_name": blueprint_pass(auto_fit_blueprint, "display_name").style,
        "better_inventory_blessing_text_1": blueprint_pass(
            auto_fit_blueprint, "better_inventory_blessing_text_1"
        ).style,
        "better_inventory_blessing_text_2": blueprint_pass(
            auto_fit_blueprint, "better_inventory_blessing_text_2"
        ).style,
    }
    auto_fit_widget = lua.table_from(
        {"content": lua.table_from({}), "style": lua.table_from(auto_fit_styles)}
    )
    auto_fit_blueprint.init(
        None,
        auto_fit_widget,
        long_blessing_element,
        None,
        None,
        lua.table_from({}),
        None,
        auto_fit_blueprint,
    )
    auto_fit_style = auto_fit_styles["better_inventory_blessing_text_2"]
    assert auto_fit_widget.content.better_inventory_blessing_text_2 == "Rending Shockwave"
    assert auto_fit_widget.content.better_inventory_full_blessing_text_2 == "Rending Shockwave"
    assert auto_fit_style.font_size < 13
    assert auto_fit_style.word_wrap is False

    mod.settings.auto_fit_long_blessing_names = False
    mod.settings.truncate_long_blessing_names = True
    truncated_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, truncated_blueprint, 640)
    truncated_styles = {
        "display_name": blueprint_pass(truncated_blueprint, "display_name").style,
        "better_inventory_blessing_text_1": blueprint_pass(
            truncated_blueprint, "better_inventory_blessing_text_1"
        ).style,
        "better_inventory_blessing_text_2": blueprint_pass(
            truncated_blueprint, "better_inventory_blessing_text_2"
        ).style,
    }
    truncated_widget = lua.table_from(
        {"content": lua.table_from({}), "style": lua.table_from(truncated_styles)}
    )
    truncated_blueprint.init(
        None,
        truncated_widget,
        long_blessing_element,
        None,
        None,
        lua.table_from({}),
        None,
        truncated_blueprint,
    )
    truncated_style = truncated_styles["better_inventory_blessing_text_2"]
    assert truncated_widget.content.better_inventory_blessing_text_2.endswith("...")
    assert truncated_widget.content.better_inventory_full_blessing_text_2 == "Rending Shockwave"
    assert truncated_style.font_size == 13
    assert truncated_style.word_wrap is False

    mod.settings.truncate_long_blessing_names = False
    wrapping_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, wrapping_blueprint, 640)
    wrapping_styles = {
        "display_name": blueprint_pass(wrapping_blueprint, "display_name").style,
        "better_inventory_blessing_text_1": blueprint_pass(
            wrapping_blueprint, "better_inventory_blessing_text_1"
        ).style,
        "better_inventory_blessing_text_2": blueprint_pass(
            wrapping_blueprint, "better_inventory_blessing_text_2"
        ).style,
    }
    wrapping_widget = lua.table_from(
        {"content": lua.table_from({}), "style": lua.table_from(wrapping_styles)}
    )
    wrapping_blueprint.init(
        None,
        wrapping_widget,
        long_blessing_element,
        None,
        None,
        lua.table_from({}),
        None,
        wrapping_blueprint,
    )
    wrapping_style = wrapping_styles["better_inventory_blessing_text_2"]
    assert wrapping_widget.content.better_inventory_blessing_text_2.endswith("...")
    assert wrapping_style.font_size == 13
    assert wrapping_style.word_wrap is False

    # Character Overview owns a separate long-name policy. Its default retains
    # wrapping, shrink mode lowers only overflowing rows, and ellipsis mode
    # preserves the normal font size while guaranteeing one line.
    def overview_blessing_blueprint(mode):
        mod.settings.character_overview_blessing_name_mode = mode
        blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
        blueprint.size[1] = 600
        layout.configure_native_item_blueprint(
            mod, blueprint, 600, lua.table_from({"character_overview": True})
        )
        return blueprint

    very_long_blessing_element = lua.eval("table.clone")(narrow_weapon_element)
    very_long_blessing_element.item.traits[2].id = "blessing_very_long"
    two_line_blueprint = overview_blessing_blueprint("two_lines")
    two_line_style = blueprint_pass(
        two_line_blueprint, "better_inventory_blessing_text_2"
    ).style
    two_line_widget = lua.table_from(
        {
            "content": lua.table_from({}),
            "style": lua.table_from(
                {
                    "display_name": blueprint_pass(
                        two_line_blueprint, "display_name"
                    ).style,
                    "better_inventory_blessing_text_1": blueprint_pass(
                        two_line_blueprint, "better_inventory_blessing_text_1"
                    ).style,
                    "better_inventory_blessing_text_2": two_line_style,
                }
            ),
        }
    )
    two_line_blueprint.init(
        None, two_line_widget, very_long_blessing_element, None, None,
        lua.table_from({}), None, two_line_blueprint,
    )
    assert two_line_style.better_inventory_auto_fit_long_name is True
    assert two_line_style.better_inventory_truncate_long_name is False
    assert two_line_style.better_inventory_force_single_line is False
    assert two_line_style.better_inventory_minimum_font_size == 8
    assert two_line_style.word_wrap is True
    assert two_line_widget.content.better_inventory_blessing_text_2 == "Overload Voltage Overload Voltage"

    shrink_blueprint = overview_blessing_blueprint("shrink_to_fit")
    shrink_style = blueprint_pass(
        shrink_blueprint, "better_inventory_blessing_text_2"
    ).style
    shrink_widget = lua.table_from(
        {
            "content": lua.table_from({}),
            "style": lua.table_from(
                {
                    "display_name": blueprint_pass(shrink_blueprint, "display_name").style,
                    "better_inventory_blessing_text_1": blueprint_pass(
                        shrink_blueprint, "better_inventory_blessing_text_1"
                    ).style,
                    "better_inventory_blessing_text_2": shrink_style,
                }
            ),
        }
    )
    shrink_blueprint.init(
        None, shrink_widget, long_blessing_element, None, None,
        lua.table_from({}), None, shrink_blueprint,
    )
    assert shrink_style.better_inventory_minimum_font_size == 6
    assert shrink_style.better_inventory_fit_font_size_bonus == 1
    assert shrink_style.font_size == 10
    assert shrink_style.word_wrap is False
    assert shrink_widget.content.better_inventory_blessing_text_2 == "Rending\u00a0Shockwave"

    ellipsis_blueprint = overview_blessing_blueprint("ellipsis")
    ellipsis_style = blueprint_pass(
        ellipsis_blueprint, "better_inventory_blessing_text_2"
    ).style
    ellipsis_widget = lua.table_from(
        {
            "content": lua.table_from({}),
            "style": lua.table_from(
                {
                    "display_name": blueprint_pass(ellipsis_blueprint, "display_name").style,
                    "better_inventory_blessing_text_1": blueprint_pass(
                        ellipsis_blueprint, "better_inventory_blessing_text_1"
                    ).style,
                    "better_inventory_blessing_text_2": ellipsis_style,
                }
            ),
        }
    )
    ellipsis_blueprint.init(
        None, ellipsis_widget, long_blessing_element, None, None,
        lua.table_from({}), None, ellipsis_blueprint,
    )
    assert ellipsis_style.better_inventory_auto_fit_long_name is False
    assert ellipsis_style.better_inventory_truncate_long_name is True
    assert ellipsis_style.font_size == 12
    assert ellipsis_style.word_wrap is False
    assert ellipsis_widget.content.better_inventory_blessing_text_2.endswith("...")
    assert "\u00a0" in ellipsis_widget.content.better_inventory_blessing_text_2
    assert (
        len(ellipsis_widget.content.better_inventory_blessing_text_2)
        * ellipsis_style.font_size
        * 0.6
        <= ellipsis_style.better_inventory_max_text_width - 4
    )

    # The mode is read again when a Character Overview widget initializes.
    # Match InventoryView's native call: no renderer argument is supplied, so
    # fitting must resolve the renderer directly from the parent view.
    live_blueprint = overview_blessing_blueprint("two_lines")
    live_style = blueprint_pass(
        live_blueprint, "better_inventory_blessing_text_2"
    ).style
    live_widget = lua.table_from(
        {
            "content": lua.table_from({}),
            "style": lua.table_from(
                {
                    "display_name": blueprint_pass(live_blueprint, "display_name").style,
                    "better_inventory_blessing_text_1": blueprint_pass(
                        live_blueprint, "better_inventory_blessing_text_1"
                    ).style,
                    "better_inventory_blessing_text_2": live_style,
                }
            ),
        }
    )
    mod.settings.character_overview_blessing_name_mode = "ellipsis"
    live_parent = lua.table_from({"_ui_renderer": lua.table_from({})})
    live_blueprint.init(
        live_parent, live_widget, long_blessing_element, None, None,
        None, None, live_blueprint,
    )
    assert live_style.better_inventory_auto_fit_long_name is False
    assert live_style.better_inventory_truncate_long_name is True
    assert live_style.better_inventory_force_single_line is True
    assert live_style.font_size == 12
    assert live_style.word_wrap is False
    assert live_widget.content.better_inventory_blessing_text_2.endswith("...")
    assert "\u00a0" in live_widget.content.better_inventory_blessing_text_2

    # An unrecognised saved mode is treated as the "ellipsis" default by both
    # the blueprint build and the live per-widget path (they used to disagree).
    unknown_blueprint = overview_blessing_blueprint("bogus")
    unknown_build_style = blueprint_pass(
        unknown_blueprint, "better_inventory_blessing_text_2"
    ).style
    for flag in (
        "better_inventory_auto_fit_long_name",
        "better_inventory_truncate_long_name",
        "better_inventory_minimum_font_size",
        "better_inventory_force_single_line",
        "better_inventory_fit_font_size_bonus",
    ):
        assert unknown_build_style[flag] == ellipsis_style[flag], flag
    mod.settings.character_overview_blessing_name_mode = "bogus"
    live_blueprint.init(
        live_parent, live_widget, long_blessing_element, None, None,
        None, None, live_blueprint,
    )
    for flag in (
        "better_inventory_auto_fit_long_name",
        "better_inventory_truncate_long_name",
        "better_inventory_minimum_font_size",
        "better_inventory_force_single_line",
        "better_inventory_fit_font_size_bonus",
    ):
        assert live_style[flag] == ellipsis_style[flag], flag
    mod.settings.character_overview_blessing_name_mode = "ellipsis"

    mod.settings.auto_fit_long_blessing_names = True
    mod.settings.truncate_long_blessing_names = False
    ordinary_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, ordinary_blueprint, 640)
    ordinary_style = blueprint_pass(
        ordinary_blueprint, "better_inventory_blessing_text_2"
    ).style
    assert ordinary_style.better_inventory_auto_fit_long_name is True
    assert ordinary_style.better_inventory_truncate_long_name is False
    assert ordinary_style.better_inventory_force_single_line is False

    mod.settings.auto_fit_long_blessing_names = True
    mod.settings.character_overview_blessing_name_mode = "two_lines"
    mod.settings.columns = 3

    mod.settings.weapon_blessing_display_mode = "text"
    assert layout.card_height(mod, store_configuration) == 117
    mod.settings.weapon_blessing_display_mode = "off"
    assert layout.card_height(mod, store_configuration) == 110
    mod.settings.weapon_blessing_display_mode = "icons"

    mod.settings.show_item_level_icon = False
    no_power_icon_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, no_power_icon_blueprint, 640)
    no_power_icon_widget = lua.table_from(
        {
            "content": lua.table_from({}),
            "style": lua.table_from(
                {
                    "display_name": blueprint_pass(
                        no_power_icon_blueprint, "display_name"
                    ).style,
                }
            ),
        }
    )
    no_power_icon_blueprint.init(
        None,
        no_power_icon_widget,
        narrow_weapon_element,
        None,
        None,
        lua.table_from({}),
        None,
        no_power_icon_blueprint,
    )
    assert no_power_icon_widget.content.item_level == "460"
    mod.settings.show_item_level_icon = True

    narrow_weapon_element.item.perks = lua.table_from(
        [
            lua.table_from(
                {
                    "id": "content/items/perks/test_weapon_flak",
                    "rarity": 4,
                    "value": 0.8,
                }
            ),
            lua.table_from(
                {
                    "id": "content/items/perks/test_weapon_maniacs",
                    "rarity": 4,
                    "value": 0.8,
                }
            ),
        ]
    )
    mod.settings.show_weapon_perks = True
    perk_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    perk_size = layout.configure_item_blueprint(mod, perk_blueprint, 640)
    assert (perk_size[1], perk_size[2]) == (206, 119)
    perk_styles = {
        "display_name": blueprint_pass(perk_blueprint, "display_name").style,
        "better_inventory_weapon_perk_1": blueprint_pass(
            perk_blueprint, "better_inventory_weapon_perk_1"
        ).style,
        "better_inventory_weapon_perk_2": blueprint_pass(
            perk_blueprint, "better_inventory_weapon_perk_2"
        ).style,
    }
    assert tuple(
        perk_styles["better_inventory_weapon_perk_1"].text_color[index]
        for index in range(1, 5)
    ) == (255, 190, 210, 180)
    perk_widget = lua.table_from(
        {"content": lua.table_from({}), "style": lua.table_from(perk_styles)}
    )
    perk_blueprint.init(
        None,
        perk_widget,
        narrow_weapon_element,
        None,
        None,
        lua.table_from({}),
        None,
        perk_blueprint,
    )
    assert perk_widget.content.better_inventory_full_weapon_perk_1 == "+25% Flak Damage"
    assert perk_widget.content.better_inventory_full_weapon_perk_2 == "+25% Maniacs Damage"
    assert "\n" not in perk_widget.content.better_inventory_weapon_perk_1
    assert perk_styles["better_inventory_weapon_perk_1"].drop_shadow is True

    baseline_perk_1_y = perk_styles["better_inventory_weapon_perk_1"].offset[2]
    baseline_perk_2_y = perk_styles["better_inventory_weapon_perk_2"].offset[2]
    mod.settings.weapon_perk_vertical_spacing = 7
    mod.settings.weapon_perk_blessing_spacing = 12
    spaced_perk_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    spaced_perk_size = layout.configure_item_blueprint(mod, spaced_perk_blueprint, 640)
    spaced_perk_1 = blueprint_pass(
        spaced_perk_blueprint, "better_inventory_weapon_perk_1"
    ).style
    spaced_perk_2 = blueprint_pass(
        spaced_perk_blueprint, "better_inventory_weapon_perk_2"
    ).style
    assert spaced_perk_2.offset[2] - spaced_perk_1.offset[2] == 24
    assert spaced_perk_2.offset[2] == baseline_perk_2_y - 7
    assert spaced_perk_1.offset[2] == baseline_perk_1_y - 12
    assert spaced_perk_size[2] == 131
    mod.settings.weapon_perk_vertical_spacing = 2
    mod.settings.weapon_perk_blessing_spacing = 5

    globals_.TestTraitDescriptions.weapon_trait_melee_common_wield_increased_berserker_damage = "+25% Damage\n(Maniacs)"
    perk_blueprint.update_data(test_grid, perk_widget, narrow_weapon_element)
    assert "\n" not in perk_widget.content.better_inventory_weapon_perk_2
    globals_.TestTraitDescriptions.weapon_trait_melee_common_wield_increased_berserker_damage = "+25% Damage (Maniacs)"

    mod.settings.weapon_perk_text_color_r = 12
    mod.settings.weapon_perk_text_color_g = 34
    mod.settings.weapon_perk_text_color_b = 56
    custom_perk_color_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, custom_perk_color_blueprint, 640)
    custom_perk_color_style = blueprint_pass(
        custom_perk_color_blueprint, "better_inventory_weapon_perk_1"
    ).style
    assert tuple(
        custom_perk_color_style.text_color[index] for index in range(1, 5)
    ) == (255, 12, 34, 56)
    mod.settings.weapon_perk_text_color_r = 190
    mod.settings.weapon_perk_text_color_g = 210
    mod.settings.weapon_perk_text_color_b = 180

    mod.settings.weapon_perk_text_opacity = 25
    translucent_perk_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, translucent_perk_blueprint, 640)
    translucent_perk_style = blueprint_pass(
        translucent_perk_blueprint, "better_inventory_weapon_perk_1"
    ).style
    assert tuple(
        translucent_perk_style.text_color[index] for index in range(1, 5)
    ) == (64, 190, 210, 180)
    mod.settings.weapon_perk_text_opacity = 100

    # Unset opacity falls back to the data.lua default (80%), not 100%.
    mod.settings.weapon_perk_text_opacity = None
    default_opacity_perk_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, default_opacity_perk_blueprint, 640)
    assert (
        blueprint_pass(
            default_opacity_perk_blueprint, "better_inventory_weapon_perk_1"
        ).style.text_color[1]
        == 204
    )
    mod.settings.weapon_perk_text_opacity = 100

    standard_weapon_perk_expectations = {
        "weapon_trait_melee_common_wield_increased_unarmored_damage": "+25% Unarmoured Damage",
        "weapon_trait_melee_common_wield_increased_armored_damage": "+25% Flak Damage",
        "weapon_trait_melee_common_wield_increased_resistant_damage": "+25% Unyielding Damage",
        "weapon_trait_melee_common_wield_increased_berserker_damage": "+25% Maniacs Damage",
        "weapon_trait_melee_common_wield_increased_super_armor_damage": "+25% Carapace Damage",
        "weapon_trait_melee_common_wield_increased_disgustingly_resilient_damage": "+25% Infested Damage",
        "weapon_trait_increase_crit_chance": "+5% Melee Crit Chance",
        "weapon_trait_increase_crit_damage": "+10% Melee Crit Dmg",
        "weapon_trait_increase_stamina": "+2 Stamina",
        "weapon_trait_increase_weakspot_damage": "+10% Melee Weakspot Dmg",
        "weapon_trait_increase_damage": "+4% Melee Damage",
        "weapon_trait_increase_finesse": "+4% Melee Finesse",
        "weapon_trait_increase_power": "+4% Melee Power",
        "weapon_trait_increase_impact": "+8% Melee Impact",
        "weapon_trait_reduced_block_cost": "+20% Block Efficiency",
        "weapon_trait_increase_damage_elites": "+10% Elites Melee Dmg",
        "weapon_trait_increase_damage_hordes": "+10% Horde Melee Dmg",
        "weapon_trait_increase_damage_specials": "+10% Specialist Melee Dmg",
        "weapon_trait_reduce_sprint_cost": "+15% Sprint Efficiency",
        "weapon_trait_ranged_common_wield_increased_unarmored_damage": "+25% Unarmoured Damage",
        "weapon_trait_ranged_common_wield_increased_armored_damage": "+25% Flak Damage",
        "weapon_trait_ranged_common_wield_increased_resistant_damage": "+25% Unyielding Damage",
        "weapon_trait_ranged_common_wield_increased_berserker_damage": "+25% Maniacs Damage",
        "weapon_trait_ranged_common_wield_increased_super_armor_damage": "+25% Carapace Damage",
        "weapon_trait_ranged_common_wield_increased_disgustingly_resilient_damage": "+25% Infested Damage",
        "weapon_trait_ranged_increase_crit_chance": "+5% Ranged Crit Chance",
        "weapon_trait_ranged_increase_crit_damage": "+10% Ranged Crit Dmg",
        "weapon_trait_ranged_increase_stamina": "+2 Stamina",
        "weapon_trait_ranged_increase_weakspot_damage": "+10% Ranged Weakspot Dmg",
        "weapon_trait_ranged_increase_damage": "+4% Ranged Damage",
        "weapon_trait_ranged_increase_finesse": "+4% Ranged Finesse",
        "weapon_trait_ranged_increase_power": "+4% Ranged Power",
        "weapon_trait_ranged_increase_damage_elites": "+10% Elites Ranged Dmg",
        "weapon_trait_ranged_increase_damage_hordes": "+10% Horde Ranged Dmg",
        "weapon_trait_ranged_increase_damage_specials": "+10% Specialist Ranged Dmg",
        "weapon_trait_ranged_increased_reload_speed": "+10% Reload Speed",
    }

    for perk_id, expected_text in standard_weapon_perk_expectations.items():
        narrow_weapon_element.item.perks[1].id = perk_id
        perk_blueprint.update_data(test_grid, perk_widget, narrow_weapon_element)
        assert (
            perk_widget.content.better_inventory_full_weapon_perk_1 == expected_text
        ), perk_id

    mod.settings.weapon_perk_compression = "heavy"
    heavy_perk_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, heavy_perk_blueprint, 640)
    heavy_perk_styles = {
        "display_name": blueprint_pass(heavy_perk_blueprint, "display_name").style,
        "better_inventory_weapon_perk_1": blueprint_pass(
            heavy_perk_blueprint, "better_inventory_weapon_perk_1"
        ).style,
        "better_inventory_weapon_perk_2": blueprint_pass(
            heavy_perk_blueprint, "better_inventory_weapon_perk_2"
        ).style,
    }
    heavy_perk_widget = lua.table_from(
        {"content": lua.table_from({}), "style": lua.table_from(heavy_perk_styles)}
    )
    narrow_weapon_element.item.perks[1].id = "weapon_trait_increase_damage_specials"
    heavy_perk_blueprint.init(
        None,
        heavy_perk_widget,
        narrow_weapon_element,
        None,
        None,
        lua.table_from({}),
        None,
        heavy_perk_blueprint,
    )
    heavy_weapon_perk_expectations = {
        "weapon_trait_melee_common_wield_increased_unarmored_damage": "+25% Unarmoured Dmg",
        "weapon_trait_melee_common_wield_increased_armored_damage": "+25% Flak Dmg",
        "weapon_trait_melee_common_wield_increased_resistant_damage": "+25% Unyielding Dmg",
        "weapon_trait_melee_common_wield_increased_berserker_damage": "+25% Maniac Dmg",
        "weapon_trait_melee_common_wield_increased_super_armor_damage": "+25% Carapace Dmg",
        "weapon_trait_melee_common_wield_increased_disgustingly_resilient_damage": "+25% Infested Dmg",
        "weapon_trait_increase_crit_chance": "+5% Melee Crit",
        "weapon_trait_increase_crit_damage": "+10% Crit Dmg",
        "weapon_trait_increase_stamina": "+2 Stamina",
        "weapon_trait_increase_weakspot_damage": "+10% Weakspot Dmg",
        "weapon_trait_increase_damage": "+4% Melee Dmg",
        "weapon_trait_increase_finesse": "+4% Finesse",
        "weapon_trait_increase_power": "+4% Power",
        "weapon_trait_increase_impact": "+8% Impact",
        "weapon_trait_reduced_block_cost": "+20% Block",
        "weapon_trait_increase_damage_elites": "+10% Elite Dmg",
        "weapon_trait_increase_damage_hordes": "+10% Horde Dmg",
        "weapon_trait_increase_damage_specials": "+10% Spec Dmg",
        "weapon_trait_reduce_sprint_cost": "+15% Sprint",
        "weapon_trait_ranged_common_wield_increased_unarmored_damage": "+25% Unarmoured Dmg",
        "weapon_trait_ranged_common_wield_increased_armored_damage": "+25% Flak Dmg",
        "weapon_trait_ranged_common_wield_increased_resistant_damage": "+25% Unyielding Dmg",
        "weapon_trait_ranged_common_wield_increased_berserker_damage": "+25% Maniac Dmg",
        "weapon_trait_ranged_common_wield_increased_super_armor_damage": "+25% Carapace Dmg",
        "weapon_trait_ranged_common_wield_increased_disgustingly_resilient_damage": "+25% Infested Dmg",
        "weapon_trait_ranged_increase_crit_chance": "+5% Ranged Crit",
        "weapon_trait_ranged_increase_crit_damage": "+10% Crit Dmg",
        "weapon_trait_ranged_increase_stamina": "+2 Stamina",
        "weapon_trait_ranged_increase_weakspot_damage": "+10% Weakspot Dmg",
        "weapon_trait_ranged_increase_damage": "+4% Ranged Dmg",
        "weapon_trait_ranged_increase_finesse": "+4% Finesse",
        "weapon_trait_ranged_increase_power": "+4% Power",
        "weapon_trait_ranged_increase_damage_elites": "+10% Elite Dmg",
        "weapon_trait_ranged_increase_damage_hordes": "+10% Horde Dmg",
        "weapon_trait_ranged_increase_damage_specials": "+10% Spec Dmg",
        "weapon_trait_ranged_increased_reload_speed": "+10% Reload",
    }

    for perk_id, expected_text in heavy_weapon_perk_expectations.items():
        narrow_weapon_element.item.perks[1].id = perk_id
        heavy_perk_blueprint.update_data(
            test_grid, heavy_perk_widget, narrow_weapon_element
        )
        assert (
            heavy_perk_widget.content.better_inventory_full_weapon_perk_1
            == expected_text
        ), perk_id

    assert set(standard_weapon_perk_expectations) == set(
        heavy_weapon_perk_expectations
    )
    assert len(standard_weapon_perk_expectations) == 36

    mod.settings.weapon_perk_compression = "none"
    uncompressed_perk_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, uncompressed_perk_blueprint, 640)
    uncompressed_perk_styles = {
        "display_name": blueprint_pass(
            uncompressed_perk_blueprint, "display_name"
        ).style,
        "better_inventory_weapon_perk_1": blueprint_pass(
            uncompressed_perk_blueprint, "better_inventory_weapon_perk_1"
        ).style,
        "better_inventory_weapon_perk_2": blueprint_pass(
            uncompressed_perk_blueprint, "better_inventory_weapon_perk_2"
        ).style,
    }
    uncompressed_perk_widget = lua.table_from(
        {
            "content": lua.table_from({}),
            "style": lua.table_from(uncompressed_perk_styles),
        }
    )
    narrow_weapon_element.item.perks[1].id = "content/items/perks/test_weapon_flak"
    uncompressed_perk_blueprint.init(
        None,
        uncompressed_perk_widget,
        narrow_weapon_element,
        None,
        None,
        lua.table_from({}),
        None,
        uncompressed_perk_blueprint,
    )
    assert (
        uncompressed_perk_widget.content.better_inventory_full_weapon_perk_1
        == "+25% Damage (Flak Armoured Enemies)"
    )

    globals_.TestTraitDescriptions.weapon_trait_melee_common_wield_increased_armored_damage = "{#color(218, 64, 64)}+25%{#reset()} Damage\n    (Flak Armoured Enemies)"
    uncompressed_perk_blueprint.update_data(
        test_grid, uncompressed_perk_widget, narrow_weapon_element
    )
    assert (
        uncompressed_perk_widget.content.better_inventory_full_weapon_perk_1
        == "+25% Damage (Flak Armoured Enemies)"
    )
    assert "\n" not in uncompressed_perk_widget.content.better_inventory_weapon_perk_1

    mod.settings.weapon_perk_compression = "heavy"
    heavy_perk_blueprint.update_data(
        test_grid, heavy_perk_widget, narrow_weapon_element
    )
    assert (
        heavy_perk_widget.content.better_inventory_full_weapon_perk_1
        == "+25% Flak Dmg"
    )
    assert "218" not in heavy_perk_widget.content.better_inventory_weapon_perk_1
    globals_.TestTraitDescriptions.weapon_trait_melee_common_wield_increased_armored_damage = "+25% Damage (Flak Armoured Enemies)"

    mod.settings.weapon_perk_compression = "compression"
    mod.settings.show_weapon_perk_rank_symbols = True
    mod.settings.remove_weapon_perk_plus_signs = True
    narrow_weapon_element.item.perks[1].rarity = 4
    narrow_weapon_element.item.perks[2].rarity = 3
    ranked_perk_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    ranked_perk_size = layout.configure_item_blueprint(mod, ranked_perk_blueprint, 640)
    assert (ranked_perk_size[1], ranked_perk_size[2]) == (206, 123)
    ranked_perk_text_1 = blueprint_pass(
        ranked_perk_blueprint, "better_inventory_weapon_perk_1"
    )
    ranked_perk_rank_1 = blueprint_pass(
        ranked_perk_blueprint, "better_inventory_weapon_perk_rank_1"
    )
    assert ranked_perk_rank_1.pass_type == "texture"
    assert (ranked_perk_rank_1.style.size[1], ranked_perk_rank_1.style.size[2]) == (
        18,
        18,
    )
    assert ranked_perk_text_1.style.offset[1] - ranked_perk_rank_1.style.offset[1] == 21
    assert ranked_perk_text_1.style.offset[2] == ranked_perk_rank_1.style.offset[2]
    ranked_perk_styles = {
        "display_name": blueprint_pass(
            ranked_perk_blueprint, "display_name"
        ).style,
        "better_inventory_weapon_perk_1": ranked_perk_text_1.style,
        "better_inventory_weapon_perk_2": blueprint_pass(
            ranked_perk_blueprint, "better_inventory_weapon_perk_2"
        ).style,
    }
    ranked_perk_widget = lua.table_from(
        {
            "content": lua.table_from({}),
            "style": lua.table_from(ranked_perk_styles),
        }
    )
    ranked_perk_blueprint.init(
        None,
        ranked_perk_widget,
        narrow_weapon_element,
        None,
        None,
        lua.table_from({}),
        None,
        ranked_perk_blueprint,
    )
    assert ranked_perk_widget.content.better_inventory_full_weapon_perk_1 == "25% Flak Damage"
    assert ranked_perk_widget.content.better_inventory_full_weapon_perk_2 == "25% Maniacs Damage"
    assert ranked_perk_widget.content.better_inventory_weapon_perk_rank_1 == "perk/rank_4"
    assert ranked_perk_widget.content.better_inventory_weapon_perk_rank_2 == "perk/rank_3"
    assert ranked_perk_rank_1.visibility_function(ranked_perk_widget.content) is True

    mod.settings.weapon_perk_rank_icon_size = 30
    large_rank_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    large_rank_size = layout.configure_item_blueprint(mod, large_rank_blueprint, 640)
    large_rank_pass = blueprint_pass(large_rank_blueprint, "better_inventory_weapon_perk_rank_1")
    assert (large_rank_size[1], large_rank_size[2]) == (206, 147)
    assert (large_rank_pass.style.size[1], large_rank_pass.style.size[2]) == (30, 30)
    mod.settings.weapon_perk_rank_icon_size = 18

    mod.settings.weapon_perk_compression = "compression"
    mod.settings.show_weapon_perk_rank_symbols = False
    mod.settings.remove_weapon_perk_plus_signs = False
    mod.settings.show_weapon_perks = False

    curio_stat_pass = blueprint_pass(blueprint, "better_inventory_curio_stat_1")
    curio_widget = lua.table_from(
        {
            "content": lua.table_from({}),
            "style": lua.table_from(
                {
                    "display_name": blueprint_pass(blueprint, "display_name").style,
					"better_inventory_curio_stat_1": curio_stat_pass.style,
					"rarity_tag": lua.table_from(
						{"color": lua.table_from([255, 1, 2, 3]), "default_color": lua.table_from([255, 4, 5, 6])}
					),
				}
            ),
        }
    )
    curio_element = lua.table_from(
        {
            "test_display_name": "Mechanicus Icon",
            "test_sub_display_name": "Transcendent",
            "item": lua.table_from(
                {
                    "item_type": "GADGET",
                    "rarity": 5,
                    "traits": lua.table_from(
                        [
                            lua.table_from(
                                {
									"id": "content/items/traits/test_health",
                                    "rarity": 4,
                                    "value": 0.7,
                                }
                            )
                        ]
                    ),
                    "perks": lua.table_from(
                        [
                            lua.table_from(
                                {
									"id": "content/items/perks/test_stamina_regeneration",
                                    "rarity": 4,
                                    "value": 0.5,
                                }
                            ),
                            lua.table_from(
                                {
									"id": "content/items/perks/test_sprint_efficiency",
                                    "rarity": 4,
                                    "value": 0.5,
                                }
                            ),
                            lua.table_from(
                                {
									"id": "content/items/perks/test_gunners",
                                    "rarity": 4,
                                    "value": 0.5,
                                }
                            ),
                        ]
                    ),
                }
            ),
        }
    )

    blueprint.init(
        None,
        curio_widget,
        curio_element,
        None,
        None,
        lua.table_from({}),
        None,
        blueprint,
    )

    assert curio_widget.content.better_inventory_curio_stat_1 == "+19% Health"
    assert curio_widget.content.better_inventory_curio_stat_2 == "+12% Stamina Regen"
    assert curio_stat_pass.visibility_function(curio_widget.content)
    assert tuple(curio_widget.style.rarity_tag.color[index] for index in range(1, 5)) == (255, 145, 70, 40)

    curio_element.item.test_rarity_color = lua.table_from([255, 30, 40, 50])
    blueprint.update_data(test_grid, curio_widget, curio_element)
    assert tuple(curio_widget.style.rarity_tag.color[index] for index in range(1, 5)) == (255, 30, 40, 50)

    # Darktide 1.14.0 made rarity 0 (the nil fallback) fully transparent; such
    # items keep the tag's default colour instead of an invisible one.
    curio_element.item.rarity = 0
    blueprint.update_data(test_grid, curio_widget, curio_element)
    assert tuple(curio_widget.style.rarity_tag.color[index] for index in range(1, 5)) == (255, 4, 5, 6)
    curio_element.item.rarity = 5
    blueprint.update_data(test_grid, curio_widget, curio_element)

    # Enhanced Descriptions spells these modifiers as "Maximum". The setting
    # applies to both the innate line and supported secondary Curio perks.
    globals_.TestTraitDescriptions.gadget_innate_toughness_increase = (
        "+17% Maximum Toughness"
    )
    curio_element.item.traits[1].id = "content/items/traits/test_toughness"
    curio_element.item.perks[1].id = "content/items/perks/test_health"
    blueprint.update_data(test_grid, curio_widget, curio_element)
    assert curio_widget.content.better_inventory_curio_stat_1 == "+17% Toughness"
    assert curio_widget.content.better_inventory_curio_stat_2 == "+5% Health"

    globals_.TestTraitDescriptions.gadget_innate_toughness_increase = "+16% Toughness"
    curio_element.item.traits[1].id = "content/items/traits/test_health"
    curio_element.item.perks[1].id = (
        "content/items/perks/test_stamina_regeneration"
    )
    blueprint.update_data(test_grid, curio_widget, curio_element)

    mod.settings.remove_curio_stat_plus_signs = True
    blueprint.update_data(test_grid, curio_widget, curio_element)
    assert curio_widget.content.better_inventory_curio_stat_1 == "19% Health"
    assert curio_widget.content.better_inventory_curio_stat_2 == "12% Stamina Regen"
    mod.settings.remove_curio_stat_plus_signs = False
    blueprint.update_data(test_grid, curio_widget, curio_element)
    assert curio_widget.content.better_inventory_curio_stat_1 == "+19% Health"
    assert curio_widget.content.better_inventory_curio_stat_2 == "+12% Stamina Regen"

    # Generated Curio titles reuse the four trait records already resolved for
    # card content. Heavy compression is stable-ID based and performs no second
    # MasterItems pass.
    mod.settings.curio_name_format = "primary"
    mod.settings.curio_display_profile = "primary"
    generated_primary_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, generated_primary_blueprint, 640)
    generated_primary_widget = lua.table_from(
        {
            "content": lua.table_from({}),
            "style": lua.table_from(
                {
                    "display_name": blueprint_pass(
                        generated_primary_blueprint, "display_name"
                    ).style,
                    "better_inventory_curio_stat_1": blueprint_pass(
                        generated_primary_blueprint, "better_inventory_curio_stat_1"
                    ).style,
                }
            ),
        }
    )
    globals_.master_item_lookup_count = 0
    generated_primary_blueprint.init(
        None,
        generated_primary_widget,
        curio_element,
        None,
        None,
        lua.table_from({}),
        None,
        generated_primary_blueprint,
    )
    assert generated_primary_widget.content.display_name == "+19% HP"
    assert (
        generated_primary_widget.content.better_inventory_generated_curio_name
        == "+19% HP"
    )
    assert globals_.master_item_lookup_count == 4

    mod.settings.curio_name_format = "primary_and_perks"
    generated_summary_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, generated_summary_blueprint, 640)
    generated_summary_widget = lua.table_from(
        {
            "content": lua.table_from({}),
            "style": lua.table_from(
                {
                    "display_name": blueprint_pass(
                        generated_summary_blueprint, "display_name"
                    ).style,
                    "better_inventory_curio_stat_1": blueprint_pass(
                        generated_summary_blueprint, "better_inventory_curio_stat_1"
                    ).style,
                }
            ),
        }
    )
    globals_.master_item_lookup_count = 0
    generated_summary_blueprint.init(
        None,
        generated_summary_widget,
        curio_element,
        None,
        None,
        lua.table_from({}),
        None,
        generated_summary_blueprint,
    )
    assert (
        generated_summary_widget.content.better_inventory_generated_curio_name
        == "(+19% HP) Stamina Regen, Sprint, Gunners DR"
    )
    assert "12%" not in (
        generated_summary_widget.content.better_inventory_generated_curio_name
    )
    assert globals_.master_item_lookup_count == 4

    # "Added to Wargear" popup (Accurate Curio Names integration): the real
    # runtime hook titles a granted Curio like its card, and nothing else.
    runtime_path = PROJECT_ROOT / "scripts" / "mods" / "BetterInventory" / "BetterInventory_runtime.lua"
    runtime_source = runtime_path.read_text(encoding="utf-8")
    hook_start = runtime_source.index("local NotificationFeed = optional_require(")
    notification_hook = runtime_source[hook_start : runtime_source.index("\nend\n\nreturn Runtime")]
    # Free names in the block resolve to these globals; padding keeps the real
    # line numbers so coverage is attributed to the runtime module.
    globals_.TestNotificationLayout = layout
    lua.execute(
        """
        saved_global_mod, saved_global_layout = mod, Layout
        mod = setmetatable({hook = function(_, object, method, handler)
            notification_hook = handler
        end}, {__index = test_mod})
        Layout = TestNotificationLayout
        function optional_require() return {_generate_notification_data = function() end} end
        function ensure_class_method(class) return type(class) == "table" end
        """
    )
    lua.execute(
        "\n" * runtime_source[:hook_start].count("\n") + notification_hook,
        name=str(runtime_path),
    )
    lua.execute(
        """
        function notify(message_type, data)
            return notification_hook(function()
                return {texts = {{display_name = "Wayfarer's Seal"}, {display_name = "Exalted"}}}
            end, nil, message_type, data)
        end
        """
    )
    notify = globals_.notify
    granted = lua.table_from({"item": curio_element.item, "reason": "purchase"})
    mod.settings.curio_notification_name_format = "original"
    assert notify("item_granted", curio_element.item).texts[1].display_name == "Wayfarer's Seal"
    mod.settings.curio_notification_name_format = "primary_and_perks"
    titled = notify("item_granted", granted)
    assert titled.texts[1].display_name == "(+19% HP) Stamina Regen, Sprint, Gunners DR"
    assert titled.texts[2].display_name == "Exalted"
    mod.settings.curio_notification_name_format = "primary"
    assert notify("item_granted", curio_element.item).texts[1].display_name == "+19% HP"
    assert notify("currency", curio_element.item).texts[1].display_name == "Wayfarer's Seal"
    weapon = lua.table_from({"item_type": "WEAPON_MELEE"})
    assert notify("item_granted", weapon).texts[1].display_name == "Wayfarer's Seal"
    assert layout.generated_curio_name(mod, curio_element.item, "original") is None
    mod.settings.curio_notification_name_format = None
    lua.execute(
        "mod, Layout, optional_require, ensure_class_method = saved_global_mod, saved_global_layout, nil, nil"
    )

    mod.settings.remove_curio_stat_plus_signs = True
    generated_summary_blueprint.update_data(
        None, generated_summary_widget, curio_element
    )
    assert generated_summary_widget.content.better_inventory_generated_curio_name.startswith(
        "(19% HP)"
    )
    mod.settings.remove_curio_stat_plus_signs = False

    mod.settings.curio_display_profile = "title_only"
    title_only_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    title_only_size = layout.configure_item_blueprint(mod, title_only_blueprint, 640)
    assert not blueprint_passes_with_prefix(
        title_only_blueprint, "better_inventory_curio_stat_"
    )
    assert title_only_size[2] == 110
    assert blueprint_pass(title_only_blueprint, "display_name").visibility_function(
        generated_summary_widget.content
    ) is True

    mod.settings.curio_name_format = "original"
    title_only_original_blueprint = lua.eval("table.clone")(
        globals_.raw_test_blueprint
    )
    layout.configure_item_blueprint(mod, title_only_original_blueprint, 640)
    title_only_widget = lua.table_from(
        {
            "content": lua.table_from({}),
            "style": lua.table_from(
                {
                    "display_name": blueprint_pass(
                        title_only_original_blueprint, "display_name"
                    ).style,
                }
            ),
        }
    )
    globals_.master_item_lookup_count = 0
    title_only_original_blueprint.init(
        None,
        title_only_widget,
        curio_element,
        None,
        None,
        lua.table_from({}),
        None,
        title_only_original_blueprint,
    )
    assert globals_.master_item_lookup_count == 0

    mod.settings.curio_display_profile = "primary"

    curio_stat_pass.change_function(curio_widget.content, curio_stat_pass.style)
    assert tuple(curio_stat_pass.style.text_color[index] for index in range(1, 5)) == (
        255,
        235,
        85,
        85,
    )

    mod.settings.curio_health_color_r = 12
    mod.settings.curio_health_color_g = 34
    mod.settings.curio_health_color_b = 56
    blueprint.update_data(test_grid, curio_widget, curio_element)
    curio_stat_pass.change_function(curio_widget.content, curio_stat_pass.style)
    assert tuple(curio_stat_pass.style.text_color[index] for index in range(1, 5)) == (
        255,
        12,
        34,
        56,
    )
    mod.settings.curio_health_color_r = 235
    mod.settings.curio_health_color_g = 85
    mod.settings.curio_health_color_b = 85

    mod.settings.simplify_curio_primary_stat_text = False
    curio_element.item.perks[1].id = "content/items/perks/test_health"
    full_primary_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, full_primary_blueprint, 640)
    full_primary_style = blueprint_pass(
        full_primary_blueprint, "better_inventory_curio_stat_1"
    ).style
    full_primary_widget = lua.table_from(
        {
            "content": lua.table_from({}),
            "style": lua.table_from(
                {
                    "display_name": blueprint_pass(
                        full_primary_blueprint, "display_name"
                    ).style,
                    "better_inventory_curio_stat_1": full_primary_style,
                }
            ),
        }
    )
    full_primary_blueprint.init(
        None,
        full_primary_widget,
        curio_element,
        None,
        None,
        lua.table_from({}),
        None,
        full_primary_blueprint,
    )
    assert full_primary_widget.content.better_inventory_curio_stat_1 == "+19% Max Health"
    assert (
        full_primary_widget.content.better_inventory_curio_stat_2
        == "+5% Maximum Health"
    )
    curio_element.item.perks[1].id = (
        "content/items/perks/test_stamina_regeneration"
    )
    mod.settings.simplify_curio_primary_stat_text = True

    primary_color_expectations = {
        "content/items/traits/test_toughness": (255, 105, 200, 235),
        "content/items/traits/test_wounds": (255, 190, 105, 230),
        "content/items/traits/test_stamina": (255, 235, 205, 80),
    }

    for trait_id, expected_color in primary_color_expectations.items():
        curio_element.item.traits[1].id = trait_id
        blueprint.update_data(test_grid, curio_widget, curio_element)
        curio_stat_pass.change_function(curio_widget.content, curio_stat_pass.style)
        assert tuple(
            curio_stat_pass.style.text_color[index] for index in range(1, 5)
        ) == expected_color

    secondary_color_expectations = {
        "gadget_health_increase": (255, 235, 85, 85),
        "gadget_innate_health_increase": (255, 235, 85, 85),
        "gadget_toughness_increase": (255, 105, 200, 235),
        "gadget_innate_toughness_increase": (255, 105, 200, 235),
        "gadget_toughness_regen_delay": (255, 105, 200, 235),
        "gadget_innate_max_wounds_increase": (255, 190, 105, 230),
        "gadget_stamina_increase": (255, 235, 205, 80),
        "gadget_stamina_regeneration": (255, 235, 205, 80),
        "gadget_sprint_cost_reduction": (255, 235, 205, 80),
        "gadget_block_cost_reduction": (255, 235, 205, 80),
        "gadget_damage_reduction_vs_flamers": (255, 255, 94, 132),
        "gadget_damage_reduction_vs_snipers": (255, 255, 94, 132),
        "gadget_damage_reduction_vs_grenadiers": (255, 255, 94, 132),
        "gadget_damage_reduction_vs_hounds": (255, 255, 94, 132),
        "gadget_damage_reduction_vs_mutants": (255, 255, 94, 132),
        "gadget_damage_reduction_vs_gunners": (255, 255, 94, 132),
        "gadget_damage_reduction_vs_bombers": (255, 255, 94, 132),
        "gadget_corruption_resistance": (255, 190, 105, 230),
        "gadget_permanent_damage_resistance": (255, 190, 105, 230),
        "gadget_cooldown_reduction": (255, 105, 210, 120),
        "gadget_mission_xp_increase": (255, 250, 189, 142),
        "gadget_mission_credits_increase": (255, 250, 189, 142),
        "gadget_mission_reward_gear_instead_of_weapon_increase": (255, 250, 189, 142),
        "gadget_revive_speed_increase": (255, 220, 230, 210),
    }

    for trait_id, expected_color in secondary_color_expectations.items():
        color = layout.curio_secondary_color(mod, trait_id)
        assert tuple(color[index] for index in range(1, 5)) == expected_color

    unknown_color = layout.curio_secondary_color(mod, "future_unknown_curio_perk")
    assert tuple(unknown_color[index] for index in range(1, 5)) == (255, 220, 230, 210)

    mod.settings.curio_secondary_color_mode = "single"
    mod.settings.curio_secondary_text_color_r = 21
    mod.settings.curio_secondary_text_color_g = 43
    mod.settings.curio_secondary_text_color_b = 65
    single_color = layout.curio_secondary_color(mod, "gadget_damage_reduction_vs_gunners")
    assert tuple(single_color[index] for index in range(1, 5)) == (255, 21, 43, 65)
    mod.settings.curio_secondary_color_mode = "category"
    mod.settings.curio_secondary_text_color_r = 220
    mod.settings.curio_secondary_text_color_g = 230
    mod.settings.curio_secondary_text_color_b = 210

    curio_element.item.traits[1].id = "content/items/traits/test_wounds"
    blueprint.update_data(test_grid, curio_widget, curio_element)
    assert curio_widget.content.better_inventory_curio_stat_1 == "+1 Wound"
    curio_element.item.traits[1].id = "content/items/traits/test_stamina"
    blueprint.update_data(test_grid, curio_widget, curio_element)
    assert curio_widget.content.better_inventory_curio_stat_1 == "+2 Stamina"

    mod.settings.curio_display_profile = "detailed"
    detailed_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, detailed_blueprint, 640)

    detailed_styles = {
        "display_name": blueprint_pass(detailed_blueprint, "display_name").style,
    }

    for index in range(1, 5):
        style_id = f"better_inventory_curio_stat_{index}"
        detailed_styles[style_id] = blueprint_pass(detailed_blueprint, style_id).style
        assert detailed_styles[style_id].word_wrap is False
        assert (
            detailed_styles[style_id].size[1]
            > detailed_styles[style_id].better_inventory_max_text_width
        )

    assert tuple(
        detailed_styles["better_inventory_curio_stat_2"].text_color[index]
        for index in range(1, 5)
    ) == (255, 220, 230, 210)

    mod.settings.curio_secondary_text_color_r = 21
    mod.settings.curio_secondary_text_color_g = 43
    mod.settings.curio_secondary_text_color_b = 65
    custom_curio_color_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, custom_curio_color_blueprint, 640)
    custom_curio_secondary_style = blueprint_pass(
        custom_curio_color_blueprint, "better_inventory_curio_stat_2"
    ).style
    assert tuple(
        custom_curio_secondary_style.text_color[index] for index in range(1, 5)
    ) == (255, 21, 43, 65)
    mod.settings.curio_secondary_text_color_r = 220
    mod.settings.curio_secondary_text_color_g = 230
    mod.settings.curio_secondary_text_color_b = 210

    detailed_widget = lua.table_from(
        {
            "content": lua.table_from({}),
            "style": lua.table_from(detailed_styles),
        }
    )
    detailed_blueprint.init(
        None,
        detailed_widget,
        curio_element,
        None,
        None,
        lua.table_from({}),
        None,
        detailed_blueprint,
    )

    assert not blueprint_pass(detailed_blueprint, "display_name").visibility_function(
        detailed_widget.content
    )
    assert blueprint_pass(detailed_blueprint, "item_level").visibility_function(
        detailed_widget.content
    )
    assert not blueprint_pass(
        detailed_blueprint, "sub_display_name"
    ).visibility_function(detailed_widget.content)

    for index in range(1, 5):
        stat_pass = blueprint_pass(
            detailed_blueprint, f"better_inventory_curio_stat_{index}"
        )
        assert stat_pass.visibility_function(detailed_widget.content)
        stat_pass.change_function(detailed_widget.content, stat_pass.style)

    assert tuple(
        detailed_styles["better_inventory_curio_stat_2"].text_color[index]
        for index in range(1, 5)
    ) == (255, 235, 205, 80)
    assert tuple(
        detailed_styles["better_inventory_curio_stat_3"].text_color[index]
        for index in range(1, 5)
    ) == (255, 235, 205, 80)
    assert tuple(
        detailed_styles["better_inventory_curio_stat_4"].text_color[index]
        for index in range(1, 5)
    ) == (255, 255, 94, 132)

    # Detailed Curios reserve a two-line name area above all four stat rows even
    # when Name It is absent. Name It migration is owned by the customization
    # module, so layout rendering only consumes BetterInventory records.
    globals_.test_name_it_mod = lua.execute(
        """
        return {
            is_enabled = function() return true end,
            get_custom_name = function(item, is_sub)
                if item and item.item_type == "GADGET" then
					return item.test_custom_name or "First Curio"
                end

                if item and item.item_type == "WEAPON_MELEE" and not is_sub then
                    return "Custom Blade"
                end
            end,
        }
        """
    )

    mod.settings.curio_name_format = "primary_and_perks"
    mod.settings.curio_generated_name_respect_custom_names = True
    mod.settings.enable_custom_item_name_and_colors = False
    curio_element.item.traits[1].id = "content/items/traits/test_health"
    curio_element.item.perks[1].id = "content/items/perks/test_stamina_regeneration"
    curio_element.item.perks[2].id = "content/items/perks/test_sprint_efficiency"
    curio_element.item.perks[3].id = "content/items/perks/test_gunners"
    generated_summary_blueprint.update_data(
        None, generated_summary_widget, curio_element
    )
    assert generated_summary_widget.content.display_name == "First Curio"
    assert (
        generated_summary_widget.content.better_inventory_generated_curio_name
        == "(+19% HP) Stamina Regen, Sprint, Gunners DR"
    )
    mod.settings.curio_generated_name_respect_custom_names = False
    generated_summary_blueprint.update_data(
        None, generated_summary_widget, curio_element
    )
    assert generated_summary_widget.content.display_name != "First Curio"
    assert generated_summary_widget.content.better_inventory_curio_has_custom_name is True
    mod.settings.enable_custom_item_name_and_colors = True
    mod.settings.curio_generated_name_respect_custom_names = True
    mod.settings.curio_name_format = "original"
    mod.settings.curio_display_profile = "detailed"

    mod.settings.curio_rarity_rating_mode = "full_horizontal"
    rated_curio_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    rated_curio_configuration = lua.table_from({"slot_kind": "curio"})
    layout.configure_item_blueprint(
        mod, rated_curio_blueprint, 640, rated_curio_configuration
    )
    rated_curio_title = blueprint_pass(
        rated_curio_blueprint, "better_inventory_name_it_curio_name"
    ).style
    rated_curio_rating = blueprint_pass(
        rated_curio_blueprint, "better_inventory_curio_rarity_rating"
    ).style
    rated_curio_primary = blueprint_pass(
        rated_curio_blueprint, "better_inventory_curio_stat_1"
    ).style
    assert rated_curio_rating.offset[2] == 7 + rated_curio_title.size[2]
    assert rated_curio_primary.offset[2] == (
        rated_curio_rating.offset[2] + 20
    )
    mod.settings.curio_rarity_rating_mode = "off"

    name_it_curio_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    name_it_curio_size = layout.configure_item_blueprint(mod, name_it_curio_blueprint, 640)
    name_it_title_pass = blueprint_pass(
        name_it_curio_blueprint, "better_inventory_name_it_curio_name"
    )
    name_it_primary_pass = blueprint_pass(
        name_it_curio_blueprint, "better_inventory_curio_stat_1"
    )
    assert name_it_curio_size[2] >= 139
    assert name_it_title_pass.style.word_wrap is True
    assert name_it_title_pass.style.text_fit_with is False
    assert tuple(
        name_it_title_pass.style.text_color[index] for index in range(1, 5)
    ) == (
        255,
        220,
        230,
        210,
    )
    assert name_it_title_pass.style.size[2] >= 40
    assert name_it_primary_pass.style.offset[2] == 7 + name_it_title_pass.style.size[2]

    name_it_curio_styles = {
        "display_name": blueprint_pass(name_it_curio_blueprint, "display_name").style,
        "better_inventory_name_it_curio_name": name_it_title_pass.style,
    }
    for index in range(1, 5):
        style_id = f"better_inventory_curio_stat_{index}"
        name_it_curio_styles[style_id] = blueprint_pass(
            name_it_curio_blueprint, style_id
        ).style
    name_it_curio_widget = lua.table_from(
        {"content": lua.table_from({}), "style": lua.table_from(name_it_curio_styles)}
    )
    name_it_curio_blueprint.init(
        None,
        name_it_curio_widget,
        curio_element,
        None,
        None,
        lua.table_from({}),
        None,
        name_it_curio_blueprint,
    )
    assert name_it_curio_widget.content.display_name == "Mechanicus Icon"
    assert name_it_curio_widget.content.better_inventory_name_it_curio_name_text == "Mechanicus Icon"
    assert name_it_title_pass.visibility_function(name_it_curio_widget.content) is True

    long_name_it_curio_item = lua.eval("table.clone")(curio_element.item)
    long_name_it_curio_item.test_custom_name = "Guardian of the Hateful Reliquary"
    long_name_it_curio_element = lua.table_from(
        {
            "test_display_name": "Guardian of the Hateful Reliquary",
            "item": long_name_it_curio_item,
        }
    )
    name_it_curio_blueprint.init(
        None,
        name_it_curio_widget,
        long_name_it_curio_element,
        None,
        None,
        lua.table_from({}),
        None,
        name_it_curio_blueprint,
    )
    assert name_it_curio_widget.content.display_name == "Guardian of the Hateful Reliquary"
    assert (
        name_it_curio_widget.content.better_inventory_name_it_curio_name_text.count("\n")
        == 1
    )

    # A rename/recolor refresh refits the title and restores the preferred font
    # size, which the fitter otherwise only ever shrinks.
    name_it_curio_widget.content.display_name = "Icon"
    name_it_title_pass.style.font_size = 9
    assert layout.refresh_item_customization(
        mod, name_it_curio_widget, long_name_it_curio_element, None, lua.table_from({})
    )
    assert name_it_curio_widget.content.display_name == "Icon"
    assert name_it_title_pass.style.font_size == 16

    character_overview_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_native_item_blueprint(
        mod,
        character_overview_blueprint,
        193,
        lua.table_from({"character_overview": True}),
    )
    assert all(
        character_overview_blueprint.pass_template[index].style_id
        != "better_inventory_name_it_curio_name"
        for index in range(1, len(character_overview_blueprint.pass_template) + 1)
    )

    # Character Overview can replace its five maximum-potential modifier rows
    # with the same single dump-stat label used by grid and Armoury cards.
    mod.settings.character_overview_show_only_dump_stat = True
    mod.settings.character_overview_dump_stat_horizontal_offset = -45
    mod.settings.character_overview_dump_stat_font_scale_percent = 150
    mod.settings.character_overview_dump_stat_color_r = 10
    mod.settings.character_overview_dump_stat_color_g = 20
    mod.settings.character_overview_dump_stat_color_b = 30
    dump_only_overview_blueprint = lua.eval("table.clone")(
        globals_.raw_test_blueprint
    )
    dump_only_overview_blueprint.pass_template[
        len(dump_only_overview_blueprint.pass_template) + 1
    ] = lua.table_from(
        {
            "pass_type": "text",
            "style_id": "better_inventory_quick_look_card_dump_stat",
            "value_id": "better_inventory_quick_look_card_dump_stat",
            "style": lua.table_from({}),
            "visibility_function": lua.eval("function() return false end"),
        }
    )
    layout.configure_native_item_blueprint(
        mod,
        dump_only_overview_blueprint,
        193,
        lua.table_from({"character_overview": True}),
    )
    overview_dump_pass = blueprint_pass(
        dump_only_overview_blueprint,
        "better_inventory_quick_look_card_dump_stat",
    )
    assert overview_dump_pass is not None
    assert overview_dump_pass.style.horizontal_alignment == "right"
    assert overview_dump_pass.style.vertical_alignment == "bottom"
    assert overview_dump_pass.style.text_horizontal_alignment == "center"
    assert overview_dump_pass.style.offset[1] == -46
    assert overview_dump_pass.style.size[1] == 66
    assert (
        overview_dump_pass.style.offset[1]
        - overview_dump_pass.style.size[1] * 0.5
        == -79
    )
    assert overview_dump_pass.style.font_size == 20
    assert overview_dump_pass.style.size[2] == 24
    assert tuple(
        overview_dump_pass.style.text_color[index] for index in range(1, 5)
    ) == (255, 10, 20, 30)
    assert sum(
        dump_only_overview_blueprint.pass_template[index].style_id
        == "better_inventory_quick_look_card_dump_stat"
        for index in range(1, len(dump_only_overview_blueprint.pass_template) + 1)
    ) == 1
    assert all(
        not str(dump_only_overview_blueprint.pass_template[index].style_id).startswith(
            "better_inventory_weapon_modifier_"
        )
        for index in range(1, len(dump_only_overview_blueprint.pass_template) + 1)
    )
    overview_dump_content = lua.eval(
        """
        {
            element = {
                item = {
                    item_type = "WEAPON_RANGED",
                    expertise = 320,
                    projected_values = { 80, 80, 60, 80, 80 }
                }
            }
        }
        """
    )
    assert overview_dump_pass.visibility_function(overview_dump_content) is True
    assert overview_dump_content.better_inventory_quick_look_card_dump_stat == "CLVD 60"
    mod.settings.character_overview_show_only_dump_stat = False
    mod.settings.character_overview_dump_stat_horizontal_offset = 0
    mod.settings.character_overview_dump_stat_font_scale_percent = 100
    mod.settings.character_overview_dump_stat_color_r = 255
    mod.settings.character_overview_dump_stat_color_g = 94
    mod.settings.character_overview_dump_stat_color_b = 132

    name_it_weapon_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, name_it_weapon_blueprint, 640)
    name_it_weapon_widget = lua.table_from(
        {
            "content": lua.table_from({}),
            "style": lua.table_from(
                {
                    "display_name": blueprint_pass(
                        name_it_weapon_blueprint, "display_name"
                    ).style,
                }
            ),
        }
    )
    name_it_weapon_blueprint.init(
        None,
        name_it_weapon_widget,
        narrow_weapon_element,
        None,
        None,
        lua.table_from({}),
        None,
        name_it_weapon_blueprint,
    )
    assert name_it_weapon_widget.content.display_name.endswith(" Mk VI")

    # With BetterInventory customization disabled, Name It owns naming and its
    # values remain visible in BetterInventory-rendered grid cards.
    mod.settings.enable_custom_item_name_and_colors = False
    name_it_weapon_blueprint.init(
        None,
        name_it_weapon_widget,
        narrow_weapon_element,
        None,
        None,
        lua.table_from({}),
        None,
        name_it_weapon_blueprint,
    )
    assert name_it_weapon_widget.content.display_name == "Custom Blade"
    name_it_curio_blueprint.init(
        None,
        name_it_curio_widget,
        curio_element,
        None,
        None,
        lua.table_from({}),
        None,
        name_it_curio_blueprint,
    )
    assert name_it_curio_widget.content.display_name == "First Curio"
    mod.settings.enable_custom_item_name_and_colors = True

    better_inventory_name_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, better_inventory_name_blueprint, 640)
    better_inventory_name_widget = lua.table_from(
        {
            "content": lua.table_from({}),
            "style": lua.table_from(
                {
                    "display_name": blueprint_pass(
                        better_inventory_name_blueprint, "display_name"
                    ).style,
                }
            ),
        }
    )
    better_inventory_name_blueprint.init(
        None,
        better_inventory_name_widget,
        narrow_weapon_element,
        None,
        None,
        lua.table_from({}),
        None,
        better_inventory_name_blueprint,
    )
    assert better_inventory_name_widget.content.display_name.endswith(" Mk VI")
    globals_.test_name_it_mod = None

    # BetterInventory's standalone record supplies the name and both colors
    # when Name It is absent.
    layout.set_item_customization_provider(
        lua.execute(
            """
            preserve_test_shading = true
            item_customization_get_calls = 0
            return {
                get = function(_, gear_id)
                    item_customization_get_calls = item_customization_get_calls + 1
                    if gear_id == "custom-weapon" then
                        return {
                            name = "Emerald Blade",
                            name_color = { 255, 10, 20, 30 },
                            background_color = { 255, 40, 50, 60 },
                            background_preserve_shading = preserve_test_shading,
                        }
                    elseif gear_id == "custom-curio" then
                        return {
                            name = "Reliquary Prime",
                        }
                    elseif gear_id == "background-only-weapon" then
                        return {
                            background_color = { 255, 40, 50, 60 },
                        }
                    elseif gear_id == "name-only-weapon" then
                        return {
                            name_color = { 255, 10, 20, 30 },
                        }
                    elseif gear_id == "single-line-weapon" then
                        return {
                            name = "John Darktide\\nHelbore Lasgun Mk VI",
                        }
                    elseif gear_id == "renamed-without-mark" then
                        return {
                            name = "Emerald Blade",
                        }
                    end
                end,
            }
            """
        )
    )
    custom_curio_element = lua.eval("table.clone")(curio_element)
    custom_curio_element.item.gear_id = "custom-curio"
    mod.settings.curio_name_format = "primary_and_perks"
    mod.settings.curio_generated_name_respect_custom_names = True
    generated_summary_blueprint.update_data(
        None, generated_summary_widget, custom_curio_element
    )
    assert generated_summary_widget.content.display_name == "Reliquary Prime"
    assert (
        generated_summary_widget.content.better_inventory_generated_curio_name
        == "(+19% HP) Stamina Regen, Sprint, Gunners DR"
    )
    mod.settings.curio_generated_name_respect_custom_names = False
    generated_summary_blueprint.update_data(
        None, generated_summary_widget, custom_curio_element
    )
    assert generated_summary_widget.content.display_name.startswith("(+19% HP)")
    mod.settings.curio_generated_name_respect_custom_names = True
    mod.settings.curio_name_format = "original"

    custom_weapon_element = lua.eval("table.clone")(narrow_weapon_element)
    custom_weapon_element.item.gear_id = "custom-weapon"
    custom_weapon_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, custom_weapon_blueprint, 640)
    blueprint_pass(custom_weapon_blueprint, "display_name").style.text_color = lua.table_from([255, 220, 230, 210])
    blueprint_pass(custom_weapon_blueprint, "background").style.color = lua.table_from([255, 1, 2, 3])
    blueprint_pass(custom_weapon_blueprint, "background_gradient").style.color = lua.table_from([255, 4, 5, 6])
    blueprint_pass(custom_weapon_blueprint, "rarity_tag").style.color = lua.table_from([255, 200, 10, 10])
    custom_weapon_styles = {
        "display_name": blueprint_pass(custom_weapon_blueprint, "display_name").style,
        "background": blueprint_pass(custom_weapon_blueprint, "background").style,
        "background_gradient": blueprint_pass(custom_weapon_blueprint, "background_gradient").style,
        "rarity_tag": blueprint_pass(custom_weapon_blueprint, "rarity_tag").style,
    }
    custom_weapon_widget = lua.table_from(
        {"content": lua.table_from({}), "style": lua.table_from(custom_weapon_styles)}
    )
    custom_weapon_blueprint.init(
        None,
        custom_weapon_widget,
        custom_weapon_element,
        None,
        None,
        lua.table_from({}),
        None,
        custom_weapon_blueprint,
    )
    assert custom_weapon_widget.content.display_name == "Emerald Blade"
    assert tuple(custom_weapon_widget.style.display_name.text_color[index] for index in range(1, 5)) == (255, 10, 20, 30)
    assert tuple(custom_weapon_widget.style.background.color[index] for index in range(1, 5)) == (255, 1, 2, 3)
    assert tuple(custom_weapon_widget.style.background_gradient.color[index] for index in range(1, 5)) == (255, 40, 50, 60)
    assert tuple(custom_weapon_widget.style.rarity_tag.color[index] for index in range(1, 5)) == (255, 40, 50, 60)

    # Custom names and backgrounds own only their explicitly configured field.
    # Background-only records preserve GSC verdict text, including later grade
    # changes, while name-only records preserve GSC's current card background.
    background_only_element = lua.eval("table.clone")(narrow_weapon_element)
    background_only_element.item.gear_id = "background-only-weapon"
    background_only_widget = lua.table_from(
        {
            "content": lua.table_from({"element": background_only_element}),
            "style": lua.table_from(
                {
                    "display_name": lua.table_from(
                        {"text_color": lua.table_from([255, 210, 160, 40])}
                    ),
                    "background_gradient": lua.table_from(
                        {"color": lua.table_from([255, 210, 160, 40])}
                    ),
                    "rarity_tag": lua.table_from(
                        {"color": lua.table_from([255, 210, 160, 40])}
                    ),
                }
            ),
        }
    )
    layout.apply_item_customization_style(
        mod, background_only_widget, background_only_element
    )
    assert tuple(
        background_only_widget.style.display_name.text_color[index]
        for index in range(1, 5)
    ) == (255, 210, 160, 40)
    background_only_widget.style.display_name.text_color = lua.table_from(
        [255, 240, 190, 20]
    )
    background_only_widget.style.background_gradient.color = lua.table_from(
        [255, 170, 170, 170]
    )
    assert layout.reapply_tracked_item_customization_style(
        mod, background_only_widget
    ) is True
    assert tuple(
        background_only_widget.style.display_name.text_color[index]
        for index in range(1, 5)
    ) == (255, 240, 190, 20)
    assert tuple(
        background_only_widget.style.background_gradient.color[index]
        for index in range(1, 5)
    ) == (255, 40, 50, 60)

    name_only_element = lua.eval("table.clone")(narrow_weapon_element)
    name_only_element.item.gear_id = "name-only-weapon"
    name_only_widget = lua.table_from(
        {
            "content": lua.table_from({"element": name_only_element}),
            "style": lua.table_from(
                {
                    "display_name": lua.table_from(
                        {"text_color": lua.table_from([255, 210, 160, 40])}
                    ),
                    "background_gradient": lua.table_from(
                        {"color": lua.table_from([255, 210, 160, 40])}
                    ),
                    "rarity_tag": lua.table_from(
                        {"color": lua.table_from([255, 210, 160, 40])}
                    ),
                }
            ),
        }
    )
    layout.apply_item_customization_style(mod, name_only_widget, name_only_element)
    name_only_widget.style.display_name.text_color = lua.table_from(
        [255, 170, 170, 170]
    )
    name_only_widget.style.background_gradient.color = lua.table_from(
        [255, 240, 190, 20]
    )
    assert layout.reapply_tracked_item_customization_style(
        mod, name_only_widget
    ) is True
    assert tuple(
        name_only_widget.style.display_name.text_color[index]
        for index in range(1, 5)
    ) == (255, 10, 20, 30)
    assert tuple(
        name_only_widget.style.background_gradient.color[index]
        for index in range(1, 5)
    ) == (255, 240, 190, 20)

    # GSC 1.1.2 tracks the card after BI's blueprint initializer returns and
    # deliberately repaints BI custom colors. Explicit per-item name/background
    # colors are reapplied from that card's next normal blueprint update and
    # remain highest priority without scanning every widget in the grid.
    layout.apply_item_customization_style(mod, custom_weapon_widget, custom_weapon_element)
    custom_weapon_widget.style.display_name.text_color = lua.table_from([255, 210, 160, 40])
    custom_weapon_widget.style.background_gradient.color = lua.table_from([255, 210, 160, 40])
    custom_weapon_widget.style.rarity_tag.color = lua.table_from([255, 210, 160, 40])
    updates_before_gsc_reapply = globals_.sentinel_update_calls
    custom_weapon_blueprint.update(None, custom_weapon_widget)
    assert globals_.sentinel_update_calls == updates_before_gsc_reapply + 1
    assert tuple(custom_weapon_widget.style.display_name.text_color[index] for index in range(1, 5)) == (255, 10, 20, 30)
    assert tuple(custom_weapon_widget.style.background_gradient.color[index] for index in range(1, 5)) == (255, 40, 50, 60)
    assert tuple(custom_weapon_widget.style.rarity_tag.color[index] for index in range(1, 5)) == (255, 40, 50, 60)

    # Later asynchronous GSC verdict repaints are detected on this customized
    # widget even when no ownership callback had a chance to queue it.
    custom_weapon_widget.style.background_gradient.color = lua.table_from([255, 180, 180, 180])
    custom_weapon_widget.style.rarity_tag.color = lua.table_from([255, 180, 180, 180])
    custom_weapon_blueprint.update(None, custom_weapon_widget)
    assert tuple(custom_weapon_widget.style.background_gradient.color[index] for index in range(1, 5)) == (255, 40, 50, 60)
    assert tuple(custom_weapon_widget.style.rarity_tag.color[index] for index in range(1, 5)) == (255, 40, 50, 60)

    # Retained custom cards repair later repaints from their normal update.
    custom_weapon_widget.style.background_gradient.color = lua.table_from([255, 170, 170, 170])
    custom_weapon_blueprint.update(None, custom_weapon_widget)
    assert tuple(custom_weapon_widget.style.background_gradient.color[index] for index in range(1, 5)) == (255, 40, 50, 60)

    # Explicit per-item colors outrank GSC independently of tier-background
    # ownership state. Cover startup/reload windows where GSC already repainted
    # a retained widget before BI's integration state settled.
    custom_weapon_widget.style.display_name.text_color = lua.table_from([255, 210, 160, 40])
    custom_weapon_widget.style.background_gradient.color = lua.table_from([255, 210, 160, 40])
    custom_weapon_widget.style.rarity_tag.color = lua.table_from([255, 210, 160, 40])
    assert layout.reapply_tracked_item_customization_style(mod, custom_weapon_widget) is True
    assert tuple(custom_weapon_widget.style.display_name.text_color[index] for index in range(1, 5)) == (255, 10, 20, 30)
    assert tuple(custom_weapon_widget.style.background_gradient.color[index] for index in range(1, 5)) == (255, 40, 50, 60)
    assert tuple(custom_weapon_widget.style.rarity_tag.color[index] for index in range(1, 5)) == (255, 40, 50, 60)

    # Alpha is UI animation state, not color ownership. Hover fade alone must
    # not trigger another customization repaint.
    custom_weapon_widget.style.background_gradient.color[1] = 128
    assert layout.reapply_tracked_item_customization_style(mod, custom_weapon_widget) is False
    assert custom_weapon_widget.style.background_gradient.color[1] == 128

    # Reconciliation can recover a customized retained widget even without an
    # earlier weak-table tracking record.
    untracked_custom_widget = lua.table_from(
        {
            "content": lua.table_from({"element": custom_weapon_element}),
            "style": lua.table_from(
                {
                    "display_name": lua.table_from(
                        {
                            "text_color": lua.table_from([255, 210, 160, 40]),
                            "default_color": lua.table_from([255, 210, 160, 40]),
                            "hover_color": lua.table_from([255, 210, 160, 40]),
                        }
                    ),
                    "background_gradient": lua.table_from(
                        {"color": lua.table_from([255, 210, 160, 40])}
                    ),
                    "rarity_tag": lua.table_from(
                        {"color": lua.table_from([255, 210, 160, 40])}
                    ),
                }
            ),
        }
    )
    assert layout.reapply_tracked_item_customization_style(mod, untracked_custom_widget) is True
    assert tuple(untracked_custom_widget.style.display_name.text_color[index] for index in range(1, 5)) == (255, 10, 20, 30)
    assert tuple(untracked_custom_widget.style.background_gradient.color[index] for index in range(1, 5)) == (255, 40, 50, 60)

    # Ordinary cards are the common frame-update path. Cache the negative
    # customization result so their normal blueprint update does not query the
    # customization store every frame. Event-driven invalidation makes the
    # next update observe a later customization change.
    ordinary_element = lua.eval("table.clone")(narrow_weapon_element)
    ordinary_element.item.gear_id = "ordinary-weapon"
    ordinary_widget = lua.table_from(
        {
            "content": lua.table_from({"element": ordinary_element}),
            "style": lua.table_from(
                {
                    "display_name": lua.table_from(
                        {"text_color": lua.table_from([255, 210, 160, 40])}
                    ),
                    "background_gradient": lua.table_from(
                        {"color": lua.table_from([255, 210, 160, 40])}
                    ),
                    "rarity_tag": lua.table_from(
                        {"color": lua.table_from([255, 210, 160, 40])}
                    ),
                }
            ),
        }
    )
    calls_before_ordinary = globals_.item_customization_get_calls
    layout.apply_item_customization_style(mod, ordinary_widget, ordinary_element)
    assert globals_.item_customization_get_calls == calls_before_ordinary + 1
    for _ in range(120):
        assert layout.reapply_tracked_item_customization_style(mod, ordinary_widget) is False
    assert globals_.item_customization_get_calls == calls_before_ordinary + 1
    layout.invalidate_item_customization_tracking()
    assert layout.reapply_tracked_item_customization_style(mod, ordinary_widget) is False
    assert globals_.item_customization_get_calls == calls_before_ordinary + 2

    # The opt-in title policy normalizes line breaks, shrinks only to the
    # configured minimum, and truncates the custom base while preserving Mark.
    mod.settings.force_weapon_name_single_line = True
    single_line_weapon_element = lua.eval("table.clone")(narrow_weapon_element)
    single_line_weapon_element.item.gear_id = "single-line-weapon"
    single_line_weapon_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, single_line_weapon_blueprint, 640)
    single_line_name_style = blueprint_pass(
        single_line_weapon_blueprint, "display_name"
    ).style
    single_line_name_style.size[1] = 145
    single_line_weapon_widget = lua.table_from(
        {
            "content": lua.table_from({}),
            "style": lua.table_from({"display_name": single_line_name_style}),
        }
    )
    single_line_weapon_blueprint.init(
        None,
        single_line_weapon_widget,
        single_line_weapon_element,
        None,
        None,
        lua.table_from({}),
        None,
        single_line_weapon_blueprint,
    )
    assert "\n" not in single_line_weapon_widget.content.display_name
    assert single_line_weapon_widget.content.display_name.endswith("\u00a0Mk\u00a0VI")
    assert " " not in single_line_weapon_widget.content.display_name
    assert "..." in single_line_weapon_widget.content.display_name
    assert single_line_weapon_widget.style.display_name.font_size == 12
    assert single_line_weapon_widget.content.better_inventory_full_display_name == (
        "John Darktide Helbore Lasgun Mk VI"
    )
    single_line_rendered_width = globals_.TestText.text_width(
        None,
        single_line_weapon_widget.content.display_name,
        single_line_weapon_widget.style.display_name,
        lua.table_from([1000000, 30]),
        True,
    )
    # A full preferred-font glyph remains free at the right edge. This models
    # the three-column Slug spill where the final mark character wrapped even
    # though the crop helper considered the title an exact-width fit.
    assert single_line_rendered_width <= 145 - 16

    # Nexus report (fcknexusmods): a custom name the user typed without the
    # Mark must not get it re-appended.
    renamed_element = lua.eval("table.clone")(narrow_weapon_element)
    renamed_element.item.gear_id = "renamed-without-mark"
    renamed_widget = lua.table_from(
        {
            "content": lua.table_from({}),
            "style": lua.table_from({"display_name": single_line_name_style}),
        }
    )
    single_line_weapon_blueprint.init(
        None,
        renamed_widget,
        renamed_element,
        None,
        None,
        lua.table_from({}),
        None,
        single_line_weapon_blueprint,
    )
    assert renamed_widget.content.better_inventory_full_display_name == "Emerald Blade"
    assert "Mk" not in renamed_widget.content.display_name
    # Same rule on the Name It fallback (no BI record): never append a Mark to
    # its primary name, but keep one the user typed.
    mod.settings.enable_custom_item_name_and_colors = False
    globals_.test_name_it_mod = lua.execute(
        """
        return {
            get_custom_name = function(item, is_sub)
                if not is_sub then return test_name_it_weapon_name end
            end,
        }
        """
    )
    for typed_name in ("Emerald Blade", "Emerald Blade Mk VI"):
        globals_.test_name_it_weapon_name = typed_name
        single_line_weapon_blueprint.init(
            None,
            renamed_widget,
            renamed_element,
            None,
            None,
            lua.table_from({}),
            None,
            single_line_weapon_blueprint,
        )
        assert renamed_widget.content.better_inventory_full_display_name == typed_name
        assert ("Mk" in renamed_widget.content.display_name) == typed_name.endswith(" Mk VI")
    globals_.test_name_it_mod = None
    globals_.test_name_it_weapon_name = None
    mod.settings.enable_custom_item_name_and_colors = True
    mod.settings.force_weapon_name_single_line = False

    globals_.preserve_test_shading = False
    layout.apply_item_customization_style(mod, custom_weapon_widget, custom_weapon_element)
    assert tuple(custom_weapon_widget.style.background.color[index] for index in range(1, 5)) == (255, 40, 50, 60)

    # Reusing a Character Overview card for another gear ID must discard the
    # first item's custom colors and rebuild from the card's native baseline.
    replacement_weapon_element = lua.eval("table.clone")(narrow_weapon_element)
    replacement_weapon_element.item.gear_id = "replacement-weapon"
    custom_weapon_blueprint.update_data(
        None, custom_weapon_widget, replacement_weapon_element
    )
    assert tuple(
        custom_weapon_widget.style.display_name.text_color[index]
        for index in range(1, 5)
    ) == (255, 220, 230, 210)
    assert tuple(
        custom_weapon_widget.style.background.color[index] for index in range(1, 5)
    ) == (255, 1, 2, 3)
    assert tuple(
        custom_weapon_widget.style.background_gradient.color[index]
        for index in range(1, 5)
    ) == (255, 4, 5, 6)

    # The same reused widget can then acquire the original item's overrides
    # again without treating the previous custom color as its native baseline.
    custom_weapon_blueprint.update_data(
        None, custom_weapon_widget, custom_weapon_element
    )
    assert tuple(
        custom_weapon_widget.style.background_gradient.color[index]
        for index in range(1, 5)
    ) == (255, 40, 50, 60)

    # Weapon information always keeps its native background/shader; only the
    # gradient tint and optional rarity keyword receive the custom color.
    weapon_information_widget = lua.table_from(
        {
            "content": lua.table_from({"sub_display_name": "Maccabian Mk IV"}),
            "style": lua.table_from(
                {
                    "background": lua.table_from(
                        {"color": lua.table_from([255, 7, 8, 9])}
                    ),
                    "gradient_background": lua.table_from(
                        {"color": lua.table_from([255, 11, 12, 13])}
                    ),
                    "rarity_name": lua.table_from(
                        {"text_color": lua.table_from([255, 14, 15, 16])}
                    ),
                }
            )
        }
    )
    weapon_title_widget = lua.table_from(
        {
            "content": lua.table_from({"weapon_display_name": "Dueling Sword"}),
            "style": lua.table_from(
                {
                    "weapon_display_name": lua.table_from(
                        {"text_color": lua.table_from([255, 17, 18, 19])}
                    )
                }
            )
        }
    )
    weapon_stats = lua.table_from(
        {
            "_grid_widgets": lua.table_from([weapon_information_widget]),
            "_widgets_by_name": lua.table_from(
                {"grid_divider_top_weapon": weapon_title_widget}
            ),
        }
    )
    assert layout.apply_weapon_information_customization(
        mod, weapon_stats, custom_weapon_element.item
    ) is True
    assert tuple(weapon_information_widget.style.background.color[index] for index in range(1, 5)) == (255, 7, 8, 9)
    assert tuple(weapon_information_widget.style.gradient_background.color[index] for index in range(1, 5)) == (255, 40, 50, 60)
    assert tuple(weapon_information_widget.style.rarity_name.text_color[index] for index in range(1, 5)) == (255, 40, 50, 60)
    assert tuple(weapon_title_widget.style.weapon_display_name.text_color[index] for index in range(1, 5)) == (255, 10, 20, 30)
    assert weapon_title_widget.content.weapon_display_name == "Emerald Blade"
    mod.settings.custom_item_override_weapon_information_color = False
    layout.apply_weapon_information_customization(mod, weapon_stats, custom_weapon_element.item)
    assert tuple(weapon_information_widget.style.gradient_background.color[index] for index in range(1, 5)) == (255, 11, 12, 13)
    assert tuple(weapon_information_widget.style.rarity_name.text_color[index] for index in range(1, 5)) == (255, 40, 50, 60)
    mod.settings.custom_item_override_weapon_rarity_keyword_color = False
    layout.apply_weapon_information_customization(mod, weapon_stats, custom_weapon_element.item)
    assert tuple(weapon_information_widget.style.rarity_name.text_color[index] for index in range(1, 5)) == (255, 14, 15, 16)
    mod.settings.custom_item_override_weapon_information_name_color = False
    layout.apply_weapon_information_customization(mod, weapon_stats, custom_weapon_element.item)
    assert tuple(weapon_title_widget.style.weapon_display_name.text_color[index] for index in range(1, 5)) == (255, 17, 18, 19)

    # Clearing a Name It "sub" name restores the native subtitle on refresh
    # when the Mark is not appended to the name (that path returned early).
    previous_append_mark = mod.settings.append_mark_to_name
    mod.settings.append_mark_to_name = False
    sub_name_record = lua.table_from({"name": "Tide", "name_target": "sub"})
    lua.globals().sub_name_record = sub_name_record
    layout.set_item_customization_provider(
        lua.eval("{get = function(_, gear_id) return gear_id == 'sub-name-weapon' and sub_name_record or nil end}")
    )
    sub_name_element = lua.eval("table.clone")(narrow_weapon_element)
    sub_name_element.item.gear_id = "sub-name-weapon"
    sub_name_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, sub_name_blueprint, 640)
    sub_name_widget = lua.table_from({"content": lua.table_from({}), "style": lua.table_from({})})
    sub_name_blueprint.init(None, sub_name_widget, sub_name_element, None, None, lua.table_from({}), None, sub_name_blueprint)
    assert sub_name_widget.content.sub_display_name == "Tide"
    sub_name_record.name = None
    sub_name_record.name_target = None
    assert layout.refresh_item_customization(mod, sub_name_widget, sub_name_element)
    assert sub_name_widget.content.sub_display_name == "Catachan • Mk VI", sub_name_widget.content.sub_display_name
    mod.settings.append_mark_to_name = previous_append_mark
    layout.set_item_customization_provider(None)

    mod.settings.show_curio_item_level = False
    hidden_curio_level_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, hidden_curio_level_blueprint, 640)
    hidden_curio_level_widget = lua.table_from(
        {
            "content": lua.table_from({}),
            "style": lua.table_from(
                {
                    "display_name": blueprint_pass(
                        hidden_curio_level_blueprint, "display_name"
                    ).style,
                }
            ),
        }
    )
    hidden_curio_level_blueprint.init(
        None,
        hidden_curio_level_widget,
        curio_element,
        None,
        None,
        lua.table_from({}),
        None,
        hidden_curio_level_blueprint,
    )
    assert not blueprint_pass(
        hidden_curio_level_blueprint, "item_level"
    ).visibility_function(hidden_curio_level_widget.content)
    assert blueprint_pass(
        hidden_curio_level_blueprint, "item_level"
    ).visibility_function(narrow_weapon_widget.content)

    mod.settings.enable_grid_layout = False
    native_hidden_curio_level_blueprint = lua.eval("table.clone")(
        globals_.raw_test_blueprint
    )
    layout.configure_item_blueprint(mod, native_hidden_curio_level_blueprint, 640)
    assert not blueprint_pass(
        native_hidden_curio_level_blueprint, "item_level"
    ).visibility_function(hidden_curio_level_widget.content)

    mod.settings.show_curio_item_level = True
    native_visible_curio_level_blueprint = lua.eval("table.clone")(
        globals_.raw_test_blueprint
    )
    layout.configure_item_blueprint(mod, native_visible_curio_level_blueprint, 640)
    assert blueprint_pass(
        native_visible_curio_level_blueprint, "item_level"
    ).visibility_function(detailed_widget.content)
    mod.settings.enable_grid_layout = True

    assert (
        detailed_widget.content.better_inventory_full_curio_stat_4
        == "+20% Gunners DR"
    )

    # Chinese game text has none of the English terms; the trait id decides instead.
    # Languages without short labels keep the game's own text.
    chinese = "\u4f24\u5bb3\u6297\u6027\uff08\u70ae\u624b\uff09+15%"
    globals_.chinese_description = chinese
    for language, compacted in (("zh-cn", True), ("de", False)):
        globals_.game_language = language
        text = lua.execute(
            """
            local previous = Managers
            Managers = {localization = {language = function() return game_language end}}
            local value = test_mod:io_dofile("BetterInventory/scripts/mods/BetterInventory/BetterInventory_layout_content").compact_curio_description(
                test_mod, {id = "gadget_damage_reduction_vs_gunners", description = chinese_description}, "heavy")
            Managers = previous
            return value
            """
        )
        assert text == ("+15% Gunners DR" if compacted else chinese), (language, text)

    # The same trait at the same tier is described once while a view is open.
    description_calls = lua.execute(
        """
        local content = test_mod:io_dofile("BetterInventory/scripts/mods/BetterInventory/BetterInventory_layout_content")
        local native, calls = TestItems.trait_description, 0
        TestItems.trait_description = function(...) calls = calls + 1 return native(...) end
        content.clear_runtime_caches()
        local trait = {id = "gadget_cooldown_reduction"}
        for _ = 1, 10 do content.trait_description(trait, {id = "gadget_cooldown_reduction", rarity = 4, value = 1}) end
        local repeated = calls
        content.trait_description(trait, {id = "gadget_cooldown_reduction", rarity = 3, value = 1})
        local other_tier = calls
        content.clear_runtime_caches()
        content.trait_description(trait, {id = "gadget_cooldown_reduction", rarity = 4, value = 1})
        TestItems.trait_description = native
        return repeated, other_tier, calls
        """
    )
    assert description_calls == (1, 2, 3), description_calls

    compact_curio_standard, compact_curio_heavy = (
        layout.compact_curio_perk_search_terms(
            mod, "gadget_cooldown_reduction", "+3% Combat Ability Regeneration"
        )
    )
    assert compact_curio_standard is None
    assert compact_curio_heavy == "Ability Regen"
    assert layout.compact_curio_perk_search_terms(mod, "future_curio_perk", "") == (
        None,
        None,
    )
    assert layout.compact_curio_perk_search_terms(
        mod, "gadget_mission_xp_increase", "+10% Experience"
    ) == ("Experience", "XP")
    assert layout.curio_trait_search_terms(
        mod, "gadget_innate_health_increase"
    ) == ("Health", "health")
    assert layout.curio_trait_search_terms(
        mod, "gadget_innate_max_wounds_increase"
    ) == ("Wound", "wound wounds")
    assert layout.curio_trait_search_terms(mod, "future_curio_trait") == (
        None,
        None,
    )

    heavy_perk_expectations = {
        "content/items/perks/test_ability_regen": "+4% Ability Regen",
        "content/items/perks/test_toughness_regen": "+30% Tough Regen",
        "content/items/perks/test_corruption_resistance": "+15% Corruption DR",
        "content/items/perks/test_grimoires": "+20% Grim Corruption DR",
        "content/items/perks/test_block_efficiency": "+12% Block",
        "content/items/perks/test_sprint_efficiency": "+15% Sprint",
        "content/items/perks/test_stamina_regeneration": "+12% Stamina Regen",
        "content/items/perks/test_curio_reward": "+15% Curio as Reward",
        "content/items/perks/test_ordo_dockets": "+8% Ordo Dockets",
        "content/items/perks/test_revive_speed": "+10% Revive Speed",
    }

    for trait_id, expected_text in heavy_perk_expectations.items():
        curio_element.item.perks[3].id = trait_id
        detailed_blueprint.update_data(test_grid, detailed_widget, curio_element)
        actual_text = detailed_widget.content.better_inventory_full_curio_stat_4
        assert actual_text == expected_text, f"{trait_id}: expected {expected_text!r}, got {actual_text!r}"

    curio_element.item.perks[3].id = "content/items/perks/test_gunners"
    detailed_blueprint.update_data(test_grid, detailed_widget, curio_element)

    mod.settings.curio_stat_compression = "compression"
    compression_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, compression_blueprint, 640)
    compression_styles = {
        "display_name": blueprint_pass(compression_blueprint, "display_name").style,
    }
    for index in range(1, 5):
        style_id = f"better_inventory_curio_stat_{index}"
        compression_styles[style_id] = blueprint_pass(compression_blueprint, style_id).style
    compression_widget = lua.table_from(
        {"content": lua.table_from({}), "style": lua.table_from(compression_styles)}
    )
    compression_blueprint.init(
        None,
        compression_widget,
        curio_element,
        None,
        None,
        lua.table_from({}),
        None,
        compression_blueprint,
    )
    assert (
        compression_widget.content.better_inventory_full_curio_stat_4
        == "+20% Gunners Resistance"
    )

    mod.settings.columns = 5
    mod.settings.curio_stat_compression = "none"
    narrow_detailed_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, narrow_detailed_blueprint, 640)
    narrow_detailed_styles = {
        "display_name": blueprint_pass(
            narrow_detailed_blueprint, "display_name"
        ).style,
    }

    for index in range(1, 5):
        style_id = f"better_inventory_curio_stat_{index}"
        narrow_detailed_styles[style_id] = blueprint_pass(
            narrow_detailed_blueprint, style_id
        ).style

    narrow_detailed_widget = lua.table_from(
        {
            "content": lua.table_from({}),
            "style": lua.table_from(narrow_detailed_styles),
        }
    )
    narrow_detailed_blueprint.init(
        None,
        narrow_detailed_widget,
        curio_element,
        None,
        None,
        lua.table_from({}),
        None,
        narrow_detailed_blueprint,
    )
    assert (
        narrow_detailed_widget.content.better_inventory_full_curio_stat_4
        == "+20% Damage Resistance (Gunners)"
    )
    assert narrow_detailed_widget.content.better_inventory_curio_stat_4.endswith(
        "..."
    )
    assert "\n" not in narrow_detailed_widget.content.better_inventory_curio_stat_4
    mod.settings.columns = 3
    mod.settings.curio_stat_compression = "heavy"

    # The quality line and the rarity rating share a row, so the rating wins.
    mod.settings.curio_display_profile = "primary"
    mod.settings.show_curio_quality = True
    rating_mode_before = mod.settings.curio_rarity_rating_mode
    for rating_mode, quality_shown in (("off", True), ("full_horizontal", False)):
        mod.settings.curio_rarity_rating_mode = rating_mode
        quality_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
        layout.configure_item_blueprint(mod, quality_blueprint, 640)
        assert blueprint_pass(
            quality_blueprint, "sub_display_name"
        ).visibility_function(curio_content) is quality_shown
    mod.settings.curio_rarity_rating_mode = rating_mode_before
    mod.settings.show_curio_quality = False

    mod.settings.favorite_marker_position = "bottom_left"
    bottom_favorite_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, bottom_favorite_blueprint, 640)
    bottom_favorite_pass = blueprint_pass(
        bottom_favorite_blueprint, "favorite_icon"
    )
    assert bottom_favorite_pass.style.horizontal_alignment == "left"
    assert bottom_favorite_pass.style.vertical_alignment == "bottom"
    assert (bottom_favorite_pass.style.offset[1], bottom_favorite_pass.style.offset[2]) == (
        12,
        -5,
    )
    bottom_myfavorites_hotspot = blueprint_pass(
        bottom_favorite_blueprint, "myfav_hotspot"
    )
    assert bottom_myfavorites_hotspot.style.horizontal_alignment == "left"
    assert bottom_myfavorites_hotspot.style.vertical_alignment == "bottom"
    assert tuple(
        bottom_myfavorites_hotspot.style.offset[index] for index in range(1, 4)
    ) == (12, -5, 17)
    mod.settings.favorite_marker_position = "above_rating"

    # Nexus (Gruberix): weapons get their own power-number toggle; Curios keep theirs.
    mod.settings.show_weapon_item_level = False
    for grid_layout in (True, False):
        mod.settings.enable_grid_layout = grid_layout
        hidden_weapon_level_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
        layout.configure_item_blueprint(mod, hidden_weapon_level_blueprint, 640)
        hidden_weapon_level_pass = blueprint_pass(hidden_weapon_level_blueprint, "item_level")
        assert not hidden_weapon_level_pass.visibility_function(narrow_weapon_widget.content)
        assert hidden_weapon_level_pass.visibility_function(detailed_widget.content)
    mod.settings.enable_grid_layout = True

    # Nexus (Gruberix): bottom-right marker takes the power number's place when
    # the card hides it and sits just above it when the number is shown.
    mod.settings.favorite_marker_position = "bottom_right"
    right_favorite_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, right_favorite_blueprint, 640)
    right_favorite_pass = blueprint_pass(right_favorite_blueprint, "favorite_icon")
    assert right_favorite_pass.style.horizontal_alignment == "right"
    assert right_favorite_pass.style.vertical_alignment == "bottom"
    right_level_style = blueprint_pass(right_favorite_blueprint, "item_level").style
    right_base_y = right_level_style.offset[2]
    right_raised_y = right_base_y - right_level_style.font_size - 4
    right_hotspot = blueprint_pass(right_favorite_blueprint, "myfav_hotspot")
    assert right_hotspot.style.horizontal_alignment == "right"
    assert right_hotspot.style.vertical_alignment == "bottom"
    right_runtime_style = lua.table_from({"offset": lua.table_from([-8, 0, 16])})
    right_hidden_content = lua.table_from({"item_level": "500", "better_inventory_is_weapon": True, "better_inventory_is_curio": False, "better_inventory_myfavorites_hotspot_style": lua.table_from({"offset": lua.table_from([-8, 0, 17])})})
    right_favorite_pass.change_function(right_hidden_content, right_runtime_style, None, 0)
    assert right_runtime_style.offset[2] == right_base_y
    assert right_hidden_content.better_inventory_myfavorites_hotspot_style.offset[2] == right_base_y
    mod.settings.show_weapon_item_level = True
    shown_level_blueprint = lua.eval("table.clone")(globals_.raw_test_blueprint)
    layout.configure_item_blueprint(mod, shown_level_blueprint, 640)
    blueprint_pass(shown_level_blueprint, "favorite_icon").change_function(right_hidden_content, right_runtime_style, None, 0)
    assert right_runtime_style.offset[2] == right_raised_y
    right_hidden_content.item_level = ""
    blueprint_pass(shown_level_blueprint, "favorite_icon").change_function(right_hidden_content, right_runtime_style, None, 0)
    assert right_runtime_style.offset[2] == right_base_y
    mod.settings.favorite_marker_position = "above_rating"

    grid = lua.table_from({"_menu_settings": lua.table_from({})})
    layout.configure_grid(mod, grid)
    assert (grid._menu_settings.grid_spacing[1], grid._menu_settings.grid_spacing[2]) == (10, 10)

    # DMF formats every localized value through string.format. Literal percent
    # signs therefore need to be escaped as %% in the source string.
    localization = load_localization(lua, LOCALIZATION_PATH)
    format_string = lua.eval("string.format")

    for _, localized_values in localization.items():
        format_string(localized_values["en"])
        format_string(localized_values["zh-cn"])

    # Use the real Overview + Layout + Rarity modules over native-shaped slots.
    overview_path = LAYOUT_PATH.parent / "BetterInventory_character_overview_ui.lua"
    globals_.TestOverviewUI = lua.execute(overview_path.read_text(encoding="utf-8"), name=str(overview_path))
    overview_model_path = LAYOUT_PATH.parent / "BetterInventory_character_overview.lua"
    globals_.TestOverviewModel = lua.execute(overview_model_path.read_text(encoding="utf-8"), name=str(overview_model_path))
    globals_.TestOverviewLayout = layout
    assert lua.execute(r"""
        local overview = TestOverviewUI
        local settings = test_mod.settings
        settings.weapon_rarity_rating_mode = "off"
        settings.curio_rarity_rating_mode = "off"
        settings.character_overview_weapon_rarity_rating_mode = "compact_horizontal"
        settings.character_overview_curio_rarity_rating_mode = "full_horizontal"
        settings.curio_display_profile = "detailed"
        settings.name_it_force_curio_name_in_detailed_mode = true
        settings.character_overview_curio_font_size_percent = 110
        settings.character_overview_use_native_curio_overlay = false
        settings.show_pattern_mark = false
        settings.show_weapon_perks = true
        local native = table.clone(raw_test_blueprint)
        -- Darktide's title starts with a negative, right-aligned X offset.
        local native_title_pass = overview.pass_by_style_id(native.pass_template, "display_name")
        native_title_pass.pass_type = "text"
        local native_title = native_title_pass.style
        native_title.horizontal_alignment = "right"
        native_title.offset = {-20, 10, 5}
        native_title.size = {native.size[1] - 40, 40}
        local gadget = table.clone(native)
        gadget.size = {193, 250}
        overview.configure({
            mod = test_mod, Layout = TestOverviewLayout, Text = TestText,
            CharacterOverview = TestOverviewModel,
            InventoryViewContentBlueprints = {item_slot = native, gadget_item_slot = gadget},
            ItemBlueprintGenerator = function() return {item = native} end,
        })
        local function pass(bp, id)
            return overview.pass_by_style_id(bp.pass_template, id)
        end
        local function widget(bp)
            local w = {content = {}, style = {}}
            for _, p in ipairs(bp.pass_template) do
                if p.style_id then w.style[p.style_id] = table.clone(p.style) end
            end
            return w
        end
        local weapon = overview.character_overview_weapon_blueprint(nil, "melee")
        local rating = pass(weapon, "better_inventory_weapon_rarity_rating")
        assert(rating and weapon.size[2] == 130)
        assert(rating.style.offset[2] == 32 and rating.style.offset[3] == 31)
        assert(rating.style.offset[1] + rating.style.size[1] < weapon.size[1] - 40)
        local perk = pass(weapon, "better_inventory_weapon_perk_1").style
        assert(perk.offset[1] + perk.better_inventory_max_text_width < rating.style.offset[1])
        local w = widget(weapon)
        local element = {item = {item_type = "WEAPON_MELEE", rarity = 5}, test_display_name = "Sword"}
        weapon.init({_ui_renderer = {}}, w, element, nil, nil, {})
        assert(w.content.better_inventory_weapon_rarity_rating == "T ★★★★★")
        element.item = {item_type = "WEAPON_MELEE", rarity = 2}
        weapon.update_data({_ui_renderer = {}}, w, element)
        assert(w.content.better_inventory_weapon_rarity_rating == "T ★★")
        settings.character_overview_weapon_rarity_rating_mode = "full_horizontal"
        weapon = overview.character_overview_weapon_blueprint(nil, "ranged")
        w = widget(weapon)
        element.item.test_rarity_name = string.rep("Long localized name ", 40)
        weapon.init({_ui_renderer = {}}, w, element, nil, nil, {})
        assert(w.style.better_inventory_weapon_rarity_rating.font_size == 8)
        assert(w.content.better_inventory_weapon_rarity_rating == "L ★★")
        settings.character_overview_weapon_rarity_rating_mode = "off"
        assert(not pass(overview.character_overview_weapon_blueprint(nil, "melee"), "better_inventory_weapon_rarity_rating"))
        settings.character_overview_weapon_rarity_rating_mode = "overview_vertical"
        local vertical = overview.character_overview_weapon_blueprint(nil, "melee")
        local vr = pass(vertical, "better_inventory_weapon_rarity_rating").style
        assert(vr.offset[1] == 8 and vr.size[2] == 112 and vertical.size[2] == 130)
        assert(vr.line_spacing == 0.9 + 1 / 16 and vr.vertical_alignment == "top" and vr.text_vertical_alignment == "top" and vr.offset[2] == 7)
        assert(pass(vertical, "display_name").style.offset[2] == pass(weapon, "display_name").style.offset[2] - 3)
        assert(pass(vertical, "display_name").style.text_horizontal_alignment == "left")
        local left = math.huge
        for _, p in ipairs(vertical.pass_template) do
            if type(p.style_id) == "string" and p.style_id:find("better_inventory_weapon_perk_", 1, true) == 1 then left = math.min(left, p.style.offset[1]) end
        end
        assert(pass(vertical, "display_name").style.offset[1] == left)
        assert(pass(vertical, "better_inventory_weapon_perk_1").style.offset[1] == pass(weapon, "better_inventory_weapon_perk_1").style.offset[1] + 18)
        local vw = widget(vertical)
        vertical.init({_ui_renderer = {}}, vw, element, nil, nil, {})
        assert(vw.content.better_inventory_weapon_rarity_rating == "L\n★\n★")
        element.item.rarity = 6
        vertical.update_data({_ui_renderer = {}}, vw, element)
        assert(vw.content.better_inventory_weapon_rarity_rating == "L" .. string.rep("\n★", 6))
        assert(vw.style.better_inventory_weapon_rarity_rating.font_size == 16)
        local icons_checked = 0
        for _, p in ipairs(vertical.pass_template) do
            local original = p.style_id and pass(weapon, p.style_id)
            if p.pass_type == "texture" and original and p.style and p.style.size and original.style.size then
                assert(p.style.size[1] == original.style.size[1] and p.style.size[2] == original.style.size[2])
                icons_checked = icons_checked + 1
            end
        end
        assert(icons_checked > 0)
        -- Loudeman: hiding perks must retain the title inset beside the stars.
        for _, kind in ipairs({"melee", "ranged"}) do
            for _, blessing_mode in ipairs({"off", "icons", "text", "ranked_text"}) do
                settings.weapon_blessing_display_mode = blessing_mode
                for _, show_perks in ipairs({true, false}) do
                    settings.show_weapon_perks = show_perks
                    for _, show_ranks in ipairs({true, false}) do
                        settings.show_weapon_perk_rank_symbols = show_ranks
                        local candidate = overview.character_overview_weapon_blueprint(nil, kind)
                        local title = pass(candidate, "display_name").style
                        local stars = pass(candidate, "better_inventory_weapon_rarity_rating").style
                        assert(title.horizontal_alignment == "left" and title.text_horizontal_alignment == "left")
                        assert(title.offset[1] == 33, "weapon title lost its left inset when perks were hidden")
                        assert(title.offset[1] >= stars.offset[1] + stars.size[1] + 3)
                        assert(title.offset[1] + title.size[1] <= candidate.size[1] - 15,
                            string.format("title bounds: x=%s width=%s card=%s", title.offset[1], title.size[1], candidate.size[1]))
                        assert(title.offset[2] == 7 and candidate.size[2] == 130)
                        assert((pass(candidate, "better_inventory_weapon_perk_1") ~= nil) == show_perks)
                    end
                end
            end
        end
        settings.show_weapon_perks = true
        settings.show_weapon_perk_rank_symbols = true
        settings.weapon_blessing_display_mode = "ranked_text"
        assert(pass(native, "display_name").style.offset[1] == -20)
        -- Overview blessings have equal gaps below the title; large icons stay put.
        settings.secondary_text_font_size = 13
        settings.weapon_perk_rank_icon_size = 16
        settings.weapon_perk_vertical_spacing = 2
        settings.weapon_blessing_text_vertical_spacing = 2
        for _, rating_mode in ipairs({"off", "compact_horizontal", "full_horizontal", "overview_vertical"}) do
            settings.character_overview_weapon_rarity_rating_mode = rating_mode
            for _, kind in ipairs({"melee", "ranged"}) do
                for _, blessing_mode in ipairs({"text", "ranked_text"}) do
                    settings.weapon_blessing_display_mode = blessing_mode
                    settings.show_weapon_perks = true
                    local with_perks = overview.character_overview_weapon_blueprint(nil, kind)
                    settings.show_weapon_perks = false
                    local without_perks = overview.character_overview_weapon_blueprint(nil, kind)
                    local title = pass(without_perks, "display_name").style
                    local first = pass(without_perks, "better_inventory_blessing_text_1").style
                    local second = pass(without_perks, "better_inventory_blessing_text_2").style
                    local height = without_perks.size[2]
                    local first_top = height + first.offset[2] - first.size[2]
                    local second_top = height + second.offset[2] - second.size[2]
                    local title_gap = first_top - title.offset[2] - title.font_size
                    local row_gap = second_top - height - first.offset[2]
                    local bottom_gap = height - 8 - (height + second.offset[2])
                    assert(title_gap > 0 and row_gap > 0 and bottom_gap > 0)
                    assert(math.abs(title_gap - row_gap) < 0.001 and math.abs(row_gap - bottom_gap) < 0.001,
                        "overview blessing rows do not have equal title, row, and bottom gaps")
                    for i = 1, 2 do
                        local id = "better_inventory_blessing_text_" .. i
                        local shifted = pass(without_perks, id).style
                        local perk = pass(with_perks, "better_inventory_weapon_perk_" .. i).style
                        assert(shifted.offset[2] > perk.offset[2], "overview blessing should sit below the former perk row")
                        assert(shifted.offset[2] < pass(with_perks, id).style.offset[2])
                        local rank = pass(without_perks, "better_inventory_blessing_rank_" .. i)
                        if rank then assert(rank.style.offset[2] == shifted.offset[2]) end
                        local icon_id = "better_inventory_blessing_" .. i
                        assert(pass(without_perks, icon_id).style.offset[2] == pass(with_perks, icon_id).style.offset[2])
                    end
                    for _, id in ipairs({"display_name", "icon", "item_level"}) do
                        assert(pass(without_perks, id).style.offset[2] == pass(with_perks, id).style.offset[2])
                    end
                    -- The shared native inventory path keeps its blessing positions.
                    local plain_with = table.clone(native)
                    settings.show_weapon_perks = true
                    TestOverviewLayout.configure_native_item_blueprint(test_mod, plain_with, native.size[1])
                    local plain_without = table.clone(native)
                    settings.show_weapon_perks = false
                    TestOverviewLayout.configure_native_item_blueprint(test_mod, plain_without, native.size[1])
                    assert(pass(plain_with, "better_inventory_blessing_text_1").style.offset[2] == pass(plain_without, "better_inventory_blessing_text_1").style.offset[2])
                end
            end
        end
        settings.show_weapon_perks = true
        settings.weapon_blessing_display_mode = "ranked_text"
        for _, overlay in ipairs({false, true}) do
            settings.character_overview_use_native_curio_overlay = overlay
            for _, scale in ipairs({50, 110, 150}) do
                settings.character_overview_curio_font_size_percent = scale
                settings.character_overview_curio_rarity_rating_mode = "off"
                local plain = overview.character_overview_curio_blueprint()
                settings.character_overview_curio_rarity_rating_mode = "full_horizontal"
                local rated = overview.character_overview_curio_blueprint()
                local row = pass(rated, "better_inventory_curio_rarity_rating")
                assert(row and rated.size[2] == plain.size[2])
                local previous = pass(plain, "better_inventory_curio_stat_1").style.offset[2]
                assert(row.style.offset[2] == previous - 3.5)
                for i = 1, 4 do
                    local id = "better_inventory_curio_stat_" .. i
                    assert(pass(rated, id).style.offset[2] == pass(plain, id).style.offset[2] + row.style.size[2])
                end
                -- Building again must not accumulate offsets on shared native templates.
                local repeated = overview.character_overview_curio_blueprint()
                assert(pass(repeated, "better_inventory_curio_stat_1").style.offset[2] == previous + row.style.size[2])
            end
        end
        local curio = overview.character_overview_curio_blueprint()
        local cw = widget(curio)
        curio.init({_ui_renderer = {}}, cw, {item = {item_type = "GADGET", rarity = 3}, test_display_name = "Curio"}, nil, nil, {})
        assert(string.find(cw.content.better_inventory_curio_rarity_rating, "★★★", 1, true))
        assert(cw.content.better_inventory_weapon_rarity_rating == "")
        settings.curio_display_profile = "title_only"
        local title_only = overview.character_overview_curio_blueprint()
        assert(pass(title_only, "better_inventory_curio_rarity_rating").style.offset[2] > pass(title_only, "display_name").style.offset[2])
        -- Overview Curios: a long rarity name shrinks or falls back to its stars, and the
        -- title is left whole for the overview's own two-line fit.
        local native_text_width = TestText.text_width
        TestText.text_width = function(_, value, style) return #value * style.font_size end
        local wide = widget(title_only)
        title_only.init({_ui_renderer = {}}, wide, {item = {item_type = "GADGET", rarity = 3}, test_display_name = "Guardian Nocturnus (Reliquary)"}, nil, nil, {})
        TestText.text_width = native_text_width
        assert(wide.content.better_inventory_curio_rarity_rating == wide.content.better_inventory_rarity_rating_compact)
        assert(wide.content.better_inventory_name_fit == nil)
        assert(overview.is_visual_setting("character_overview_curio_rarity_rating_mode"))
        assert(overview.is_visual_setting("weapon_rarity_rating_opacity"))
        assert(TestRarityRating.horizontal_rows(test_mod, {character_overview = true}, "weapon") == 0)
        local markers = {
            content = {element = {slot = {name = "slot_attachment_1"}}, better_inventory_native_curio_overlay_enabled = true},
            style = {
                equipped_icon = {horizontal_alignment = "right", vertical_alignment = "top", offset = {-8, 8, 20}, size = {28, 28}},
                favorite_icon = {horizontal_alignment = "right", vertical_alignment = "top", offset = {-8, 125, 20}, size = {28, 28}},
                better_inventory_curio_stat_1 = {offset = {16, 110, 31}},
                maxstatmark_max_inv = {vertical_alignment = "center", offset = {-6, 0, 20}},
                maxstatmark_max_equipped = {vertical_alignment = "top", offset = {-8, 8, 20}},
            },
        }
        for i = 1, 3 do
            overview.synchronize_character_overview_equipped_icon(markers, false)
            assert(markers.style.equipped_icon.offset[2] == 108)
            for _, id in ipairs({"maxstatmark_max_inv", "maxstatmark_max_equipped"}) do
                assert(markers.style[id].offset[2] == 148)
                assert(markers.style[id].vertical_alignment == "top")
            end
        end
        markers.style.better_inventory_curio_stat_1.offset[2] = 150
        overview.synchronize_character_overview_equipped_icon(markers, false)
        assert(markers.style.maxstatmark_max_inv.offset[2] == 171)
        markers.content.element.slot.name = "slot_primary"
        markers.style.maxstatmark_max_inv.offset[2] = 0
        overview.synchronize_character_overview_equipped_icon(markers, false)
        assert(markers.style.maxstatmark_max_inv.offset[2] == 0)
        markers.content.element.slot.name = "slot_attachment_1"
        markers.content.better_inventory_native_curio_overlay_enabled = false
        overview.synchronize_character_overview_equipped_icon(markers, false)
        assert(markers.style.maxstatmark_max_inv.offset[2] == 0)
        markers.content.element.slot.name = "slot_primary"
        markers.style.better_inventory_weapon_rarity_rating = {better_inventory_rating_vertical = true}
        markers.style.maxstatmark_max_inv.size = {28, 28}
        for i = 1, 3 do
            overview.synchronize_character_overview_equipped_icon(markers, false)
            assert(markers.style.maxstatmark_max_inv.offset[2] == -8)
            assert(markers.style.equipped_icon.offset[2] == 13)
            assert(markers.style.equipped_icon.offset[1] == -6)
        end
        -- First load: unset Character Overview settings resolve to the data.lua
        -- defaults (vertical rating, native Curio overlay, two-line Curio names).
        local keys = {"character_overview_weapon_rarity_rating_mode", "character_overview_use_native_curio_overlay", "character_overview_curio_name_mode", "name_it_force_curio_name_in_detailed_mode", "curio_display_profile"}
        local saved = {}
        for _, key in ipairs(keys) do saved[key] = settings[key]; settings[key] = nil end
        settings.curio_display_profile = "detailed"
        local unset_vertical = pass(overview.character_overview_weapon_blueprint(nil, "melee"), "better_inventory_weapon_rarity_rating").style
        assert(unset_vertical.offset[1] == 8 and unset_vertical.size[2] == 112)
        local unset_curio = overview.character_overview_curio_blueprint()
        local unset_widget = widget(unset_curio)
        unset_curio.init({_ui_renderer = {}}, unset_widget, {item = {item_type = "GADGET", rarity = 3}, test_display_name = "Curio"}, nil, nil, {})
        assert(unset_widget.content.better_inventory_native_curio_overlay_enabled == true)
        settings.name_it_force_curio_name_in_detailed_mode = false
        settings.character_overview_curio_name_mode = "two_lines"
        local two_lines_offset = pass(overview.character_overview_curio_blueprint(), "better_inventory_curio_stat_1").style.offset[2]
        settings.character_overview_curio_name_mode = nil
        assert(pass(overview.character_overview_curio_blueprint(), "better_inventory_curio_stat_1").style.offset[2] == two_lines_offset)
        local unset_markers = {
            content = {element = {slot = {name = "slot_attachment_1"}}},
            style = {
                equipped_icon = {horizontal_alignment = "right", vertical_alignment = "top", offset = {-8, 8, 20}, size = {28, 28}},
                favorite_icon = {horizontal_alignment = "right", vertical_alignment = "top", offset = {-8, 125, 20}, size = {28, 28}},
                better_inventory_curio_stat_1 = {offset = {16, 110, 31}},
                maxstatmark_max_inv = {vertical_alignment = "center", offset = {-6, 0, 20}},
            },
        }
        overview.synchronize_character_overview_equipped_icon(unset_markers, false)
        assert(unset_markers.style.maxstatmark_max_inv.offset[2] == 148)
        for _, key in ipairs(keys) do settings[key] = saved[key] end
        return true
    """)
    # Cruncher screenshot: Execution and Unstoppable Force are separate rows.
    # Exercise the shared init/rebind path and retain wrapping only when it fits.
    hammer = lua.eval("table.clone")(narrow_weapon_element)
    hammer.item.traits[1].id = "Execution"
    hammer.item.traits[2].id = "Unstoppable Force"
    mod.settings.single_column_blessing_icons_on_right = True
    mod.settings.truncate_long_blessing_names = False
    mod.settings.secondary_text_font_size = 13
    for route in ("native", "grid", "store", "overview"):
        for auto_fit in (False, True):
            mod.settings.auto_fit_long_blessing_names = auto_fit
            mod.settings.character_overview_blessing_name_mode = "two_lines"
            mod.settings.weapon_blessing_display_mode = "ranked_text"
            candidate = lua.eval("table.clone")(globals_.raw_test_blueprint)
            candidate.size[1] = 600
            if route == "grid":
                layout.configure_item_blueprint(mod, candidate, 640)
            else:
                layout.configure_native_item_blueprint(mod, candidate, 600, lua.table_from({
                    "store_item": route == "store", "character_overview": route == "overview",
                }))
            styles = {p.style_id: lua.eval("table.clone")(p.style)
                      for p in candidate.pass_template.values() if p.style_id}
            widget = lua.table_from({"content": lua.table_from({}), "style": lua.table_from(styles)})
            candidate.init(live_parent, widget, hammer, None, None, None, None, candidate)
            for index, name in ((1, "Execution"), (2, "Unstoppable Force")):
                key = f"better_inventory_blessing_text_{index}"
                style = styles[key]
                assert widget.content[f"better_inventory_full_blessing_text_{index}"] == name
                assert globals_.TestText.text_height(None, widget.content[key], style, style.size, True) <= style.size[2]
            if route == "native" and not auto_fit:
                assert widget.content.better_inventory_blessing_text_1 == "Execution"
                assert widget.content.better_inventory_blessing_text_2.endswith("...")
                assert styles["better_inventory_blessing_text_2"].font_size == 13
            rebound = lua.eval("table.clone")(hammer)
            rebound.item.traits[2].id = "Impact"
            candidate.update_data(live_parent, widget, rebound)
            assert widget.content.better_inventory_blessing_text_2 == "Impact"
            assert styles["better_inventory_blessing_text_2"].font_size == 13

    # Even minimum-size text can exceed its row with long translated names.
    overflow = lua.eval("table.clone")(hammer)
    overflow.item.traits[2].id = "Unstoppable Force " * 8
    candidate.update_data(live_parent, widget, overflow)
    assert widget.content.better_inventory_blessing_text_2.endswith("...")
    assert styles["better_inventory_blessing_text_2"].font_size == 8
    assert styles["better_inventory_blessing_text_2"].word_wrap is False
    # Recolor/rename refreshes rewrite display_name unfitted; they must refit it.
    widget.style.display_name.size = lua.table_from({60, 25})
    assert layout.refresh_item_customization(mod, widget, overflow, live_parent)
    assert widget.content.display_name != "Combat Blade Mk VI"
    assert len(widget.content.display_name) < len("Combat Blade Mk VI")
    # Native GlobalStore cards re-anchor the icon, price, wallet, portrait and
    # character rows to the store footer.
    store_card = lua.eval("table.clone")(globals_.raw_test_blueprint)
    store_card.size[1] = 600
    layout.configure_native_item_blueprint(mod, store_card, 600, lua.table_from({
        "maximum_columns": 5, "store_item": True, "global_store": True,
    }))
    assert blueprint_pass(store_card, "icon").style.horizontal_alignment == "right"
    assert blueprint_pass(store_card, "display_name").style.text_vertical_alignment == "top"
    assert blueprint_pass(store_card, "portrait").style.vertical_alignment == "bottom"
    assert blueprint_pass(store_card, "character_info_text").style.word_wrap is False
    assert blueprint_pass(store_card, "character_class_icon_text").style.horizontal_alignment == "left"
    assert blueprint_pass(store_card, "wallet_icon").style.size[1] == 22
    assert blueprint_pass(store_card, "price_text").style.offset[1] == 39
    assert blueprint_pass(store_card, "owned_text").style.size[2] == 24
    assert blueprint_pass(store_card, "item_level").style.vertical_alignment == "bottom"
    # A native_single_column configuration with grid layout on (GlobalStore
    # grid off) must use the native blueprint and must not be written into.
    mod.settings.enable_grid_layout = True
    mod.settings.columns = 3
    native_store_card = lua.eval("table.clone")(globals_.raw_test_blueprint)
    native_store_configuration = lua.table_from(
        {"native_single_column": True, "store_item": True, "global_store": True}
    )
    native_store_size = layout.configure_item_blueprint(
        mod, native_store_card, 596, native_store_configuration
    )
    assert native_store_size[1] == 586
    assert native_store_configuration.card_height is None
    assert native_store_configuration.curio_rating_top is None

    # Melk limited cards lift the blessing block 5 px, so card_height reserves it.
    mod.settings.automatic_card_height = True
    mod.settings.weapon_blessing_display_mode = "icons"
    mod.settings.blessing_icon_size = 48
    melk_base = layout.card_height(
        mod, lua.table_from({"maximum_columns": 3, "store_item": True})
    )
    melk_height = layout.card_height(
        mod,
        lua.table_from(
            {"maximum_columns": 3, "store_item": True, "melk_limited": True}
        ),
    )
    assert melk_height == melk_base + 5

    # Overview blueprints record the rendered item so the == fast path works,
    # and a same-gear_id revision refreshes once instead of on every frame.
    assert lua.execute(r"""
        local overview = TestOverviewUI
        local settings = test_mod.settings
        settings.curio_display_profile = "detailed"
        settings.character_overview_use_native_curio_overlay = false
        local native = table.clone(raw_test_blueprint)
        local native_title_pass = overview.pass_by_style_id(native.pass_template, "display_name")
        native_title_pass.pass_type = "text"
        native_title_pass.style.horizontal_alignment = "right"
        native_title_pass.style.offset = {-20, 10, 5}
        native_title_pass.style.size = {native.size[1] - 40, 40}
        local native_calls = 0
        -- Darktide's native update only replaces content.item when gear_id differs.
        native.update = function(parent, widget)
            native_calls = native_calls + 1
            local content = widget.content
            local current = parent:equipped_item_in_slot(content.element.slot.name)
            if (current and not content.item) or (not current and content.item) or (current and content.item.gear_id ~= current.gear_id) then
                content.item = current
            end
        end
        local gadget = table.clone(native)
        gadget.size = {193, 250}
        overview.configure({
            mod = test_mod, Layout = TestOverviewLayout, Text = TestText,
            CharacterOverview = TestOverviewModel,
            InventoryViewContentBlueprints = {item_slot = native, gadget_item_slot = gadget},
            ItemBlueprintGenerator = function() return {item = native} end,
        })
        local function widget_for(bp, item, slot_name)
            local w = {content = {item = item, unlocked = true, element = {slot = {name = slot_name}, item = item}}, style = {}}
            for _, p in ipairs(bp.pass_template) do
                if p.style_id then w.style[p.style_id] = table.clone(p.style) end
            end
            return w
        end
        for _, case in ipairs({
            {bp = overview.character_overview_weapon_blueprint(nil, "melee"), slot = "slot_primary", type = "WEAPON_MELEE"},
            {bp = overview.character_overview_curio_blueprint(), slot = "slot_attachment_1", type = "GADGET"},
        }) do
            local equipped = {gear_id = "g1", item_type = case.type, name = "Name", rarity = 3}
            local parent = {_ui_renderer = {}, equipped_item_in_slot = function() return equipped end}
            local w = widget_for(case.bp, {gear_id = "g1", item_type = case.type, name = "Name", rarity = 3}, case.slot)
            local before = native_calls
            -- Same gear_id and revision in a new table: no refresh, but the new
            -- object is recorded so later frames take the == fast path.
            case.bp.update(parent, w, nil, 0, 0, {})
            assert(native_calls == before, case.type)
            assert(w.content.item == equipped, case.type)
            -- Same gear_id with changed content refreshes once, not every frame.
            equipped = {gear_id = "g1", item_type = case.type, name = "Renamed", rarity = 4}
            case.bp.update(parent, w, nil, 0, 0, {})
            assert(native_calls == before + 1, case.type)
            assert(w.content.item == equipped, case.type)
            case.bp.update(parent, w, nil, 0, 0, {})
            case.bp.update(parent, w, nil, 0, 0, {})
            assert(native_calls == before + 1, case.type)
        end
        return true
    """)

    # Melk borrows the Armoury's divider art, which may not be loaded outside the
    # hub; drawing an unloaded material crashes the game. The Armoury always has it.
    lua.execute(r"""
        local function dividers_changed(class_name, loaded)
            local changed = false
            Application.can_get_resource = function(kind) assert(kind == "material") return loaded end
            TestOverviewUI.update_expanded_vendor_dividers({
                __class_name = class_name,
                _better_inventory_armoury_grid_expansion = 200,
                _item_grid = {update_dividers = function(_, top, top_size) changed = top ~= nil and top_size[1] == 852 end},
            })
            return changed
        end
        assert(dividers_changed("MarksVendorView", true) == true)
        assert(dividers_changed("MarksVendorView", false) == false)
        assert(dividers_changed("CreditsVendorView", false) == true)
        Application.can_get_resource = nil
    """)
    print("BetterInventory layout behavior tests passed.")


if __name__ == "__main__":
    main()
