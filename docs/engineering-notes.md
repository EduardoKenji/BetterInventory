# BetterInventory engineering notes

Durable facts about Darktide, DMF and this codebase that were verified against
source. Read this before re-researching any of them. Each entry names where it
was confirmed, so it can be re-checked after a game or DMF update.

Last verified: v4.0.0, Darktide 1.14.3 (`Darktide-Source-Code` `185d23f04`),
2026-12-16 (1.14.0 to 1.14.3 changed nothing BI hooks or calls). DMF facts last checked 2026-11-05.

## Engine and framework behavior

### `class()` copies superclass methods at definition

`scripts/foundation/utilities/class.lua` copies every super field into the
subclass table when the subclass is defined (`for k, v in pairs(super)`).

- **Consequence:** a later `mod:hook(Base, "m")` changes only `Base.m`.
  Subclasses keep calling their copied, unhooked function.
- **Fix pattern:** `ensure_class_method(Subclass, "m")`, in
  `BetterInventory_runtime.lua` and `BetterInventory_search_hooks.lua`. It
  replaces the copy with a forwarder that looks up `super[m]` at call time.
- **Order:** install forwarders on the children before their base class
  (the vendor views first, `VendorViewBase` last). `ensure_class_method` treats
  a method that differs from `super[m]` as an override and skips it. Once the
  base has a forwarder, a child's copied method no longer equals it, so the
  child looks like an override and keeps its unhooked copy.
- **Load-order caveat:** if another mod hooks the subclass method before BI
  installs its forwarder, `ensure_class_method` sees an own method and does
  nothing. BI then drops out of that chain. In the user's setup BI loads before
  MaxStatMark, which hooks `InventoryWeaponsView`, `CreditsVendorView` and
  `MarksVendorView._present_layout_by_slot_filter`.
- **Overriding subclasses:** `InventoryWeaponsView._cb_on_present` and
  `CraftingMechanicusModifyView._cb_on_present` call `super`, so base hooks do
  reach them.

### DMF hooks

- **`mod:hook` errors are not caught**, so an error inside one can crash the
  game. **`hook_safe` handlers are pcall'd.** See
  `dmf/scripts/mods/dmf/modules/core/hooks.lua` (`safe_call_nr` is used for
  safe hooks only).
- **Inherited wrappers:** when DMF hooks a method whose inherited value is
  already a DMF wrapper, it swaps in the raw original and builds a separate
  chain on the subclass (`hooks.lua` around lines 347-356). That chain skips the
  base hooks, which is a second reason to use forwarders.
- **`mod:get` deep-clones table-valued settings** on every call
  (`modules/core/settings.lua`). Read a table setting once per scan, never per
  item. Example: `custom_item_name_and_colors` in `BetterInventory_discard_policy.lua`.
- **Defaults:** DMF fills in data defaults, but code fallbacks still run when a
  value is nil. That happens on first load and in the Python test harnesses,
  which leave settings unset.
  - Keep every `mod:get(x) or FALLBACK` and `setting(id, FALLBACK)` equal to
    its `BetterInventory_data.lua` default. v3.8.0 fixed 9 that had drifted.
  - Tests that depend on "off" behaviour must set the setting explicitly.
  - A bare `mod:get("id")` of a string setting (no `or`/comparison) is drift too;
    `tests/test_default_drift_guard.py` flags it (migrations are allowlisted).
- **Localization shards:** a new shard must be added in `BetterInventory_localization.lua`
  and in the hardcoded lists in `tests/localization_support.py`,
  `tests/check_schema_drift.py` and `tools/schema_manifest.py`, plus
  `tests/coverage_policy.json` `declarative_modules`, `docs/runtime-module-ownership.json`
  and `tests/branch_matrix.json`. Missing a loader shows up as "zh-CN missing" asserts.

### LuaJIT, with the JIT off

`scripts/boot_init.lua` calls `jit.off()`, so measure with it off. LuaJIT follows Lua 5.1:

- A weak-key table keeps an entry alive when its value reaches the key. A grid references its own
  widgets, so `weak[widget] = grid` with `__mode = "k"` never let a view go; use `"kv"`. Newer Lua
  versions collect it, which is why the tests now run on LuaJIT (see "Tests" below).
- Reading any missing field of a destroyed Darktide object raises (`foundation/utilities/class.lua`).
  Test `rawget(view, "__deleted")` before using a view kept by a popup, promise or closure.

