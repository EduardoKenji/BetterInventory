local SearchQuery = get_mod("BetterInventory"):io_dofile("BetterInventory/scripts/mods/BetterInventory/BetterInventory_search_query")
local SearchIndex = get_mod("BetterInventory"):io_dofile("BetterInventory/scripts/mods/BetterInventory/BetterInventory_search_index")
local SearchRuntime = get_mod("BetterInventory"):io_dofile("BetterInventory/scripts/mods/BetterInventory/BetterInventory_search_runtime")
local Items = require("scripts/utilities/items")
local MasterItems = require("scripts/backend/master_items")
local ProfileUtils = require("scripts/utilities/profile_utils")
local RaritySettings = require("scripts/settings/item/rarity_settings")

local Integration = {}
local warned_legacy_searcher = false

Integration.warn_legacy_searcher = function(mod, resolver)
	if warned_legacy_searcher or type(resolver) ~= "function" then
		return false
	end

	local ok, legacy = pcall(resolver, "stuff_searcher")

	if not ok or type(legacy) ~= "table" then
		return false
	end

	if type(legacy.is_enabled) == "function" then
		local enabled_ok, enabled = pcall(legacy.is_enabled, legacy)

		if enabled_ok and enabled == false then
			return false
		end
	end

	warned_legacy_searcher = true

	if mod and type(mod.warning) == "function" then
		mod:warning("Stuff Searcher is enabled. Its obsolete layout hooks can conflict with Better Inventory search; disable or remove Stuff Searcher before reporting filtered-layout issues.")
	end

	return true
end

Integration.view_family = function(view, global_store_service)
	if type(view) ~= "table" or view._destroyed or view._better_inventory_search_ui_unavailable then
		return nil
	end

	local class_name = view.__class_name

	if class_name == "InventoryWeaponsView" then
		return "inventory"
	elseif class_name == "CraftingMechanicusModifyView" then
		return "hadron"
	elseif class_name == "MarksVendorView" then
		return "melk"
	elseif class_name == "CreditsVendorView" or class_name == "CreditsGoodsVendorView" then
		if class_name == "CreditsVendorView" and (view._optional_store_service == nil or view._optional_store_service == global_store_service) then
			return "armoury"
		end

		return "vendor"
	end
end

local function search_player(view)
	local player = view and view._preview_player

	if player and not player.__deleted then
		return player
	end

	if view and type(view._player) == "function" then
		local ok, resolved = pcall(view._player, view)

		if ok and resolved and not resolved.__deleted then
			return resolved
		end
	end
end

local function search_profile(view)
	local player = search_player(view)

	if player and type(player.profile) == "function" then
		local ok, profile = pcall(player.profile, player)

		if ok then
			return profile
		end
	end
end

local function selected_tab_context(view)
	local tabs = view and view._tabs_content
	local tab_menu = view and view._tab_menu_element

	if type(tabs) ~= "table" or type(tab_menu) ~= "table" or type(tab_menu.selected_index) ~= "function" then
		return nil
	end

	local ok, selected_index = pcall(tab_menu.selected_index, tab_menu)
	local tab = ok and tabs[selected_index]

	if type(tab) ~= "table" then
		return nil
	end

	return {
		display_name = not tab.hide_display_name and tab.display_name or nil,
		item_type_filter = nil,
		kind = "native",
		slot_filter = tab.slot_types,
	}
end

local function presentation_context(view)
	if type(view) ~= "table" or view._destroyed then
		return nil
	elseif type(view._present_layout_by_slot_filter) ~= "function" then
		return nil
	end

	-- A view that was already open during Ctrl+Shift+R cannot replay the native
	-- presentation call that preceded the new runtime. Recover its selected tab
	-- contract without retaining or cloning the current item layout.
	return selected_tab_context(view) or {
		display_name = view._grid_display_name,
		item_type_filter = nil,
		kind = "native",
		slot_filter = nil,
	}
end

local function clear_array(values)
	for index = #values, 1, -1 do
		values[index] = nil
	end
end

local function clear_map(values)
	for key in pairs(values) do
		values[key] = nil
	end
end

