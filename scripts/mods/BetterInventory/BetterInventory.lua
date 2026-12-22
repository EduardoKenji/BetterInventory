local mod = get_mod("BetterInventory")

-- DMF's io_dofile runs the file again for every importer, which built the card
-- modules up to nine times. Share one instance per load; keep DMF's own loader on
-- the mod so running this file again starts from it, not from the previous cache.
local dmf_io_dofile = mod._better_inventory_dmf_io_dofile or mod.io_dofile
mod._better_inventory_dmf_io_dofile = dmf_io_dofile
local loaded_modules = {}

function mod:io_dofile(path)
	local module = loaded_modules[path] or dmf_io_dofile(self, path)

	loaded_modules[path] = module or nil

	return module
end

-- MaxStatMark hooks the views' copied methods directly; loaded first, it bypasses
-- Text Search's capture. A mod later in the load order does not exist yet here.
if get_mod("MaxStatMark") then
	mod:warning("MaxStatMark loads before BetterInventory, so Text Search misses its tab and slot changes. Move BetterInventory above MaxStatMark in mod_load_order.txt.")
end

local function no_op_fallback(defaults)
	return setmetatable({}, {
		__index = function(fallback, key)
			local default_value = defaults and defaults[key]
			local value = default_value

			-- Table defaults are sub-domains (Domains.markers.update), so they stay indexable.
			if type(default_value) == "table" then
				value = no_op_fallback(default_value)
			elseif type(default_value) ~= "function" then
				value = function()
					return default_value
				end
			end

			rawset(fallback, key, value)

			return value
		end,
	})
end

local function no_op_module(module, module_name, defaults)
	if type(module) == "table" then
		return module
	end

	mod:error("Failed to load %s; its features are disabled until the next successful reload.", module_name)

	return no_op_fallback(defaults)
end

local CraftingMechanicusModifyView = require("scripts/ui/views/crafting_mechanicus_modify_view/crafting_mechanicus_modify_view")
local CreditsVendorView = require("scripts/ui/views/credits_vendor_view/credits_vendor_view")
local MainMenuView = require("scripts/ui/views/main_menu_view/main_menu_view")
local InventoryView = require("scripts/ui/views/inventory_view/inventory_view")
local InventoryViewContentBlueprints = require("scripts/ui/views/inventory_view/inventory_view_content_blueprints")
local InventoryBackgroundView = require("scripts/ui/views/inventory_background_view/inventory_background_view")
local ItemGridViewBase = require("scripts/ui/views/item_grid_view_base/item_grid_view_base")
local ItemGridViewBaseDefinitions = require("scripts/ui/views/item_grid_view_base/item_grid_view_base_definitions")
local InventoryWeaponsView = require("scripts/ui/views/inventory_weapons_view/inventory_weapons_view")
local ViewElementGrid = require("scripts/ui/view_elements/view_element_grid/view_element_grid")
local ItemBlueprintGenerator = require("scripts/ui/view_content_blueprints/item_blueprints")
local Text = require("scripts/utilities/ui/text")
local BaseView = require("scripts/ui/views/base_view")
local UIProfileSpawner = require("scripts/managers/ui/ui_profile_spawner")
local VendorInteractionViewBase = require("scripts/ui/views/vendor_interaction_view_base/vendor_interaction_view_base")
local VendorViewBase = require("scripts/ui/views/vendor_view_base/vendor_view_base")
local Layout = mod:io_dofile("BetterInventory/scripts/mods/BetterInventory/BetterInventory_layout")

if type(Layout) ~= "table" then
	mod:error("Failed to load BetterInventory_layout.lua; BetterInventory hooks are disabled until the next successful reload.")

	return
end

local ProfileSpawnerCompatibility = no_op_module(mod:io_dofile("BetterInventory/scripts/mods/BetterInventory/BetterInventory_profile_spawner_compatibility"), "BetterInventory_profile_spawner_compatibility.lua", {
	install = false,
})

local CharacterOverview = no_op_module(mod:io_dofile("BetterInventory/scripts/mods/BetterInventory/BetterInventory_character_overview"), "BetterInventory_character_overview.lua", {
	content_revision = function()
		return nil, nil, nil, nil, nil, -1, -1, -1, -1
	end,
	identity = function()
		return
	end,
	changed = function(previous_item, current_item)
		return previous_item ~= current_item
	end,
	build_model = function(item, category, options)
		return {
			category = category,
			empty = item == nil,
			selected = options and options.selected == true or false,
			widget_type = options and options.widget_type,
		}
	end,
	clear_derived_content = function()
		return false
	end,
})
local FeatureDomains = no_op_module(mod:io_dofile("BetterInventory/scripts/mods/BetterInventory/BetterInventory_feature_domains"), "BetterInventory_feature_domains.lua", {
	global_store = {},
	markers = {
		invalidate_grid = function()
			return false
		end,
		track_grid = function()
			return false
		end,
		update = function()
			return 0
		end,
	},
})

