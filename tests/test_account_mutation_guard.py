from pathlib import Path

from coverage_support import InstrumentedLuaRuntime as LuaRuntime


PROJECT_ROOT = Path(__file__).resolve().parents[1]
GUARD_PATH = (
    PROJECT_ROOT
    / "scripts"
    / "mods"
    / "BetterInventory"
    / "BetterInventory_account_mutation_guard.lua"
)


def main() -> None:
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute(
        r'''
        package.preload["scripts/foundation/utilities/promise"] = function()
            return {
                rejected = function(error_value)
                    return {rejected = true, error_value = error_value}
                end,
                resolved = function(value)
                    return {resolved = true, value = value}
                end,
            }
        end

        notifications = {}
        Managers = {
            event = {
                trigger = function(_, event_name, category, payload)
                    notifications[#notifications + 1] = {
                        event_name = event_name,
                        category = category,
                        payload = payload,
                    }
                end,
            },
        }
        '''
    )
    guard = lua.execute(
        GUARD_PATH.read_text(encoding="utf-8"), name=str(GUARD_PATH)
    )
    lua.globals().Guard = guard
    lua.execute(
        r'''
        local state = {
            busy = false,
            snapshot = {},
            interruptions = 0,
        }
        local auto_crafter = {}
        function auto_crafter.is_busy() return state.busy end
        function auto_crafter.snapshot() return state.snapshot end
        function auto_crafter.interrupt_for_external_mutation(kind)
            state.interruptions = state.interruptions + 1
            state.last_kind = kind
            state.busy = false
            return true
        end

        local warnings = {}
        local mod = {}
        function mod:warning(message) warnings[#warnings + 1] = message end
        function mod:info(_) end
        function mod:localize(key, ...) return key .. "|" .. table.concat({...}, ",") end
        Guard.configure({mod = mod, auto_crafter = auto_crafter})

        local calls = 0
        local function original(service, value)
            calls = calls + 1
            return service.prefix .. value
        end

        -- Inactive automation never changes native/manual behavior.
        assert(Guard.intercept("store.purchase_item", original, {prefix = "ok:"}, "one") == "ok:one")
        assert(calls == 1 and state.interruptions == 0)

		-- Invalid mark PATCH inputs are visible no-ops even while automation is idle.
		local invalid_mark = Guard.intercept("mastery.switch_mark", original, {prefix = "bad:"}, "", nil)
		assert(invalid_mark.rejected == true)
		assert(invalid_mark.error_value.code == "better_inventory_invalid_mark_request")
		assert(calls == 1 and state.interruptions == 0)

        -- Between requests, a manual mutation atomically stops Auto Crafter and wins.
        state.busy = true
        state.snapshot = {operation_inflight = false, auxiliary_inflight_count = 0}
        assert(Guard.intercept("store.purchase_item", original, {prefix = "ok:"}, "two") == "ok:two")
        assert(calls == 2 and state.interruptions == 1)
        assert(state.last_kind == "store.purchase_item" and state.busy == false)

        -- During an unresolved primary or auxiliary request, external writes fail closed.
        state.busy = true
        state.snapshot = {operation_inflight = true, auxiliary_inflight_count = 0}
        local blocked = Guard.intercept("gear.delete_gear_batch", original, {prefix = "bad:"}, "three")
        assert(blocked.rejected == true)
        assert(blocked.error_value.code == "better_inventory_auto_crafter_busy")
        assert(calls == 2 and state.interruptions == 1)
		local notification_count = #notifications
		blocked = Guard.intercept("gear.delete_gear_batch", original, {prefix = "bad:"}, "three-again")
		assert(blocked.rejected == true and #notifications == notification_count)
		state.snapshot.operation_sequence = 2
		blocked = Guard.intercept("gear.delete_gear_batch", original, {prefix = "bad:"}, "three-new-operation")
		assert(blocked.rejected == true and #notifications == notification_count + 1)
		-- Localized, and names what the player tried instead of a service id.
		local notice = notifications[#notifications].payload
		assert(notice.line_1 == "account_guard_title|: account_guard_kind_discard|" and notice.line_2 == "account_guard_blocked|", notice.line_1)

        state.snapshot = {operation_inflight = false, auxiliary_inflight_count = 1}
        blocked = Guard.intercept("crafting.upgrade_weapon_rarity", original, {prefix = "bad:"}, "four")
        assert(blocked.rejected == true and calls == 2)

        state.snapshot = {operation_quarantined = true, auxiliary_inflight_count = 0}
        -- Native MasteryView has no error handler here: blocked trait purchases come
        -- back as its list of failed operations, and a blocked claim as nil.
        local trait_operations = {{index = 1, rarity = 2, trait_name = "trait"}}
        blocked = Guard.intercept("mastery.purchase_traits", original, {prefix = "bad:"}, "pattern", trait_operations)
        assert(blocked.resolved == true and blocked.value == trait_operations and calls == 2)
        blocked = Guard.intercept("mastery.claim_levels_by_new_exp", original, {prefix = "bad:"}, {}, 10)
        assert(blocked.resolved == true and blocked.value == nil and calls == 2)

		state.snapshot = {operation_inflight = true, auxiliary_inflight_count = 0}
		blocked = Guard.intercept("mastery.switch_mark", original, {prefix = "bad:"}, "mark-id")
		assert(blocked.rejected == true and calls == 2)
		-- Setting a favourite is protective and local, so it is never refused;
		-- removing one still waits.
		local function set_favorite(gear_id, value) return gear_id .. ":" .. tostring(value) end
		assert(Guard.intercept("items.set_item_id_as_favorite", set_favorite, "gear-1", true) == "gear-1:true")
		assert(Guard.intercept("items.set_item_id_as_favorite", set_favorite, "gear-1", false).rejected == true)

        -- Calls explicitly owned by Auto Crafter bypass its own service hooks only
        -- for the synchronous backend dispatch scope.
        state.snapshot = {operation_inflight = true}
        local owned_result = Guard.with_owned_call(function()
            assert(Guard.is_owned_call() == true)
            return Guard.intercept("store.purchase_item_with_wallet", original, {prefix = "owned:"}, "six")
        end)
        assert(owned_result == "owned:six" and calls == 3)
        assert(Guard.is_owned_call() == false)

		-- An idle interval resets coalescing for the next independent run.
		state.busy = false
		assert(Guard.intercept("store.purchase_item", original, {prefix = "ok:"}, "idle") == "ok:idle")
		-- P23: allowed native calls must not allocate (the notice set is only replaced when non-empty).
		do
			local service, constant = {prefix = "ok:"}, function() return "ok" end
			local hook, hook_mask, hook_count = debug.gethook()
			debug.sethook()
			collectgarbage("collect")
			collectgarbage("stop")
			local before = collectgarbage("count")
			for _ = 1, 500 do Guard.intercept("store.purchase_item", constant, service, "x") end
			local grown = collectgarbage("count") - before
			collectgarbage("restart")
			if hook then debug.sethook(hook, hook_mask, hook_count) end
			assert(grown < 1, "allowed calls allocated " .. grown .. " KB")
		end
		state.busy = true
		state.snapshot = {operation_inflight = true, operation_sequence = 2}
		notification_count = #notifications
		blocked = Guard.intercept("gear.delete_gear_batch", original, {prefix = "bad:"}, "new-run")
		assert(blocked.rejected == true and #notifications == notification_count + 1)

		-- Preserve explicit no-cost sentinel and trailing tier through the owned
		-- hook path used by CraftingService.replace_perk_in_weapon.
		local perk_arguments
		Guard.with_owned_call(function()
			return Guard.intercept("crafting.replace_perk_in_weapon", function(_, ...)
				perk_arguments = {n=select("#", ...), ...}
			end, {}, "gear-1", 1, "perk-1", false, 4)
		end)
		assert(perk_arguments.n == 5)
		assert(perk_arguments[1] == "gear-1" and perk_arguments[2] == 1)
		assert(perk_arguments[3] == "perk-1" and perk_arguments[4] == false and perk_arguments[5] == 4)

        local owned_ok, owned_error = pcall(Guard.with_owned_call, function() error("owned failure", 0) end)
        assert(owned_ok == false and Guard.is_owned_call() == false)
        -- B33: the rethrow must not prefix the guard's location onto a native error.
        assert(owned_error == "owned failure", tostring(owned_error))

        -- The hook inventory covers every account-writing service used by native UI,
        -- Quick Level Mastery, Auto Crafter, and BetterInventory discard automation.
        -- CraftingService.reset_sticker_book is deliberately absent: Darktide's
        -- MasteryService.purchase_traits invokes it asynchronously as a local cache
        -- refresh before the owned purchase promise settles. Treating that refresh
        -- as an external write makes Auto Crafter reject its own mastery allocation.
        local expected = {
            ["store.purchase_item"] = true,
            ["store.purchase_item_with_wallet"] = true,
            ["crafting.add_weapon_expertise"] = true,
            ["crafting.extract_weapon_mastery"] = true,
            ["crafting.replace_perk_in_weapon"] = true,
            ["crafting.replace_trait_in_weapon"] = true,
            ["crafting.upgrade_weapon_rarity"] = true, ["crafting.upgrade_gadget_rarity"] = true,
            ["mastery.claim_levels_by_new_exp"] = true,
            ["mastery.purchase_traits"] = true,
			["mastery.switch_mark"] = true,
            ["gear.delete_gear_batch"] = true,
            ["items.set_item_id_as_favorite"] = true,
        }
        local actual = {}
        local service_classes = {}
        for _, definition in ipairs(Guard.SERVICE_MUTATIONS) do
            local service_class = {}
            service_classes[definition.path] = service_class
            package.preload[definition.path] = function() return service_class end
            for _, method_name in ipairs(definition.methods) do
                actual[definition.prefix .. "." .. method_name] = true
                service_class[method_name] = function() end
            end
        end
        for kind in pairs(expected) do assert(actual[kind] == true, kind) end
        for kind in pairs(actual) do assert(expected[kind] == true, kind) end

        local hooks = {}
        function mod:hook(service_class, method_name, callback)
            hooks[#hooks + 1] = {service_class, method_name, callback}
        end
        assert(Guard.install_hooks(mod) == true)
        assert(#hooks == 13)

        -- DMF keeps one handler per mod and method, so whoever needs the deletion
        -- promise observes it here; a second hook silently removed this guard.
        local observed
        Guard.configure({observers = {["gear.delete_gear_batch"] = function(result) observed = result end}})
        local delete_hook
        for _, hook in ipairs(hooks) do if hook[2] == "delete_gear_batch" then delete_hook = hook[3] end end
        state.busy, state.snapshot = false, {}
        assert(delete_hook(function() return "deleted" end, {}, {"gear"}) == "deleted" and observed == "deleted")
        state.busy, state.snapshot = true, {operation_inflight = true}
        local refused = delete_hook(function() error("deleted during an in-flight request") end, {}, {"gear"})
        assert(type(refused) == "table" and observed == refused)

        print("Account mutation guard exclusion and hook coverage tests passed.")
        '''
    )


