# BetterInventory architecture and ownership

Verified engine/DMF behavior, codebase pitfalls, release workflow and the mod
compatibility map live in [engineering notes](engineering-notes.md).

## Runtime boundaries

All modules live in `scripts/mods/BetterInventory/`; the `BetterInventory_`
prefix is left out below. [`runtime-module-ownership.json`](runtime-module-ownership.json)
is the authoritative per-module list (category, hook modules, size limit).

| Area | Modules | Contract boundary |
| --- | --- | --- |
| Bootstrap | `BetterInventory.lua` | loads modules with no-op fallbacks and wires them together; owns no hooks |
| Runtime hooks | `runtime`, `runtime_lifecycle`, `character_overview_ui`, `profile_spawner_compatibility` | DMF hook chain, view lifecycle, grid configuration, hot-reload adoption |
| Card layout | `layout` (facade over `layout_blueprints`, `layout_cards`, `layout_content`, `layout_geometry`), `image_layout`, `material_safety`, `rarity_rating` | native blueprints, item/card content, icon and material ownership |
| Settings | `data`, `settings`, `option_dependencies` | stable IDs, nested DMF widgets, dependency refresh metadata |
| Localization | `localization` + shards `localization_core`, `_features`, `_zh_cn`, `_zh_cn_search`, `_zh_cn_auto_crafter` | DMF localization map, generated character-slot keys |
| Features and panels | `features` (facade over `feature_*`), `panel_definitions`, `panel_runtime`, `armoury_panel`, `weapon_options_panel`, `view_session`, `contracts` | guarded capability calls, sorting ownership, panel composition |
| Discard | `discard_policy`, `discard_transaction`, `discard_automatic`, `operation_arbiter` | candidate rules, serialized deletes, discard lease |
| Text Search | `search_hooks`, `search_ui`, `search_runtime`, `search_integration`, `search_index`, `search_query` | view hooks, field UI, per-view state, item projection, query parsing |
| Curio Buyer | `curio_acquisition` with `curio_domains`, `curio_profiles`, `curio_ledger`, `curio_store`, `curio_purchase`, `curio_values`, `curio_consecration` | serialized reads/purchases, generations, account context, consecration queue |
| Tier and mod integrations | `custom_tier`, `god_stat_checker_integration`, `wkc_integration`, `favorite_integration` | custom legendary tier, GSC background owner, WKC counters, vendor/MyFavorites favorites |
| Item customization | `item_customization` with `_store`, `_editor`, `_name_it` | dirty state, explicit DMF save outcomes, Name It sync |
| Character Overview model | `character_overview` | item identity/revision, complete rebuilt card inputs, derived-content reset |
| Equipment persistence | `equipment_persistence` | native equip outcome observation, bounded idempotent retry, authoritative profile reconciliation |
| Account guard and diagnostics | `account_mutation_guard`, `diagnostics` | one account-mutation owner, logout reset; opt-in hot-path counters |
| Auto Crafter Helper | `auto_crafter` + `auto_crafter/{core,darktide,games_lantern}/` | explicit core/workflow/Darktide/Games Lantern composition; see [Auto Crafter architecture](auto-crafter-architecture.md) |

## Generated-contract workflow

`tools/schema_manifest.py` loads the actual data and localization Lua tables, validates referenced localization IDs, and produces `docs/generated-settings-manifest.json`. The verifier runs `tests/check_schema_drift.py`; any setting/schema/localization edit must regenerate and review the manifest in the same change.

`tools/runtime_bundle_manifest.py` records the descriptor and every discovered runtime Lua source in `docs/generated-runtime-bundle-manifest.json`. B38 intentionally keeps DMF's fixed data/localization entry points until a clean-install generator smoke test proves source splitting safe.

`tests/case_manifest.json` names the risk cases represented by each behavior script. `tests/run_tests.py` rejects zero-test or manifest drift, reports case-level status, and applies `tests/coverage_policy.json` to behavior-bearing runtime modules. Declarative data/localization files remain visible without a line threshold. A runtime integration facade that cannot execute independently may use `static_modules` only while at least one passing branch-matrix contract explicitly owns that module.

## Refactoring rules

- Extract pure helpers and adapters before moving behavior-bearing state machines.
- Preserve native icon/resource ownership and DMF hook chaining.
- Keep destructive workflows fail closed and preserve generation/account guards.
- Add a behavior test before changing a lifecycle or async contract.
- Treat the audit ledger as the source of truth for staged architecture work.