### Native calls that end the session

`ProfilesService.fetch_all_profiles`, `fetch_profile` and `new_character_to_profile` report a failed
read as a `BackendError` of level `error`. `StateGameplay` and `StateMainMenu` then go to `StateError`
and log out, before a caller's `catch` runs. Background work reads `backend.interfaces.*` directly.

### Popups outlive views

`event_show_ui_popup` belongs to a constant element. A mission vote or launch closes all views and
leaves the popup, whose buttons still work. Keep the id from the event's callback and trigger
`event_remove_ui_popup` when the view closes.

### Expertise costs

`crafting_costs().weapon.addExpertise.startCost` is keyed by displayed item level / 10, in tens
("1", "10" ... "50"), one cost per ten displayed levels (`upgrade_expertise.get_costs`).

### ViewElementGrid

`select_grid_index` and `select_first_index` index `self._grid` with no nil
check (`view_element_grid.lua:1077`, `:1083`). Before the grid is presented,
`_grid` is nil and the call crashes. Guard every call site with
`element._grid`. `selected_grid_index` does check (`:1090-1096`).

`present_grid_layout` rebuilds every widget when any layout entry lacks an
`entry_id` (BI panel entries never have one), and the rebuilt grid has no
selection. Controller focus therefore needs restoring after each panel rebuild:
`PanelRuntime.keep_controller_selection` re-selects the row by
`entry.control_id` (inventory panel) or `entry.option_index` (Armoury panel),
remembered on the panel element, which survives rebuilds.

### Inventory background view (loadout) save path

- **Batching:** native `InventoryBackgroundView._equip_local_changes` sends
  every changed slot in `_preview_profile_equipped_items` in one backend batch.
  One unequippable item, such as a fake gear id, fails the whole batch.
- **Snapshot, not live profile:** `_presentation_profile` is
  `table.clone_instance(profile)`, and `_preview_profile_equipped_items` is that
  clone's `.loadout`.
- **1.13.x changes:**
  - `on_exit` now sets `_preview_player = nil`.
  - `_handle_back_pressed(force_close)` no longer calls `_switch_active_view(nil)`.
  - `event_switch_mark` became a promise chain that strips weapon skins
    incompatible with the new mark and re-attaches trinkets. The Auto Crafter
    switches marks through `Managers.data_service.mastery:switch_mark` directly,
    so it doesn't get that cleanup. This is fine for its fresh Brunt weapons.
- **Preview markers:**
  - Native store previews carry `__is_preview_item = true`.
  - Character Cosmetics View Improved (CCVI, checked through 4.7.09) builds
    unowned preview cosmetics with `__locked = true` and a fake `math.uuid()`
    gear id.
  - Owned items never carry either marker; native `__locked` exists only on
    `table.make_locked` tables.
  - `EquipmentPersistence` restores the owned starting item for those slots
    before native equip runs.

### Archetypes, storefronts and rarity 0 (1.14.0)

- `StoreNames.by_archetype` (`settings/backend/store_names.lua`) is generated
  from `ArchetypeSettings.archetype_names_array`, so a new class gets storefronts
  without a BI change. 1.14.0 added `dauntless`. BI's per-class lists
  (`CurioProfiles.ARCHETYPE_SETTINGS`, the Curio panel rows, data.lua,
  option dependencies, `verify.ps1`, `test_settings.py`) still need the new id.
- Since 1.14.0, rarity 0 colours are fully transparent and native blueprints skip
  rarity colouring for `rarity <= 0`. Never colour text from `RaritySettings[0]`.

### Settings store does not round-trip large numbers

`Application.set_user_setting` / `user_setting` (what DMF's `mod:set` ends in) keeps integers that fit in 32 bits exactly (second timestamps such as `1775957457` survive), but larger numbers and fractions are kept as floats with about 6 significant digits: a ms timestamp such as 1791676800000 is written to `user_settings.config` as `1791680000000` (seen 2026-12-11 in the user's file). Any save-and-read-back check (`table.equals` on the read-back) fails for such values, and the value reloaded after a restart is off by up to ~1.4 h. Persist ms timestamps (and other values that need more than 6 digits) as decimal strings and `tonumber()` them on read. 32-bit integers, strings and booleans round-trip exactly. This broke every Curio Buyer purchase in 3.9.0-3.9.3 (fixed in 3.9.4, `CurioLedger.persistable_rotation_history`).