def test_reload_fence():
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute("""
        package.preload["scripts/foundation/utilities/promise"] = function()
            return {rejected=function(err) return {rejected=true, error_value=err} end}
        end
        persistent = {}
        test_mod = {
            persistent_table=function(_, key, initial)
                persistent[key] = persistent[key] or initial
                return persistent[key]
            end,
        }
        idle = {is_busy=function() return false end}
        function pending()
            local p = {}
            function p:next(success, failure)
                self.success, self.failure = success, failure
                return self
            end
            return p
        end
        dispatches = 0
        function dispatch() dispatches=dispatches+1; return "dispatched" end
    """)
    source = GUARD_PATH.read_text(encoding="utf-8")
    lua.globals().Old = lua.execute(source, name=str(GUARD_PATH))
    lua.execute("""
        Old.configure({mod=test_mod, auto_crafter=idle})
        old_scope = Old.scope()
        request = pending()
        assert(old_scope.with_owned_call(function() return request end) == request)
        assert(Old.has_pending())
        Old.set_active(false)
        assert(Old.intercept("store.purchase_item", dispatch, {}).rejected)
    """)
    lua.globals().New = lua.execute(source, name=str(GUARD_PATH))
    lua.execute("""
        New.configure({mod=test_mod, auto_crafter=idle})
        assert(New.has_pending())
        assert(New.with_owned_call(dispatch).rejected)
        assert(New.intercept("store.purchase_item", dispatch, {}).rejected)
        assert(old_scope.with_owned_call(dispatch).rejected)
        assert(dispatches == 0)
        request.success({})
        request.failure("duplicate callback")
        assert(not New.has_pending())
        assert(New.intercept("store.purchase_item", dispatch, {}) == "dispatched")
        assert(old_scope.with_owned_call(dispatch).rejected)
        local failed = pending()
        New.with_owned_call(function() return failed end)
        assert(New.has_pending())
        failed.failure("native rejection")
        assert(not New.has_pending())
        local scoped = New.scope()
        New.set_active(false)
        New.set_active(true)
        assert(scoped.with_owned_call(dispatch).rejected)
        assert(New.scope().with_owned_call(dispatch) == "dispatched")
        assert(dispatches == 2)
    """)
    print("Cross-generation native write fence and late-dispatch regressions passed.")


