from pathlib import Path

from lupa.luajit21 import LuaRuntime


PROJECT_ROOT = Path(__file__).resolve().parents[1]
FACADE_PATH = (
    PROJECT_ROOT
    / "scripts"
    / "mods"
    / "BetterInventory"
    / "BetterInventory_auto_crafter.lua"
)


def main() -> None:
    source = FACADE_PATH.read_text(encoding="utf-8")

    # Per-frame UI failures detach only the panel; controller failures stop the
    # workflow and cannot escape through mod.update into Darktide's frame loop.
    assert "pcall(active_panel.update, active_panel, dt)" in source
    assert 'pcall(controller.update, controller, dt)' in source
    assert 'pcall(controller.on_context_exit, controller, "controller_update_crash")' in source
    assert "controller_faulted = true" in source
    assert "pcall(rebuild_hud_lines, snapshot)" in source
    assert "pcall(panel.sync_controller_snapshot, panel, snapshot)" in source
    assert "function AutoCrafter.interrupt_for_external_mutation(kind)" in source
    assert "snapshot.operation_inflight or snapshot.operation_quarantined" in source
    assert "queue_owned = queue_state and queue_state.job_count > 0" in source
    assert "games_lantern_queue:is_settling()" in source
    assert "local controller_busy = controller and controller:is_busy() or false" in source
    assert "pcall(games_lantern_queue.clear, games_lantern_queue)" in source
    assert 'pcall(games_lantern_import.cancel, games_lantern_import, "shutdown")' in source
    assert "if view and active_brunt_view ~= view then" in source
    assert "active_brunt_view = nil" in source
    assert "local configured_dependencies" in source
    assert "function AutoCrafter.ensure_configured()" in source
    assert "return controller ~= nil or AutoCrafter.configure()" in source
    assert "local function publish_hud_lines(lines)" in source
    assert "function AutoCrafter.hud_presentation()" in source
    assert 'table.concat(lines, "\\n")' in source
    assert "HudPolicy.presentation_needs_update" in source
    assert "HudPolicy.advance_completion_elapsed" in source
    assert '"Verifying final crafted weapon"' in source
    assert '"Applying selected weapon mark"' in source

    # Controller-detected Psych Ward context loss must also stop and settle the
    # host-owned imported queue after any late backend response becomes inert.
    assert 'kind == "context_exit" or kind == "phase4_complete"' in source
    assert 'games_lantern_queue:stop_requested()' in source
    assert '"stop_settled", { reason = "context_exit_settled" }' in source
    assert "games_lantern_queue:stop_requested() and not (busy_ok and busy)" in source
    assert "local controller_snapshot = controller:snapshot()" not in source

    # Staged Games Lantern planner selection mirrors Brunt's native weapon
    # preview through a bounded deferred-tab coordinator. It is cancelled at
    # crafting/lifecycle boundaries and owns no queue execution cursor.
    assert 'games_lantern/selection_coordinator' in source
    assert "games_lantern_selection.capture_original" in source
    assert '"queue_installed"' in source
    assert '"queue_card_selected"' in source
    assert "games_lantern_selection.restore" in source
    assert "games_lantern_selection.cancel_pending" in source
    assert "games_lantern_selection.abandon" in source
    assert "games_lantern_selection, active_brunt_view, dt" in source
    assert 'log("info", string.format(' in source
    assert "Brunt preview synchronization is presentation-only" in source
    assert "Games Lantern Brunt preview selection" in source
    assert "timeout=%s" in source

    # Unknown Games Lantern marks must surface their automatic native fallback.
    assert 'kind == "import_staged"' in source
    assert "job.mark_fallback" in source
    assert "could not be identified. Using fallback mark" in source
    assert "Incompatible profile fields were replaced with valid native choices" in source
    assert 'notify(localize("auto_crafter_notification_title"), message, true)' in source

    # Import waits for one coherent native-layout/backend snapshot and checks
    # staged offer IDs again before acquiring mutation ownership.
    assert "native_store_ready = native_store_ready" in source
    assert 'native_store_reason = type(layout) ~= "table"' in source
    assert "games_lantern_import:is_busy()" in source
    assert 'localize("auto_crafter_import_store_changed")' in source and "Paste the build again" not in source

    # DMF log methods pass their first payload through string.format. Imported
    # perk/blessing labels contain literal percent signs, so runtime text must
    # always be supplied as a value for a constant format string.
    assert 'pcall(logger, mod, "%s", tostring(message))' in source

    # A controller crash must not leave the imported queue "stopping" forever:
    # is_busy() would stay true and AccountMutationGuard would refuse every
    # native purchase/craft/delete/favorite for the rest of the session.
    lua = LuaRuntime(unpack_returned_tuples=True)
    facade = lua.execute(source, name=str(FACADE_PATH))
    lua.execute(
        r'''
        local facade = ...
        local function upvalue(name, value)
            local index = 1
            while true do
                local found, current = debug.getupvalue(facade.update, index)
                if not found then error("missing upvalue " .. name) end
                if found == name then
                    if value ~= nil then debug.setupvalue(facade.update, index, value) end
                    return current
                end
                index = index + 1
            end
        end
        local function fake_queue(state)
            local queue = {state_value = state, stop_wanted = true, events = {}}
            function queue:state() return self.state_value end
            function queue:is_settling() return self.state_value == "stopping" or self.state_value == "quarantined" end
            function queue:is_pre_dispatch() return false end
            function queue:is_busy() return self.state_value ~= "stopped" end
            function queue:stop_requested() return self.stop_wanted end
            function queue:on_event(kind)
                self.events[#self.events + 1] = kind
                if kind == "stop_settled" then self.state_value = "stopped" end
            end
            return queue
        end
        local function fake_controller(busy)
            local controller = {busy = busy}
            function controller:update() error("boom") end
            function controller:on_context_exit() end
            function controller:is_busy() return self.busy end
            return controller
        end

        local queue = fake_queue("running")
        local controller = fake_controller(false)
        upvalue("controller", controller)
        upvalue("games_lantern_queue", queue)
        facade.update(0.1)
        assert(upvalue("controller_faulted") == true, "controller crash must fault the facade")
        local hud = facade.hud_presentation()
        assert(string.find(hud, "controller update failed", 1, true), "crash must reach the HUD")

        -- Queue entered stopping via the controller context_exit report.
        queue.state_value = "stopping"
        controller.busy = true
        facade.update(0.1)
        assert(queue.state_value == "stopping" and #queue.events == 0, "in-flight work must keep the lock held")
        assert(facade.is_busy() == true)
        controller.busy = false
        facade.update(0.1)
        assert(queue.state_value == "stopped", "faulted controller must still settle a stopping queue")
        assert(facade.is_busy() == false)

        -- A dead controller whose is_busy() errors cannot hold work.
        queue = fake_queue("stopping")
        upvalue("games_lantern_queue", queue)
        controller.is_busy = function() error("dead") end
        facade.update(0.1)
        assert(queue.state_value == "stopped")

        -- Backend logout: no in-flight callback will ever arrive, so a running
        -- queue must end and clear in the same call and release the account lock.
        upvalue("controller_faulted", false)
        queue = fake_queue("running")
        function queue:is_stoppable() return self.state_value == "running" end
        function queue:stop() self.state_value = "stopping" end
        function queue:is_busy() return self.state_value ~= "stopped" and self.state_value ~= "empty" end
        function queue:clear() if self:is_busy() then return false end self.state_value = "empty" end
        controller = fake_controller(true)
        function controller:on_backend_logout() self.busy = false end
        upvalue("controller", controller)
        upvalue("games_lantern_queue", queue)
        facade.on_backend_logout()
        assert(queue.state_value == "empty" and facade.is_busy() == false)
        ''',
        facade,
    )

    # Games Lantern paste over an existing queue: the Paste button and Ctrl+V
    # are the explicit replacement action (a completed queue is replaceable
    # too), and an import the Auto Crafter would reject must be refused before
    # the existing queue is cleared.
    paste_lua = LuaRuntime(unpack_returned_tuples=True)
    paste_facade = paste_lua.execute(source, name=str(FACADE_PATH))
    paste_lua.execute(
        r'''
        local facade = ...
        local ok_fn = function() return true end
        local calls, queue_state, controller_busy = {}, "complete", false
        local fake_queue = {
            snapshot = function() return {job_count = 1, state = queue_state} end,
            state = function() return queue_state end,
            is_busy = function() return false end,
            belongs_to_current_character = function() return queue_owner_current ~= false end,
            presentation_snapshot = function() return nil end,
            clear = function() calls[#calls + 1] = "queue_clear"; return true end,
        }
        local fake_import = {
            clipboard_matches_current = function() return false end,
            clear = function() calls[#calls + 1] = "import_clear" end,
            paste = function() calls[#calls + 1] = "import_paste"; return true end,
            state = function() return "idle" end,
        }
        local fake_controller = {
            snapshot = function() return {operation_inflight = controller_busy} end,
            clear_imported_job = function() calls[#calls + 1] = "controller_clear" end,
        }
        local panel_dependencies
        local modules = {
            ["auto_crafter/core/controller"] = {configure = ok_fn, new = function() return fake_controller end},
            ["auto_crafter/core/hud_policy"] = {presentation_needs_update = ok_fn},
            ["auto_crafter/core/planner"] = {build = ok_fn},
            ["auto_crafter/darktide/backend"] = {new = function() return {} end},
            ["auto_crafter/darktide/context"] = {new = function() return {} end},
            ["auto_crafter/games_lantern/queue"] = {new = function() return fake_queue end},
            ["auto_crafter/games_lantern/clipboard"] = {extract_url = ok_fn},
            ["auto_crafter/games_lantern/clipboard_host"] = {read = ok_fn},
            ["auto_crafter/games_lantern/parser"] = {parse = ok_fn},
            ["auto_crafter/games_lantern/resolver"] = {resolve_identities = ok_fn, attach_catalogs = ok_fn},
            ["auto_crafter/games_lantern/transport"] = {new = function() return {} end},
            ["auto_crafter/games_lantern/transport_win"] = {spawn = ok_fn},
            ["auto_crafter/games_lantern/transport_wine"] = {spawn = ok_fn},
            ["auto_crafter/games_lantern/import_controller"] = {new = function(dependencies) import_dependencies = dependencies return fake_import end},
            ["auto_crafter/darktide/panel"] = {
                configure = ok_fn,
                new = function(dependencies) panel_dependencies = dependencies; return {attach = ok_fn, detach = ok_fn} end,
            },
            ["auto_crafter/darktide/viewport_layout"] = {panel_pivot = ok_fn},
        }
        local mod = {
            io_dofile = function(_, path)
                for name, module in pairs(modules) do
                    if string.sub(path, -#name) == name then return module end
                end
                return false
            end,
            get = function() end,
            info = function() end,
            error = function() end,
            localize = function(_, id) return id end,
        }
        assert(facade.configure({mod = mod}) == true, "stubbed Auto Crafter must configure")
        assert(panel_dependencies, "panel must be constructed")
        local paste = panel_dependencies.games_lantern_paste

        -- Completed queue + Ctrl+V: replaced, not silently refused.
        assert(paste() == true)
        assert(table.concat(calls, ",") == "queue_clear,controller_clear,import_clear,import_paste", table.concat(calls, ","))

        -- Rejected import: the existing queue survives untouched.
        calls, controller_busy = {}, true
        local pasted, reason = paste()
        assert(pasted == false and reason == "auto_crafter_busy", tostring(reason))
        assert(#calls == 0, "a rejected import must not clear the queue")

        -- Another operative of the same class opens Brunt: the staged queue is not theirs.
        fake_controller.on_brunt_view_ready, fake_controller.on_view_closed = ok_fn, ok_fn
        fake_queue.is_pre_dispatch = function() return false end
        fake_import.is_busy = function() return false end
        fake_import.cancel = ok_fn
        facade.on_brunt_view_ready({})
        assert(#calls == 0)
        queue_owner_current = false
        facade.on_brunt_view_ready({})
        assert(table.concat(calls, ",") == "queue_clear,controller_clear", table.concat(calls, ","))
        facade.on_view_closed()

        -- A resumed queue shows the cost of the weapons still to craft.
        fake_queue.snapshot = function() return {job_count = 2, state = "stopped", jobs = {{status = "complete", name = "one"}, {status = "stopped", name = "two"}}} end
        local previewed
        fake_controller.preview_imported_queue = function(_, build) previewed = build.jobs return {} end
        panel_dependencies.games_lantern_cost_authority()
        assert(#previewed == 1 and previewed[1].name == "two")
        -- All crafted but not verified: Craft must still get a preview to run the check.
        fake_queue.snapshot = function() return {job_count = 2, state = "stopped", jobs = {{status = "complete"}, {status = "complete"}}} end
        panel_dependencies.games_lantern_cost_authority()
        assert(#previewed == 2, "a finished, unverified queue became a dead end")
        -- A refused paste keeps its reason with and without a queue.
        fake_queue.snapshot = function() return {job_count = 0, state = "empty", jobs = {}} end
        fake_import.paste = function() return false, "auto_crafter_busy" end
        local accepted, refusal = panel_dependencies.games_lantern_paste()
        assert(accepted == false and refusal == "auto_crafter_busy", tostring(refusal))

        -- Refusals are shown, and a failed import in another game language names the cause.
        local shown = {}
        Managers = {event = {trigger = function(_, _, _, data) shown[#shown + 1] = data.line_2 end}, localization = {language = function() return game_language end}}
        panel_dependencies.notify_import_refused("already_current")
        panel_dependencies.notify_import_refused("auto_crafter_busy")
        assert(shown[1] == "auto_crafter_import_already_current" and string.find(shown[2], "auto_crafter_busy", 1, true))
        for language, hinted in pairs({en = false, ["zh-cn"] = true}) do
            game_language = language
            import_dependencies.report("import_failed", {reason = "melee_weapon_unavailable"})
            assert((string.find(shown[#shown], "auto_crafter_import_english_only", 1, true) ~= nil) == hinted, language)
        end
        Managers = nil
        ''',
        paste_facade,
    )

    # A fallback or First Weapon acceptance is never announced as a match, and the
    # HUD search line follows the acquisition mode.
    paste_lua.execute(
        r'''
        local facade = ...
        local function upvalue(fn, name)
            local index = 1
            while true do
                local found, current = debug.getupvalue(fn, index)
                if not found then error("missing upvalue " .. name) end
                if found == name then return current end
                index = index + 1
            end
        end
        local notices = {}
        Managers = {event = {trigger = function(_, _, _, data) notices[#notices + 1] = data.line_2 end}}
        local rep = upvalue(facade.configure, "reporter")(nil)
        local candidate = {display_name = "Weapon", dump_stat = 70}
        rep:emit("purchase_search_complete", {fallback = true, reason = "search_max_purchases", candidate = candidate})
        rep:emit("purchase_search_complete", {fallback = true, reason = "first_weapon", candidate = candidate})
        rep:emit("purchase_search_complete", {candidate = candidate})
        assert(notices[1] == "auto_crafter_fallback_accepted", tostring(notices[1]))
        assert(notices[2] == "auto_crafter_first_weapon_accepted", tostring(notices[2]))
        assert(string.find(notices[3], "Found matching weapon: ", 1, true) == 1, tostring(notices[3]))
        -- A run that ends on its own always says so.
        rep:emit("operation_quarantined", {error = "network down"})
        assert(notices[4] == "Operation failed: network down", tostring(notices[4]))
        rep:emit("context_exit", {reason = "GameplayStateRun_exit", run_active = true})
        assert(string.find(notices[5], "Crafting stopped", 1, true) == 1, tostring(notices[5]))
        rep:emit("context_exit", {reason = "GameplayStateRun_exit", run_active = false})
        assert(#notices == 5)
        Managers = nil

        local rebuild = upvalue(facade.update, "rebuild_hud_lines")
        for index = 1, math.huge do
            local name = debug.getupvalue(rebuild, index)
            if name == nil then break end
            -- The stub HudPolicy lacks completion helpers; the HUD falls back without one.
            if name == "HudPolicy" then debug.setupvalue(rebuild, index, nil) end
        end
        rebuild({search = {running = true, acquisition_mode = "first_weapon"}})
        assert(string.find(facade.hud_presentation(), "auto_crafter_hud_buying_first_weapon", 1, true), facade.hud_presentation())
        rebuild({search = {running = true, acquisition_mode = "target_search"}})
        assert(string.find(facade.hud_presentation(), "auto_crafter_hud_searching_target", 1, true), facade.hud_presentation())
        assert(not string.find(facade.hud_presentation(), "perfect dump-stat", 1, true))
        ''',
        paste_facade,
    )

    # Backend logout with the real controller and Games Lantern queue, in the
    # preflighting and running states: the queue must go stopping -> stopped ->
    # empty in the same call, release the account lock, and no new queue may
    # start until a fresh probe clears the reconciliation requirement.
    for target_state in ("preflighting", "running"):
        logout_lua = LuaRuntime(unpack_returned_tuples=True)
        logout_facade = logout_lua.execute(source, name=str(FACADE_PATH))
        logout_lua.execute(
            r'''
            local facade, root, target_state = ...
            package.preload["scripts/foundation/utilities/promise"] = function() return {} end
            local function upvalue(name)
                local index = 1
                while true do
                    local found, current = debug.getupvalue(facade.update, index)
                    if not found then error("missing upvalue " .. name) end
                    if found == name then return current end
                    index = index + 1
                end
            end
            local function resolved(value)
                local promise = {}
                function promise:next(callback)
                    local result = callback(value)
                    if type(result) == "table" and type(result.next) == "function" then return result end
                    return resolved(result)
                end
                function promise:catch() return self end
                return promise
            end
            local purchase = {}
            function purchase:next(callback) self.next_callback = callback return self end
            function purchase:catch(callback) self.catch_callback = callback return self end

            local function target_offer()
                return {
                    offer_id = "offer-1", master_id = "weapon-1", parent_pattern = "pattern-1",
                    display_name = "Test Weapon", price_amount = 100, price_type = "credits",
                    base_stats = {
                        {name = "damage_stat", display_name_key = "loc_stats_display_damage_stat"},
                        {name = "mobility_stat", display_name_key = "loc_stats_display_mobility_stat"},
                    },
                }
            end
            local function build()
                return {kind = "games_lantern_build", jobs = {{
                    kind = "games_lantern_job", slot = "melee", offer = target_offer(),
                    dump_stat = "damage_stat", dump_target = 60,
                    perks = {{id = "perk-1", rarity = 4}, {id = "perk-2", rarity = 4}},
                    blessings = {{id = "blessing-1", rarity = 4}, {id = "blessing-2", rarity = 4}},
                    catalog = {available = true, perks = {}, blessings = {}},
                }}}
            end
            local backend = {probes = 0, purchases = 0}
            function backend:probe_snapshot()
                self.probes = self.probes + 1
                return resolved({
                    character_id = "character-1",
                    store = {available = true, offer_count = 1, offers = {target_offer()}},
                    wallets = {currencies = {credits = {amount = 10000}}},
                    gear = {available = true, item_count = 0, items = {}},
                })
            end
            function backend:discover_weapon_catalog() return resolved({available = true, perks = {}, blessings = {}}) end
            function backend:purchase_offer() self.purchases = self.purchases + 1 return purchase end
            local context = {
                current_character_id = function() return "character-1" end,
                is_valid_brunt_view = function() return true end,
                is_runtime_valid = function() return true end,
            }
            local lock = {token = nil, releases = 0}
            local account_operation = {
                acquire = function() if lock.token then return nil end lock.token = 7 return 7 end,
                is_current = function(_, token) return token ~= nil and token == lock.token end,
                release = function(_, token) assert(token == lock.token) lock.token = nil lock.releases = lock.releases + 1 return true end,
            }
            local values = {
                auto_crafter_enable = true, auto_crafter_buy_until_target = true,
                auto_crafter_target_dump_stat = "damage_stat", auto_crafter_dump_stat_target = 60,
                auto_crafter_dump_stat_comparison = "exact", auto_crafter_cap_by_dockets = false,
                auto_crafter_cap_by_max_purchases = true, auto_crafter_max_purchases = 1,
                auto_crafter_best_candidate_fallback = false, auto_crafter_defer_bad_weapon_processing = false,
                auto_crafter_favorite_result = false, auto_crafter_level_mastery_20 = false,
                auto_crafter_request_mode = "sequential", auto_crafter_reuse_inventory_base = false,
                auto_crafter_consecrate_transcendent = false, auto_crafter_upgrade_expertise_500 = false,
                auto_crafter_allocate_mastery_points = false, auto_crafter_change_perks = false,
                auto_crafter_change_blessings = false,
            }
            local real = {}
            for _, name in ipairs({"core/controller", "core/hud_policy", "core/candidate_policy", "core/mastery_policy", "core/phase3_workflow", "core/phase4_workflow", "core/inventory_workflow", "core/imported_queue_workflow", "core/planner", "games_lantern/queue"}) do
                real["auto_crafter/" .. name] = true
            end
            local stubs = {
                ["auto_crafter/darktide/backend"] = {new = function() return backend end},
                ["auto_crafter/darktide/context"] = {new = function() return context end},
            }
            local events = {}
            local mod = {
                io_dofile = function(_, path)
                    local relative = string.gsub(path, "^BetterInventory/scripts/mods/BetterInventory/", "")
                    if real[relative] then return dofile(root .. "/" .. relative .. ".lua") end
                    return stubs[relative] or false
                end,
                get = function(_, id) return values[id] end,
                info = function(_, _, message)
                    local event = string.match(message, "^Games Lantern queue event=(%S+)")
                    if event then events[#events + 1] = event end
                end,
                error = function() end,
                localize = function(_, id) return id end,
            }
            local selected_offer = {offerId = "offer-1", masterId = "weapon-1"}
            assert(facade.configure({
                mod = mod,
                account_operation = account_operation,
                select_offer = function() return true end,
                get_selected_offer = function(view) return view and selected_offer or nil end,
            }) == true, "real Auto Crafter must configure")
            local controller, queue = upvalue("controller"), upvalue("games_lantern_queue")
            assert(controller and queue and queue.on_event, "real controller and queue must be composed")
            local view = {}
            local function settle_probe()
                assert(facade.on_brunt_view_ready(view) == true)
                for _ = 1, 4 do facade.update(0.5) end
                assert(controller:snapshot().reconciliation_required == false, "probe must complete")
            end

            settle_probe()
            assert(queue:install(build()) == true)
            local policy = assert(controller:capture_queue_run_policy())
            assert(controller:begin_queue_operation(policy) == true and lock.token == 7)
            assert(queue:start(true) == true)
            assert(queue:state() == "preflighting", queue:state())
            if target_state == "running" then
                for _ = 1, 8 do
                    facade.update(0.5)
                    if queue:state() == "running" then break end
                end
                assert(queue:state() == "running", queue:state())
                assert(backend.purchases == 1 and controller:snapshot().operation_inflight == true)
                assert(purchase.next_callback, "purchase promise must be pending")
            end
            assert(facade.is_busy() == true)
            events = {}

            facade.on_backend_logout()
            local order = table.concat(events, ",")
            local stopping, stopped = string.find(order, "queue_stopping", 1, true), string.find(order, "queue_stopped", 1, true)
            assert(stopping and stopped and stopping < stopped, order)
            assert(queue:state() == "empty" and queue:snapshot().job_count == 0, queue:state())
            assert(facade.is_busy() == false)
            assert(lock.token == nil and lock.releases == 1, "logout must release the account lock")
            local snapshot = controller:snapshot()
            assert(snapshot.reconciliation_required == true and snapshot.operation_inflight == false)
            assert(snapshot.queue_operation_owner == false)

            -- No new queue or run can start until a probe reconciles the account.
            assert(controller:capture_queue_run_policy() == nil)
            assert(controller:begin_queue_operation(policy) == false)
            assert(controller:start_purchase_search() == false)
            assert(lock.token == nil and backend.purchases == (target_state == "running" and 1 or 0))

            settle_probe()
            policy = assert(controller:capture_queue_run_policy())
            assert(queue:install(build()) == true)
            assert(controller:begin_queue_operation(policy) == true and lock.token == 7)
            assert(queue:start(true) == true and queue:state() == "preflighting")
            ''',
            logout_facade,
            (PROJECT_ROOT / "scripts" / "mods" / "BetterInventory").as_posix(),
            target_state,
        )

    # Reopening Brunt during a background run: its preview is empty until the
    # store fetch settles, then shows the first offer. The host points Brunt back
    # at the run's offer, and the run's selection poll waits until it is shown.
    reopen_lua = LuaRuntime(unpack_returned_tuples=True)
    reopen_facade = reopen_lua.execute(source, name=str(FACADE_PATH))
    reopen_lua.execute(
        r'''
        local facade, root = ...
        package.preload["scripts/foundation/utilities/promise"] = function() return {} end
        local function upvalue(name)
            local index = 1
            while true do
                local found, current = debug.getupvalue(facade.update, index)
                if not found then error("missing upvalue " .. name) end
                if found == name then return current end
                index = index + 1
            end
        end
        local function resolved(value)
            local promise = {}
            function promise:next(callback)
                local result = callback(value)
                if type(result) == "table" and type(result.next) == "function" then return result end
                return resolved(result)
            end
            function promise:catch() return self end
            return promise
        end
        local purchase = {}
        function purchase:next(callback) self.next_callback = callback return self end
        function purchase:catch(callback) self.catch_callback = callback return self end
        local function offer(id)
            return {
                offer_id = id, master_id = "weapon-" .. id, parent_pattern = "pattern-1",
                display_name = "Test Weapon", price_amount = 100, price_type = "credits",
                base_stats = {{name = "damage_stat", display_name_key = "loc_stats_display_damage_stat"}},
            }
        end
        local backend = {purchases = 0}
        function backend:probe_snapshot()
            return resolved({
                character_id = "character-1",
                store = {available = true, offer_count = 2, offers = {offer("offer-1"), offer("offer-2")}},
                wallets = {currencies = {credits = {amount = 10000}}},
                gear = {available = true, item_count = 0, items = {}},
            })
        end
        function backend:discover_weapon_catalog() return resolved({available = true, perks = {}, blessings = {}}) end
        function backend:purchase_offer() self.purchases = self.purchases + 1 return purchase end
        local context = {
            current_character_id = function() return "character-1" end,
            is_valid_brunt_view = function(_, view) return view ~= nil end,
            is_runtime_valid = function() return true end,
        }
        local values = {
            auto_crafter_enable = true, auto_crafter_buy_until_target = true,
            auto_crafter_target_dump_stat = "damage_stat", auto_crafter_dump_stat_target = 60,
            auto_crafter_dump_stat_comparison = "exact", auto_crafter_cap_by_dockets = false,
            auto_crafter_cap_by_max_purchases = true, auto_crafter_max_purchases = 5,
            auto_crafter_best_candidate_fallback = false, auto_crafter_defer_bad_weapon_processing = false,
            auto_crafter_favorite_result = false, auto_crafter_level_mastery_20 = false,
            auto_crafter_request_mode = "sequential", auto_crafter_reuse_inventory_base = false,
            auto_crafter_consecrate_transcendent = false, auto_crafter_upgrade_expertise_500 = false,
            auto_crafter_allocate_mastery_points = false, auto_crafter_change_perks = false,
            auto_crafter_change_blessings = false,
        }
        local real = {}
        for _, name in ipairs({"core/controller", "core/hud_policy", "core/candidate_policy", "core/mastery_policy", "core/phase3_workflow", "core/phase4_workflow", "core/inventory_workflow", "core/imported_queue_workflow", "core/planner", "games_lantern/selection_coordinator"}) do
            real["auto_crafter/" .. name] = true
        end
        local stubs = {
            ["auto_crafter/darktide/backend"] = {new = function() return backend end},
            ["auto_crafter/darktide/context"] = {new = function() return context end},
        }
        local mod = {
            io_dofile = function(_, path)
                local relative = string.gsub(path, "^BetterInventory/scripts/mods/BetterInventory/", "")
                if real[relative] then return dofile(root .. "/" .. relative .. ".lua") end
                return stubs[relative] or false
            end,
            get = function(_, id) return values[id] end,
            info = function() end,
            error = function() end,
            localize = function(_, id) return id end,
        }
        local function native(id) return {offerId = id, masterId = "weapon-" .. id} end
        assert(facade.configure({
            mod = mod,
            account_operation = {acquire = function() return 7 end, is_current = function() return true end, release = function() return true end},
            get_selected_offer = function(view) return view and view.previewed end,
            get_selected_offer_snapshot = function(view)
                local selected = view and view.previewed
                return selected and {offer_id = selected.offerId, master_id = selected.masterId} or nil
            end,
            select_offer = function(view, wanted)
                if not view.loaded then return false, "offer_not_in_native_store", 0 end
                if view.tab_pending then view.tab_pending = false return false, "tab_switch_pending" end
                view.previewed = native(wanted.offer_id or wanted.offerId)
                return true
            end,
        }) == true, "real Auto Crafter must configure")
        local controller = upvalue("controller")
        local first = {previewed = native("offer-1"), loaded = true}
        assert(facade.on_brunt_view_ready(first) == true)
        for _ = 1, 4 do facade.update(0.5) end
        assert(controller:start_purchase_search() == true and backend.purchases == 1)
        facade.on_view_closed(first)
        assert(controller:snapshot().search.running == true)

        local reopened = {loaded = false, tab_pending = true}
        facade.on_brunt_view_ready(reopened)
        -- However long the store takes to load.
        for _ = 1, 20 do facade.update(0.6) end
        assert(controller:snapshot().search.running == true, "a loading Brunt must not stop the run: " .. tostring(controller:snapshot().phase))
        -- The store fetch settles on the first offer; the run's offer needs one more tab-switch frame.
        reopened.loaded = true
        reopened.previewed = native("offer-2")
        facade.update(0.6)
        assert(controller:snapshot().search.running == true, "re-selection in progress must not stop the run: " .. tostring(controller:snapshot().phase))
        facade.update(0.6)
        assert(reopened.previewed.offerId == "offer-1", "the run's offer must be re-selected")
        facade.update(0.6)
        assert(controller:snapshot().search.running == true, tostring(controller:snapshot().phase))
        -- Once shown, moving Brunt off the run's offer still stops it.
        reopened.previewed = native("offer-2")
        facade.update(0.6)
        assert(controller:snapshot().search.running == false, "a real selection change must still stop the run")
        ''',
        reopen_facade,
        (PROJECT_ROOT / "scripts" / "mods" / "BetterInventory").as_posix(),
    )

    print("Auto Crafter facade crash-containment checks passed.")


if __name__ == "__main__":
    main()