### Cancelled promises never settle

- `Promise.cancel` (`foundation/utilities/promise.lua`) empties the callback
  queue: next/catch on the cancelled promise and everything chained after it
  never run. Any counter or lease released in a callback must also be
  released by whoever cancels (discard revalidation, Curio buyer report flush).
- `BackendManager.logout` (`backend_manager.lua` ~213) calls `Promise.reset()`
  and cancels every in-flight backend promise. The account-mutation guard
  hooks it (`hook_safe`) to reset its fence and the Auto Crafter in-flight
  state; otherwise mutations stay blocked until restart. Other features plug in
  through `Guard.configure{ logout_resets = {...} }` (wired in
  `BetterInventory.lua`: Curio buyer + consecration, operation arbiter for
  manual/automatic discard); each runs in its own pcall and a reconfigure
  replaces the table. New code that releases a lock in a promise callback must
  add a reset there.

### Typed letters are hotkeys in four places

A focused text field does not consume keys (checked 2026-12-16, 1.14.3). Letters also reach:
- the input legend (`ViewElementInputLegend`), which BI's search hides while focused;
- `ViewElementGrid.draw`: `_sort_button_input` (`hotkey_item_sort`, `O`) cycles the sort option;
- `ViewElementTabMenu.update`: `_is_handling_navigation_input` with Z/C. It applies to the view's own
  tabs and to the parent `TabbedMenuViewBase._elements.tab_bar`, because vendor views pass input down;
- `dmf.check_keybinds()`, which polls raw keys for every mod with no text-input check. Well-behaved
  mods test `Managers.ui:chat_using_input()` instead.

BI's search switches all four off while writing (`own_typed_hotkeys`, `SearchUI.is_typing`). Do not
hook `UIConstantElements.using_input`: it also cuts view input, including the field itself. BI's
rename popup blocks the DMF and raw-key keybinds the same way (`is_naming`); native letters are
already off there because popups give views the null input service.

### Blocked native writes must keep the native contract

`MasteryService.purchase_traits` and `claim_levels_by_new_exp` never reject: they resolve to the list
of failed operations and to nil. `MasteryView.on_exit`, the sacrifice view and the end-of-mission
`Promise.all` attach no error handler, so the account-mutation guard resolves these two the same way.

### Buying a blessing in the mastery screen (traced 2026-12-20, game 1.14.3)

`MasteryView._cb_trait_left_pressed` -> `event_add_notification_message` "item_granted" with the trait
master item -> `event_mastery_traits_update` (`InventoryBackgroundView`, `MasteriesOverviewView`).
Nothing is sent until `MasteryView.on_exit` calls `purchase_traits`.
- Trait master items are `item_type = "TRAIT"` with no `rarity` (seen in a user log), so
  `Items.rarity_color` and the custom-tier wrapper are not called.
- BI touches this path in two places only: the `_generate_notification_data` hook and the mutation
  guard. Its grid hooks ignore the mastery views and `CraftingMechanicusReplacePerkView`, which are
  not in `OWNED_GRID_VIEW_CLASSES`.
- Running the native view, animator and notification code with both BI hooks for about 61,600 random
  purchases raised no error. Drawing was stubbed, so engine-level crashes are not covered.

### One hook per game function

`BetterInventory_data.lua` sets `allow_rehooking`, so a second `mod:hook` on the same function replaces the
first without a message. `GearService.delete_gear_batch` is hooked by the account guard only; the manual
discard lock observes the promise through `Guard.configure{observers}`.

### Panel row callbacks run during draw

Hotspot callbacks fire inside `ViewElementGrid._draw_grid`. Never call `present_grid_layout` from one: it
clears the widget list being drawn. Mark the view and let its next update rebuild.

### DMF log calls

`mod:info/warning/error/echo/notify` run the first argument through `string.format`. Pass runtime text
as a `%s` argument. `verify.ps1` rejects anything but a literal first argument.

### Favorites

`Items.set_item_id_as_favorite` writes only the **active** character's save,
with a sound plus `queue_save`. Gear is per character. For another character,
write `Managers.save:character_data(id).favorite_items` and call `queue_save`,
as `favorite_purchase_items(..., target_character_id)` does.

### Weapon marks have different stats

Brunt sells a weapon family; a purchase can return any mark of it. These
families have marks with different displayed stats (1.13.4 templates):

