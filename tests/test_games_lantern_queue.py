from pathlib import Path

from coverage_support import InstrumentedLuaRuntime as LuaRuntime


PROJECT_ROOT = Path(__file__).resolve().parents[1]
QUEUE_PATH = PROJECT_ROOT / "scripts" / "mods" / "BetterInventory" / "auto_crafter" / "games_lantern" / "queue.lua"
IMPORTED_WORKFLOW_PATH = PROJECT_ROOT / "scripts" / "mods" / "BetterInventory" / "auto_crafter" / "core" / "imported_queue_workflow.lua"


def main() -> None:
    lua = LuaRuntime(unpack_returned_tuples=True)

    def to_lua(value):
        if isinstance(value, dict):
            return lua.table_from({key: to_lua(item) for key, item in value.items()})
        if isinstance(value, list):
            return lua.table_from([to_lua(item) for item in value])
        return value

    queue_module = lua.execute(QUEUE_PATH.read_text(encoding="utf-8"), name=str(QUEUE_PATH))

    build = to_lua(
        {
            "kind": "games_lantern_build",
            "jobs": [
                {
                    "kind": "games_lantern_job",
                    "slot": "melee",
                    "dump_stat": "damage",
                    "offer": {"master_id": "melee"},
                    "perks": [{"id": "p1"}, {"id": "p2"}],
                    "blessings": [{"id": "b1"}, {"id": "b2"}],
                },
                {
                    "kind": "games_lantern_job",
                    "slot": "ranged",
                    "dump_stat": "mobility",
                    "offer": {"master_id": "ranged"},
                    "perks": [{"id": "p3"}, {"id": "p4"}],
                    "blessings": [{"id": "b3"}, {"id": "b4"}],
                },
            ],
        }
    )

    def callback_wrapper(callback):
        return lua.eval("function(callback) return function(...) return callback(...) end end")(callback)

    events = []
    starts = []
    selections = []
    configured = []
    view_valid = [True]

    queue = queue_module.new(
        to_lua(
            {
                "select_job": callback_wrapper(lambda job, index: selections.append(int(index)) or True),
                "configure_job": callback_wrapper(lambda job, index: configured.append(int(index)) or True),
                "start_job": callback_wrapper(lambda job, index: starts.append(int(index)) or True),
                "stop_job": callback_wrapper(lambda reason: True),
                "view_is_valid": callback_wrapper(lambda: view_valid[0]),
                "report": callback_wrapper(lambda kind, payload: events.append(str(kind))),
            }
        )
    )

    install_result = queue.install(queue, build)
    assert install_result is True
    assert queue.snapshot(queue)["state"] == "staged"
    assert queue.snapshot(queue)["planner_index"] == 1

    # Planner selection is independent from the execution cursor. Editing the
    # ranged card cannot reorder or advance the serial melee-first queue.
    selected, selected_job = queue.select_for_planning(queue, 2)
    assert selected is True and selected_job["slot"] == "ranged"
    assert queue.snapshot(queue)["planner_index"] == 2
    assert queue.snapshot(queue)["current_index"] == 1
    assert queue.snapshot(queue)["jobs"][2]["selected"] is True
    assert queue.start(queue) is True
    assert starts == [1]
    assert selections == [1]
    assert configured == [1]
    assert queue.snapshot(queue)["jobs"][1]["current"] is True
    assert queue.select_for_planning(queue, 1)[0] is False

    def completion(target_queue, sequence, gear_id):
        snapshot = target_queue.snapshot(target_queue)
        job = snapshot["jobs"][snapshot["current_index"]]
        return to_lua({
            "candidate": {"gear_id": gear_id},
            "character_id": "character-1",
            "job_id": job["job_id"],
            "queue_id": snapshot["queue_id"],
            "terminal_sequence": sequence,
        })

    first_completion = completion(queue, 1, "melee-result")
    assert queue.on_event(queue, "phase4_complete", first_completion) is True
    assert queue.snapshot(queue)["state"] == "waiting_next"
    queue.update(queue)
    assert starts == [1, 2]
    assert queue.snapshot(queue)["current_index"] == 2
    assert queue.on_event(queue, "phase4_complete", first_completion) is False
    assert queue.snapshot(queue)["current_index"] == 2
    assert queue.on_event(queue, "phase4_complete", completion(queue, 2, "ranged-result")) is True
    queue.update(queue)
    assert queue.snapshot(queue)["state"] == "complete"
    assert "queue_complete" in events

    # An explicit stop at the item boundary must prevent the next request.
    stopped_starts = []
    stopped = queue_module.new(
        to_lua(
            {
                "select_job": callback_wrapper(lambda job, index: True),
                "configure_job": callback_wrapper(lambda job, index: True),
                "start_job": callback_wrapper(lambda job, index: stopped_starts.append(int(index)) or True),
                "stop_job": callback_wrapper(lambda reason: True),
                "view_is_valid": callback_wrapper(lambda: True),
            }
        )
    )
    assert stopped.install(stopped, build) is True
    assert stopped.start(stopped) is True
    assert stopped.on_event(stopped, "phase4_complete", completion(stopped, 1, "stopped-melee")) is True
    assert stopped.stop(stopped, "user_stopped") is True and stopped.stop_requested(stopped) is True
    stopped.update(stopped)
    assert stopped.snapshot(stopped)["state"] == "stopped"
    assert stopped_starts == [1]

    # A failed first item never dispatches the ranged item.
    failed_starts = []
    failed = queue_module.new(
        to_lua(
            {
                "select_job": callback_wrapper(lambda job, index: True),
                "configure_job": callback_wrapper(lambda job, index: True),
                "start_job": callback_wrapper(lambda job, index: failed_starts.append(int(index)) or True),
                "stop_job": callback_wrapper(lambda reason: True),
                "view_is_valid": callback_wrapper(lambda: True),
            }
        )
    )
    assert failed.install(failed, build) is True
    assert failed.start(failed) is True
    assert failed.on_event(failed, "operation_failed", {"error": "backend"}) is True
    failed.update(failed)
    assert failed.snapshot(failed)["state"] == "failed"
    assert failed_starts == [1]

    # If native selection never converges, retain its concrete adapter failure
    # instead of reducing the user's next console log to selection_timeout.
    selection_failures = []
    selection_timeout = queue_module.new(
        to_lua(
            {
                "select_job": lua.eval("function() return false, 'offer_not_in_native_layout', 12 end"),
                "view_is_valid": callback_wrapper(lambda: True),
                "report": callback_wrapper(lambda kind, payload: selection_failures.append((str(kind), payload))),
                "max_selection_seconds": 0.05,
            }
        )
    )
    assert selection_timeout.install(selection_timeout, build) is True
    assert selection_timeout.start(selection_timeout) is True
    selection_timeout.update(selection_timeout, 0.1)
    assert selection_timeout.snapshot(selection_timeout)["last_error"] == "selection_timeout"
    failure_kind, failure_payload = selection_failures[-1]
    assert failure_kind == "queue_failed"
    assert failure_payload["error"] == "offer_not_in_native_layout"
    assert failure_payload["detail"] == 12

    # The selection timeout is wall time, not frame count: 300 frames at 240 fps
    # (1.25 s) must not time out, but 4 s of frames must.
    fast_selection = queue_module.new(
        to_lua(
            {
                "select_job": lua.eval("function() return false, 'offer_not_in_native_layout', 12 end"),
                "view_is_valid": callback_wrapper(lambda: True),
                "report": callback_wrapper(lambda kind, payload: None),
            }
        )
    )
    assert fast_selection.install(fast_selection, build) is True
    assert fast_selection.start(fast_selection) is True
    for _ in range(300):
        fast_selection.update(fast_selection, 1 / 240)
    assert fast_selection.snapshot(fast_selection)["state"] == "selecting"
    for _ in range(1000):
        fast_selection.update(fast_selection, 1 / 240)
    assert fast_selection.snapshot(fast_selection)["last_error"] == "selection_timeout"

    # View loss is checked at the transition boundary, before job 2.
    boundary_starts = []
    boundary = queue_module.new(
        to_lua(
            {
                "select_job": callback_wrapper(lambda job, index: True),
                "configure_job": callback_wrapper(lambda job, index: True),
                "start_job": callback_wrapper(lambda job, index: boundary_starts.append(int(index)) or True),
                "stop_job": callback_wrapper(lambda reason: True),
                "view_is_valid": callback_wrapper(lambda: view_valid[0]),
            }
        )
    )
    assert boundary.install(boundary, build) is True
    assert boundary.start(boundary) is True
    assert boundary.on_event(boundary, "phase4_complete", completion(boundary, 1, "boundary-melee")) is True
    view_valid[0] = False
    boundary.update(boundary)
    assert boundary.snapshot(boundary)["state"] == "stopped"
    assert boundary.snapshot(boundary)["last_error"] is None
    assert boundary.snapshot(boundary)["current_index"] == 2
    view_valid[0] = True
    assert boundary.start(boundary) is True
    assert boundary_starts == [1, 2]
    assert boundary.snapshot(boundary)["state"] == "running"

    invalid = to_lua({"kind": "games_lantern_build", "jobs": [build["jobs"][1], build["jobs"][1]]})
    result, reason = queue_module._test.valid_build(invalid)
    assert result is False
    assert reason == "invalid_ranged_job"

    # Either card can be removed before execution. The remaining job becomes
    # both planner selection and execution cursor, and is a complete queue.
    removed_starts = []
    verified_sizes = []
    removable = queue_module.new(
        to_lua(
            {
                "select_job": callback_wrapper(lambda job, index: True),
                "configure_job": callback_wrapper(lambda job, index: True),
                "start_job": callback_wrapper(lambda job, index: removed_starts.append(str(job["slot"])) or True),
                "stop_job": callback_wrapper(lambda reason: True),
                "view_is_valid": callback_wrapper(lambda: True),
                "verify_results": callback_wrapper(
                    lambda results, queue_id, jobs: verified_sizes.append((len(results), len(jobs))) or True
                ),
                "report": callback_wrapper(lambda kind, payload: events.append(str(kind))),
            }
        )
    )
    assert removable.install(removable, build) is True
    assert removable.select_for_planning(removable, 2)[0] is True
    removed, remaining, discarded = removable.remove_staged_job(removable, 1)
    assert removed is True
    assert remaining["slot"] == "ranged" and discarded["slot"] == "melee"
    removed_snapshot = removable.snapshot(removable)
    assert removed_snapshot["job_count"] == 1
    assert removed_snapshot["current_index"] == 1 and removed_snapshot["planner_index"] == 1
    assert removed_snapshot["jobs"][1]["current"] is True and removed_snapshot["jobs"][1]["selected"] is True
    assert removable.presentation_snapshot(removable)["job_count"] == 1
    assert removable.remove_staged_job(removable, 1)[0] is False
    assert removable.start(removable) is True
    assert removed_starts == ["ranged"]
    assert removable.remove_staged_job(removable, 1)[0] is False
    assert removable.on_event(removable, "phase4_complete", completion(removable, 1, "ranged-only-result")) is True
    removable.update(removable)
    assert removable.snapshot(removable)["state"] == "complete"
    assert verified_sizes == [(1, 1)]
    assert "queue_job_removed" in events

    melee_only = queue_module.new(to_lua({}))
    assert melee_only.install(melee_only, build) is True
    assert melee_only.remove_staged_job(melee_only, 2)[0] is True
    assert melee_only.snapshot(melee_only)["jobs"][1]["slot"] == "melee"
    single_valid = to_lua({"kind": "games_lantern_build", "jobs": [build["jobs"][2]]})
    assert queue_module._test.valid_build(single_valid) is True

    # Cost preview and final reconciliation use the same one-or-two-job
    # contract as the coordinator, not the original two-card import shape.
    imported_workflow = lua.execute(
        IMPORTED_WORKFLOW_PATH.read_text(encoding="utf-8"), name=str(IMPORTED_WORKFLOW_PATH)
    )
    workflow_host = to_lua(
        {
            "_snapshot": {"character_id": "character-1"},
            "_planner": {
                "build": callback_wrapper(
                    lambda snapshot, config: to_lua(
                        {
                            "estimate": {
                                "dockets_floor": 10,
                                "dockets_cap": 20,
                                "plasteel_min": 1,
                                "plasteel_max": 2,
                                "diamantine_min": 3,
                                "diamantine_max": 4,
                            }
                        }
                    )
                )
            },
        }
    )
    imported_workflow.install(
        workflow_host,
        to_lua(
            {
                "constants": {"MAX_EXPERTISE_LEVEL": 20, "TRANSCENDENT_RARITY": 4},
                "copy_stat_targets": callback_wrapper(lambda values: values),
                "current_character_id": callback_wrapper(lambda: "character-1"),
                "planner_config": callback_wrapper(lambda: to_lua({})),
                "planner_config_signature": callback_wrapper(lambda config: "single-job"),
                "setting": callback_wrapper(lambda setting_id, default=None: default),
                "snapshot_matches_character": callback_wrapper(lambda snapshot, character_id: True),
            }
        ),
    )
    authority = workflow_host.preview_imported_queue(workflow_host, to_lua({"jobs": [remaining]}))
    assert authority["aggregate"]["dockets_min"] == 10
    assert authority["aggregate"]["dockets_max"] == 20
    workflow_host._verify_imported_result = lua.eval("function() return true end")
    one_result = to_lua([{"gear_id": "ranged-only-result"}])
    assert workflow_host.verify_imported_queue_results(workflow_host, one_result, to_lua([remaining])) is True

    editable = to_lua({
        "kind": "games_lantern_build",
        "jobs": [
            {
                "kind": "games_lantern_job", "slot": "melee", "dump_stat": "damage", "dump_target": 60,
                "offer": {"master_id": "melee"}, "custom_stats_enabled": True,
                "custom_stat_targets": [
                    {"name": "damage", "value": 60}, {"name": "mobility", "value": 80},
                    {"name": "penetration", "value": 80}, {"name": "finesse", "value": 80},
                    {"name": "defense", "value": 80},
                ],
                "custom_stat_total": 380,
                "catalog": {
                    "perks": [{"id": "p1", "tier": 4}, {"id": "p2", "tier": 4}, {"id": "p5", "tier": 4}],
                    "blessings": [{"id": "b1", "tiers": [{"tier": 4}]}, {"id": "b2", "tiers": [{"tier": 4}]}],
                },
                "perks": [{"id": "p1", "rarity": 4}, {"id": "p2", "rarity": 4}],
                "blessings": [{"id": "b1", "rarity": 4}, {"id": "b2", "rarity": 4}],
            },
            build["jobs"][2],
        ],
    })
    editor = queue_module.new(to_lua({}))
    assert editor.install(editor, editable) is True
    updated, edited_job = editor.update_selected_custom_stat(editor, 2, 79)
    assert updated is True and edited_job["custom_stat_total"] == 379
    assert editor.snapshot(editor)["current_index"] == 1
    assert editor.update_selected_custom_stat(editor, 1, 61)[0] is True
    assert editor.snapshot(editor)["jobs"][1]["custom_stat_total"] == 380
    assert editor.update_selected_trait(editor, "perk", 1, to_lua({"id": "p5", "rarity": 4, "label": "P5"}))[0] is True
    assert editor.snapshot(editor)["jobs"][1]["perks"][1]["id"] == "p5"
    assert editor.update_selected_trait(editor, "perk", 2, to_lua({"id": "p5", "rarity": 4}))[0] is False
    assert editor.start(editor) is False  # no execution dependencies; edit lock still applies after start attempt

    # State predicates are the single source for busy/stoppable/pre-dispatch/settling decisions.
    # running and dispatching are stoppable but not pre-dispatch: a Brunt view close must not stop them.
    expected = {
        "empty": (), "staged": (), "complete": (), "failed": (), "stopped": (), "blocked": (),
        "starting": ("busy", "stoppable", "pre_dispatch"),
        "selecting": ("busy", "stoppable", "pre_dispatch"),
        "preflighting": ("busy", "stoppable", "pre_dispatch"),
        "waiting_next": ("busy", "stoppable", "pre_dispatch"),
        "dispatching": ("busy", "stoppable"),
        "running": ("busy", "stoppable"),
        "stopping": ("busy", "settling"),
        "quarantined": ("busy", "settling"),
        "reconciliation_required": ("busy", "settling"),
    }
    predicates = {"busy": "is_busy", "stoppable": "is_stoppable", "pre_dispatch": "is_pre_dispatch", "settling": "is_settling"}
    probe = queue_module.new(to_lua({}))
    for state, flags in expected.items():
        probe._state = state
        for flag, method in predicates.items():
            assert probe[method](probe) is (flag in flags), (state, method)
        assert probe.snapshot(probe)["busy"] is ("busy" in flags), state
        assert probe.presentation_snapshot(probe)["busy"] is ("busy" in flags), state


