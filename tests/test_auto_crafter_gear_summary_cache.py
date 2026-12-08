"""Auto Crafter backend: per-gear summary memoization and its invalidation."""

from pathlib import Path

from coverage_support import InstrumentedLuaRuntime as LuaRuntime


PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_PATH = (
    PROJECT_ROOT / "scripts" / "mods" / "BetterInventory" / "auto_crafter" / "darktide" / "backend.lua"
)


def main() -> None:
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute(
        r'''
        local function resolved(value)
            local promise = {value = value}
            function promise:next(callback)
                local result = callback(self.value)
                if type(result) == "table" and type(result.next) == "function" then return result end
                return resolved(result)
            end
            function promise:catch(_) return self end
            return promise
        end
        package.preload["scripts/foundation/utilities/promise"] = function()
            return {resolved = resolved, rejected = resolved}
        end
        favorited_ids = {}
        package.preload["scripts/utilities/items"] = function()
            return {
                expertise_level = function(item) return item.expertise_level or 300 end,
                is_item_id_favorited = function(gear_id) return favorited_ids[gear_id] == true end,
                max_expertise_level = function() return 500 end,
                preview_stats_change = function() return {} end,
                weapon_card_display_name = function(item) return item.name end,
            }
        end
        package.preload["scripts/utilities/mastery"] = function() return {} end
        master_version = 1
        instance_calls = 0
        package.preload["scripts/backend/master_items"] = function()
            return {
                get_item = function(item_id) return {name = item_id} end,
                get_cached = function() return {} end,
                get_cached_version = function() return master_version end,
                get_item_instance = function(raw_item)
                    instance_calls = instance_calls + 1
                    -- Mirrors the native merge: the instance exposes the overrides.
                    local overrides = raw_item.masterDataInstance.overrides
                    return {
                        name = raw_item.masterDataInstance.id,
                        rarity = overrides.rarity,
                        item_type = "WEAPON_MELEE",
                        base_stats = overrides.base_stats,
                    }
                end,
            }
        end
        package.preload["scripts/utilities/profile_utils"] = function() return {} end
        package.preload["scripts/settings/item/crafting_settings"] = function() return {recipes = {}} end
        package.preload["scripts/settings/item/rank_settings"] = function() return {max_perk_rank = 4, max_trait_rank = 4} end
        package.preload["scripts/utilities/weapon/weapon_template"] = function()
            return {weapon_template_from_item = function() return nil end}
        end
        character = "character-1"
        Managers = {player = {local_player = function() return {character_id = function() return character end} end}}
        rarity_of = {}
        present = {}
        -- Every fetch returns freshly built tables, as a backend JSON decode does.
        function fetch()
            local gear = {}
            for index = 1, 4 do
                local id = "gear-" .. index
                if present[id] ~= false then
                    gear[id] = {
                        uuid = id,
                        characterId = character,
                        slots = {"slot_primary"},
                        masterDataInstance = {id = "weapon-" .. index, overrides = {
                            rarity = rarity_of[id] or 1,
                            base_stats = {{name = "damage_stat", value = 0.6}},
                        }},
                    }
                end
            end
            return resolved(gear)
        end
        '''
    )
    lua.globals().Backend = lua.execute(BACKEND_PATH.read_text(encoding="utf-8"), name=str(BACKEND_PATH))
    lua.execute(
        r'''
        local backend = Backend.new({services = {gear = {fetch_gear = fetch}}})
        local function refresh()
            local snapshot
            backend:refresh_gear_snapshot({}):next(function(value) snapshot = value end)
            return snapshot.gear
        end
        local function calls(fn) local before = instance_calls fn() return instance_calls - before end

        local gear
        assert(calls(function() gear = refresh() end) == 4)
        assert(gear.items_by_id["gear-1"].rarity == 1 and gear.items_by_id["gear-1"].damage == 60)
        assert(calls(function() gear = refresh() end) == 0, "unchanged gear was summarized again")
        assert(gear.item_count == 4 and gear.items_by_id["gear-2"].rarity == 1)

        -- A nested backend field change (rarity) invalidates only that item.
        rarity_of["gear-2"] = 5
        assert(calls(function() gear = refresh() end) == 1)
        assert(gear.items_by_id["gear-2"].rarity == 5, "stale rarity served from cache")

        -- Favorites change without any gear change and are always read fresh.
        favorited_ids["gear-3"] = true
        gear = refresh()
        assert(gear.items_by_id["gear-3"].favorited == true and gear.items_by_id["gear-3"].favorite_known == true)
        favorited_ids["gear-3"] = nil
        gear = refresh()
        assert(gear.items_by_id["gear-3"].favorited == false)

        -- Workflows mutate summary items optimistically; that must not leak into the next snapshot.
        gear.items_by_id["gear-4"].rarity = 99
        gear.items_by_id["gear-4"].favorited = true
        gear = refresh()
        assert(gear.items_by_id["gear-4"].rarity == 1, "mutated summary leaked from the cache")
        assert(gear.items_by_id["gear-4"].favorited == false)

        -- Gear that disappears is dropped from the cache.
        present["gear-1"] = false
        gear = refresh()
        assert(gear.items_by_id["gear-1"] == nil and backend._item_summary_cache["gear-1"] == nil)
        present["gear-1"] = nil
        assert(calls(refresh) == 1)

        -- Master data reload, character switch and release_read_cache all invalidate.
        master_version = 2
        assert(calls(refresh) == 4)
        character = "character-2"
        assert(calls(refresh) == 4)
        backend:release_read_cache()
        assert(backend._item_summary_cache == nil)
        assert(calls(refresh) == 4)
        assert(calls(refresh) == 0)
        '''
    )

    print("Auto Crafter gear summary cache tests passed.")


if __name__ == "__main__":
    main()