| Family | Difference |
| --- | --- |
| combatsword_p3 (Duelling Sword) | m3 (Mk V) Defence vs Cleave Damage on m1/m2 |
| combataxe_p1 | m2 Cleave Targets vs Finesse |
| autogun_p2 | m3 Power vs Control |
| ogryn_heavystubber_p2 | m1 Power vs Crit |
| ogryn_pickaxe_2h_p1 | all three marks differ |
| ogryn_powermaul_p1 | m2 Cleave Damage vs Power Output |
| ogryn_thumper_p1 | m2 shares only Mobility |

Stats are matched across marks by `display_name_key` (`candidate_policy.lua`
`candidate_stat`). A sibling mark without the dump stat is a miss. The selected
mark itself missing it means stat resolution is broken, so the run fails fast.

### Games Lantern and Cloudflare

- Cloudflare returns 403 to curl's default User-Agent. BI sends
  `BetterInventory-Darktide-Mod (+nexus URL)` from `transport_win.lua` and
  `transport_wine.lua`.
- Cloudflare often judges the TLS fingerprint rather than the UA, so an honest
  UA may still be challenged. If it is, the reliable fix is asking the site to
  allowlist the client. Do not impersonate a browser: that is fragile, and a
  live probe of it was refused as bot-check circumvention.
- **Quoting rules for the UA string:**
  - Windows `.bat`: no `%` and no `"`.
  - bash: no `'`.

## Codebase rules that bite

- **Size limit:** each runtime module must be 100,000 bytes or less
  (`tests/check_architecture.py`). `auto_crafter/core/controller.lua`
  and `BetterInventory_features.lua` sit near the limit. Move pure helpers out
  (for example `MasteryPolicy.diagnostic_message`) rather than raising it.
- **Test case manifest:** `tests/case_manifest.json` maps line ranges in each
  test to named cases. Inserting test lines needs
  `python tools/remap_manifest.py . <test.py> [...]`.
- **Generated manifests:** regenerate them after edits.
  - Runtime edits: `tools/generate_runtime_bundle_manifest.py`.
  - Setting or localization edits: `tools/generate_schema_manifest.py`.
  - Run both without `python -I`, because they import sibling modules.
- **`verify.ps1`:**
  - It checks release-zip parity, so run `tools/package_release.ps1 -OutputPath BetterInventory.zip` first.
  - It contains source-text contracts (log messages, hook shapes). Update them
    on purpose when a contract changes.
- **Structure checks:** `tests/check_lua_structure.py` rejects undeclared bare
  globals and ALL_CAPS constants read without a declaration in the same file.
  The second rule was added after an undefined constant from another module
  aborted the Curio scan.
- **Dead code:** `python tools/dead_locals.py scripts/mods/BetterInventory`
  uses the Lua AST. The test harness can't reach locals, so a local referenced
  only at its declaration is dead.
- **`io_dofile` copies:** DMF `io_dofile` does not cache. Since 4.0.1 the top of
  `BetterInventory.lua` wraps it, so every module runs once per load and all
  importers share that instance (before, `layout_content` existed nine times).
  The localization shards load outside the wrapper. Do not return a table that an
  importer then changes for its own use: every other importer sees the change.
- **Stale per-pass flags:** a flag read by a later code path must be scoped to
  the pass that set it (for example `state.started and state.pass_dispatched`
  in the Curio Buyer deferral). Otherwise a deferral before the next scan can
  inherit the previous pass's state and skip the rotation gate.
- **Curio Buyer settings wait for the next rotation:** a finished pass consumes the
  rotation even when it bought nothing, and `on_setting_changed` never rescans. This is
  deliberate: a rescan while a slider is being dragged could spend on half-set filters.
  The near-miss notice and the once-per-rotation tooltip tell the user (FoxyDaddy, 2026-12-17).
- **Holey tables:** `#t` is undefined when `t` has nil holes. Iterate a fixed
  count when entries may be nil.

## Install and release workflow

- **Folders:**
  - Development: `Content/mod_creations/BetterInventory` (remote `EduardoKenji/BetterInventory`).
  - Deployed copy: `Content/mods/BetterInventory`, managed by Vortex.
    `tools/sync_installed_mod.ps1` copies runtime files there and hash-checks
    them. Vortex then reports external changes; keep them when asked.