def test_reselects_after_brunt_selection_moves() -> None:
    lua = LuaRuntime(unpack_returned_tuples=True)
    queue_module = lua.execute(QUEUE_PATH.read_text(encoding="utf-8"), name=str(QUEUE_PATH))
    harness = lua.execute(
        """
        local h = {brunt = nil, selections = 0, starts = 0, probe_ready = true}
        h.deps = {
            select_job = function(job) h.selections = h.selections + 1; h.brunt = job.offer.master_id; return true end,
            configure_job = function() return true end,
            prepare_job = function(job)
                if h.brunt ~= job.offer.master_id then return nil, "waiting for native weapon selection" end
                if not h.probe_ready then return nil, "waiting for fresh authoritative probe" end
                return true
            end,
            start_job = function() h.starts = h.starts + 1; return true end,
            stop_job = function() return true end,
            view_is_valid = function() return true end,
        }
        h.build = {kind = "games_lantern_build", jobs = {{kind = "games_lantern_job", slot = "melee", dump_stat = "damage",
            offer = {master_id = "melee"}, perks = {{id = "p1"}, {id = "p2"}}, blessings = {{id = "b1"}, {id = "b2"}}}}}
        return h
        """
    )
    harness.character = "character-1"
    harness.deps.current_character_id = lua.eval("function(h) return function() return h.character end end")(harness)
    queue = queue_module.new(harness.deps)
    assert queue.belongs_to_current_character(queue) is True
    assert queue.install(queue, harness.build) is True
    assert queue.belongs_to_current_character(queue) is True
    harness.character = "character-2"
    assert queue.belongs_to_current_character(queue) is False
    harness.character = "character-1"
    assert queue.start(queue) is True and queue.state(queue) == "running"
    assert queue.on_event(queue, "operation_failed", lua.table_from({"error": "boom"})) is True
    assert queue.state(queue) == "failed"
    # The player browses Brunt before resuming: start must re-select, not wait in preflight forever.
    harness.brunt = "other"
    assert queue.start(queue) is True
    assert queue.state(queue) == "running" and harness.selections == 2 and harness.starts == 2

    # The last weapon finishes while Brunt is closed: nothing is left to craft, so the
    # queue completes instead of stopping with every job done.
    harness.view_open = True
    harness.deps.view_is_valid = lua.eval("function(h) return function() return h.view_open end end")(harness)
    selections_before, brunt_before = harness.selections, harness.brunt
    background = queue_module.new(harness.deps)
    assert background.install(background, harness.build) is True and background.start(background) is True
    harness.view_open = False
    job = background.snapshot(background).jobs[1]
    assert background.on_event(background, "phase4_complete", lua.table_from({
        "queue_id": background.snapshot(background).queue_id, "job_id": job.job_id,
        "terminal_sequence": 1, "gear_id": "gear-1", "character_id": "character-1",
    })) is True
    background.update(background, 0.1)
    assert background.state(background) == "complete", background.state(background)
    harness.view_open, harness.selections, harness.brunt = True, selections_before, brunt_before

    # Selection moved mid-preflight (waiting on a probe): the next update re-selects the job.
    queue = queue_module.new(harness.deps)
    assert queue.install(queue, harness.build) is True
    harness.probe_ready = False
    assert queue.start(queue) is True and queue.state(queue) == "preflighting"
    harness.brunt = "other"
    queue.update(queue, 0.1)
    harness.probe_ready = True
    queue.update(queue, 0.1)
    assert queue.state(queue) == "running" and harness.selections == 4, (queue.state(queue), harness.selections)
    assert "last_event" not in dict(queue.snapshot(queue))


if __name__ == "__main__":
    main()
    test_reselects_after_brunt_selection_moves()