mod._feature_domains = FeatureDomains

local Capabilities = mod:io_dofile("BetterInventory/scripts/mods/BetterInventory/BetterInventory_contracts")

if type(Capabilities) ~= "table" or type(Capabilities.registry_refresh_required) ~= "function" then
	Capabilities = {
		mutation = function()
			return "unavailable", "method unavailable"
		end,
		registry_refresh_required = function()
			return true, "unavailable", "method unavailable"
		end,
	}
end

local Features = no_op_module(mod:io_dofile("BetterInventory/scripts/mods/BetterInventory/BetterInventory_features"), "BetterInventory_features.lua", {
	quick_discard_candidates = function() return {} end,
	quick_discard_candidates_from_items = function() return {} end,
})
local CurioAcquisition = no_op_module(mod:io_dofile("BetterInventory/scripts/mods/BetterInventory/BetterInventory_curio_acquisition"), "BetterInventory_curio_acquisition.lua", {
	character_slots = function() return {} end,
	known_profiles = function() return {} end,
})
local FavoriteIntegration = no_op_module(mod:io_dofile("BetterInventory/scripts/mods/BetterInventory/BetterInventory_favorite_integration"), "BetterInventory_favorite_integration.lua", {
	apply_auto_crafter_color = function() return false end,
	favorite_purchase_items = function() return 0 end,
})
local ItemCustomization = no_op_module(mod:io_dofile("BetterInventory/scripts/mods/BetterInventory/BetterInventory_item_customization"), "BetterInventory_item_customization.lua")
local SearchUI = no_op_module(mod:io_dofile("BetterInventory/scripts/mods/BetterInventory/BetterInventory_search_ui"), "BetterInventory_search_ui.lua", {
	decorate_definitions = function(definitions) return definitions end,
})
local SearchHooks = no_op_module(mod:io_dofile("BetterInventory/scripts/mods/BetterInventory/BetterInventory_search_hooks"), "BetterInventory_search_hooks.lua")
local RuntimeLifecycle = no_op_module(mod:io_dofile("BetterInventory/scripts/mods/BetterInventory/BetterInventory_runtime_lifecycle"), "BetterInventory_runtime_lifecycle.lua", {
	present_reused_grid = function(func, item_grid, layout, blueprints, callback_arguments)
		local function pack(...) return { n = select("#", ...), ... } end

		return pack(func(item_grid, layout, blueprints, (table.unpack or unpack)(callback_arguments, 1, callback_arguments.n)))
	end,
})
local CustomTier = no_op_module(mod:io_dofile("BetterInventory/scripts/mods/BetterInventory/BetterInventory_custom_tier"), "BetterInventory_custom_tier.lua", {
	install = function() return false end,
	on_disabled = function() end,
	on_setting_changed = function() return false end,
	refresh = function() return false end,
})
CustomTier.install = type(CustomTier.install) == "function" and CustomTier.install or function() return false end
CustomTier.on_disabled = type(CustomTier.on_disabled) == "function" and CustomTier.on_disabled or function() end
CustomTier.on_setting_changed = type(CustomTier.on_setting_changed) == "function" and CustomTier.on_setting_changed or function() return false end
CustomTier.refresh = type(CustomTier.refresh) == "function" and CustomTier.refresh or function() return false end
CustomTier.set_background_owner_provider = type(CustomTier.set_background_owner_provider) == "function" and CustomTier.set_background_owner_provider or function() end
local GodStatCheckerIntegration = no_op_module(mod:io_dofile("BetterInventory/scripts/mods/BetterInventory/BetterInventory_god_stat_checker_integration"), "BetterInventory_god_stat_checker_integration.lua", {
	install = function() return false end,
	god_stat_checker_owns_background = function() return false end,
	is_active = function() return false end,
	on_disabled = function() end,
	on_enabled = function() return false end,
	on_setting_changed = function() return false end,
	on_settings_reset = function() return false end,
})
GodStatCheckerIntegration.install = type(GodStatCheckerIntegration.install) == "function" and GodStatCheckerIntegration.install or function() return false end
GodStatCheckerIntegration.god_stat_checker_owns_background = type(GodStatCheckerIntegration.god_stat_checker_owns_background) == "function" and GodStatCheckerIntegration.god_stat_checker_owns_background or function() return false end
GodStatCheckerIntegration.is_active = type(GodStatCheckerIntegration.is_active) == "function" and GodStatCheckerIntegration.is_active or function() return false end
GodStatCheckerIntegration.on_disabled = type(GodStatCheckerIntegration.on_disabled) == "function" and GodStatCheckerIntegration.on_disabled or function() end
GodStatCheckerIntegration.on_enabled = type(GodStatCheckerIntegration.on_enabled) == "function" and GodStatCheckerIntegration.on_enabled or function() return false end
GodStatCheckerIntegration.on_setting_changed = type(GodStatCheckerIntegration.on_setting_changed) == "function" and GodStatCheckerIntegration.on_setting_changed or function() return false end
GodStatCheckerIntegration.on_settings_reset = type(GodStatCheckerIntegration.on_settings_reset) == "function" and GodStatCheckerIntegration.on_settings_reset or function() return false end
CustomTier.set_background_owner_provider(GodStatCheckerIntegration)
local EquipmentPersistence = no_op_module(mod:io_dofile("BetterInventory/scripts/mods/BetterInventory/BetterInventory_equipment_persistence"), "BetterInventory_equipment_persistence.lua", {
	persist_local_changes = function(_, native_function, view, ...) return native_function(view, ...) end,
})
local SettingsRegistry = no_op_module(mod:io_dofile("BetterInventory/scripts/mods/BetterInventory/BetterInventory_settings"), "BetterInventory_settings.lua", {
	should_refresh_dependencies = function() return true end,
})
local Diagnostics = no_op_module(mod:io_dofile("BetterInventory/scripts/mods/BetterInventory/BetterInventory_diagnostics"), "BetterInventory_diagnostics.lua")
local WeaponOptionsPanel = no_op_module(mod:io_dofile("BetterInventory/scripts/mods/BetterInventory/BetterInventory_weapon_options_panel"), "BetterInventory_weapon_options_panel.lua", {
	prepare_layout = function(_, _, layout)
		return layout, false
	end,
})
local AutoCrafter = mod:io_dofile("BetterInventory/scripts/mods/BetterInventory/BetterInventory_auto_crafter")

