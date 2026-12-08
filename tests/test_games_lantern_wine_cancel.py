"""Wine transport: a cancel before the script wrote its pid still cleans up."""

from pathlib import Path

from coverage_support import InstrumentedLuaRuntime as LuaRuntime


PROJECT_ROOT = Path(__file__).resolve().parents[1]
WINE_ADAPTER_PATH = (
    PROJECT_ROOT / "scripts" / "mods" / "BetterInventory" / "auto_crafter" / "games_lantern" / "transport_wine.lua"
)


def main() -> None:
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.globals().wine_adapter = lua.execute(
        WINE_ADAPTER_PATH.read_text(encoding="utf-8"), name=str(WINE_ADAPTER_PATH)
    )
    lua.execute(
        r'''
        local files, popens, removed = {}, {}, {}
        local real_io, real_remove = io, os.remove
        io = {
            open = function(path, mode)
                if string.find(path, "proc", 1, true) then
                    return {read = function() return "Linux" end, close = function() end}
                end
                if mode == "wb" then
                    local lines = {}
                    files[path] = ""
                    return {
                        write = function(_, line) lines[#lines + 1] = line end,
                        close = function() files[path] = table.concat(lines, "\n") end,
                    }
                end
                local content = files[path]
                if content == nil then return nil end
                return {
                    seek = function(_, whence) return whence == "end" and #content or 0 end,
                    read = function() return content end,
                    close = function() end,
                }
            end,
            popen = function(command)
                popens[#popens + 1] = command
                return {read = function() return nil end, close = function() end}
            end,
        }
        os.remove = function(path) removed[path] = true files[path] = nil return true end

        local handle = assert(wine_adapter.spawn("https://darktide.gameslantern.com/builds/12345678-1234-1234-1234-123456789abc", 1))
        local script = files[handle.script_path]
        assert(handle.cancel_path and string.find(handle.cancel_path, "%.cancel$"))
        -- The script removes its own files on exit once the marker exists, and
        -- skips curl entirely when cancelled before it started.
        assert(string.find(script, "trap 'if [ -e \"$cancel\" ]; then rm -f", 1, true), script)
        assert(string.find(script, "' EXIT", 1, true))
        local early_exit = string.find(script, "if [ -e \"$cancel\" ]; then exit 143; fi", 1, true)
        assert(early_exit and early_exit < string.find(script, "\ncurl ", 1, true))

        -- Cancel before the script wrote its pid: no kill is possible, so the
        -- marker must be left for the script.
        popens, removed = {}, {}
        assert(wine_adapter.cleanup(handle) == true)
        assert(#popens == 0)
        assert(files[handle.cancel_path] ~= nil, "cancel marker not written")
        assert(removed[handle.output_path] and removed[handle.pid_path])
        -- The unstarted script must stay: its EXIT trap removes itself and the marker.
        assert(not removed[handle.script_path] and files[handle.script_path] ~= nil, "unstarted script deleted; cancel marker would leak")

        -- With a known pid the script is killed, so its file can go.
        local running = assert(wine_adapter.spawn("https://darktide.gameslantern.com/builds/12345678-1234-1234-1234-123456789abe", 3))
        files[running.pid_path] = "4242"
        popens, removed = {}, {}
        wine_adapter.cleanup(running)
        assert(#popens == 1 and string.find(popens[1], "kill -TERM 4242", 1, true))
        assert(removed[running.script_path] and files[running.cancel_path] ~= nil)

        -- A finished process gets no marker (nothing would remove it).
        local finished = assert(wine_adapter.spawn("https://darktide.gameslantern.com/builds/12345678-1234-1234-1234-123456789abd", 2))
        files[finished.done_path] = "0"
        wine_adapter.cleanup(finished)
        assert(files[finished.cancel_path] == nil)

        io, os.remove = real_io, real_remove
        '''
    )

    print("Games Lantern Wine cancel cleanup tests passed.")


if __name__ == "__main__":
    main()