def test_backend_logout_reset():
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute("""
        package.preload["scripts/foundation/utilities/promise"] = function()
            return {rejected=function(err) return {rejected=true, error_value=err} end}
        end
        BackendManager = {logout=function() end}
        package.preload["scripts/foundation/managers/backend/backend_manager"] = function() return BackendManager end
        safe_hooks, enabled_hooks = {}, {}
        test_mod = {
            hook=function() end,
            hook_safe=function(_, target, method, handler) safe_hooks[#safe_hooks + 1] = {target, method, handler} end,
            hook_enable=function(_, target, method) enabled_hooks[#enabled_hooks + 1] = {target, method} end,
            error=function() end, info=function() end,
        }
        crafter = {logouts=0, is_busy=function() return false end}
        function crafter.on_backend_logout() crafter.logouts = crafter.logouts + 1 end
        function pending()
            local p = {}
            function p:next(success, failure) self.success, self.failure = success, failure; return self end
            return p
        end
    """)
    lua.globals().Guard = lua.execute(GUARD_PATH.read_text(encoding="utf-8"), name=str(GUARD_PATH))
    lua.execute("""
        Guard.configure({mod=test_mod, auto_crafter=crafter})
        Guard.install_hooks(test_mod)
        assert(#safe_hooks == 1 and safe_hooks[1][1] == BackendManager and safe_hooks[1][2] == "logout")
        -- Logout cancels the in-flight write, so its callbacks never run; the fence must still clear.
        local canceled = pending()
        Guard.with_owned_call(function() return canceled end)
        assert(Guard.has_pending())
        safe_hooks[1][3](BackendManager)
        assert(not Guard.has_pending() and crafter.logouts == 1)
        -- A stray callback from before the reset cannot release a newer write.
        local fresh = pending()
        Guard.with_owned_call(function() return fresh end)
        canceled.success({})
        assert(Guard.has_pending())
        fresh.success({})
        assert(not Guard.has_pending())
        -- DMF disables hooks before on_disabled; the logout reset stays live.
        Guard.set_active(false)
        assert(#enabled_hooks == 1 and enabled_hooks[1][1] == BackendManager and enabled_hooks[1][2] == "logout")
    """)
    print("Backend logout fence reset regressions passed.")