local function layout_item(entry)
	return type(entry) == "table" and (entry.real_item or entry.item) or nil
end

-- Search ties keep the order the player sees without a query. `_grid_layout`
-- keeps its first-presentation order, so read the native visible order instead.
local function rebuild_baseline(view, buffers, source, visible)
	local order = buffers.baseline_order
	local item_count = 0

	clear_array(order)
	clear_map(buffers.baseline)

	for index = 1, #source do
		if layout_item(source[index]) then
			item_count = item_count + 1
		end
	end

	for index = 1, type(visible) == "table" and #visible or 0 do
		if layout_item(visible[index]) then
			order[#order + 1] = visible[index]
		end
	end

	-- Hide mode left entries out, or a sort ranked an earlier query's matches
	-- first: sort the full source once, with search ranking off.
	if #order ~= item_count or view._better_inventory_search_ranked_sort then
		clear_array(order)

		for index = 1, #source do
			if layout_item(source[index]) then
				order[#order + 1] = source[index]
			end
		end

		local options = view._sort_options
		local option = type(options) == "table" and options[view._selected_sort_option_index or 1]
		local sort_function = type(option) == "table" and option.sort_function

		if type(sort_function) == "function" and #order > 1 then
			local rank_active = view._better_inventory_search_rank_active

			view._better_inventory_search_rank_active = nil
			pcall(table.sort, order, sort_function)
			view._better_inventory_search_rank_active = rank_active
		end
	end

	view._better_inventory_search_ranked_sort = nil

	for index = 1, #order do
		local entry_id = order[index].entry_id

		if entry_id ~= nil then
			buffers.baseline[entry_id] = index
		end
	end
end

-- Search presentation reuses current grid membership and widget identities.
-- Replaying `_present_layout_by_slot_filter` is especially costly: native
-- `present_grid_layout` adds a fresh spacing entry without an entry_id, which
-- makes ViewElementGrid destroy and recreate every card. Build the new order
-- from the grid's canonical widgets and commit it through the native in-place
-- reorder API instead. Hide omits unmatched entries only from visible layout;
-- canonical `_grid_layout` stays complete. Two retained buffers ensure grid
-- never observes an array being cleared for next query.
local function reorder_existing_grid(view, configure_sort, runtime, hide_unmatched, normalize_global_store_widgets, keep_scroll)
	local item_grid = view and view._item_grid
	local source = item_grid and item_grid._grid_layout
	local alignments = item_grid and item_grid._all_grid_alignment_widgets
	local widgets_by_id = item_grid and item_grid._widgets_by_entry_id

	local presented = item_grid and item_grid._visible_grid_layout

	-- Darktide keeps the previous tab's `_grid_layout` when it presents an empty one.
	if type(presented) == "table" and #presented == 0 and type(source) == "table" and #source > 0 then
		local own = view and view._better_inventory_search_grid_buffers

		if type(own) ~= "table" or presented ~= own.layouts[1] and presented ~= own.layouts[2] then
			return true
		end
	end

	if not view or view._destroyed or type(source) ~= "table" or type(alignments) ~= "table"
		or type(widgets_by_id) ~= "table" or type(item_grid.update_grid_layout) ~= "function"
		or #source ~= #alignments then
		return false
	end

	if type(configure_sort) ~= "function" then
		return false
	end

	configure_sort(view)

	local buffers = view._better_inventory_search_grid_buffers

	if type(buffers) ~= "table" then
		buffers = {
			active = 0,
			anchors = {{}, {}},
			layouts = {{}, {}},
			positions = {{}, {}},
			source_positions = {},
			source_ranks = {},
		}
		view._better_inventory_search_grid_buffers = buffers
	end

	if type(buffers.source_positions) ~= "table" then
		buffers.source_positions = {}
	end
	if type(buffers.source_ranks) ~= "table" then
		buffers.source_ranks = {}
	end

	-- The tie-break is the baseline order, rebuilt only after a native sort or
	-- presentation, instead of invoking the comparator again for every settled
	-- query. This is both stable and important for compatibility:
	-- name-decorating mods such as GodRolls can perform a full weapon-stat
	-- projection inside Items.display_name, which native name tie-breakers call
	-- O(n log n) times during an otherwise allocation-free search reorder.
	--
	-- Cache one scalar rank per canonical entry before sorting. Calling
	-- SearchRuntime.rank from the comparator repeated view/state resolution
	-- O(n log n) times even though every entry already has a settled result.
	-- Version the retained closure so Ctrl+Shift+R replaces pre-v3.4.1 closures
	-- that captured the old runtime generation.
	if buffers.rank_sort_version ~= 1 or type(buffers.rank_sort) ~= "function" then
		buffers.rank_sort_version = 1
		buffers.rank_sort = function(left, right)
			local left_rank = buffers.source_ranks[left] or 0
			local right_rank = buffers.source_ranks[right] or 0

			if left_rank ~= right_rank then
				return left_rank > right_rank
			end

			return (buffers.source_positions[left] or math.huge) < (buffers.source_positions[right] or math.huge)
		end
	end

	-- Drop closures left by pre-v3.4.1 hot reloads so an already-open view does
	-- not retain the previous search runtime until it closes.
	buffers.fallback_runtime = nil
	buffers.fallback_sort = nil
	buffers.rank_runtime = nil
	clear_map(buffers.source_positions)
	clear_map(buffers.source_ranks)

	-- Native sorts and presentations always leave `_visible_grid_layout` on a
	-- table of their own, never one of search's buffers.
	local visible = item_grid._visible_grid_layout or source
	local fresh_baseline = type(buffers.baseline) ~= "table"

	if fresh_baseline then
		buffers.baseline = {}
		buffers.baseline_order = {}
	end

	if fresh_baseline or visible ~= buffers.layouts[1] and visible ~= buffers.layouts[2] then
		rebuild_baseline(view, buffers, source, visible)
	end

	local buffer_index = buffers.active == 1 and 2 or 1
	local target = buffers.layouts[buffer_index]
	local anchors = buffers.anchors[buffer_index]
	local positions = buffers.positions[buffer_index]
	local anchor_count = 0
	local selected_widget = type(item_grid.selected_grid_widget) == "function" and item_grid:selected_grid_widget() or nil
	local selected_entry_id = selected_widget and selected_widget.entry_id

	clear_array(target)

	for index = 1, #source do
		local alignment = alignments[index]
		local entry_id = alignment and alignment.entry_id
		local widget_record = entry_id and widgets_by_id[entry_id]
		local source_entry = source[index]

		if not entry_id or type(widget_record) ~= "table" then
			return false
		end

		local widget = widget_record.widget
		local content = widget and widget.content
		local entry = content and (content.entry or content.element) or source_entry

		if layout_item(entry) then
			if entry.entry_id ~= entry_id then
				return false
			end
			buffers.source_positions[entry] = buffers.baseline[entry_id] or index
			buffers.source_ranks[entry] = SearchRuntime.rank(runtime, view, entry)

			if hide_unmatched ~= true or SearchRuntime.matches(runtime, view, entry) then
				target[#target + 1] = entry
			end
		else
			anchor_count = anchor_count + 1
			positions[anchor_count] = index

			if source_entry and source_entry.entry_id == entry_id then
				anchors[anchor_count] = source_entry
			else
				local anchor = anchors[anchor_count]

				if type(anchor) ~= "table" or anchor._better_inventory_search_anchor ~= true then
					anchor = {_better_inventory_search_anchor = true}
					anchors[anchor_count] = anchor
				end

				anchor.entry_id = entry_id
				anchor.is_external = true
				anchor.widget_type = source_entry and source_entry.widget_type or "spacing_vertical"
			end
		end
	end

	for index = #anchors, anchor_count + 1, -1 do
		anchors[index] = nil
		positions[index] = nil
	end

	if #target > 1 then
		table.sort(target, buffers.rank_sort)
	end

	for index = 1, anchor_count do
		table.insert(target, math.min(positions[index], #target + 1), anchors[index])
	end

	-- update_grid_layout selects index 1 and scrolls to it.
	local scrolled_ok, scrolled = pcall(item_grid.length_scrolled, item_grid)

	item_grid:update_grid_layout(target)

	-- GlobalStore may rebind its combined class-glyph/name field while retaining
	-- the existing cards. Repair the two-pass footer after the authoritative
	-- layout update; the provider rejects non-GlobalStore routes before walking
	-- any widgets.
	if type(normalize_global_store_widgets) == "function" then
		normalize_global_store_widgets(view, item_grid)
	end

	local reordered_widgets = item_grid._grid_widgets

	if selected_entry_id and type(reordered_widgets) == "table" and item_grid._grid then
		for index = 1, #reordered_widgets do
			if reordered_widgets[index].entry_id == selected_entry_id then
				item_grid._grid._selected_grid_index = index
				break
			end
		end
	end

	if keep_scroll and scrolled_ok and tonumber(scrolled) then
		local length_ok, length = pcall(item_grid.scroll_length, item_grid)

		if length_ok and tonumber(length) and length > 0 then
			-- Instant also cancels the scroll-to-top animation update_grid_layout started.
			pcall(item_grid.set_scrollbar_progress, item_grid, math.max(0, math.min(1, scrolled / length)), true)
		end
	end

	buffers.active = buffer_index

	return true
end

Integration.new = function(mod, dependencies)
	dependencies = type(dependencies) == "table" and dependencies or {}

	if type(SearchQuery) ~= "table" or type(SearchIndex) ~= "table" or type(SearchRuntime) ~= "table" or type(SearchRuntime.new) ~= "function" then
		return nil
	end

	local DiscardPolicy = dependencies.DiscardPolicy
	local ItemCustomization = dependencies.ItemCustomization
	local ProfileUtils = dependencies.ProfileUtils
	local function loadout_gear_ids(view)
		local presets_ok, profile_presets = pcall(ProfileUtils.get_profile_presets)

		return DiscardPolicy.equipped_gear_ids(search_profile(view), presets_ok and profile_presets or nil)
	end
	local function is_item_equipped(item, context)
		local context_view = context and context.view
		local slots = item and item.slots

		if not context_view or not slots then
			return false
		end

		if type(context_view.is_item_equipped_in_any_slot) == "function" then
			local ok, equipped = pcall(context_view.is_item_equipped_in_any_slot, context_view, item, slots)

			return ok and equipped == true
		elseif type(context_view.equipped_item_in_slot) == "function" then
			local ok, equipped_item = pcall(context_view.equipped_item_in_slot, context_view, slots[1])

			return ok and equipped_item and equipped_item.gear_id == item.gear_id
		end

		return false
	end
	local function new_index(view)
		-- invalidate_all (which equip calls) rebuilds this, so `loadout:` follows new gear.
		local loadout = {gear_ids = loadout_gear_ids(view)}

		return SearchIndex.new({
			compact_curio_perk_search_terms = function(id, description)
				if type(dependencies.CompactCurioPerkSearchTerms) == "function" then
					return dependencies.CompactCurioPerkSearchTerms(mod, id, description)
				end
			end,
			curio_trait_search_terms = function(id)
				if type(dependencies.CurioTraitSearchTerms) == "function" then
					return dependencies.CurioTraitSearchTerms(mod, id)
				end
			end,
			compact_perk_search_terms = function(id, description)
				if type(dependencies.CompactWeaponPerkSearchTerms) == "function" then
					return dependencies.CompactWeaponPerkSearchTerms(mod, id, description)
				end
			end,
			custom_tier = dependencies.CustomTier,
			customization_get = function(gear_id)
				if ItemCustomization and type(ItemCustomization.get) == "function" and mod:get("enable_custom_item_name_and_colors") ~= false then
					return ItemCustomization.get(mod, gear_id)
				end
			end,
			is_equipped = is_item_equipped,
			-- The saved loadout changes only when the inventory closes, so an equip made
			-- since then counts too.
			is_loadout = function(item, context)
				return item and item.gear_id and (loadout.gear_ids[item.gear_id] == true or is_item_equipped(item, context))
			end,
			loadout = loadout,
			is_new = function(_, context)
				return context and context.entry and context.entry.new_item_marker == true
			end,
			is_perfect = dependencies.is_perfect,
			items = dependencies.Items,
			localize = rawget(_G, "Localize"),
			master_items = dependencies.MasterItems,
			normalize = SearchQuery.normalize,
			rarity_settings = dependencies.RaritySettings,
		})
	end
	local runtime

	runtime = SearchRuntime.new({
		character_id = function(view)
			local player = search_player(view)

			if player and type(player.character_id) == "function" then
				local ok, character_id = pcall(player.character_id, player)

				if ok then
					return character_id
				end
			end

			local profile = search_profile(view)

			return profile and (profile.character_id or profile.id)
		end,
		invalidate = SearchIndex.invalidate,
		invalidate_all = function(index, view, keep_records)
			local loadout = type(index) == "table" and type(index.dependencies) == "table" and index.dependencies.loadout

			if loadout then
				loadout.gear_ids = loadout_gear_ids(view)
			end

			if keep_records == true then
				return SearchIndex.recheck_all(index)
			end

			return SearchIndex.invalidate_all(index)
		end,
		memory_scope = function(view)
			local slot_name = view and view.__class_name == "InventoryWeaponsView" and view._selected_slot and view._selected_slot.name

			if type(slot_name) == "string" then
				return string.match(slot_name, "^slot_attachment_") and "curio" or slot_name
			end
		end,
		mode = function()
			return mod:get("inventory_search_non_match_behavior") or "dim"
		end,
		new_index = new_index,
		present = function(view, slot_filter, item_type_filter, display_name)
			if not view or view._destroyed or type(view._present_layout_by_slot_filter) ~= "function" then
				return false
			end

			-- Hide mode, post-hide restoration, and a drifted in-place grid contract
			-- fall back to Darktide's authoritative filtering/presentation path.
			dependencies.configure_sort(view)
			view:_present_layout_by_slot_filter(slot_filter, item_type_filter, display_name)

			return true
		end,
		presentation_context = presentation_context,
		prioritize_equipped = function()
			return mod:get("prioritize_equipped_favorites") ~= false
		end,
		project = SearchIndex.project,
		query = SearchQuery,
		rarity_aliases = SearchIndex.rarity_aliases,
		reorder = function(view, hide_unmatched, keep_scroll)
			return reorder_existing_grid(view, dependencies.configure_sort, runtime, hide_unmatched, dependencies.NormalizeGlobalStoreWidgets, keep_scroll)
		end,
		release_grid = function(view)
			if type(view) == "table" then
				view._better_inventory_search_grid_buffers = nil
				view._better_inventory_search_ranked_sort = nil
			end
		end,
		release_index = SearchIndex.release,
		remember_query = function()
			return mod:get("inventory_search_remember_query") == true
		end,
		time = function()
			return Managers and Managers.time and Managers.time:time("main") or 0
		end,
		view_family = function(view)
			if mod:get("enable_inventory_search") == false then
				return nil
			elseif view and view.__class_name == "CreditsGoodsVendorView"
				and mod:get("enable_inventory_search_brunt") ~= true then
				return nil
			end

			return dependencies.view_family(view)
		end,
	})
	local function release(view)
		return SearchRuntime.release(runtime, view)
	end
	local function release_view_search(session_view)
		return release(session_view)
	end
	local function settings_changed(setting_id)
		if setting_id == "enable_inventory_search" and mod:get(setting_id) == false then
			SearchRuntime.show_all(runtime)

			local released = SearchRuntime.release_all(runtime)
			SearchRuntime.clear_memory(runtime)

			return released
		elseif setting_id == "inventory_search_remember_query" and mod:get(setting_id) ~= true then
			SearchRuntime.clear_memory(runtime)
		end

		local rebuild = type(setting_id) == "string" and string.sub(setting_id, 1, 12) == "custom_tier_"
		local refresh = rebuild
			or setting_id == "inventory_search_non_match_behavior"
			or setting_id == "prioritize_equipped_favorites"
			or setting_id == "enable_custom_item_name_and_colors"
			or setting_id == "customization_changed"

		if not refresh then
			return 0
		end

		local refreshed = 0

		for view in pairs(runtime.states) do
			if SearchRuntime.invalidate_all(runtime, view, nil, not rebuild) then
				refreshed = refreshed + 1
			end
		end

		return refreshed
	end

	return {
		apply_widget_alpha = function(view)
			return SearchRuntime.apply_widget_alpha(runtime, view)
		end,
		capture_presentation = function(view, slot_filter, item_type_filter, display_name)
			if not SearchRuntime.capture_presentation(runtime, view, slot_filter, item_type_filter, display_name) then
				return false
			end

			dependencies.begin_view_session(view, "search")
			dependencies.register_cleanup(view, "inventory_search", release_view_search)
			dependencies.configure_sort(view)

			return true
		end,
		clear_memory = function()
			return SearchRuntime.clear_memory(runtime)
		end,
		filter_result = function(view, entry, native_result)
			return SearchRuntime.native_filter(runtime, view, entry, native_result)
		end,
		-- Equips and favorites.
		invalidate_all = function(view, time)
			return SearchRuntime.invalidate_all(runtime, view, time, true)
		end,
		is_active = function(view)
			return SearchRuntime.is_active(runtime, view)
		end,
		query = function(view)
			return SearchRuntime.query(runtime, view)
		end,
		rank = function(view, entry)
			return SearchRuntime.rank(runtime, view, entry)
		end,
		release = release,
		release_all = function()
			return SearchRuntime.release_all(runtime)
		end,
		set_query = function(view, query, time)
			return SearchRuntime.set_query(runtime, view, query, time)
		end,
		settings_changed = settings_changed,
		states = runtime.states,
		update = function(view, time)
			return SearchRuntime.update(runtime, view, time)
		end,
	}
end

Integration.install = function(facade, mod, providers, configure_sort, global_store_service)
	providers = type(providers) == "table" and providers or {}
	-- Share the facade's instance so Features.clear_runtime_caches reaches its caches.
	local DiscardPolicy = facade._discard_policy
	local integration = Integration.new(mod, {
		CompactCurioPerkSearchTerms = providers.CompactCurioPerkSearchTerms,
		CompactWeaponPerkSearchTerms = providers.CompactWeaponPerkSearchTerms,
		CurioTraitSearchTerms = providers.CurioTraitSearchTerms,
		CustomTier = providers.CustomTier,
		DiscardPolicy = DiscardPolicy,
		ItemCustomization = providers.ItemCustomization,
		NormalizeGlobalStoreWidgets = providers.NormalizeGlobalStoreWidgets,
		Items = Items,
		MasterItems = MasterItems,
		ProfileUtils = ProfileUtils,
		RaritySettings = RaritySettings,
		begin_view_session = facade.begin_view_session,
		configure_sort = configure_sort,
		is_perfect = DiscardPolicy.is_perfect_roll_weapon,
		register_cleanup = facade.register_view_session_cleanup,
		view_family = function(view)
			return Integration.view_family(view, global_store_service)
		end,
	})

	if not integration then
		return false
	end

	Integration.warn_legacy_searcher(mod, rawget(_G, "get_mod"))

	facade.search_apply_widget_alpha = integration.apply_widget_alpha
	-- v3.2-v3.5.2 exposed this only for Hadron's Sacrifice Weapons selector.
	-- Explicitly retire a surviving facade closure after Ctrl+Shift+R now that
	-- this non-equipment route is intentionally unsupported.
	facade.search_compose_layout = nil
	facade.search_filter_result = integration.filter_result
	facade.search_invalidate_all = integration.invalidate_all
	facade.search_is_active = integration.is_active
	facade.search_query = integration.query
	facade.search_rank = integration.rank
	facade.search_release = integration.release
	facade.search_set_query = integration.set_query
	facade.search_settings_changed = integration.settings_changed
	facade.search_update = integration.update
	facade.search_capture_presentation = function(_, view, slot_filter, item_type_filter, display_name)
		return integration.capture_presentation(view, slot_filter, item_type_filter, display_name)
	end
	facade.search_shutdown = function(clear_memory)
		local released = integration.release_all()

		if clear_memory ~= false then
			integration.clear_memory()
		end

		return released
	end

	return true
end

return Integration
