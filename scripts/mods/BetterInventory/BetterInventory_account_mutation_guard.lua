local Promise = require("scripts/foundation/utilities/promise")

local Guard = {}
local auto_crafter
local additional_busy
local observers = {}
local logout_resets = {}
local host_mod
local owned_call_depth = 0
local blocked_notice_keys = {}
-- DMF owns this tiny table across Ctrl+Shift+R. It contains no views, promises,
-- callbacks or controller references; only native-write settlement counters.
local fence = { generation = 0, pending = 0 }
local generation = 0
local active = true
local installed_hooks = {}
local logout_hook
local pack_values = table.pack or function(...)
	return { n = select("#", ...), ... }
end
local unpack_values = table.unpack or unpack

local SERVICE_MUTATIONS = {
	{
		path = "scripts/managers/data_service/services/store_service",
		methods = { "purchase_item", "purchase_item_with_wallet" },
		prefix = "store",
	},
	{
		path = "scripts/managers/data_service/services/crafting_service",
		methods = {
			"add_weapon_expertise",
			"extract_weapon_mastery",
			"replace_perk_in_weapon",
			"replace_trait_in_weapon",
			"upgrade_weapon_rarity",
			"upgrade_gadget_rarity",
		},
		prefix = "crafting",
	},
	{
		path = "scripts/managers/data_service/services/mastery_service",
		methods = { "claim_levels_by_new_exp", "purchase_traits", "switch_mark" },
		prefix = "mastery",
	},
	{
		path = "scripts/managers/data_service/services/gear_service",
		methods = { "delete_gear_batch" },
		prefix = "gear",
	},
	{
		path = "scripts/utilities/items",
		methods = { "set_item_id_as_favorite" },
		prefix = "items",
	},
}

local function log(level, message)
	local logger = host_mod and host_mod[level]

	if type(logger) == "function" then
		pcall(logger, host_mod, "%s", "[AutoCrafterGuard] " .. tostring(message))
	end
end

-- Players see what they tried to do, not an internal service id.
local KIND_LABELS = {
	["store.purchase_item"] = "account_guard_kind_purchase",
	["store.purchase_item_with_wallet"] = "account_guard_kind_purchase",
	["mastery.purchase_traits"] = "account_guard_kind_blessing",
	["mastery.claim_levels_by_new_exp"] = "account_guard_kind_mastery_claim",
	["mastery.switch_mark"] = "account_guard_kind_mark",
	["gear.delete_gear_batch"] = "account_guard_kind_discard",
	["items.set_item_id_as_favorite"] = "account_guard_kind_favorite",
}

local function localize(key, ...)
	if host_mod and type(host_mod.localize) == "function" then
		local ok, text = pcall(host_mod.localize, host_mod, key, ...)

		if ok and type(text) == "string" then
			return text
		end
	end

	return key
end

local function kind_label(kind)
	return localize(KIND_LABELS[kind] or "account_guard_kind_crafting")
end

local function notify(message, kind)
	local managers = rawget(_G, "Managers")
	local event_manager = managers and managers.event
	local title = localize("account_guard_title")

	if event_manager and type(event_manager.trigger) == "function" then
		pcall(event_manager.trigger, event_manager, "event_add_notification_message", "custom", {
			line_1 = kind and string.format("%s: %s", title, kind_label(kind)) or title,
			line_2 = message,
		})
	end
end

local function rejected(kind)
	return Promise.rejected({
		code = "better_inventory_auto_crafter_busy",
		description = "Auto Crafter has an account request in flight; " .. tostring(kind) .. " was blocked until it settles",
	})
end

local function rejected_invalid_mark(gear_id, mark_id)
	local description = "Malformed weapon-mark request was ignored (gear_id=" .. tostring(gear_id) .. ", mark_id=" .. tostring(mark_id) .. ")"

	log("error", description)
	notify(description)

	return Promise.rejected({
		code = "better_inventory_invalid_mark_request",
		description = description,
	})
end

function Guard.configure(dependencies)
	dependencies = dependencies or {}
	host_mod = dependencies.mod or host_mod
	auto_crafter = dependencies.auto_crafter or auto_crafter
	additional_busy = dependencies.additional_busy or additional_busy
	observers = dependencies.observers or observers
	-- Replaced, not appended: a reconfigure can never duplicate or keep a stale reset.
	logout_resets = dependencies.logout_resets or logout_resets
	if host_mod and type(host_mod.persistent_table) == "function" then
		fence = host_mod:persistent_table("account_write_fence", { generation = 0, pending = 0 })
	end
	fence.generation = (fence.generation or 0) + 1
	fence.pending = fence.pending or 0
	generation = fence.generation
	active = true
	blocked_notice_keys = {}