- **Release:** `tools/package_release.ps1 -OutputPath BetterInventory-<ver>.zip`.
- **Branches:** one branch per release (`v3.x.y`), fast-forwarded into `main`.
  The remote has only `main`.
- **Tests:** each test runs on LuaJIT, the game's engine. With `--coverage-output` it must also pass
  on lupa's default Lua, where the coverage floors were measured (LuaJIT reports fewer line events).
  `PYTHONPATH=tests python tests/run_tests.py --timeout-seconds 600`,
  then `tests/verify.ps1 -DarktideSourcePath ../../Darktide-Source-Code`.
  Optionally add `-DmfSourcePath ../../mods/dmf`.

## Auditing a new Darktide version

1. `git -C ../../Darktide-Source-Code pull --ff-only`, then
   `git diff --name-only <old> <new>`. The previous baseline is recorded in the
   latest `docs/v*-audit.md`.
   `git diff --name-only` misses nothing, but hooks defined as
   `Class.method = function (...)` (not `function Class.method`) and views declared
   via `_declare_view(...)` need matching patterns when scripting the check.
2. Intersect the changed files with BI's surface:
   - `require` paths;
   - `mod:hook*` targets, including class-name strings and
     `ensure_class_method` targets;
   - game basenames referenced in runtime Lua.
3. Check that every `Items.*` and `Text.*` function BI calls still exists with a
   compatible signature. A grep of `Items\.([a-z_]+)` against `items.lua` is enough.
4. Record the result in a new `docs/v<ver>-...-audit.md` and update this file
   if any fact above changes.

## Mod compatibility map (user's 57 enabled mods, 2026-11-05)

- **BI integrations, still compatible:** wkc, GlobalStore, MyFavorites,
  ItemSorting, god_stat_checker, red_weapons_at_home, GodRolls,
  EquippedIconPlus, hub_hotkey_menus, psych_ward, InstantCharacterChange,
  Enhanced_descriptions, InspectFromPartyFinder/Social, Alfs_DMF_Extensions.
  - wkc symbols BI relies on: `_layout_gen`, `_overlay_kills_for_item`,
    `_overlay_per_instance_for_item`, `_overlay_icon_material(cfg, per_instance)`
    (returns material and scale), `_card_offsets`, `_abbrev_num`, `_layout_geom().card`.
- **Coexist, no BI code for them:** PerformanceAllInOne, NumericUI, true_level.
- **Shared hook points that chain correctly:**
  - `ViewElementGrid._create_entry_widget_from_config`: BI, wkc, MyFavorites, GSC.
  - `ViewElementGrid.present_grid_layout`: BI, GSC.
  - `InventoryView.update`: BI, wkc, GSC.
  - `CreditsVendorView` and `MarksVendorView.present_grid_layout`: BI, GlobalStore.
  - `InventoryWeaponsView` and `CreditsVendorView._setup_sort_options`:
    ItemSorting replaces them with `hook_origin`; BI's `mod:hook` wraps that.
  - `ViewElementGrid.setup_sort_button`: hooked by GSC; BI calls it when it
    rebuilds the sort choices.
  - `UIProfileSpawner.spawn_profile`: BI, valkyrie.
  - `ConstantElementNotificationFeed._generate_notification_data`: BI, Realms.
  - DMF `check_keybinds`: BI and GrandfathersTarot. Each skips the call while
    its own text field is in use.
  - DMF `create_mod_options_settings` (`hook_safe`): BI, PlayerAssist.
  - `Items.set_item_id_as_favorite`: BI's account guard, MyFavorites
    (`hook_safe`). MaxStatMark calls it but does not hook it.
- **Auto Crafter status shown twice (found 2026-12-09):** tab child views
  (Brunt's `CreditsGoodsVendorView`) are real views opened on top of their host
  (`TabbedMenuViewBase` → `Managers.ui:open_view`), and the host
  (`CreditsVendorBackgroundView`) matches the overlay's "Vendor" filter. Whether
  its draw reaches BI's post-draw hook depends on `class()` copy timing (it
  inherits `VendorInteractionViewBase.draw`), so the overlay gates on
  `Managers.ui:active_top_view()`. The HUD element (`in_hub_view` group) also
  draws under views; it hides for a frame after the overlay sets
  `bridge.view_overlay_drawn`.