if type(AutoCrafter) ~= "table" then
	AutoCrafter = {}
end

local AccountMutationGuard = no_op_module(mod:io_dofile("BetterInventory/scripts/mods/BetterInventory/BetterInventory_account_mutation_guard"), "BetterInventory_account_mutation_guard.lua", {
	configure = function() end,
	install_hooks = function() return false end,
	with_owned_call = function(callback) return callback() end,
})
AccountMutationGuard.configure = type(AccountMutationGuard.configure) == "function" and AccountMutationGuard.configure or function() end
AccountMutationGuard.install_hooks = type(AccountMutationGuard.install_hooks) == "function" and AccountMutationGuard.install_hooks or function() return false end
AccountMutationGuard.with_owned_call = type(AccountMutationGuard.with_owned_call) == "function" and AccountMutationGuard.with_owned_call or function(callback) return callback() end

mod.auto_crafter_hud_lines = function()
	return type(AutoCrafter.hud_lines) == "function" and AutoCrafter.hud_lines() or {}
end

mod.auto_crafter_hud_presentation = function()
	if type(AutoCrafter.hud_presentation) == "function" then
		return AutoCrafter.hud_presentation()
	end

	local lines = mod:auto_crafter_hud_lines()

	return #lines > 0 and table.concat(lines, "\n") or "", #lines, lines
end

local function hud_read_member(object, key)
	return object[key]
end

local function hud_noop() end
local function hud_not_matchmaking() return false end

local auto_crafter_hud_bridge = {
	enabled = function()
		local mod_enabled = type(mod.is_enabled) ~= "function" or mod:is_enabled()

		return mod_enabled and mod:get("auto_crafter_enable") ~= false and mod:get("auto_crafter_show_status_hud") ~= false
	end,
	lines = function()
		return mod:auto_crafter_hud_lines()
	end,
	presentation = function()
		return mod:auto_crafter_hud_presentation()
	end,
	visible_context = function(view)
		local managers = rawget(_G, "Managers")
		local state = managers and managers.state
		local game_mode = state and state.game_mode
		local ok, mode = pcall(game_mode and game_mode.game_mode_name or hud_noop, game_mode)
		local class_ok, class_name = pcall(hud_read_member, view, "__class_name")
		local destroyed_ok, destroyed = pcall(hud_read_member, view, "_destroyed")
		local non_hub_brunt = ok and (mode == nil or mode == "shooting_range") and class_ok and class_name == "CreditsGoodsVendorView" and (not destroyed_ok or destroyed ~= true)

		if not ok or mode ~= "hub" and mode ~= "hub_singleplay" and not non_hub_brunt then
			return false
		end

		local party = managers and managers.party_immaterium
		local matchmaking_ok, matchmaking = pcall(party and party.is_in_matchmaking or hud_not_matchmaking, party)

		return not matchmaking_ok or matchmaking ~= true
	end,
}

