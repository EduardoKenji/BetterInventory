from pathlib import Path

from coverage_support import InstrumentedLuaRuntime as LuaRuntime


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ARBITER_PATH = (
    PROJECT_ROOT
    / "scripts"
    / "mods"
    / "BetterInventory"
    / "BetterInventory_operation_arbiter.lua"
)


def main() -> None:
    lua = LuaRuntime(unpack_returned_tuples=True)
    factory = lua.execute(ARBITER_PATH.read_text(encoding="utf-8"), name=str(ARBITER_PATH))
    arbiter = factory.new()
    view = lua.execute("return {}")

    token = arbiter.acquire(arbiter, "manual", view)
    assert token == 1
    assert arbiter.acquire(arbiter, "automatic") is None
    assert arbiter.is_current(arbiter, "manual", token) is True
    assert arbiter.set_popup(arbiter, "manual", token, "popup-1") is True
    assert arbiter.set_popup(arbiter, "automatic", token, "stale-popup") is False
    assert arbiter.manual_settlement_active(arbiter) is False

    lua.execute("settlement_callback_count = 0")
    promise = lua.execute(
        "return {next = function(self, callback) self.callback = callback return self end, "
        "catch = function(self, callback) self.catch_callback = callback return self end}"
    )
    assert arbiter.observe_manual_settlement(
        arbiter,
        promise,
        lua.eval("function() settlement_callback_count = settlement_callback_count + 1 end"),
    ) is True
    assert arbiter.manual_settlement_active(arbiter) is True
    promise.callback("ok")
    assert lua.globals().settlement_callback_count == 1
    released, released_view, popup_id = arbiter.release(arbiter, "manual", token)
    assert released is True
    assert lua.eval("function(left, right) return left == right end")(released_view, view) is True
    assert popup_id == "popup-1"
    assert arbiter.manual_settlement_active(arbiter) is False

    # An unresolved destructive request keeps its owner/token but must not keep
    # an exited inventory view alive.
    retained_view = lua.execute("return {}")
    retained_token = arbiter.acquire(arbiter, "manual", retained_view)
    retained_promise = lua.execute(
        "return {next = function(self, callback) self.callback = callback return self end, "
        "catch = function(self, callback) self.catch_callback = callback return self end}"
    )
    assert arbiter.observe_manual_settlement(
        arbiter, retained_promise, lua.eval("function() end")
    ) is True
    assert arbiter.detach_view(arbiter, view) is False
    detached, detached_view = arbiter.detach_view(arbiter, retained_view)
    assert detached is True
    assert lua.eval("function(left, right) return left == right end")(
        detached_view, retained_view
    ) is True
    assert arbiter.active_view(arbiter) is None
    assert arbiter.is_current(arbiter, "manual", retained_token) is True
    assert arbiter.manual_settlement_active(arbiter) is True
    retained_promise.callback("ok")
    assert arbiter.release(arbiter, "manual", retained_token)[0] is True

    # Stale generations cannot release a newer owner.
    next_token = arbiter.acquire(arbiter, "automatic")
    assert arbiter.release(arbiter, "manual", token) is False
    assert arbiter.is_current(arbiter, "automatic", next_token) is True
    assert arbiter.release(arbiter, "automatic", next_token)[0] is True

    # Backend logout cancels the manual DELETE, so its settlement never runs:
    # the module-level reset must free the lease and run instance listeners.
    logout_token = arbiter.acquire(arbiter, "manual", view)
    logout_promise = lua.execute(
        "return {next = function(self, callback) self.callback = callback return self end, "
        "catch = function(self, callback) self.catch_callback = callback return self end}"
    )
    settled = lua.eval("function() settlement_callback_count = settlement_callback_count + 1 end")
    assert arbiter.observe_manual_settlement(arbiter, logout_promise, settled) is True
    lua.execute("logout_listener_count = 0")
    arbiter.add_logout_listener(arbiter, lua.eval("function() error('listener failure') end"))
    arbiter.add_logout_listener(arbiter, lua.eval("function() logout_listener_count = logout_listener_count + 1 end"))
    factory.on_backend_logout()
    assert lua.globals().logout_listener_count == 1
    assert arbiter.active_owner(arbiter) is None
    assert arbiter.manual_settlement_active(arbiter) is False
    assert arbiter.is_current(arbiter, "manual", logout_token) is False
    after_logout = arbiter.acquire(arbiter, "automatic")
    assert after_logout is not None
    logout_promise.callback("late")
    assert lua.globals().settlement_callback_count == 1
    assert arbiter.is_current(arbiter, "automatic", after_logout) is True

    print("BetterInventory operation arbiter tests passed.")


if __name__ == "__main__":
    main()