- **GlobalStore portrait renderer mismatch (found 2026-12-08):** GlobalStore's
  `cb_unset_player_icon` calls `UIWidget.set_visible(widget, view._ui_renderer, false)`,
  but grid cards are drawn by `ViewElementGrid._ui_resource_renderer` (named
  `ViewElementGrid_<addr>`). So unloading a portrait while the grid gui lives
  leaks the card material, still bound to the portrait atlas; the atlas is
  destroyed 1 s later (`RenderTargetAtlasGenerator`, delay 1) and Darktide
  1.14.0 crashes with "Trying to destroy RenderResource ... still in use".
  BI's tab retire therefore runs `UIWidget.destroy(grid renderer, widget)` before
  unloading. On view close it's harmless: the grid gui is destroyed in the same call,
  before the atlas timer fires. The
  crash is new in 1.14.0, which reworked render-resource teardown:
  `UIManager.destroy_renderer` and `create_renderer` reference-count shared GUIs
  (`ui_manager.lua:271`, `:339`); `UIRenderer.destroy` destroys the target
  material and returns the render target (`ui_renderer.lua:110-145`);
  `RenderTargetIconGeneratorBase` now destroys its viewport and world before the
  capture target (`render_target_icon_generator_base.lua:435`, `:476-493`).
  Second path (2026-12-09): `ViewElementGrid._on_present_grid_layout_changed`
  reuses widgets when every entry_id already exists (rare for vendors: their
  layouts and GlobalStore's `_add_external_layout` add a fresh spacer without an
  entry_id, forcing a rebuild; BI search reorders use `update_grid_layout`), and
  `present_grid_layout` defers to the grid's next update when the grid is drawn. GlobalStore's
  on-present callback still runs `update_portrait` on the reused cards (unload via
  the wrong renderer, then reload). BI wraps that callback on both paths and runs
  `release_portrait_materials` first. Atlas slots are allocated lazily per render
  request (`RenderTargetIconGeneratorBase._handle_request`), so an atlas whose
  profiles each lose their last reference is emptied and destroyed 1 s later.
  Root fix (3.9.5, after KindaCon still crashed on 3.9.4): GlobalStore builds its
  unload callback with `callback(mod, "cb_unset_player_icon", ...)`, which looks the
  method up by name at call time, so BI hooks `get_mod("GlobalStore").cb_unset_player_icon`
  (installed lazily on the first GlobalStore card) and destroys that card's materials
  through the grid renderer first. Cards map to grids in a weak table filled by the
  `_create_entry_widget_from_config` hook, independent of BI's GlobalStore settings
  (with integration off, BI's present hook returns before retire/release ever ran).
  Upstream GlobalStore 0.4.0 (Nexus file 692) has the same portrait code as the
  installed, locally patched copy; it differs only in hooking without
  `ensure_class_method`. Item icons are safe: Darktide's `_remove_live_item_icon_cb_func`
  uses the grid renderer, and UIManager shares one atlas generator for icons and portraits.
  `apply_material_values` skips nil keys, so clearing `texture_icon` never unbinds a
  live material; only destroying the material does.
- **MaxStatMark:** subclass hooks on `_present_layout_by_slot_filter` are
  handled by BI's forwarders, as long as BI loads first. That means BI must sit
  above MaxStatMark in `mods/mod_load_order.txt`. MaxStatMark hooks the
  subclasses' copied methods directly, so loading it first bypasses BI's search
  capture (BI logs a warning). The `load_after` field in `.mod` files is not
  honored: the loader reads only the order file (`mods/base/mod_manager.lua:194-206`).
- **Cosmetic only:** Alf's RGB widget merges BI's `*_r/_g/_b` sliders into one
  widget, which doesn't show BI's disabled state.
- **Everything else:** gameplay or HUD only, no overlap.

## Open, deferred findings

From the 4.0.0 audit (2026-12-21), left open:
- Read in the source only, needs a live check: Enter may open the chat while the search field is
  focused; the optional search focus key may be typed into the field; other mods' keybinds still
  fire while the hex colour field is edited.
- The Auto Crafter panel has no controller navigation.
- `backend.lua` rebuilds gear fingerprints after every purchase (about 10 ms with 1,000 items).
  Comparing raw entries is faster, but the raw gear is edited in place, so it needs its own copy.
- Curio cards carry 12 passes that only weapons use, and the reverse 5 (about 9 MB per 500 Curios).


See "Deferred, with rationale" in `docs/v3.8.0-darktide-1.13.4-audit.md`.
Re-verify those before building on them.