rawset(_G, "AutoCrafterHelperHudState", auto_crafter_hud_bridge)

local AutoCrafterViewStatusOverlay = mod:io_dofile("BetterInventory/scripts/mods/BetterInventory/auto_crafter/darktide/view_status_overlay")

if type(AutoCrafterViewStatusOverlay) == "table" and type(AutoCrafterViewStatusOverlay.install) == "function" then
	AutoCrafterViewStatusOverlay.install(mod, {
		base = BaseView,
		brunt = VendorViewBase,
		item_grid = ItemGridViewBase,
		inventory = InventoryView,
		vendor = VendorInteractionViewBase,
	})
end

if type(mod.register_hud_element) == "function" then
	mod:register_hud_element({
		class_name = "HudElementBetterInventoryAutoCrafter",
		filename = "BetterInventory/scripts/mods/BetterInventory/auto_crafter/darktide/hud_element",
		use_hud_scale = true,
		visibility_groups = { "alive", "in_hub_view" },
	})
end

local function read_member(object, key)
	return object[key]
end

local function auto_crafter_read(object, key)
	if type(object) ~= "table" and type(object) ~= "userdata" then
		return nil
	end

	local ok, value = pcall(read_member, object, key)

	return ok and value or nil
end

local function auto_crafter_master_id(offer)
	local description = auto_crafter_read(offer, "description")
	local choices = auto_crafter_read(description, "lootChoices") or auto_crafter_read(description, "loot_choices")
	local choice = type(choices) == "table" and choices[1] or nil

	if type(choice) == "table" then
		return choice.masterId or choice.master_id or choice.id or choice.name
	end

	return choice or auto_crafter_read(description, "masterId") or auto_crafter_read(description, "master_id")
end

local function auto_crafter_same_id(left, right)
	return left ~= nil and right ~= nil and (left == right or tostring(left) == tostring(right))
end

local function auto_crafter_offer_matches(selected_offer, offer)
	local offer_id = auto_crafter_read(offer, "offerId") or auto_crafter_read(offer, "offer_id")
	local master_id = auto_crafter_master_id(offer)

	return auto_crafter_same_id(selected_offer.offer_id, offer_id) or selected_offer.offer_id == nil and auto_crafter_same_id(selected_offer.master_id, master_id)
end

local function auto_crafter_selected_offer_snapshot(view)
	local offer = auto_crafter_read(view, "_previewed_offer")
	if not offer then
		return nil
	end

	local tab_menu = auto_crafter_read(view, "_tab_menu_element")
	local tab_index
	if tab_menu and type(tab_menu.selected_index) == "function" then
		local ok, selected = pcall(tab_menu.selected_index, tab_menu)
		tab_index = ok and tonumber(selected) or nil
	end

	local tabs = auto_crafter_read(view, "_tabs_content")
	local tab = tab_index and type(tabs) == "table" and tabs[tab_index] or nil
	local slot_types = auto_crafter_read(tab, "slot_types")

	return {
		offer_id = auto_crafter_read(offer, "offerId") or auto_crafter_read(offer, "offer_id"),
		master_id = auto_crafter_master_id(offer),
		slot_type = type(slot_types) == "table" and slot_types[1] or nil,
		tab_index = tab_index,
	}
end

