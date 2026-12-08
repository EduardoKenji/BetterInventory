from pathlib import Path

from coverage_support import InstrumentedLuaRuntime as LuaRuntime

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = ROOT / "scripts/mods/BetterInventory"


def main():
    # Nexus request (5zY7rqRfzm5hwgRYh): Name A-Z / Z-A follow custom names.
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute('''
        package.preload["scripts/utilities/items"] = function()
            return {
                display_name = function(item) return item.native_name end,
                is_item_id_favorited = function() return false end,
            }
        end
        get_mod = function() return {} end
    ''')
    path = RUNTIME / "BetterInventory_feature_sorting.lua"
    lua.globals().Sorting = lua.execute(path.read_text(encoding="utf-8"), name=str(path))
    lua.execute('''
        local function entry(gear_id, native_name)
            return {item = {gear_id = gear_id, native_name = native_name}}
        end
        local custom = {
            ["axe"] = {name = "Zulu"},
            ["blade"] = {name = "Alpha\\nOne"},
            ["colour-only"] = {name_color = {255, 1, 2, 3}},
        }
        settings = {}
        local mod = {get = function(_, key) return settings[key] end}
        Sorting.set_item_customization_provider({get = function(_, gear_id) return custom[gear_id] end})

        local native_name_sort = function(left, right)
            return left.item.native_name < right.item.native_name
        end
        local function manager()
            return Sorting.new_comparator_manager({
                begin_view_session = function() end,
                contracts = {
                    safe_call = function(callback, ...) return true, callback(...) end,
                    safe_method = function() return false, nil end,
                },
                is_armoury_sort_view = function() return false end,
                is_sortable_view = function() return true end,
                name_sort_order = function(option) return option.order end,
                perfect_roll_dump_stat_value = function() return nil end,
                register_view_session_cleanup = function() end,
            })
        end
        local function sorted(order)
            local view = {_sort_options = {{order = order, sort_function = native_name_sort}}}
            local comparators = manager()
            comparators.configure(mod, view)
            local layout = {
                entry("axe", "Axe"), entry("blade", "Blade"),
                entry("colour-only", "Maul"), entry("plain", "Club"),
            }
            table.sort(layout, view._sort_options[1].sort_function)
            local ids = {}
            for i = 1, #layout do ids[i] = layout[i].item.gear_id end
            comparators.restore(view)
            assert(view._better_inventory_sort_name_cache == nil)
            return table.concat(ids, ",")
        end

        -- Shown names: AlphaOne, Club, Maul, Zulu (newline stripped like native).
        assert(sorted("asc") == "blade,plain,colour-only,axe", sorted("asc"))
        assert(sorted("desc") == "axe,colour-only,plain,blade", sorted("desc"))
        -- Non-name options keep the native comparator (native names).
        assert(sorted(nil) == "axe,blade,plain,colour-only", sorted(nil))
        -- Disabling custom names reverts Name sorts to native names.
        settings.enable_custom_item_name_and_colors = false
        assert(sorted("asc") == "axe,blade,plain,colour-only", sorted("asc"))
        settings.enable_custom_item_name_and_colors = nil

        -- A rename while the view stays configured reaches the next sort.
        local view = {_sort_options = {{order = "asc", sort_function = native_name_sort}}}
        manager().configure(mod, view)
        local layout = {entry("axe", "Axe"), entry("plain", "Club")}
        table.sort(layout, view._sort_options[1].sort_function)
        assert(layout[1].item.gear_id == "plain")
        custom["axe"] = {name = "Able"}
        Sorting.invalidate_custom_names()
        table.sort(layout, view._sort_options[1].sort_function)
        assert(layout[1].item.gear_id == "axe")
        -- A Name It "sub" name is the subtitle; the title (native name) is sorted.
        custom["axe"] = {name = "Zed", name_target = "sub"}
        Sorting.invalidate_custom_names()
        table.sort(layout, view._sort_options[1].sort_function)
        assert(layout[1].item.gear_id == "axe")
        assert(Sorting.custom_name(mod, {gear_id = "axe"}) == nil)

        -- ItemSorting's own Name options (new/equipped/MyFavorites groups inside
        -- an opaque closure) keep their comparator; custom names are not applied.
        local item_sorting_name = function(left, right)
            return left.item.native_name > right.item.native_name
        end
        Sorting.set_integration({
            is_enabled = function() return true end,
            io_dofile = function()
                return {customized_vanilla_methods = {inventory = {{id = "name_asc", sort_function = item_sorting_name}}}}
            end,
        })
        local item_sorting_view = {_sort_options = {{order = "asc", sort_function = item_sorting_name}}}
        manager().configure(mod, item_sorting_view)
        local item_sorting_layout = {entry("axe", "Axe"), entry("plain", "Club")}
        table.sort(item_sorting_layout, item_sorting_view._sort_options[1].sort_function)
        assert(item_sorting_layout[1].item.gear_id == "plain")
        Sorting.set_integration(nil)
    ''')

    # A rename must re-sort open views even with Equipment Text Search off
    # (search's reorder path was the only one that re-sorted).
    bootstrap = (RUNTIME / "BetterInventory.lua").read_text(encoding="utf-8")
    start = bootstrap.index('if type(ItemCustomization.set_change_listener) == "function" then')
    stop = bootstrap.index("AccountMutationGuard.configure(", start)
    lua.execute(
        '''
        local source = ...
        local listener, requested, invalidated = nil, {}, 0
        local view_a, view_b = {}, {}
        local env = setmetatable({
            ItemCustomization = {set_change_listener = function(callback) listener = callback end},
            Layout = {},
            Features = {
                _sorting = {invalidate_custom_names = function() invalidated = invalidated + 1 end},
                -- Text Search off: the search facade reorders nothing.
                search_settings_changed = function() return 0 end,
                _registered_sort_views = {[view_a] = true, [view_b] = true},
                request_inventory_resort = function(view) requested[#requested + 1] = view end,
            },
        }, {__index = _G})
        local chunk = (loadstring or load)(source, "=change_listener", "t", env)
        if setfenv then setfenv(chunk, env) end
        chunk()
        listener("axe")
        assert(invalidated == 1)
        assert(#requested == 2, "resorts requested " .. #requested)
        ''',
        bootstrap[start:stop],
    )
    print("Custom-name sort checks passed.")


if __name__ == "__main__":
    main()