end

function Guard.has_pending()
	return fence.pending > 0
end

function Guard.set_active(value)
	if active and value ~= true then
		fence.generation = fence.generation + 1
		generation = fence.generation
	end
	active = value == true
	-- DMF disables hooks before on_disabled. Retain only the account guard
	-- while a native write is pending; once settled it is a pass-through.
	if not active and Guard.has_pending() and host_mod and type(host_mod.hook_enable) == "function" then
		for _, hook in ipairs(installed_hooks) do
			pcall(host_mod.hook_enable, host_mod, hook[1], hook[2])
		end
	end
	-- Logout only clears state that can never settle, so it stays live while disabled.
	if not active and logout_hook and host_mod and type(host_mod.hook_enable) == "function" then
		pcall(host_mod.hook_enable, host_mod, logout_hook, "logout")
	end
end

-- BackendManager.logout runs Promise.reset() and cancels every backend promise;
-- a canceled promise never runs next/catch, so in-flight writes can never settle.
function Guard.on_backend_logout()
	fence.epoch = (fence.epoch or 0) + 1
	fence.pending = 0
	fence.owner_generation = nil
	blocked_notice_keys = {}
	if auto_crafter and type(auto_crafter.on_backend_logout) == "function" then
		local ok, err = pcall(auto_crafter.on_backend_logout)
		if not ok then log("error", "Auto Crafter logout reset failed: " .. tostring(err)) end
	end
	for name, reset in pairs(logout_resets) do
		local ok, err = pcall(reset)
		if not ok then log("error", tostring(name) .. " logout reset failed: " .. tostring(err)) end
	end
end

local function observe_settlement(result)
	if type(result) ~= "table" or type(result.next) ~= "function" then
		return
	end
	local state = fence
	if state.pending == 0 then
		state.owner_generation = generation
	end
	state.pending = state.pending + 1
	local epoch = state.epoch
	local settled = false
	local function settle()
		-- A write from before a logout reset was already dropped from pending.
		if not settled and state.epoch == epoch then
			settled = true
			state.pending = state.pending - 1
			if state.pending == 0 then state.owner_generation = nil end
		end
	end
	-- Observe the original promise, not a cancelable read wrapper or a
	-- controller-generation callback. Failure to attach stays fail-closed.
	local ok, err = pcall(result.next, result, settle, settle)
	if not ok then log("error", "Could not observe native write settlement: " .. tostring(err)) end
end

function Guard.scope()
	local epoch = generation
	return {
		with_owned_call = function(callback)
			if epoch ~= fence.generation then return rejected("stale runtime dispatch") end
			return Guard.with_owned_call(callback)
		end,
	}
end

function Guard.with_owned_call(callback)
	if type(callback) ~= "function" then
		error("owned account mutation callback is unavailable")
	end
	if not active or generation ~= fence.generation or fence.pending > 0 and fence.owner_generation ~= generation then
		return rejected("previous runtime dispatch")
	end

	owned_call_depth = owned_call_depth + 1
	local results = pack_values(pcall(callback))
	owned_call_depth = math.max(0, owned_call_depth - 1)

	if not results[1] then
		error(results[2], 0)
	end
	observe_settlement(results[2])

	return unpack_values(results, 2, results.n)
end

function Guard.is_owned_call()
	return owned_call_depth > 0
end