local function auto_crafter_select_offer(view, selected_offer)
	if not view or not selected_offer then
		return false, "selection_context_unavailable"
	end

	local native_offer
	local offers = auto_crafter_read(view, "_offers")

	if type(offers) == "table" then
		for _, offer in ipairs(offers) do
			if auto_crafter_offer_matches(selected_offer, offer) then
				native_offer = offer

				break
			end
		end
	end

	if not native_offer or type(view.focus_on_offer) ~= "function" then
		return false, not native_offer and "offer_not_in_native_store" or "focus_on_offer_unavailable", type(offers) == "table" and #offers or 0
	end

	local native_entry
	local layout = auto_crafter_read(view, "_offer_items_layout")

	if type(layout) == "table" then
		for _, entry in ipairs(layout) do
			local entry_offer = auto_crafter_read(entry, "offer")

			if entry_offer and auto_crafter_offer_matches(selected_offer, entry_offer) then
				native_entry = entry

				break
			end
		end
	end

	if not native_entry then
		return false, "offer_not_in_native_layout", type(layout) == "table" and #layout or 0
	end

	local tabs = auto_crafter_read(view, "_tabs_content")
	local target_tab_index = tonumber(selected_offer.tab_index)
	local native_item = auto_crafter_read(native_entry, "item")
	local native_slots = auto_crafter_read(native_item, "slots")

	if (selected_offer.slot_type or type(native_slots) == "table") and type(tabs) == "table" then
		for tab_index, tab in ipairs(tabs) do
			local slot_types = auto_crafter_read(tab, "slot_types")

			if type(slot_types) == "table" then
				for _, slot_type in ipairs(slot_types) do
					local native_slot_matches = false

					if type(native_slots) == "table" then
						for _, native_slot in ipairs(native_slots) do
							if native_slot == slot_type then
								native_slot_matches = true

								break
							end
						end
					end

					if slot_type == selected_offer.slot_type or native_slot_matches then
						target_tab_index = tab_index

						break
					end
				end
			end

			if target_tab_index then
				break
			end
		end
	end

	local tab_menu = auto_crafter_read(view, "_tab_menu_element")
	local selected_tab_index

	if tab_menu and type(tab_menu.selected_index) == "function" then
		local selected_ok, value = pcall(tab_menu.selected_index, tab_menu)

		if selected_ok then
			selected_tab_index = value
		end
	end

	if target_tab_index and selected_tab_index and target_tab_index ~= selected_tab_index then
		if type(view.cb_switch_tab) == "function" then
			local switch_ok = pcall(view.cb_switch_tab, view, target_tab_index, true)

			if not switch_ok then
				return false, "tab_switch_failed", selected_tab_index
			end
		else
			return false, "tab_switch_unavailable", selected_tab_index
		end

		return false, "tab_switch_pending", selected_tab_index
	end

	local focused_ok, focus_error = pcall(view.focus_on_offer, view, native_offer)

	if not focused_ok then
		return false, "focus_on_offer_failed", focus_error
	end

	local previewed_offer = auto_crafter_read(view, "_previewed_offer")
	local previewed_id = auto_crafter_read(previewed_offer, "offerId") or auto_crafter_read(previewed_offer, "offer_id")

	local selected = auto_crafter_same_id(selected_offer.offer_id, previewed_id) or selected_offer.offer_id == nil and auto_crafter_same_id(selected_offer.master_id, auto_crafter_master_id(previewed_offer))
	if not selected and type(view._preview_element) == "function" then
		local preview_ok, preview_error = pcall(view._preview_element, view, native_entry)

		if not preview_ok then
			return false, "preview_element_failed", preview_error
		end

		previewed_offer = auto_crafter_read(view, "_previewed_offer")
		previewed_id = auto_crafter_read(previewed_offer, "offerId") or auto_crafter_read(previewed_offer, "offer_id")
		selected = auto_crafter_same_id(selected_offer.offer_id, previewed_id) or selected_offer.offer_id == nil and auto_crafter_same_id(selected_offer.master_id, auto_crafter_master_id(previewed_offer))
	end

	if selected then
		return true
	end

	return false, "preview_not_confirmed", previewed_id
end

AutoCrafter.configure = type(AutoCrafter.configure) == "function" and AutoCrafter.configure or function()
	return false
end
AutoCrafter.on_brunt_view_ready = type(AutoCrafter.on_brunt_view_ready) == "function" and AutoCrafter.on_brunt_view_ready or function()
	return false
end
AutoCrafter.on_view_closed = type(AutoCrafter.on_view_closed) == "function" and AutoCrafter.on_view_closed or function()
	return false
end
AutoCrafter.on_context_exit = type(AutoCrafter.on_context_exit) == "function" and AutoCrafter.on_context_exit or function()
end
AutoCrafter.on_setting_changed = type(AutoCrafter.on_setting_changed) == "function" and AutoCrafter.on_setting_changed or function()
	return false
end
AutoCrafter.update = type(AutoCrafter.update) == "function" and AutoCrafter.update or function()
end
AutoCrafter.needs_update = type(AutoCrafter.needs_update) == "function" and AutoCrafter.needs_update or function()
	return false
end
AutoCrafter.shutdown = type(AutoCrafter.shutdown) == "function" and AutoCrafter.shutdown or function()
end
AutoCrafter.is_busy = type(AutoCrafter.is_busy) == "function" and AutoCrafter.is_busy or function()
	return false
end
AutoCrafter.snapshot = type(AutoCrafter.snapshot) == "function" and AutoCrafter.snapshot or function()
	return {}
end
AutoCrafter.interrupt_for_external_mutation = type(AutoCrafter.interrupt_for_external_mutation) == "function" and AutoCrafter.interrupt_for_external_mutation or function()
	return false
