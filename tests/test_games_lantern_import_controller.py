from pathlib import Path

from coverage_support import InstrumentedLuaRuntime as LuaRuntime


PROJECT_ROOT = Path(__file__).resolve().parents[1]
IMPORT_PATH = PROJECT_ROOT / "scripts" / "mods" / "BetterInventory" / "auto_crafter" / "games_lantern" / "import_controller.lua"
CLIPBOARD_PATH = PROJECT_ROOT / "scripts" / "mods" / "BetterInventory" / "auto_crafter" / "games_lantern" / "clipboard.lua"


def main() -> None:
    lua = LuaRuntime(unpack_returned_tuples=True)
    import_module = lua.execute(IMPORT_PATH.read_text(encoding="utf-8"), name=str(IMPORT_PATH))
    clipboard = lua.execute(CLIPBOARD_PATH.read_text(encoding="utf-8"), name=str(CLIPBOARD_PATH))
    url = "https://darktide.gameslantern.com/builds/00000000-0000-0000-0000-000000000000"
    clipboard_value = [url]

    def to_lua(value):
        if isinstance(value, dict):
            return lua.table_from({key: to_lua(item) for key, item in value.items()})
        if isinstance(value, list):
            return lua.table_from([to_lua(item) for item in value])
        return value

    def callback_wrapper(callback):
        return lua.eval("function(callback) return function(...) return callback(...) end end")(callback)

    transport_state = ["idle"]
    transport_starts = []
    transport_cancels = []
    staged_callbacks = []
    installed = []
    errors = []
    build_model = to_lua(
        {
            "source_archetype": "psyker",
            "source_uuid": "00000000-0000-0000-0000-000000000000",
            "weapons": [{"display_name": "melee"}, {"display_name": "ranged"}],
        }
    )
    identity = to_lua({"kind": "games_lantern_identity_build", "jobs": []})
    resolved = to_lua({"kind": "games_lantern_build", "jobs": []})

    def start_transport(*args):
        transport_starts.append(args)
        transport_state[0] = "running"
        return True

    def cancel_transport(*args):
        transport_cancels.append(args)
        transport_state[0] = "cancelled"
        return True

    transport = to_lua(
        {
            "start": callback_wrapper(start_transport),
            "cancel": callback_wrapper(cancel_transport),
            "update": callback_wrapper(lambda *args: "complete" if transport_state[0] == "running" else transport_state[0]),
            "take_result": callback_wrapper(lambda *args: (to_lua({"body": "<html>"}), None)),
            "snapshot": callback_wrapper(lambda *args: to_lua({"last_error": "transport_failed"})),
        }
    )

    parser = to_lua({"parse": callback_wrapper(lambda html: (build_model, None))})
    resolver = to_lua(
        {
            "resolve_identities": callback_wrapper(lambda model, context: (identity, None)),
            "attach_catalogs": callback_wrapper(lambda identity_build, catalogs, context=None: (resolved, None)),
        }
    )

    def fetch_catalogs(identity_build, complete, generation):
        staged_callbacks.append(complete)
        return True

    controller = import_module.new(
        to_lua(
            {
                "clipboard_read": callback_wrapper(lambda: clipboard_value[0]),
                "clipboard": clipboard,
                "transport": transport,
                "parser": parser,
                "resolver": resolver,
                "get_resolution_context": callback_wrapper(lambda: to_lua({"active_archetype": "psyker"})),
                "fetch_catalogs": callback_wrapper(fetch_catalogs),
                "install_queue": callback_wrapper(lambda build: installed.append(build) or True),
                "queue_snapshot": callback_wrapper(lambda: to_lua({"state": "empty"})),
                "report": callback_wrapper(lambda kind, payload: errors.append(str(kind)) if str(kind) == "import_failed" else None),
            }
        )
    )

    assert controller.paste(controller) is True
    assert controller.snapshot(controller)["state"] == "fetching"
    assert controller.update(controller) == "resolving_catalogues"
    # Catalog completion is the atomic installation boundary.
    assert len(staged_callbacks) == 1
    assert staged_callbacks[0](to_lua({"melee": {"available": True}, "ranged": {"available": True}}), None) is True
    assert controller.snapshot(controller)["state"] == "staged"
    assert len(installed) == 1
    assert lua.eval("function(a, b) return rawequal(a, b) end")(controller.presentation_snapshot(controller), controller.presentation_snapshot(controller)) is True

    # Repeated identical pastes are idempotent after staging and while fetching:
    # no transport cancellation, process restart, queue install, or UI event churn.
    assert controller.clipboard_matches_current(controller) == (True, None)
    for _ in range(100):
        assert controller.paste(controller) == (True, "already_current")
    assert len(transport_starts) == 1
    assert len(transport_cancels) == 1
    assert len(installed) == 1

    # A genuinely different paste replaces the generation; callbacks from the
    # previous generation remain inert, and duplicate new requests do not restart it.
    stale = staged_callbacks[-1]
    clipboard_value[0] = "https://darktide.gameslantern.com/builds/11111111-1111-1111-1111-111111111111"
    assert controller.paste(controller) is True
    for _ in range(100):
        assert controller.paste(controller) == (True, "already_current")
    assert len(transport_starts) == 2
    assert len(transport_cancels) == 2
    assert stale(to_lua({}), None) is False
    assert len(installed) == 1

    # The store-changed notice says to clear the queue and paste again: a
    # same-URL paste is "already_current", but clearing forgets the URL.
    assert controller.paste(controller) == (True, "already_current")
    assert controller.clear(controller) is True
    assert controller.paste(controller) is True
    assert len(transport_starts) == 3

    # Ambiguous live weapon cards require an explicit valid choice, then
    # continue the same generation into catalogue resolution.
    chooser_callbacks = []
    chooser_installed = []
    choice_candidates = to_lua({
        "melee": [
            {"display_name": "A", "external": {"card_index": 1}},
            {"display_name": "B", "external": {"card_index": 2}},
        ],
        "ranged": [],
    })

    def resolve_with_choice(model, context):
        choices = context["weapon_choices"]
        if choices is None or choices["melee"] is None:
            return None, "weapon_choice_required", choice_candidates
        return identity, None

    chooser_resolver = to_lua({
        "resolve_identities": callback_wrapper(resolve_with_choice),
        "attach_catalogs": callback_wrapper(lambda identity_build, catalogs, context=None: (resolved, None)),
    })
    chooser = import_module.new(to_lua({
        "clipboard_read": callback_wrapper(lambda: url),
        "clipboard": clipboard,
        "transport": transport,
        "parser": parser,
        "resolver": chooser_resolver,
        "get_resolution_context": callback_wrapper(lambda: to_lua({"active_archetype": "psyker"})),
        "fetch_catalogs": callback_wrapper(lambda identity_build, complete, generation: chooser_callbacks.append(complete) or True),
        "install_queue": callback_wrapper(lambda build: chooser_installed.append(build) or True),
        "queue_snapshot": callback_wrapper(lambda: to_lua({"state": "empty"})),
    }))
    assert chooser.paste(chooser) is True
    assert chooser.update(chooser) == "awaiting_weapon_choice"
    assert chooser.select_weapon_choice(chooser, "melee", 99)[0] is False
    assert chooser.select_weapon_choice(chooser, "melee", 2) is True
    assert chooser.snapshot(chooser)["state"] == "resolving_catalogues"
    assert len(chooser_callbacks) == 1
    assert chooser_callbacks[0](to_lua({"melee": {"available": True}, "ranged": {"available": True}}), None) is True
    assert chooser.snapshot(chooser)["state"] == "staged"
    assert len(chooser_installed) == 1

    # Invalid clipboard text is rejected before transport starts.
    bad = import_module.new(
        to_lua(
            {
                "clipboard_read": callback_wrapper(lambda: "https://evil.example/builds/nope"),
                "clipboard": clipboard,
                "transport": transport,
                "parser": parser,
                "resolver": resolver,
                "get_resolution_context": callback_wrapper(lambda: to_lua({})),
                "fetch_catalogs": callback_wrapper(fetch_catalogs),
                "install_queue": callback_wrapper(lambda build: True),
                "report": callback_wrapper(lambda kind, payload: errors.append(str(kind))),
            }
        )
    )
    assert bad.paste(bad) is False
    assert bad.snapshot(bad)["state"] == "failed"
    assert errors

    transport_reports = []
    failed_transport = to_lua({})
    failed_transport.start = lua.eval("function() return false, 'process_spawn_failed' end")
    failed_transport.cancel = lua.eval("function() return false end")
    transport_failure = import_module.new(
        to_lua(
            {
                "clipboard_read": callback_wrapper(lambda: url),
                "clipboard": clipboard,
                "transport": failed_transport,
                "report": callback_wrapper(lambda kind, payload: transport_reports.append((str(kind), str(payload["error"])))),
            }
        )
    )
    assert transport_failure.paste(transport_failure) is False
    assert transport_reports == [("import_failed", "process_spawn_failed")]

    mismatch_reports = []
    mismatch_resolver = to_lua({})
    mismatch_resolver.resolve_identities = lua.eval("function() return nil, 'archetype_mismatch' end")
    mismatch_resolver.canonical_archetype = lua.eval("function(value) if value == 'skitarii' then return 'cryptic' end return value end")
    mismatch = import_module.new(to_lua({
        "resolver": mismatch_resolver,
        "get_resolution_context": callback_wrapper(lambda: to_lua({"active_archetype": "veteran"})),
        "report": callback_wrapper(lambda kind, payload: mismatch_reports.append((str(kind), str(payload["error"])) )),
    }))
    mismatch._model = to_lua({"source_archetype": "skitarii"})
    assert mismatch._begin_catalog_resolution(mismatch) is False
    assert mismatch_reports == [("import_failed", "source=skitarii->cryptic active=veteran->veteran")]

    settling_reports = []
    settling_resolver_calls = []
    settling_resolver = to_lua(
        {
            "resolve_identities": callback_wrapper(
                lambda model, context: settling_resolver_calls.append(True)
                or (identity, None)
            )
        }
    )
    settling = import_module.new(
        to_lua(
            {
                "resolver": settling_resolver,
                "get_resolution_context": callback_wrapper(
                    lambda: to_lua(
                        {
                            "identity_stable": False,
                            "identity_reason": "character_context_settling",
                        }
                    )
                ),
                "report": callback_wrapper(
                    lambda kind, payload: settling_reports.append(str(payload["reason"]))
                ),
            }
        )
    )
    settling._model = build_model
    assert settling._begin_catalog_resolution(settling) is False
    assert settling.snapshot(settling)["last_error"] == "character_context_settling"
    assert settling_resolver_calls == []
    assert settling_reports == ["character_context_settling"]

    # Native Brunt layout and the read-only backend snapshot settle
    # independently. Wait without resolving against an empty layout, then
    # revalidate after async catalogues and restart once if offer IDs changed.
    native_ready = [False]
    store_revision = [1]
    native_callbacks = []
    native_installed = []
    native_reports = []
    native_resolver_calls = []

    def native_identity(model, context):
        revision = store_revision[0]
        native_resolver_calls.append(revision)
        return to_lua({
            "kind": "games_lantern_identity_build",
            "jobs": [
                {"slot": "melee", "master_id": f"melee-{revision}", "offer": {"offer_id": f"melee-offer-{revision}", "master_id": f"melee-{revision}"}},
                {"slot": "ranged", "master_id": f"ranged-{revision}", "offer": {"offer_id": f"ranged-offer-{revision}", "master_id": f"ranged-{revision}"}},
            ],
        }), None

    native_resolver = to_lua({
        "resolve_identities": callback_wrapper(native_identity),
        "attach_catalogs": callback_wrapper(lambda identity_build, catalogs, context=None: (to_lua({"kind": "games_lantern_build", "jobs": identity_build["jobs"]}), None)),
    })
    native_waiter = import_module.new(to_lua({
        "resolver": native_resolver,
        "get_resolution_context": callback_wrapper(lambda: to_lua({
            "active_archetype": "psyker",
            "native_store_ready": native_ready[0],
            "native_store_reason": "native_offer_layout_loading",
        })),
        "fetch_catalogs": callback_wrapper(lambda identity_build, complete, generation: native_callbacks.append(complete) or True),
        "install_queue": callback_wrapper(lambda build: native_installed.append(build) or True),
        "report": callback_wrapper(lambda kind, payload: native_reports.append(str(kind))),
    }))
    native_waiter._model = build_model
    assert native_waiter._begin_catalog_resolution(native_waiter) is True
    assert native_waiter.snapshot(native_waiter)["state"] == "waiting_for_store"
    assert native_resolver_calls == []
    assert native_waiter.update(native_waiter) == "waiting_for_store"
    assert native_reports.count("import_waiting_for_store") == 1
    assert native_waiter.is_busy(native_waiter) is True
    assert native_waiter.presentation_snapshot(native_waiter)["busy"] is True
    # Awaiting the player's weapon choice is not async work: not busy, but the panel still blocks crafting.
    for state, busy in {"idle": False, "fetching": True, "resolving_catalogues": True, "awaiting_weapon_choice": False, "staged": False}.items():
        native_waiter._state = state
        assert native_waiter.is_busy(native_waiter) is busy, state
    native_waiter._state = "waiting_for_store"

    native_ready[0] = True
    assert native_waiter.update(native_waiter, 0.25) == "resolving_catalogues"
    assert native_resolver_calls == [1]
    assert len(native_callbacks) == 1

    store_revision[0] = 2
    assert native_callbacks[0](to_lua({}), None) is True
    assert native_waiter.snapshot(native_waiter)["state"] == "resolving_catalogues"
    assert native_resolver_calls == [1, 2, 2]
    assert len(native_callbacks) == 2
    assert native_installed == []
    assert "import_store_changed" in native_reports
    assert native_callbacks[0](to_lua({}), None) is False

    assert native_callbacks[1](to_lua({}), None) is True
    assert native_waiter.snapshot(native_waiter)["state"] == "staged"
    assert native_resolver_calls == [1, 2, 2, 2]
    assert len(native_installed) == 1

    cache_controller = import_module.new(to_lua({}))
    cache_controller._state = "staged"
    staged_presentation = cache_controller.presentation_snapshot(cache_controller)
    assert cache_controller._presentation_cache is not None
    assert cache_controller.cancel(cache_controller, "test_cancel") is True
    assert cache_controller._presentation_cache is None
    assert cache_controller._presentation_signature is None
    cancelled_presentation = cache_controller.presentation_snapshot(cache_controller)
    assert cancelled_presentation["state"] == "cancelled"
    assert cache_controller.clear(cache_controller) is True
    assert cache_controller._presentation_cache is None
    assert cache_controller._presentation_signature is None
    assert lua.eval("function(a, b) return rawequal(a, b) end")(
        staged_presentation, cancelled_presentation
    ) is False

    reads = []
    waiter = import_module.new(to_lua({
        "get_resolution_context": callback_wrapper(lambda: reads.append(1) or to_lua({"native_store_ready": False})),
    }))
    assert waiter._begin_catalog_resolution(waiter) is True
    for _ in range(12000):
        assert waiter.update(waiter, 0.001) == "waiting_for_store"
    assert len(reads) <= 49
    assert waiter.update(waiter, 30) == "failed"
    assert waiter.snapshot(waiter)["last_error"] == "native_store_timeout"
    assert waiter.clear(waiter) is True

    assert native_waiter.clear(native_waiter) is True
    native_waiter._model = build_model
    assert native_waiter._begin_catalog_resolution(native_waiter) is True
    never_settled = native_callbacks[-1]
    assert native_waiter.update(native_waiter, 30) == "failed"
    assert native_waiter.snapshot(native_waiter)["last_error"] == "catalog_resolution_timeout"
    assert native_waiter.clear(native_waiter) is True
    assert never_settled(to_lua({}), None) is False
    native_waiter._model = build_model
    assert native_waiter._begin_catalog_resolution(native_waiter) is True
    assert native_callbacks[-1](to_lua({}), None) is True
    assert native_waiter.state(native_waiter) == "staged"
    assert native_waiter.clear(native_waiter) is True
    native_waiter._model = build_model
    assert native_waiter._begin_catalog_resolution(native_waiter) is True
    cancelled_read = native_callbacks[-1]
    assert native_waiter.clear(native_waiter) is True
    assert cancelled_read(to_lua({}), None) is False


if __name__ == "__main__":
    main()