function Guard.intercept(kind, original, service, ...)
	if type(original) ~= "function" then
		return rejected(kind)
	end

	if kind == "mastery.switch_mark" then
		local gear_id, mark_id = ...

		if type(gear_id) ~= "string" or gear_id == "" or type(mark_id) ~= "string" or mark_id == "" then
			return rejected_invalid_mark(gear_id, mark_id)
		end
	end

	-- Setting a favourite only protects an item and never reaches the backend;
	-- refusing it lost MaxStatMark's one-shot auto-favourite for good.
	if kind == "items.set_item_id_as_favorite" and (...) == true then
		return original(service, ...)
	end

	local pending = Guard.has_pending()
	local other_busy = false
	if type(additional_busy) == "function" then
		local ok, busy = pcall(additional_busy)
		other_busy = not ok or busy == true
	end
	local busy = pending or other_busy

	if auto_crafter and type(auto_crafter.is_busy) == "function" then
		local busy_ok, resolved_busy = pcall(auto_crafter.is_busy)
		busy = pending or other_busy or not busy_ok or resolved_busy == true
	end

	if Guard.is_owned_call() or not busy then
		if not busy then
			if next(blocked_notice_keys) ~= nil then
				blocked_notice_keys = {}
			end
		end

		return original(service, ...)
	end

	local snapshot_ok, snapshot = pcall(auto_crafter and type(auto_crafter.snapshot) == "function" and auto_crafter.snapshot or function() return {} end)
	snapshot = snapshot_ok and type(snapshot) == "table" and snapshot or {}
	local mutation_inflight = pending or other_busy or snapshot.operation_inflight == true or snapshot.operation_quarantined == true or (tonumber(snapshot.auxiliary_inflight_count) or 0) > 0

	if not mutation_inflight and auto_crafter and type(auto_crafter.interrupt_for_external_mutation) == "function" then
		local interrupt_ok, interrupted = pcall(auto_crafter.interrupt_for_external_mutation, kind)
		local after_ok, after_busy = pcall(auto_crafter.is_busy)

		if interrupt_ok and interrupted == true and after_ok and after_busy ~= true then
			log("warning", "Stopped Auto Crafter before external " .. tostring(kind) .. ".")
			notify(localize("account_guard_auto_crafter_stopped"), kind)

			return original(service, ...)
		end
	end

	-- Native mastery initialization can retry the same mutation dozens of times
	-- in one frame. Keep rejecting every call, but surface only one warning for
	-- each unresolved operation so a safe interruption cannot create a toast
	-- storm when the player changes context.
	local notice_key = table.concat({
		tostring(kind),
		tostring(snapshot.operation_sequence),
		tostring(snapshot.operation_kind),
		tostring(snapshot.operation_quarantined),
		tostring(snapshot.auxiliary_inflight_count),
	}, "|")

	if not blocked_notice_keys[notice_key] then
		blocked_notice_keys[notice_key] = true
		log("warning", "Blocked external " .. tostring(kind) .. " while an Auto Crafter request is unresolved.")
		notify(localize("account_guard_blocked"), kind)
	end

	-- Native callers attach no error handler to these two: a failed claim resolves
	-- to nil, and failed trait purchases resolve to the operations, which
	-- MasteryView then marks unspent. A rejection left them shown as bought.
	if kind == "mastery.claim_levels_by_new_exp" then
		return Promise.resolved()
	elseif kind == "mastery.purchase_traits" then
		return Promise.resolved((select(2, ...)) or {})
	end

	return rejected(kind)
end

function Guard.install_hooks(mod)
	if not mod or type(mod.hook) ~= "function" then
		return false
	end

	local installed = 0

	for _, definition in ipairs(SERVICE_MUTATIONS) do
		local ok, service_class = pcall(require, definition.path)

		if ok and type(service_class) == "table" then
			for _, method_name in ipairs(definition.methods) do
				if type(service_class[method_name]) == "function" then
					local kind = definition.prefix .. "." .. method_name
					local hook_ok, hook_error = pcall(mod.hook, mod, service_class, method_name, function(original, service, ...)
						local result = Guard.intercept(kind, original, service, ...)
						-- DMF keeps one handler per mod and method: a second hook elsewhere
						-- would replace this guard, so interested code observes the result here.
						local observe = observers[kind]

						if observe then observe(result) end

						return result
					end)

					if hook_ok then
						installed = installed + 1
						installed_hooks[#installed_hooks + 1] = { service_class, method_name }
					else
						log("error", "Could not hook " .. kind .. ": " .. tostring(hook_error))
					end
				end
			end
		end
	end

	local backend_ok, backend_manager = pcall(require, "scripts/foundation/managers/backend/backend_manager")
	if backend_ok and type(backend_manager) == "table" and type(backend_manager.logout) == "function" and type(mod.hook_safe) == "function" then
		local hook_ok, hook_error = pcall(mod.hook_safe, mod, backend_manager, "logout", function() Guard.on_backend_logout() end)
		if hook_ok then logout_hook = backend_manager else log("error", "Could not hook backend logout: " .. tostring(hook_error)) end
	end

	log("info", string.format("Installed %d account-mutation interception hook(s).", installed))

	return installed > 0
end


Guard.SERVICE_MUTATIONS = SERVICE_MUTATIONS

return Guard