end

local CharacterOverviewUI = no_op_module(mod:io_dofile("BetterInventory/scripts/mods/BetterInventory/BetterInventory_character_overview_ui"), "BetterInventory_character_overview_ui.lua", {
	configure = function()
		return nil
	end,
	install_hooks = function()
		return nil
	end,
	update_registered_views = function()
		return 0
	end,
	needs_update = function()
		return false
	end,
	constants = {},
})

CharacterOverviewUI.configure({
	mod = mod,
	Layout = Layout,
	CharacterOverview = CharacterOverview,
	FeatureDomains = FeatureDomains,
	Diagnostics = Diagnostics,
	InventoryView = InventoryView,
	InventoryViewContentBlueprints = InventoryViewContentBlueprints,
	ItemBlueprintGenerator = ItemBlueprintGenerator,
	Text = Text,
	lantern_recommendations_active = function()
		return type(Features.lantern_recommendations_active) == "function" and Features.lantern_recommendations_active()
	end,
	release_runtime_caches = function()
		if type(Layout.clear_runtime_caches) == "function" then
			Layout.clear_runtime_caches()
		end
		if type(Features.clear_runtime_caches) == "function" then
			Features.clear_runtime_caches()
		end
	end,
})

if type(Features.set_curio_acquisition_provider) == "function" then
	Features.set_curio_acquisition_provider(CurioAcquisition)
end

if type(CurioAcquisition.set_favorite_integration) == "function" then
	CurioAcquisition.set_favorite_integration(FavoriteIntegration)
end

if type(Features.set_diagnostics_provider) == "function" then
	Features.set_diagnostics_provider(Diagnostics)
end

if type(Layout.set_item_customization_provider) == "function" then
	Layout.set_item_customization_provider(ItemCustomization)
end

if type(Features._sorting) == "table" and type(Features._sorting.set_item_customization_provider) == "function" then
	Features._sorting.set_item_customization_provider(ItemCustomization)
end

if type(Layout.set_custom_tier_provider) == "function" then
	Layout.set_custom_tier_provider(CustomTier)
end

if type(ItemCustomization.install) == "function" then
	ItemCustomization.install(mod, InventoryWeaponsView, Layout)
end

if type(Features.configure_search) == "function" then
	Features.configure_search(mod, {
		CompactCurioPerkSearchTerms = Layout.compact_curio_perk_search_terms,
		CompactWeaponPerkSearchTerms = Layout.compact_weapon_perk_search_terms,
		CurioTraitSearchTerms = Layout.curio_trait_search_terms,
		CustomTier = CustomTier,
		ItemCustomization = ItemCustomization,
		NormalizeGlobalStoreWidgets = function(view, item_grid)
			local armoury_global = type(CharacterOverviewUI.is_global_store_view) == "function"
				and CharacterOverviewUI.is_global_store_view(view)
			local melk_global = false

			if type(CharacterOverviewUI.melk_grid_route) == "function" then
				local _, global_store = CharacterOverviewUI.melk_grid_route(view)
				melk_global = global_store == true
			end

			if not armoury_global and not melk_global then
				return 0, 0
			end

			local global_store = FeatureDomains and FeatureDomains.global_store
			local normalize_widgets = global_store and global_store.normalize_widgets

			if type(normalize_widgets) ~= "function" then
				return 0, 0
			end

			local portrait_size = 34

			if type(Layout.global_store_character_photo_size) == "function" then
				portrait_size = Layout.global_store_character_photo_size(mod)
			end

			return normalize_widgets(item_grid, portrait_size)
		end,
	})
end
RuntimeLifecycle.configure({
	Features = Features,
	Layout = Layout,
	SearchUI = SearchUI,
	ViewElementGrid = ViewElementGrid,
	mod = mod,
})
if type(ItemCustomization.set_change_listener) == "function" then
	ItemCustomization.set_change_listener(function()
		if type(Layout.invalidate_item_customization_tracking) == "function" then
			Layout.invalidate_item_customization_tracking()
		end
		if type(Features._sorting) == "table" and type(Features._sorting.invalidate_custom_names) == "function" then
			Features._sorting.invalidate_custom_names()
		end
		if type(Features.search_settings_changed) == "function" then
			Features.search_settings_changed("customization_changed")
		end
		-- Search re-sorts only while Text Search is on; a rename must reach Name sorts regardless.
		-- The request is flushed from each view's post-update hook.
		if type(Features._registered_sort_views) == "table" and type(Features.request_inventory_resort) == "function" then
			for view in pairs(Features._registered_sort_views) do
				Features.request_inventory_resort(view)
			end
		end
	end)