def test_logout_resets_after_hot_reload():
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute("""
        package.preload["scripts/foundation/utilities/promise"] = function()
            return {rejected=function(err) return {rejected=true, error_value=err} end}
        end
        BackendManager = {logout=function() end}
        package.preload["scripts/foundation/managers/backend/backend_manager"] = function() return BackendManager end
        persistent, safe_hooks, calls = {}, {}, {}
        test_mod = {
            hook=function() end,
            hook_safe=function(_, target, method, handler) safe_hooks[#safe_hooks + 1] = handler end,
            error=function() end, info=function() end,
            persistent_table=function(_, name, default) persistent[name] = persistent[name] or default; return persistent[name] end,
        }
        function resets(tag)
            return {
                broken = function() error("boom") end,
                curio = function() calls[#calls + 1] = tag .. ":curio" end,
                discard = function() calls[#calls + 1] = tag .. ":discard" end,
            }
        end
        function pending()
            local p = {}
            function p:next(success, failure) self.success = success; return self end
            return p
        end
    """)
    source = GUARD_PATH.read_text(encoding="utf-8")
    lua.globals().Old = lua.execute(source, name=str(GUARD_PATH))
    lua.globals().New = lua.execute(source, name=str(GUARD_PATH))
    lua.execute("""
        Old.configure({mod=test_mod, logout_resets=resets("old")})
        Old.install_hooks(test_mod)
        Old.configure({mod=test_mod, logout_resets=resets("old2")})
        Old.install_hooks(test_mod)
        -- The old generation observes a write; then DMF reloads the mod.
        local stale = pending()
        Old.with_owned_call(function() return stale end)
        assert(New.has_pending() == false)
        New.configure({mod=test_mod, logout_resets=resets("new")})
        New.install_hooks(test_mod)
        assert(New.has_pending())
        -- DMF unloads the old hooks on reload, so only the newest handler runs.
        safe_hooks[#safe_hooks](BackendManager)
        assert(not New.has_pending())
        table.sort(calls)
        -- One failing reset cannot skip the others; each runs exactly once.
        assert(#calls == 2 and calls[1] == "new:curio" and calls[2] == "new:discard", table.concat(calls, ","))
        -- The cancelled write's late callback cannot release a newer one.
        local fresh = pending()
        New.with_owned_call(function() return fresh end)
        stale.success({})
        assert(New.has_pending())
        -- A reconfigure without resets keeps the current ones.
        calls = {}
        New.configure({mod=test_mod})
        safe_hooks[#safe_hooks](BackendManager)
        assert(#calls == 2 and not New.has_pending())
    """)
    print("Hot-reload logout reset regressions passed.")


if __name__ == "__main__":
    main()
    test_reload_fence()
    test_backend_logout_reset()
    test_logout_resets_after_hot_reload()