end

AccountMutationGuard.configure({
	mod = mod,
	auto_crafter = AutoCrafter,
	additional_busy = CurioAcquisition.consecration_busy,
	-- Hold manual discard ownership until the native deletion promise settles.
	observers = { ["gear.delete_gear_batch"] = Features.observe_manual_discard_settlement },
	-- Promise callbacks release these; a backend logout cancels them all.
	logout_resets = {
		curio = CurioAcquisition.on_backend_logout,
		discard = type(Features._operation_arbiter) == "table" and Features._operation_arbiter.on_backend_logout or nil,
	},
})

if type(CurioAcquisition.set_consecration_dependencies) == "function" then
	CurioAcquisition.set_consecration_dependencies(mod, AccountMutationGuard, Features.acquire_account_operation, Features.release_account_operation)
end

AutoCrafter.configure({
	mod = mod,
	is_typing = SearchUI.is_typing,
	mutation_guard = AccountMutationGuard,
	account_operation = {
		acquire = function(owner, view)
			return type(Features.acquire_account_operation) == "function" and Features.acquire_account_operation(owner, view) or nil
		end,
		conflict = function(view)
			if AccountMutationGuard.has_pending and AccountMutationGuard.has_pending() then
				return "a previous native account request is still settling"
			end
			-- Only already-dispatched mutations are hard conflicts. Read-only scans,
			-- scheduled passes, and unanswered discard prompts are safely deferred so
			-- stale automation state cannot permanently lock Auto Crafter.
			if type(CurioAcquisition.account_mutation_inflight) == "function" and CurioAcquisition.account_mutation_inflight() then
				return "automatic Curio acquisition has a purchase request in flight"
			elseif type(CurioAcquisition.account_mutation_inflight) ~= "function" and type(CurioAcquisition.is_busy) == "function" and CurioAcquisition.is_busy() then
				return "automatic Curio acquisition is already running"
			end

			if type(CurioAcquisition.defer_for_account_operation) == "function" then
				local ok, deferred, reason = pcall(CurioAcquisition.defer_for_account_operation, mod)

				if not ok or deferred == false then
					return ok and tostring(reason or "automatic Curio acquisition could not be deferred") or "automatic Curio acquisition deferral failed"
				end
			end

			if type(Features.defer_morningstar_auto_discard_for_account_operation) == "function" then
				local ok, deferred, reason = pcall(Features.defer_morningstar_auto_discard_for_account_operation, mod)

				if not ok or deferred == false then
					return ok and tostring(reason or "automatic inventory discard could not be deferred") or "automatic inventory discard deferral failed"
				end
			elseif type(Features.morningstar_auto_discard_has_started) == "function" and Features.morningstar_auto_discard_has_started() then
				return "automatic inventory discard is already running"
			end

			-- Quick Level Mastery and native vendor purchases expose their active
			-- request through this field. Never start over that wallet mutation.
			if auto_crafter_read(view, "_purchase_promise") ~= nil then
				return "another Brunt purchase is already in flight"
			end

			return nil
		end,
		is_current = function(owner, token)
			return type(Features.account_operation_is_current) ~= "function" or Features.account_operation_is_current(owner, token)
		end,
		release = function(owner, token)
			return type(Features.release_account_operation) ~= "function" or Features.release_account_operation(owner, token)
		end,
	},
	get_selected_offer = function(view)
		return view and view._previewed_offer
	end,
	get_selected_offer_snapshot = auto_crafter_selected_offer_snapshot,
	on_item_favorited = function(gear_id)
		return FavoriteIntegration.apply_auto_crafter_color(mod, gear_id)
	end,
	is_myfavorites_available = FavoriteIntegration.is_myfavorites_available,
	myfavorites_color_preview = function(index)
		return FavoriteIntegration.color_preview(mod, index)
	end,
	select_offer = auto_crafter_select_offer,
	ViewElementGrid = ViewElementGrid,
})
AccountMutationGuard.install_hooks(mod)

local OptionDependencies = no_op_module(mod:io_dofile("BetterInventory/scripts/mods/BetterInventory/BetterInventory_option_dependencies"), "BetterInventory_option_dependencies.lua", {
	create = function()
		return {
			COLOR_TARGETS = {},
			color_target_by_setting_id = {},
			apply_color_preset = function() end,
			refresh_option_dependencies = function() end,
			bind_option_dependencies = function() end,
		}
	end,
})
local Runtime = no_op_module(mod:io_dofile("BetterInventory/scripts/mods/BetterInventory/BetterInventory_runtime"), "BetterInventory_runtime.lua", {
	configure = function()
		return nil
	end,
	install = function()
		return nil
	end,
})

Runtime.configure({
	mod = mod,
	Layout = Layout,
	Features = Features,
	CurioAcquisition = CurioAcquisition,
	ItemCustomization = ItemCustomization,
	EquipmentPersistence = EquipmentPersistence,
	SettingsRegistry = SettingsRegistry,
	Diagnostics = Diagnostics,
	AutoCrafter = AutoCrafter,
	Capabilities = Capabilities,
	CharacterOverviewUI = CharacterOverviewUI,
	FeatureDomains = FeatureDomains,
	FavoriteIntegration = FavoriteIntegration,
	GodStatCheckerIntegration = GodStatCheckerIntegration,
	CraftingMechanicusModifyView = CraftingMechanicusModifyView,
	CreditsVendorView = CreditsVendorView,
	MainMenuView = MainMenuView,
	InventoryBackgroundView = InventoryBackgroundView,
	ItemGridViewBase = ItemGridViewBase,
	ItemGridViewBaseDefinitions = ItemGridViewBaseDefinitions,
	InventoryWeaponsView = InventoryWeaponsView,
	ViewElementGrid = ViewElementGrid,
	VendorInteractionViewBase = VendorInteractionViewBase,
	WeaponOptionsPanel = WeaponOptionsPanel,
	SearchUI = SearchUI,
	RuntimeLifecycle = RuntimeLifecycle,
	OptionDependencies = OptionDependencies,
})
if type(ProfileSpawnerCompatibility.install) == "function" then
	ProfileSpawnerCompatibility.install(mod, UIProfileSpawner)
end
Runtime.install()
SearchHooks.install({
	mod = mod,
	Features = Features,
	SearchUI = SearchUI,
	RuntimeLifecycle = RuntimeLifecycle,
	ItemGridViewBase = ItemGridViewBase,
	InventoryWeaponsView = InventoryWeaponsView,
	CraftingMechanicusModifyView = CraftingMechanicusModifyView,
	CreditsVendorView = CreditsVendorView,
	VendorViewBase = VendorViewBase,
	ViewElementGrid = ViewElementGrid,
	dmf_mod = get_mod("DMF"),
	is_naming = ItemCustomization.is_typing,
	release_item_grid_view_runtime = Runtime.release_item_grid_view_runtime,
})

local function extend_runtime_callback(callback_name, extension)
	local runtime_callback = mod[callback_name]

	mod[callback_name] = function(...)
		if type(runtime_callback) == "function" then
			if callback_name == "on_unload" or callback_name == "on_disabled" then
				local ok, err = pcall(runtime_callback, ...)
				if not ok then
					pcall(mod.error, mod, "%s", "Cleanup callback failed: " .. tostring(err))
				end
			else
				runtime_callback(...)
			end
		end

		return extension(...)
	end
end

extend_runtime_callback("on_enabled", function()
	if AccountMutationGuard.set_active then AccountMutationGuard.set_active(true) end
	return CustomTier.refresh(mod)
end)
extend_runtime_callback("on_enabled", function()
	return GodStatCheckerIntegration.on_enabled(mod, CustomTier)
end)
extend_runtime_callback("on_all_mods_loaded", function()
	return CustomTier.install(mod)
end)
extend_runtime_callback("on_all_mods_loaded", function()
	return GodStatCheckerIntegration.install(mod, CustomTier)
end)
extend_runtime_callback("on_setting_changed", function(setting_id)
	return CustomTier.on_setting_changed(mod, setting_id)
end)
extend_runtime_callback("on_setting_changed", function(setting_id)
	return GodStatCheckerIntegration.on_setting_changed(mod, setting_id)
end)
extend_runtime_callback("on_settings_reset", function()
	return CustomTier.refresh(mod)
end)
extend_runtime_callback("on_settings_reset", function()
	return GodStatCheckerIntegration.on_settings_reset(mod)
end)
extend_runtime_callback("on_disabled", function()
	if AccountMutationGuard.set_active then AccountMutationGuard.set_active(false) end
	return CustomTier.on_disabled()
end)
extend_runtime_callback("on_disabled", function()
	return GodStatCheckerIntegration.on_disabled()
end)
extend_runtime_callback("on_unload", function()
	if AccountMutationGuard.set_active then AccountMutationGuard.set_active(false) end
	return CustomTier.on_disabled()
end)
extend_runtime_callback("on_unload", function()
	return GodStatCheckerIntegration.on_disabled()
end)
extend_runtime_callback("on_unload", function()

	if rawget(_G, "AutoCrafterHelperHudState") == auto_crafter_hud_bridge then
		rawset(_G, "AutoCrafterHelperHudState", nil)
	end
end)
