# BetterInventory changelog

## 4.0.2 - Released on Nexus Mods

- **Hadron: sorting by name follows custom item names again** (Nexus report: entropy8at). 4.0.0 stopped Text Search from adding BetterInventory's equipped and favorite order to Hadron, and removed the custom-name order with it, so renamed Curios and weapons were sorted by their original names there. As before 4.0.0, this needs Text Search to be on (the default).

## 4.0.1 - Released on Nexus Mods

Fixes from a full audit of 4.0.0. Each fix has a regression test that fails without it.

**Lost items, wrong spending, crashes**

- **Curio Buyer: a server hiccup no longer sends you to the title screen.** The buyer re-reads your operatives every five minutes through a game function that treats any failure as fatal. It now reads the same data directly, and a failed read is simply tried again later.
- **Automated discard no longer runs a second time after Auto Crafter.** The "one pass per Morningstar entry" started again five seconds after a crafting run and took the unfavorited weapons the run had kept. This also stopped the Curio Buyer in Operative Selection when automated discard was on (since 4.0.0).
- **Automated discard waits five seconds after the inventory closes.** A weapon equipped just before could still be judged by the old loadout for a second or two.
- **Renaming: fixed a crash.** If a mission vote or launch closed the inventory while the rename or colour popup was open, Confirm crashed the game and erased the item's custom name. The popup now closes with the inventory.
- **Auto Crafter: mastery sacrifice checks favorites and loadouts again right before it is sent**, as discarding already did, including equips the open inventory has not saved yet.
- **Auto Crafter: Craft after a finished Games Lantern queue** started a manual run while the panel still showed the imported build. The panel now shows the settings that Craft will use.
- **GlobalStore: every visit kept about 8 MB in memory** until the game was closed (since 3.9.5).

**Auto Crafter**

- Estimates and the material check now include the upgrade to item level 500, which always showed 0 Plasteel and 0 Diamantine.
- Craft can finish a weapon you already own when you have the materials for the remaining steps. It asked for the materials of a fresh weapon.
- Perk or blessing changes without the level 500 upgrade, or before the weapon's perk and blessing list has loaded, are refused before anything is bought. Such runs failed at the end.
- A run that stops because a fodder upgrade failed, or because you left the area, now says so.
- Reopening Brunt's Armoury on a slow connection no longer stops a background run.
- A queue prepared on one operative is cleared when another mod swaps operatives inside the hub.
- Fixed a false "read-only probe timed out" message over a healthy run.

**Games Lantern import**

- Builds with the horde damage perk ("Groaners, Poxwalkers") can be imported.
- Weapons with an apostrophe in the name, such as the Devil's Claw Sword, are found in every mark.
- The import works when the Windows user name has accented letters or a `%`.
- In other game languages a failed import now explains that the site uses English names.
- A refused paste says why, and a resumed queue shows only the cost of the weapons still to craft.

**Cards, search and sorting**

- Melk's shop: cards of the second item kind show their rarity row again.
- With BetterInventory's grid turned off for a tab, its cards were built twice and the selection jumped to the first card.
- Changing "Equipped items at the top" in the inventory or Armoury panel works while a search is active.
- Text Search: `favorite:` follows Hadron's favorite button, `loadout:` follows an equip without a loadout preset, an empty tab stays empty, custom names are ignored when that feature is off, and turning the search off brings hidden cards back.
- Character Overview: long Curio rarity names shrink to fit, and long Curio titles use both lines.
- The Curio quality line no longer overlaps the rarity rating.
- Curio perk text is shortened in Chinese too.
- Two GlobalStore options named the wrong switch when greyed out.

**Curio Buyer**

- Changing a filter during the first scan silenced the buyer until you re-entered the hub.
- Curio settings changed in the inventory panel now reach a pass that is already running, and an operative unticked during a purchase is no longer bought for.

**Performance**

- Equipping, favoriting or renaming with a search active: about 4 ms instead of 31 ms with 1,000 items (offline measurement).
- "Hide unmatched" no longer rebuilds all cards for each query after a tab switch.
- The Auto Crafter panel is no longer rebuilt on every purchase, and cards resolve each trait text once.
- **Less memory and a faster load.** The mod framework runs a file again each time another file asks for it, so the card modules were built up to nine times. Each file now runs once per load: 86 instead of 110 at startup, with the mod's Lua memory down from about 3.5 MB to 2.6 MB in an offline measurement.

## 4.0.0 - Released on Nexus Mods

Works through the open Nexus reports on 3.9.5. Each fix has a regression test that fails on 3.9.5.

- **Curio Buyer: it now says why a matching Curio was not bought** (Nexus report: FoxyDaddy). A Curio with a wanted primary roll could be passed over because the operative already owned the target number of equally good ones (**Owned Curio target per primary stat**, default 3, `0` = no limit) or because its item level was below **Minimum curio item level** (default 410). The notice only said that nothing matched your filters. It now lists those Curios with the operative and the reason, and the reason is always written to the game log. It also says that changed settings apply after the next hourly refresh: with **Scan at most once per store rotation** on (the default), switching between Characters and Classes or changing a filter after a scan did nothing until then, without any message. The option's tooltip explains how to apply them sooner. What gets bought is unchanged.
- **Curio Buyer: an idle buyer recovers when the Armoury refresh is late.** When Darktide's servers took more than about a minute to publish a new hourly store (or operatives' stores disagreed about the refresh time), the buyer gave up silently and did nothing more until you re-entered the hub or Operative Selection. It now shows "could not finish" and tries again after the next hourly refresh. Since 3.9.0. The opposite case is fixed too: when the scan after a refresh kept failing for another reason, such as a server error, an idle buyer asked the Armoury again every few seconds and repeated the "could not finish" notice (35 notices in 10 minutes in a test). It now stops after three attempts and one notice until the next refresh.
- **"Equipped and favorited items at the top" is now two options**, Equipped items and Favorited items, in Mod Options, the inventory options panel and the Armoury sort panel (Nexus request: L10nheart). Both are on by default. If you had the old option off, both stay off.
- **Text Search: typing no longer triggers hotkeys** (Nexus request: L10nheart). While the search box is being typed in, `O` no longer changes the sort option, `Z`/`C` no longer switch tabs in the vendor and Hadron views, and other mods' keybinds no longer fire. Ctrl+V into the search box at Brunt's Armoury no longer also starts a Games Lantern import. Typing a custom item name gets the same protection. Everything works again as soon as you leave the box.
- **Auto Crafter fixes**:
  - Stop and character changes now also stop a batch of fodder rarity upgrades; up to 29 more upgrades were still sent.
  - Reopening Brunt's Armoury during a background run no longer stops the run as "selected weapon changed": the run's weapon is selected again.
  - An exact dump-stat target outside 60-80 (or an at-most target below 60) is refused before buying. Level-500 dump stats are always 60-80, so such a run spent the whole cap.
  - A closest-fallback or first-weapon result is announced as such, not as a match; the status line shows readable phase names; the HUD wording follows the acquisition mode.
- **Games Lantern import fixes**:
  - An unknown mark no longer swaps both perks or both blessings for the first catalogue entries; unresolved traits now stop the job.
  - A family only matches the same family ("Foe-Rend Mk II Heavy Stubber" no longer resolves to the Twin-Linked Heavy Stubber).
  - A finished weapon of the same family in another mark, including an equipped one, is skipped instead of crafted again; the notice names its mark.
  - "Paste the build again" now says to clear the queue first; oversized build cards are refused quickly.
- **Text Search fixes**:
  - Brunt's Armoury, the Armoury Exchange and Melk now get the full search behaviour; its hooks never reached those three views.
  - With "Hide unmatched", switching tabs or a store refresh while a query was active no longer loses cards until the view is reopened.
  - Search order and a cleared query follow the sort you picked after opening the view, not the one it opened with.
  - Text Search no longer changes Hadron, Melk and Brunt sorting: BetterInventory's equipped, favorite and name ordering apply only in Inventory and the Armoury, as documented.
  - On a controller, Up returns to the search box when a query matches nothing.
  - With "remember query" on, melee, ranged and Curio tabs each keep their own query.
  - `loadout:` results update after you equip something in the open view.
- Masteries: points spent in Darktide's mastery screen while BetterInventory had a purchase or crafting request in flight looked spent but were never sent. Darktide is now told they failed, so it can mark them unspent. Blocked mastery level claims no longer break the native end-of-mission or sacrifice flow either. Found while looking into a crash report about buying perks (Nexus report: Shal1230); that crash itself has not been reproduced and needs a log.
- Auto Crafter: a run no longer stops with "workflow stalled in phase phase3_fodder_sync_complete" when the weapon's mastery already has the XP for level 20 but some of its levels are unclaimed. It failed there before consecration, item level, perks and blessings, with **Only process bad weapons after finding perfect-rolled weapon** on (the default).
- Inventory options panel: fixed a crash when a quick-discard or Curio Buyer option was clicked in the same moment the panel needed new rows, for example just after the operative list changed. The rows are now always rebuilt on the next frame, never while the game is drawing them.
- red_weapons_at_home: fixed a crash (stack overflow) after installing it while the game runs and reloading mods with Ctrl+Shift+R.
- Discarding weapons while BetterInventory has a purchase or crafting request in flight is blocked with a notice again, and a running Auto Crafter stops before your discard. A second hook inside the mod had silently switched this protection off.
- Melk's wide grid no longer uses the Armoury's frame art when the game hasn't loaded it, which could crash when Melk's shop is opened outside the hub. Precaution; not reproduced.
- When another mod or the game fails while filling an item grid, the original error location is now written to the log. Crash reports pointed at BetterInventory instead.
- Log messages that contain text from the game or an error, such as `21% Health`, are no longer read as format templates by the mod framework, which dropped the message and showed a red formatting error instead.
- **Automated discard could delete a weapon you had just equipped.** Equips made in the open inventory are saved only when it closes, and the scan judged items by the saved loadout. The scan now waits while the inventory is open, and the final check before deleting refuses while it is open. Since automated discard was added.
- **Curio Buyer no longer interrupts a running Auto Crafter in Operative Selection** (for example with Psych Ward). It waited only in the Morningstar; in Operative Selection its purchase stopped the crafting run, or failed and lost that hour's purchases.
- **Curio consecration: one failed upgrade no longer blocks every later Curio.** An upgrade whose result could not be confirmed kept the queue's first place forever. It now moves to the back and is still never sent twice.
- Protection notices are localized and name what was paused (purchase, crafting, blessing purchase, mastery level claim, mark change, discard or favorite change) instead of an internal id, and no longer blame Auto Crafter when the Curio Buyer is the one busy. Setting a favorite is never refused, so MaxStatMark's automatic favorite is no longer lost during a craft.
- Mod Options greyed out the wrong rows when several share a title such as "Preset" or "Red": with a highlight off, some Curio colour rows were disabled instead of the highlight's own.
- Removed Auto Crafter's "request mode" option: parallel reads did nothing and the experimental mode blocked every craft. Requests always run one at a time.
- Tooltips: three Character Overview options stated the opposite default; quick-discard's checkbox is now labelled as the master switch it is; the Curio Buyer tooltip mentions the hourly scan and the crafting materials consecration spends; Auto Crafter's dump-stat and inventory-reuse tooltips match what they do. Several zh-CN terms were aligned (Melk, perk, pattern).
- BetterInventory warns when MaxStatMark loads before it, which bypasses Text Search's tab and slot tracking.
- Darktide 1.14.1 to 1.14.3: checked, nothing BetterInventory hooks or calls changed.

## 3.9.5 - Released on Nexus Mods

- **GlobalStore: crash "Trying to destroy RenderResource ... still in use" while browsing the Multi-Operative store** (Nexus reports: ghos7ger, KindaCon on 3.9.4). GlobalStore releases a card's operative portrait through the vendor view's renderer, but the card's material belongs to the grid's renderer, so it stayed bound to the portrait atlas and the game crashed when Darktide destroyed that atlas a second later. 3.9.1 and 3.9.2 patched the tab-switch and re-present paths through BetterInventory's grid hooks, which miss unloads that don't pass through them, including every unload while BetterInventory's GlobalStore integration is turned off. BetterInventory now wraps GlobalStore's own portrait-unload callback, so every unload first releases the card's material through the grid's renderer. Works with GlobalStore 0.4.0 as published, with BetterInventory's GlobalStore options on or off.
- Text Search: the first equip or favourite after opening the inventory no longer scrolls the list to the top. 3.9.4 kept the scroll only once a search had already re-sorted the grid, so only the first change after opening jumped (Nexus report: Gruberix).

## 3.9.4 - Released on Nexus Mods

Fixes the Automatic Curio Buyer (broken since 3.9.0), adds Nexus-requested card options, and works through the 3.9.3 code-quality audit findings. Each fix has a regression test that fails on 3.9.3.

- **Curio Buyer: purchases failed every time since 3.9.0 with "Automatic Curio Buyer could not finish / The Armoury or wallet backend could not be validated"** (Nexus reports: buc117, Quloide). Before the first purchase of a rotation the buyer saves the rotation boundary and reads it back, and refuses to buy if the read-back differs (so a crash can't cause a second purchase in the same rotation). Darktide's settings store keeps numbers above 32 bits, like millisecond timestamps, only to about 6 significant digits (`user_settings.config` holds e.g. `1791680000000`), so the read-back never matched and the buyer stopped before every purchase. Timestamps are now saved as exact text, and the read-back compares only the boundary. Existing saved values are still read. Nothing was bought or spent by the failed passes.
- Text Search: equipping or favouriting a weapon further down the inventory no longer scrolls the list back to the top. After the item changes, the search re-sorts the grid with Darktide's `update_grid_layout`, which selects the first card and scrolls to it. When the query is unchanged, the scroll position is now restored instantly. A new query still starts at the top (Nexus report: Gruberix).
- New option **Card content > Show weapon power number** (on by default). Turn it off to hide the power number in the lower-right corner of weapon cards. Curios keep their own **Show Curio base level** option (Nexus request: Gruberix).
- **Favorite marker position** has a new **Bottom right** choice. The marker takes the power number's place when the card hides it, and sits just above the number otherwise (Nexus request: Gruberix).
- Auto Crafter: a finished run's favorited weapon could be treated as "this session's unfinished result" by the next run if Brunt's catalog or the inventory probe refreshed in between, so a new target could overwrite a completed build. The resume check now uses the run's own completion flag instead of the current phase name.
- Curio Buyer: if Auto Crafter deferred the buyer before a new pass had started scanning, a flag left over from the previous pass let that pass skip the once-per-rotation check and buy again in a rotation that was already used. The flag now only counts for the pass that set it.
- Curio Buyer: an operative missing from two roster fetches (for example after switching accounts) no longer loses its "excluded" setting. A stale exclusion costs nothing; losing it could buy for an excluded operative.
- Curio Buyer: when the target character's wallet belongs to another character, the purchase now has a test proving it stops before any POST (behaviour unchanged).
- Games Lantern queue: with "Level mastery to 20" off, a finished queue weapon no longer fails verification for "changed perks/blessings". Runs only change them with mastery on, matching the run's own rule.
- Quick discard: if Darktide has not loaded saved loadout presets yet, quick discard now offers no candidates (like automatic discard) instead of ignoring preset protection.
- Quick discard: the legacy level steppers step from the real defaults (490 / 410) when the setting is unset, instead of from 0.
- Curio consecration: a failing consecration keeps its 30-600 s back-off. Before, any frame where another operation blocked the worker reset it to 2 s, so a stuck head was re-polled about every 2 s.
- Cards: projected-stat and customization-tracking caches are shared by every copy of the card module (DMF loads one copy per importer). Clearing them on view close and after a rename now reaches all copies, so they no longer grow for the whole session.
- Controller: rebuilding the inventory options panel or the Armoury sort panel (for example collapsing a section) keeps the controller on the same row instead of jumping to row 1.
- Weapon Filter: BetterInventory's options panel comes back on the frame the Weapon Filter panel closes, not up to 15 frames later.
- Armoury sort panel: the first frame is sized to its rows instead of the 520 px maximum.
- Mod Options: Text Search sub-options grey out when Text Search is off; options-panel size settings grey out when the options widget is hidden (the shared controller focus key stays active for the Armoury panel).
- Hot-path diagnostics (debug option, off by default) now writes a summary line to the log every 10 s; before it collected counters nobody could read.
- Stability: if a BetterInventory module ever fails to load, its fallback no longer turns sub-tables (marker and GlobalStore helpers) into functions, which would have raised errors every frame.
- Removed unused code: the Auto Crafter plan-preview chain and three unused Features wrappers. A Curio card rule that re-read settings every frame now resolves once when the card is built.

## 3.9.3 - Released on Nexus Mods

- New Mod Options section **Mod Integration: Accurate Curio Names** with **Curio name in "Added to Wargear" popup** (default Original name). Primary stat or Primary + perk names titles newly acquired Curios by their stats in that notification, like Accurate Curio Names did, so Mystery Curio purchases can be judged without opening the inventory. It uses the same title builder as the Curio name format option; only the popup's first line changes. With Accurate Curio Names installed, Original name keeps that mod's title (Nexus request: Level12Lobster).

## 3.9.2 - Released on Nexus Mods

- Auto Crafter: the progress status no longer shows twice in Brunt's Armoury. Two status displays could draw at once: the hub HUD element under the open view, and the in-view overlay of the Armoury Exchange tab host that stays open beneath Brunt's view (it matched the "Vendor" view filter). The overlay now draws only on the top view, and the HUD steps aside whenever the overlay is showing (Nexus report: Level12Lobster).
- GlobalStore (defensive): if the store grid is ever re-presented with the same cards (Darktide then reuses the card widgets instead of rebuilding them), GlobalStore reloads each portrait itself and releases the old material through the wrong renderer, the same leak 3.9.1 fixed for tab switches. BetterInventory now drops those cards' materials through the grid renderer right before GlobalStore's callback runs. Vendor and GlobalStore presentations normally add a new spacer entry and so rebuild, so this path is rare; BI's search reorders don't go through it. Nexus report ghos7ger (crash while scrolling the store) matches the 3.9.1 bug; their version is unconfirmed.

## 3.9.1 - Released on Nexus Mods

- GlobalStore: switching category tabs in the Multi-Operative store no longer crashes the game about a second later (`render_target_atlas_generator.lua: Trying to destroy RenderResource ... still in use`, holder `ViewElementGrid_...->Material.set_resource`). GlobalStore's portrait-unload callback releases the portrait material through the vendor view's renderer, but cards are drawn by the grid's own renderer, so the material stayed bound to the portrait atlas when BetterInventory retired the outgoing tab. BetterInventory now destroys the outgoing cards' materials through the grid renderer before unloading their portraits (Nexus report: MAKOisHungry).

## 3.9.0 - Released on Nexus Mods

Built from commit `7f38393`. Darktide 1.14.0 compatibility release (audited against Darktide-Source-Code `293af811c`, see docs/v3.9.0-darktide-1.14.0-audit.md), plus the 3.8.0 file-by-file audit fixes (see docs/v3.8.0-file-by-file-audit.md).

- Darktide 1.14.0: every hooked method, required game module and called game function was re-checked; none changed in a way that affects BetterInventory.
- Automatic Curio buyer: new class checkbox for Darktide 1.14.0's new archetype (`dauntless`, labelled "Dauntless" until its public name is confirmed). Its Curio storefront was already reachable; the checkbox lets you exclude it.
- Custom names: a weapon renamed without its Mark no longer gets "Mk III" (or similar) re-added at the end. A Mark you type yourself is still kept when a long title is shortened (Nexus report: fcknexusmods).
- Sorting: Darktide's Name A-Z / Z-A in Inventory and the Armoury now order weapons and Curios by their custom name when they have one (Nexus request: 5zY7rqRfzm5hwgRYh). Items without custom names sort exactly as before. ItemSorting's own Name choices keep their new/equipped/favourite grouping and native names, and Hadron's views are unchanged.
- Rarity colours: Darktide 1.14.0 made the rarity-0 colour fully transparent; the rarity tag and rarity-rating colours now fall back to their defaults for items without a rarity instead of turning invisible.
- Logging out (back to the title screen) no longer leaves native purchases, crafting, discards and favourites blocked until a game restart. Darktide cancels every in-flight backend request on logout, so BetterInventory's account-mutation guard, the Auto Crafter, automatic and manual discard, the Curio buyer and Curio consecration now reset their in-flight state when that happens (an active Auto Crafter run or Games Lantern queue ends and the next Brunt visit re-probes). A Curio purchase interrupted this way is reported as possibly failed and is never retried in the same rotation; an interrupted consecration is re-checked, not re-sent.
- Automatic discard: cancelling during the final pre-delete check (leaving the hub, switching character, timeout) no longer keeps the discard lock forever, which blocked manual discard, the Auto Crafter and the Curio buyer until restart.
- Curio buyer: cancelling a pass after some Curios were already bought (leaving Operative Selection, changing a filter, an Auto Crafter run) now still shows the purchase notice, refreshes the wallet and saves the report, exactly once.
- Games Lantern queue: resuming after a stop, failure or block no longer hangs in "preflighting" when Brunt's selection moved in the meantime; the queue re-selects its weapon.
- Auto Crafter: changing Brunt's selected weapon during a manual run now always stops the run (`selected_weapon_changed`); before, an authoritative refresh between polls could hide the change.
- Auto Crafter: toggling the status HUD, probe notifications, perk/blessing grids, MyFavorites colour or favourite-result setting no longer triggers a full backend probe (which mid-run overwrote the phase label and showed "probe complete").
- Auto Crafter: a Ctrl+V tap shorter than 0.1 s is no longer missed.
- Sorting: renaming an item now re-sorts open Inventory/Armoury views by the new name even when Equipment Text Search is off. Names Name It shows as the subtitle no longer change Name sort order (the card title is what is sorted).
- Sorting: Curios named through Name It sort by that name (Curio cards always show it as the title).
- Custom names: a name set through Name It no longer gets the weapon's Mark appended either (a Mark you typed is kept).
- Item names: clearing a Name It subtitle name now restores the weapon's native subtitle instead of leaving the old name (only with "append mark to name" off).
- Stability: an error in BetterInventory's sort-option panel setup is now caught and logged once instead of crashing the game when opening Inventory or the Armoury.
- Games Lantern (Linux/Wine): cancelling an import right after it starts no longer leaves temporary files in `/tmp`.
- Automatic discard: a cancelled final pre-delete check can no longer dispatch a late delete without holding the discard lock.
- Weapon Kill Counter: a WKC mod disabled in Mod Options no longer shows "0" kills on every weapon card.
- Performance: Weapon Kill Counter overlays skip all work on Curio cards and when WKC is not installed, and Brunt cards resolve their kill count once per item instead of every frame.
- Performance: Curio consecration waiting for materials backs off from 30 s to 10 minutes between checks instead of re-downloading all account gear every 30 s; re-entering the hub checks again right away. The Curio buyer no longer fetches the character roster twice on hub entry.
- Performance: the Auto Crafter reuses item summaries for unchanged gear after each operation, only rebuilds its panel when the plan's visible structure changes (not after every operation), and caches per-frame stat and trait labels.
- Auto Crafter: turning the feature off mid-run now stops the run with a terminal event and releases the shared account lock (a Games Lantern queue stayed "running" and the Curio buyer stayed blocked until the view closed).
- Auto Crafter: after a controller update crash the Games Lantern queue now settles out of "stopping", so `is_busy()` no longer blocks every native purchase/craft/delete/favorite for the rest of the session; the HUD shows the failure.
- Auto Crafter: a fast-upgrade start failure while a purchase is pending now quarantines the run instead of releasing the account lock; auxiliary aborts and reconciliation stops release the lock once nothing is in flight.
- Auto Crafter: a run whose operation context is lost (for example account-lock ownership) during a purchase-confirmation, mastery or blessing poll now stops for reconciliation instead of hanging busy.
- Auto Crafter: a Brunt view closing in the same frame as the selected-weapon poll no longer stops a background run as `selected_weapon_changed`.
- Auto Crafter: pure mastery/cost GETs are dispatched read-only, so a hung one fails at 15 s instead of the 45 s quarantine.
- Auto Crafter: a stable character identity no longer reports a `character_context_unavailable` reason.
- Auto Crafter: invalidate the native wallet cache before each probe/runtime refresh. Expertise, perk and blessing crafting never debited the cached wallet, so later material checks could over-report and the backend reject mid-run.
- Curio buyer: the once-per-rotation boundary is now flushed to disk and read back before the first purchase POST; if it cannot be saved the pass sends nothing. Previously a crash right after a purchase lost the boundary and the next launch could buy again in the same rotation.
- Curio buyer: a pending store-rotation mismatch now gives up after 6 backed-off waits instead of refetching every profile and storefront every 1-5 s for the whole session; it retries on the next context entry and never consumes the rotation.
- Curio buyer: leaving and re-entering Operative Selection while a purchase POST is in flight no longer clears its in-flight marker, and no new scan starts until the POST settles, so the same offer cannot be sent twice.
- Curio buyer: when the Auto Crafter defers the buyer after the first purchase of a pass, the resumed pass now finishes the remaining candidates instead of skipping them as an already-consumed rotation.
- Curio buyer: unset "buy stamina/wounds" now means off (matching the default) instead of buying; an unset target mode now means Characters instead of Classes, which could widen purchases to every enabled class.
- Equipment persistence: the authoritative-profile refresh now installs a clone of the live profile (re-aliased to the preview loadout like native `_setup_inventory`) instead of the live profile itself, so native equip and mark-switch can no longer write unconfirmed items into the authoritative loadout; profile events carrying another character's profile (friend presence updates) are ignored.
- Item names: the rename editor pre-fills with the saved or default item name instead of the grid card's rewritten text (non-breaking spaces, `...` crop, appended mark), and name normalization turns non-breaking spaces into plain spaces, so confirming no longer saves a mangled name.
- Name It handoff: re-enabling BetterInventory's name ownership only retags names Name It actually changed; names it returned unchanged keep their existing sub/primary target instead of being re-tagged from Name It's global replace-pattern flag.
- Item names: a failure in BetterInventory's character-deletion cleanup is now caught and logged, so it can no longer abort the native character deletion hook.
- Settings: code fallbacks used before a value is saved (first load) now match the data.lua defaults for the new-item highlight colour (green, not equipped-item gold), weapon perk/blessing text opacity (80%), rarity rating modes and card-background colour, Character Overview vertical rating, native Curio overlay and Curio name mode (two lines), perk/blessing/dump-stat display, the Games Lantern inventory section, the Curio buyer target mode (characters) and perfect-roll sort priority.
- Settings: Mod Options greying for perk rank symbols, Curio display profile, Auto Crafter mastery/perk/blessing rows, the pulsing-dashes animation flag and the Auto Crafter status HUD now use the same unset defaults as the code they control.
- Tests: a drift guard compares literal-ID `mod:get("id")` fallbacks in runtime Lua with data.lua defaults (dynamic IDs are not covered); the documented fail-closed Curio buyer scan gates are allowlisted.
- Search: the full-width `＆`, `：` and ideographic space (U+3000) typed by zh-CN IMEs now act as `&`, `:` and a space in search queries.
- Search: the search integration now shares the Features discard-policy instance, so clearing runtime caches also clears its perfect-roll cache (it previously loaded a separate copy).
- Games Lantern import: HTML label parsing rejects captures longer than six times the field limit before trimming, so hostile pages with huge interior whitespace runs can no longer freeze the game thread (the trim was quadratic); `&amp;lt;` now decodes to the literal `&lt;` instead of `<`.
- Games Lantern import: transport cleanup no longer kills a PID once the done file exists (the PID may have been reused), and an empty or digit-less done file is treated as not finished.
- Games Lantern queue: the native-selection timeout is now 4 seconds of frame time instead of 240 frames (1 second at 240 fps).
- Auto Crafter: Ctrl+V after a completed Games Lantern queue now replaces it (it was silently refused with `replacement_confirmation_required`); the Paste button and Ctrl+V are the explicit replacement action, and the Auto Crafter's import admission check now runs before the existing queue is cleared, so a rejected import no longer loses it.
- Startup: if a hot-reloaded module fails to load, equipment persistence, search definitions and grid reuse now fall back to pass-through behaviour instead of a nil-returning stub (which dropped loadout saves and crashed grid creation).
- Inventory: the Games Lantern recommendation panel reacts to a weapon-preview change on the next frame instead of at the next periodic probe.
- Options panel: the legacy quick-discard mode and rarity labels end in a plain `  >` instead of mojibake.
- Errors thrown by native or other mods' grid presenters are rethrown unchanged (level 0), so crash logs no longer blame BetterInventory.
- Layout: with the grid layout on and the GlobalStore grid off, GlobalStore cards now use the native single-column blueprint (they previously went down the grid path with up to 5 columns), and the shared native configuration is cloned so card height and Curio rating offsets are no longer written into the constant.
- Layout: after a rename or recolor from the item editor, the card name is refit (non-wrapping NBSP name, crop, Curio two-line title) and the Curio title font size is restored to its preferred size instead of staying at the last shrunk size.
- Character Overview: renaming a Curio now clears the overview widget's fit state, so the new name is refit instead of drawing with the old name's fitting.
- Character Overview: weapon and Curio widgets record the rendered item after every update, so a same-gear replacement object takes the cheap `==` fast path and a same-gear item revision refreshes once instead of re-running the full update and text wrapping every frame.
- Layout: Melk limited-offer cards reserve the 5 px of footer their blessing block is lifted by, so it no longer rises into the name rows.
- Performance: Auto Crafter no longer re-plans and re-reads settings every 0.5 s while a Games Lantern job is staged (or the selected Brunt offer is not in the store snapshot) and Brunt shows a different weapon. The selection poll now tracks only Brunt's native selection, and Brunt's selection no longer re-plans or stops a merely staged Games Lantern job. A running imported run still stops (`selected_weapon_changed`) if Brunt moves off the run's own offer.
- Performance: the Auto Crafter perk/blessing target lists are built once per trait catalogue instead of every frame while the Traits section is open.
- Performance: Weapon Kill Counter cards cache the icon material per item and the formatted kill text per count, and Brunt zero-kill cards resolve their kill count once per pass instead of twice.
- Performance: search no longer evaluates the perfect-roll check for every item on every presentation just to validate its cache (it is derived from fields the cache already compares).
- Performance: the Auto Crafter panel reuses the Target row's weapon name and the Estimates currency text while their inputs are unchanged instead of re-cleaning and re-formatting them every frame; the trait option lists no longer allocate on a cache hit.
- Performance: one Auto Crafter refresh that replaces the dump stat now builds the plan twice instead of three times (the controller's own setting write no longer re-enters its change handler); changes from Mod Options still refresh immediately.
- Performance: Auto Crafter per-frame pending checks, backend stat sorting and trait summaries, HUD visibility probes, completion checks and report formatting allocate less.
- Performance: the Curio buyer's 1 Hz idle throttle now also applies outside any context (for example the main menu with profile discovery pending) instead of running the full update every frame.
- Performance: quick/automatic discard scans read each setting and resolve each Curio's primary trait once per scan; toggling a buyer character reads the slot table once; Curio evaluation messages are only formatted when diagnostic logging is on; allowed native mutation calls no longer allocate.
- Performance: Mod Options reuses one disabled-reason table per Character Overview dump-stat option, and search definitions are deep-cloned once instead of four times per view.
- Maintenance: moved the Mod Options dependency greying and colour presets out of `BetterInventory_runtime.lua` into the new `BetterInventory_option_dependencies.lua` (runtime.lua was 99,783 of 100,000 bytes; it is now about 49 KB). Behaviour unchanged.
- Options panel: eleven Auto Crafter rows (defer bad weapon processing, include favourite inventory bases, allocate mastery points, change perks/blessings, perk/blessing targets and grids) were greyed by the dependency logic but never bound, so they never greyed out. One declarative rule table in `BetterInventory_option_dependencies.lua` now drives both the binding list and the greying, so the two cannot drift again (audit B19).
- Internal: removed dead Auto Crafter code (unreachable controller branches, the test-only single-weapon mastery path, unused panel variants and the test-only `Resolver.resolve`), factored repeated controller/panel blocks into helpers, and gave the Games Lantern queue/import one set of busy/stoppable state predicates instead of ~14 hand-copied lists. No behaviour change; `controller.lua` and `panel.lua` shrink by about 6 KB and 3 KB (they were at the 100,000-byte module limit).
- Internal: removed dead code outside the Auto Crafter (about 100 unreferenced module exports and test-only wrappers, the unused `CurioDomains` stub fallback, a second unused `CurioValues` load in `features.lua`, duplicate `ARCHETYPE_SETTINGS`, unreachable branches and load-time test registrations that always skipped), and `tools/dead_locals.py --exports` now lists unreferenced module-table exports. `Query.normalize` returns only the normalized string. No behaviour change.
- Internal: removed 33 unreferenced localization keys and 10 shadowed duplicate zh-CN assignments (the six Melk search strings keep the `zh_cn_search.lua` wording that was already in effect), dropped about 100 inline English fallbacks from Auto Crafter `localize` calls (never shown in game), and added a drift check that no locale key is assigned twice. `localization_zh_cn.lua` shrinks by about 4 KB. No behaviour change.
- Internal: consolidated duplicated logic: one sync for the quick-discard/curio-acquisition panel rows, shared pass construction for the equipped and new-item highlights (pinned by a golden test), one Character Overview blessing name-mode mapping (unknown values now fall back to ellipsis in both paths), `Features` reuses the single `FeatureDomains` instance, and `data.lua` inlines range literals and shares the color-channel widget block (settings schema unchanged).
- Fixed: zh-CN rendered Hadron as 哈德隆 in three strings (inventory-search tooltip, Curio consecration notice, Image layout group); it now matches 海德昂 used everywhere else.
- Weapon Kill Counter: toggling WKC's per-instance option now updates the kill-counter icon on open cards immediately; the per-item icon cache did not include that flag, so cards kept the old icon until the view was reopened. A missing WKC card configuration no longer allocates a table every frame.
- Errors thrown inside an owned Auto Crafter account mutation are rethrown unchanged (level 0), so crash logs no longer blame `BetterInventory_account_mutation_guard.lua`.
- Settings: more first-load fallbacks now match data.lua: unset search non-match behaviour dims (not unchanged); unset equipped/new-item highlight modes count as their dash defaults, so their dash sub-options are no longer greyed and the "mode default" colour is gold, not white; unset inventory-options focus and custom name/colour keybinds use their default keys instead of no binding. The drift guard now also flags bare `mod:get("id")` reads of string settings with no fallback.
- Maintenance: moved the 133 zh-CN Auto Crafter strings into `BetterInventory_localization_zh_cn_auto_crafter.lua`; `localization_zh_cn.lua` drops from 101,981 to 89,255 bytes, so its 100 KB size exception is removed. Merged translations unchanged.

## 3.8.0 - Released on Nexus Mods

Darktide 1.13.4 compatibility release (audited against Darktide-Source-Code `e46b8926c`, 1.13.0 → 1.13.4). Built from commit `2d7a522`.

- Keep Character Overview weapon names clear of the left edge and vertical rarity/stars when weapon perk text is hidden (Nexus report: loudeman).
- Evenly space Character Overview blessing names and rank symbols between the weapon name and card bottom when weapon perk text is hidden.
- Character Cosmetics View Improved compatibility: unowned preview cosmetics (`__locked` / `__is_preview_item`) are restored to the owned starting item before the loadout is saved. Previously one fabricated gear id failed the whole backend equip batch, logged "Failed to persist loadout" and left the character unequipped (Nexus report: planetbrown).
- Auto Crafter: a Brunt family purchase that returns a sibling mark without the frozen dump stat is now an ordinary miss instead of a terminal "authoritative weapon did not expose configured dump stat" failure. Example: Duelling Sword Mk V has Defences while Mk II/IV have Cleave Damage (Nexus bug: joblauder).
- Auto Crafter: new **Include mastery leveling purchases in Ordo dockets cap** option (off by default). When enabled, the docket cap also bounds mastery fodder bought after a fallback or exact target was accepted; previously those purchases always continued past the cap (Nexus bug: CrinkleSnap).
- Auto Crafter: when the selected mark itself lacks the frozen dump stat (broken stat resolution), fail after one purchase instead of treating every roll as a miss and draining the budget.
- Auto Crafter: a favorited Transcendent level-500 weapon is treated as a finished build and is no longer reused as a crafting base (its perks/blessings could be overwritten), except for this session's interrupted run and Games Lantern queue jobs. An interrupted run resumed after a game restart buys a fresh weapon instead.
- Auto Crafter: release the quarantine left by a character change or context exit once in-flight fodder upgrades settle; previously the crafter stayed busy until reload.
- Discard: items with a custom name or colours are never automatic/quick-discard candidates; manual discard fails closed when profile presets cannot be read.
- Curio buyer: favorite purchased Curios on the character they were bought for, not the active character.
- Auto Crafter: clear the previous run's Phase 4/mastery state at start so the HUD cannot replay a stale completion.
- Equipment persistence: ignore slot changes that are not equippable (no gear id, not always-owned) instead of scheduling futile retries.
- Curio buyer: an empty character scan no longer permanently switches targeting to Classes (which could widen purchases to every enabled class); it buys nothing that pass.
- Inventory options panel: the profile revision no longer aliases panel flag bits after 256 revisions.
- Curio buyer: fix an undefined constant that aborted the whole account scan when any storefront offer was unreadable.
- Curio buyer: skip building full item instances for non-Curio gear when counting owned Curios (less work and garbage per scan).
- Settings: code fallbacks now match data.lua defaults (Auto Crafter enable, highlight border widths, new-item highlight mode, overview dump-stat-only, rarity rating modes).
- Weapon Kill Counter: pass WKC's per-instance flag so its per-instance kill icon is shown, at WKC's own icon scale.
- Localization: add the missing Auto Crafter Active Queue string, replace a corrupted zh-CN sorting tooltip, and add zh-CN for the name editor and panel focus global strings.
- Search: Darktide copies base-class methods into each view class, so search presentation/filter hooks on the item grid base never reached Inventory, Armoury, Hadron or Melk views; install forwarders so tab switches re-capture search and hide mode filters correctly.
- Code quality: remove about 480 lines of dead code (unused aliases, constants and functions found via the Lua AST), including a load-time pcall(require) in the Curio buyer.
- Tests: the AST structure check now rejects ALL_CAPS constants read without a declaration in the same file.
- Controller focus: skip grid selection on panels/grids that have not been presented yet (crash guard).
- Localization: add missing melee/ranged Character Overview mirror requirement strings (en, zh-CN).
- Games Lantern import: both the Windows and Wine/Proton curl adapters send a descriptive BetterInventory User-Agent; Cloudflare now rejects curl's default agent with HTTP 403 (Discord report: reisei).

## 3.7.4 - Unreleased

- Refresh the README around current features, installation, defaults and compatibility; remove duplicated release history and stale test counts. Correct Melk grid support and add current sorting/consecration guidance to the user guide.
- Removed the sorting customization master switch; each choice now works directly.
- All sorting choices remain on by default, with a safe fallback if all are turned off.

## 3.7.3 - Unreleased

- Verifies Curio recovery records after DMF saves, blocking automatic upgrades when the framework silently fails to serialize settings.
- Adds opt-in sorting-choice visibility under Inventory Sorting. All existing choices remain visible by default; users can keep only their preferred native and ItemSorting methods.
- Hides unchecked panel rows and skips them when cycling the native sort button, preserving the original option objects, comparators and saved indices. Keeps one fallback choice when all available methods are unchecked and leaves unknown third-party choices visible.
- Updates open sorting panels when visibility settings change and restores the complete list when customization is disabled. Reopen the item view to update the active sort. Includes English and Simplified Chinese labels.

## 3.7.2 - Unreleased

- Audits Darktide 1.13.0 inventory, vendor, crafting, mastery and UI integration contracts; no additional API migration was identified. Live-game acceptance remains pending.
- Prevents long blessing names such as Unstoppable Force from wrapping into adjacent rows: preserves fitting text and uses an ellipsis when wrapped text exceeds its allocated height.
- Removes controller snapshot allocation from stopped/quarantined queue polling by reusing the existing busy check, preserving all pending-write and active-workflow guards.
- Runs the full behavior suite on Lua 5.5 and LuaJIT 2.1 and audits search scaling, idle work and view cleanup; see `docs/v3.7.2-compatibility-performance-audit.md` for measurements and live-game limits.

## 3.7.1 - Unreleased

- Adds default-enabled automatic Transcendent consecration for confirmed Automatic Curio Buyer purchases, with a synchronized settings/widget checkbox. The Curio Buyer master switch remains opt-in.
- Persists acquired item IDs in an account/character-scoped FIFO; finishes one Curio at a time using native costs and authoritative inventory checks. Pauses for missing materials and unsafe contexts; never blindly retries an uncertain upgrade after interruption.
- Extends the shared account guard to Curio consecration and tests mission/menu transitions, reload, restart reconciliation, stale reads, ownership changes and duplicate receipts.
- Fixes v3.7.0 parser backtracking and malformed-stat acceptance through unknown-mark fallback.
- Live-game acceptance remains pending; see `docs/v3.7.1-curio-consecration.md`.

## 3.7.0 - Unreleased

- Preserves pending account-write fences across reload and rejects retired-generation dispatches.
- Isolates lifecycle cleanup failures and restores facade snapshot and queue-clear diagnostics.
- Bounds malformed Games Lantern parsing, stalled catalogue reads, and native-store polling; ignores stale callbacks.
- Accepts valid build pages containing login/captcha footer text.
- Stages uniquely identified but incompatible stat distributions as native-compatible targets requiring explicit review, with English and Chinese notifications.
- Shares WKC draw-time work, narrows stop-state polling, and removes the duplicate fallback operation arbiter.
- Enforces recursive runtime coverage and adds lifecycle, parser, import, and host-boundary regressions. Live acceptance remains pending; see `docs/v3.7.0-project-audit.md`.

## 3.6.0 - 2026-09-05

- Keeps weapon and Curio rarity text synchronized with live card background recolouring while preserving text opacity.
- Adds an optional left-edge vertical rarity initial and stars for Character Overview weapons.
- Places MaxStatMark badges below equipped/favorite markers on native-overlay Character Overview Curios.
- Adds independently selectable Off, Compact and Full rarity + stars to mirrored Character Overview weapons and detailed Curios.
- Keeps weapon rarity beside the perk rows and reserves a row beneath Curio names without enlarging native frames.
- Reuses existing rarity/custom-tier calculation, colour and opacity, with fitting at item binding and layout rebuilds when options change.

## 3.5.7 - 2026-09-04

- Binds Games Lantern's hidden exact-mark identities to visible native Brunt family offers; unknown marks use a named native fallback with a mandatory notification.
- Degrades valid but incompatible future-mark stats, perks, and blessings to deterministic catalogue-valid native choices while malformed external values remain rejected.
- Waits for matching native layout and backend snapshots, revalidates identities after asynchronous trait-catalogue discovery, and rejects stale offers before mutation ownership.
- Preserves localized fallback family/mark labels without `<unlocalized>` artifacts and carries concrete native-selection failures into timeout diagnostics.
- Enforces the selected fallback mark during inventory completion and final verification, and adds critical regression coverage for store races and schema drift.

## 3.5.6 - 2026-09-03

- Distinguishes an uncached mission-board progression snapshot from authoritative cached facility data, allowing eligible characters to craft through direct Realms/Psykanium Brunt sessions without weakening genuine Hadron locks.
- Records Hadron unlock, facility, and cache state in the read-only probe log for direct diagnosis.
- Hooks the persistent crafting-status overlay through `VendorViewBase`, the superclass used by Brunt's concrete `CreditsGoodsVendorView.draw`, so the top HUD renders in the Psykanium route.
- Adds cached-lock, cached-missing-facility, uncached-fallback, and concrete Brunt post-draw regressions.

## 3.5.5 - 2026-08-30

- Allows Auto Crafter's read-only Brunt probe and explicitly started workflows through Hub Hotkey Menus' Psykanium route while the exact live `CreditsGoodsVendorView` remains valid.
- Recognizes only the Psykanium's `shooting_range` mode in addition to the existing Morningstar and Psych Ward routes; mission modes, destroyed or unrelated views, and active matchmaking remain rejected.
- Keeps the Auto Crafter status overlay visible for the same narrowly authorized Psykanium Brunt context and adds route-boundary regressions.
- Adds DMF package metadata so Mod Options displays the v3.5.5 version and `dodaldo50 / Moarcakes` author attribution beneath Better Inventory's name.

## 3.5.4 - 2026-08-30

- Fixes duplicate class glyphs in GlobalStore operative footers after Equipment Text Search reorders in both Armoury Exchange and Sire Melk Multi-Operative Supply.
- Moves the combined class-glyph/name split into one idempotent GlobalStore normalizer shared by full card presentations and retained in-place search updates.
- Preserves card identity, selection, canonical ordering, cached search projections, and double-buffered visible layouts; no replacement card generation or persistent update hook is added.
- Rejects native inventory and vendor routes before traversing widget maps, and touches only cards exposing GlobalStore's two owner-footer passes.
- Adds repeated rebind, multi-word operative-name, unrelated-portrait, Armoury GlobalStore, and Melk GlobalStore regressions.

## 3.5.3 - 2026-08-30

- Removes Equipment Text Search from both melee and ranged Hadron **Sacrifice Weapons** tabs, including their dedicated field, grid-offset, sorting, update, input, and cleanup hooks. Hadron's Entreat equipment view remains supported.
- Adds a dedicated Ctrl+Shift+R unload lifecycle that releases BetterInventory-owned view callbacks, search state, customization caches, pending Curio read state, view sessions, and the global Auto Crafter HUD bridge before DMF reloads the runtime.
- Uses generation-owned view adoption so Inventory, Armoury Exchange, and GlobalStore views that survive a reload receive the new callbacks once and cannot retain the previous module graph through BetterInventory widgets.
- Extends generation ownership to equipment-card widgets in Inventory, Hadron, Armoury, Brunt, GlobalStore, and Sire Melk: deferred native presentations are cancelled at unload and surviving card generations rebuild exactly once, including the first live upgrade from an untagged older release.
- Retires Character Overview's globally registered custom blueprints to native lifecycle placeholders and recreates surviving individual-layout cards once, preventing shared tables and widget-pass callbacks from retaining an unloaded module generation.
- Reuses native card blueprints and renderer resources for ordinary same-generation search/sort reorders instead of deep-cloning an ignored replacement blueprint; category and offer membership changes still use Darktide's full card lifecycle.
- Reuses and explicitly releases the compact Curio detail-header blueprint cache instead of cloning it on every presentation.
- Drops unload-only transient containers instead of replacing them immediately, including the Curio read-promise registry and customization record cache.
- Preserves normal disable behavior, including Name It handoff, while keeping hot reload teardown distinct and idempotent.
- Confirms bounded search and sorting behavior: query work remains coalesced, card projections and visible-layout buffers are reused, weak registries remain weak, and no new per-frame rebuild or external-comparator pass was introduced.
- Adds a dependent, default-on Weapon Kill Counter store option that shows the skull icon and `0` on supported vendor weapons while leaving positive WKC statistics untouched.
- Adds reload-order, repeated teardown/adoption, legacy live-upgrade, surviving-card rebuild, reorder reuse, Character Overview blueprint retirement, cache-release, Curio promise-container, normal-disable, and coverage-gate regressions. See the [v3.5.3 audit](docs/v3.5.3-hot-reload-performance-memory-audit.md).

## 3.5.1 - 2026-08-30

- Adds a default-on Weapon Kill Counter integration option that displays a skull icon and `0` for owned inventory weapons with no recorded kills.
- Keeps WKC statistics authoritative and untouched: existing positive counts remain unchanged, and disabling the option restores WKC's native hide-empty presentation.
- Restricts synthesized zero-kill counters to owned inventory cards; Armoury Exchange, Brunt's Armoury, Sire Melk, GlobalStore, and other store cards retain native WKC behavior.
- Removes the deprecated **Show weapon quality text** option and its legacy layout reservation. The localized rarity-and-stars system is now the sole weapon-quality label on BetterInventory cards.
- Retains English and Simplified Chinese settings coverage and adds inventory/store boundary regressions for the WKC presentation.

## 3.5.0 - 2026-08-30

- Adds default-on rarity-and-star ratings to weapon and Curio grid cards, with localized full-rarity and compact first-character modes.
- Adds independent weapon and Curio controls for mode, opacity, and use of the card's effective background colour, including custom per-item colours.
- Preserves native Transcendent and custom Sainted as distinct five-star and six-star tiers.
- Resolves the card type per item in Sire Melk's mixed native and GlobalStore grids, allowing weapon and Curio rating profiles to coexist in the same layout.
- Removes the experimental wider vertical-rail mode and safely migrates stale saved vertical selections to the full single-line presentation.

## 3.4.1 - 2026-08-29

- Adds exact, idempotent teardown for native and GlobalStore `MarksVendorView` instances, releasing Equipment Text Search state, retained grid buffers, dim ownership, focus, marker ownership, and transient caches across repeated Melk close/reopen cycles.
- Preserves the already-selected BetterInventory/ItemSorting/native order as the stable search-rank tie-break instead of re-running its comparator for every query. This removes GodRolls' expensive full weapon-stat/name projection from query-time sorting without changing equal-rank order.
- Resolves one search rank per card before sorting and reuses bounded scalar rank/source-position maps plus the existing two visible-layout buffers.
- Removes a redundant second search-release attempt from normal session teardown, avoids allocating a throwaway weak rank table on close, and stores optional remembered queries as bounded strings with hot-reload migration support.
- Audits the v3.4.0 Melk focus fixes: discarded parent-back and invalid-key attempts are absent; the exact copied-class input hook, physical Escape fallback, and outside-click fallback remain because each covers a confirmed Darktide input seam.
- Adds repeated Melk open/query/close, zero-external-comparator, retained-buffer, bounded-map, and failed-focus-path regression coverage. See the [v3.4.1 audit](docs/v3.4.1-melk-search-memory-godrolls-audit.md).

## 3.4.0 - 2026-08-29

- Adds an independent default-on Equipment Text Search option for both equipment-bearing Sire Melk grids, with `-40 / 40` Limited Time and `-40 / 45` Multi-Operative default spacing; non-equipment Mystery Acquisitions remains search-free.
- Adds BetterInventory's responsive, maximum-three-column Armoury card layout to Sire Melk's native Limited Time Acquisitions.
- Adds the matching character-footer card layout to Sire Melk's GlobalStore Multi-Operative Supply.
- Adds separate default-on controls for both Melk routes under Additional inventory views > Sire Melk's Requisitorium.
- Gives native Limited Time Acquisition cards a Melk-specific footer profile: blessing rows clear the footer divider while item level and dump-stat labels sit slightly lower; GlobalStore and Armoury geometry remain unchanged.
- Detects GlobalStore's Marks route from initialization context as well as the live view, preserving correct geometry regardless of hook order.
- Uses a scoped shared-grid fallback for GlobalStore's direct Marks presentation while leaving unknown custom Marks services native.
- Reuses existing Armoury sizing, image, price, item-level, character-footer, divider, search, and resource-retirement paths instead of introducing a second card implementation.

## 3.3.1 - 2026-08-29

- Adds independent top and bottom Equipment Text Search spacing sliders for Hadron's Entreat Item view.
- Positions the default Hadron search field from the native tab-frame boundary instead of stacking it below the unrelated 80-pixel grid-title reserve.
- Uses `34 / 50` as Hadron's default top/bottom spacing while preserving native title and tab geometry.
- Leaves Inventory, Armoury Exchange, GlobalStore, Brunt's Armoury, Melk, and Hadron's Sacrifice Item geometry unchanged.

## 3.3.0 - 2026-08-28

- Adds three Curio naming formats: the original Darktide item name, the resolved primary stat, or the primary stat followed by the three perk-category labels.
- Reuses BetterInventory's already-resolved stable trait identities and localized compact labels, including mission experience, so generated names remain compatible with standard/heavy compression without a second MasterItems or trait-description pass.
- Applies the existing Curio stat simplification and plus-sign preferences to generated titles while omitting secondary numeric rolls to limit visual clutter.
- Adds a compact title-only Curio profile that removes all stat-row passes and their reserved height; title-only cards with original names perform no trait lookups.
- Preserves saved BetterInventory and Name It Curio names by default, with an explicit option allowing generated names to override them.
- Avoids a global `Items.display_name` hook, repeated localization substitutions, per-frame work, and retained trait caches; weapon semantic renaming remains out of scope.
- Adds profile geometry, localization, custom-name precedence, generated-label, bounded lookup-count, and zero-lookup title-only regressions.

## 3.2.6 - 2026-08-28

- Keeps Brunt's native weapon-selection reconciliation on its bounded twice-per-second schedule while trait discovery is in flight, so a stalled request can no longer freeze the Auto Crafter queue on the previously selected weapon for 45 seconds.
- Retires the previous discovery generation as soon as another weapon is selected, refreshes the manual plan and queue immediately, and prevents canceled or late callbacks from replacing the new weapon's catalogue.
- Records the frozen request target and current backend stage (`crafting_metadata`, `mastery`, `sticker_book`, or `summarizing`) for discovery failures and timeouts, while distinguishing the currently selected weapon when it changed mid-request.
- Reports resolved-but-unavailable catalogue responses as trait-discovery failures instead of displaying a misleading `probe_complete` status.
- Adds stalled-request, rapid target-change, late-callback, stage-order, unavailable-catalogue, timeout-attribution, and bounded in-flight polling regressions.

## 3.2.5 - 2026-08-28

- Completes the Simplified Chinese localization audit, removes two retired generic-column translation IDs, and gives both Equipment Text Search examples functional Chinese query terms.
- Retires GlobalStore's outgoing asynchronous character-portrait loads before Darktide destroys a category's card generation, preventing repeated melee/ranged/Curio tab changes from retaining every old 100-150-card generation.
- Resets Better Inventory's weak favorite-marker generation only for destructive GlobalStore main-grid rebuilds; auxiliary grids and identity-preserving Equipment Text Search reorders remain untouched.
- Makes inactive Equipment Text Search cache warming monotonic per authoritative offer layout, so repeated category presentations continue a bounded 16-item pass instead of repeatedly restarting at item one.
- Adds a 40-generation, 150-card tab-switch stress regression that holds portrait resources to the current generation, plus hook-scope, missing-service, same-layout, bounded-cache, full behavior-suite, and package verification coverage.

## 3.2.4 - 2026-08-28

- Gives focused Armoury and GlobalStore search fields temporary visibility ownership of both the vendor view and its background input legend, preventing typed `G`/`V` characters from also triggering Compare or Inspect.
- Preserves every native/third-party input action and dynamic visibility callback, then restores only Better Inventory-owned state when text entry loses focus, is disabled, is released, or survives a hot reload.
- Hides the existing Armoury sorting panel while native weapon or Curio comparison is active and restores that same panel when comparison closes, without rebuilding its rows or allocating a replacement element.
- Releases controller focus before hiding the sorting panel and suppresses its controller legend action until the comparison view closes.
- Adds native-parent legend, Inspect/Compare, comparison visibility, no-rebuild, restoration, and 2,000-cycle retained-memory regressions; the full 52-file behavior suite passes.

## 3.2.3 - 2026-08-28

- Removes the temporary live Curio-ranking trace from Equipment Text Search, including its query-specific per-item string construction, logging, and reordered-result dump.
- Evaluates search match status and relevance rank in one bounded clause pass while preserving the public `matches`/`rank` contracts and every Curio, weapon, equipped, item-level, fail-open, and partial-match ordering rule.
- Caches one shared negative customization sentinel for ordinary cards, eliminating repeated customization-store lookups from their native frame updates; customization and relevant setting events invalidate the weak cache immediately.
- Reuses search and sort view-session cleanup callbacks instead of allocating replacement closures on repeated presentations/configuration.
- Releases fallback source-order entry references as soon as a native/ItemSorting comparator becomes available, rather than retaining the last bounded generation until view closure.
- Reduces dynamic material validation from two calls to one on the common texture-pass path with no native/third-party change callback; delegated callbacks retain the required before-and-after containment.
- Re-audits all runtime hooks, recurring subsystem gates, weak/view-owned registries, search projection/result/grid buffers, asynchronous ownership, Auto Crafter queues, and teardown; no additional unbounded collection or account-operation defect was found.
- Adds equivalence and 120-frame negative-cache regressions. The full 52-file, 178-case suite and deterministic package verifier pass.

## 3.2.2 - 2026-08-27

- Repairs Darktide's reused mission-ready `UIProfileSpawner` after loadout weapon presentation teardown, preventing later talent/profile synchronization from dereferencing a nil single-item loader while preserving native and Valkyrie hook execution.
- Preserves `BaseView.init`'s dynamic level-package argument through Equipment Text Search's Hadron decoration hook, preventing mission-ready `LobbyView` from opening before `content/levels/ui/lobby/lobby` is loaded and crashing at `ScriptWorld.spawn_level`.
- Makes shared `ViewElementGrid` hooks exact pass-throughs for profile-preset, cosmetic, lobby-preview, and unknown third-party grids, preventing Better Inventory state, callback wrappers, blueprint clones, markers, material guards, or clipping from leaking into unrelated menu mods.
- Retires destroyed, closing, and replaced Character Overview generations before delayed Curio/icon reconciliation can rebuild stale loadout widgets during loadout, gear, or cosmetic transitions.
- Keeps transient view activation fail-open, scopes detection to Darktide's native UI manager, and adds no polling beyond the existing bounded Character Overview update.
- Audits the supplied BetterLoadouts, Loadout Previews, LoadoutMoveButtons, LoadoutNames, Character Cosmetics View Improved, More Characters and Loadouts, VLCCP, and Guarantee Weapon Swap builds against current Darktide source.
- Separates Archnium's still-unlogged report from FirstFleet's proven v2.9.8 missing-material crash; the latter remains covered by inventory-package-safe highlight materials and targeted stale-widget repair.

## 3.2.1 - 2026-08-27

- Makes Equipment Text Search in Brunt's Armoury independently opt-in and disabled by default. A newly opened Brunt view receives no search widget, padding, search state, or input handling unless the option is enabled.
- Reorders Brunt's native weapon-family buttons through a retained in-place fallback comparator when search is enabled. Because Brunt deliberately exposes no native sort option, this avoids the previous full presentation fallback that destroyed and recreated its buttons after each settled query.
- Preserves canonical Brunt button order as the tie-breaker, reuses two bounded layout buffers and one source-position map, retains selected widget identity, and refreshes only the comparator closure after a mod hot reload.
- Adds an enabled-by-default God Stat Checker integration option that anchors Armoury Exchange and GlobalStore's shared Acquire row below an extended detail panel. Shorter panels retain the fixed vanilla position; disabling the option or GSC restores it live.

## 3.2.0 - 2026-08-27

- Fixes live weapon perk indexing by resolving backend master-item paths to gameplay trait IDs and indexing all perk identities/compact aliases before optional long Enhanced Descriptions text, making `flak` and `unyielding` reliable within the bounded record.
- Adds controller navigation from any first-row card to search with Up, native text-entry activation with Confirm, and return to the current first result with Down.
- Verifies Simplified Chinese weapon/Curio names, perks, blessings, rarity labels, partial queries, and UTF-8 caret handling; sets spacing defaults to Inventory `14/46` and Armoury `22/34`.
- Clips scrolled equipment cards below the text-search field and flushes deferred search sorting in Armoury Requisition and GlobalStore Multi-Operative Supply views.
- Adds original standalone search to inventory, Armoury/other supported vendors, Hadron modify, and Hadron sacrifice views through current native presentation seams.
- Searches custom and native names, weapon families and marks, blessings, perks, item types, ratings, state flags, effective rarity, and underlying native rarity with bounded literal parsing.
- Keeps Better Inventory's visible `Sainted` tier distinct from native `Transcendent`; `native-rarity:` can deliberately include both stored rarity-5 groups.
- Supports quoted phrases, explicit `&`, and field-qualified text, boolean, numeric comparison, and range clauses through one compact text field.
- Defaults to promoting matches and dimming unmatched cards while preserving Better Inventory priorities and the selected native or ItemSorting comparator within each group; optional hide mode composes with native filtering.
- Coalesces rapid edits, reuses bounded weak projection/result caches, restores owned alpha values, fails open when a view contract is unavailable, and releases per-view state on close or hot reload.
- Defocuses search without clearing it when a card is selected. Query memory is optional, bounded by character and logical view family, and disabled by default.
- Warns once when legacy Stuff Searcher is also enabled and avoids invoking GodRolls' decorated-name/stat projection while indexing.
- Restores the `InventoryWeaponsView` runtime dependency accidentally omitted during search-adapter extraction and guards its optional hook targets, preventing the four startup `hook_safe`/`hook` nil-object errors.
- Validates search focus and Escape actions against each view's input service before reading them, preventing the instant textbox-focus crash caused by the unavailable `cancel_pressed` action in vendor views.
- Removes the redundant expandable quick-filter controls and their dead chip state, and reserves the single search row through native content padding so grid titles such as `Primary Weapon` retain their original position.
- Places the text field fully below titled grid headers and indexes both Darktide's canonical perk descriptions and Better Inventory's standard/heavy abbreviations, so searches such as `flak` match regardless of card compression.
- Gives Curio line searches an equipped-aware relevance hierarchy: primary+secondary matches, primary-only matches, then secondary-only matches, with partial terms supported and every non-match retaining the existing sort order.
- Adds final view-specific search-field clearance below inventory headers and the deeper shared Armoury Requisition/Multi-Operative Supply tab row without moving native titles.
- Renames the dedicated Mod Options tab to `Equipment Text Search` and clarifies that its master switch hides the field, clears session state, and disables filtering and ranking.
- Finalizes search spacing by raising Armoury cards 32 pixels and inventory cards 12 pixels from the initial layout while adding two pixels of clearance above both fields.
- Exposes independent Inventory and Armoury top/bottom search-field padding sliders, preserving the finalized geometry as their defaults while leaving other supported views unchanged.
- Fixes match promotion after ItemSorting replaces sort options: settled searches rebind once and enter one native filter/sort/presentation transaction after the quiet interval, restoring weapon-name, perk, and blessing ordering without any per-frame rebuild.
- Makes rapid typing allocation-free inside the search runtime, parses and scans only after the 80 ms quiet interval, warms cold rich projections in bounded 16-item slices, removes redundant normalization/protected reads and the duplicate match map, and leaves fully settled idle updates allocation-free with all projection memory reclaimed on close.
- Removes global per-frame `ViewElementGrid.update` and `ItemGridViewBase.update` search wrappers; Inventory reuses Better Inventory's existing update/input hooks, runtime updates run only while warming or settling, inactive native filters/comparators bypass search entirely, the legend guard reads the existing widget state once, and focus owns only the main grid's native input-disabled state without overriding discard/options ownership.
- Fixes the optimized dim-search no-op by restoring Darktide's native indexed presentation transaction after coalescing, resolving the current comparator instead of a stale convenience pointer, and applying unmatched-card alpha once to newly presented `content.element` widgets without restoring a frame scan.

## 3.1.0 - 2026-08-26

- Blocks enabled crafting mutations before the first purchase when native Hadron progression is locked, including the reported level-1 Auto Crafter path.
- Requires affirmative selected-family mastery discovery for mastery automation on characters below level 30 while preserving valid low-level and Psych Ward workflows.
- Preserves the configured Ordo-docket and optional maximum-purchase limits as the only Auto Crafter acquisition ceilings; exact matches after purchase 40 remain reachable.
- Processes pre-target misses in rolling 30-item mastery-fodder batches, reserving only the current closest fallback when enabled, so long searches no longer accumulate every purchase in inventory without excessive cleanup pauses.
- When fallback is disabled, consumes only current-run misses toward mastery 20, discards verified run-owned excess, and stops at the configured acquisition boundary without selecting, favoriting, or crafting a fallback weapon.
- Reuses the native weapon card's already-decorated family name, preserving GodRolls stars/colours while avoiding BetterInventory's redundant second GodRolls `WeaponStats` projection per compatible card.
- Confirms the supplied crash at Hadron card 163 exhausted Darktide's fixed 1 GiB Lua heap while BetterInventory and GodRolls were both in the eager per-card allocation path; no infinite loop, independent retention leak, or mass favoriting was present.

## 3.0.0 - 2026-08-26

- Adds a dedicated God Stat Checker 1.1.2 integration section and a mirrored control in Custom legendary tier for selecting one exclusive weapon/Curio background-colour owner.
- Defaults to Custom legendary tier ownership across item cards and the right detail panel while retaining God Stat Checker's name-text grading.
- Saves God Stat Checker's preferred background card style while Custom Tier owns backgrounds, restores it when God Stat Checker is selected, and remembers later GSC style changes without recursive setting callbacks.
- Makes Custom Tier defer its rarity-colour wrapper when God Stat Checker owns backgrounds while preserving the Sainted rarity name; existing per-item custom backgrounds retain their higher priority over Custom Tier.
- Falls back to Custom Tier when God Stat Checker is absent, display-disabled, or mod-disabled; disabling Better Inventory restores any GSC style it temporarily suppressed.
- Reuses God Stat Checker's live repaint callback and captured native rarity seam, adding no per-frame scan, item registry, backend work, or account mutation.

## 2.9.9 - 2026-08-24

- Fixes the post-v2.9.8 `Repaired unsafe UI material` warning burst reported for generated fields such as `value_id_36`, `value_id_48`, and `value_id_60`.
- Restores `frame_tile_1px` as a valid native/DMF material instead of rewriting unrelated widget frames to `frame_tile_2px`.
- Limits the retired dashed-material migration to Better Inventory's own equipped/new-item highlight style IDs and keeps that expected upgrade repair silent.
- Retains the v2.9.1/v2.9.7 numeric and malformed dynamic-material containment, including one-time warnings for genuine invalid values, without adding a renderer hook, widget scan, registry, or package load.
- Documents the reporter's 105-mod compatibility audit, including EWC pass-number shifts, resource-loader boundaries, the unverified `smaller_grid` seam, and overlapping Lua garbage-collection tools without broadening the runtime rewrite.

## 2.9.8 - 2026-08-22

- Uses FirstFleet's full crash locals to identify `128` as renderer material flags, not the requested material name; the missing material was Better Inventory's equipped-highlight frame.
- Removes the crafting-package-only animated dashed frame from equipped and newly acquired item cards, replacing it with the frame already owned by Darktide's inventory package.
- Rewrites stale hot-reload widgets that still contain either the old dashed frame or the uncertain one-pixel frame before rendering, while preserving unrelated native and custom material strings.
- Retains saved highlight mode IDs and bounded layer/colour/pulse behavior, updates English and Simplified Chinese labels, and adds exact static/dynamic missing-package regressions without loading a large crafting package globally.

## 2.9.7 - 2026-08-22

- Extends invalid dynamic-material containment to equipped loadout-slot widgets created directly by `InventoryView`, covering the asynchronous icon refresh used after switching weapons.
- Protects secondary grids owned by `InventoryWeaponsView` instead of limiting repair to the primary item grid.
- Keeps the fix local to widget construction and normal texture-pass validation: no global renderer hook, frame-wide scan, retained widget registry, backend work, or account mutation is added.
- Adds regression coverage for numeric atlas-index corruption on primary grids, secondary grids, and equipped slots while preserving valid custom material references and one-time warning behavior.

## 2.9.6 - 2026-08-22

- Fixes simultaneous use with Red Weapons At Home no longer honoring that mod's saved colour and Curio Power requirements.
- On first detection, imports Red Weapons At Home's three RGB channels and four per-Curio Power thresholds into untouched matching Better Inventory settings.
- Preserves Better Inventory fields the user has already customized, records a one-time migration marker, and then keeps Better Inventory authoritative without stacking both classifiers.
- Keeps migration at the all-mods-loaded boundary, with no new frame callback, item cache, or per-card framework lookup; disabling Better Inventory's tier still restores the other mod.

## 2.9.5 - 2026-08-22

- Audits all 79 runtime Lua sources for DMF compatibility, crashes, asynchronous ownership, account-operation races, retained state, allocation hot paths, and teardown without changing established feature behavior.
- Verifies both installed legacy/current DMF and Alf generations: shared mod APIs and baseline options must exist everywhere, while native colour and retained-template seams are required only from current DMF.
- Fixes opt-in performance diagnostics under-reporting Automatic Curio Buyer reads because the sampler used an obsolete counter name.
- Makes deferred customization persistence compatible with receiver-free and method-style DMF save functions while preserving bounded retry/delegation behavior.
- Documents fixed findings, reviewed non-findings, regression evidence, and remaining live-soak limits in the v2.9.5 audit record.

## 2.9.4 - 2026-08-22

- Restores startup on older DMF releases that do not recognize the newer `color` Mod Options widget type.
- Detects colour-widget support once while constructing the settings schema: current DMF keeps the live custom-tier picker, while legacy DMF safely omits only that optional preview.
- Keeps custom-tier presets, RGB sliders, classification rules, and stored colours available on both framework generations.
- Adds modern/legacy schema regression coverage so one unsupported optional widget cannot make BetterInventory fail to load again.

## 2.9.3 - 2026-08-22

- Adds a default +3 minimum primary-roll setting for Automatic Curio Buyer's Stamina Curios.
- Adds a default target of three qualifying owned Curios per operative and primary-stat type; after the target is filled, candidates must strictly improve the lowest Power in the current best-three set.
- Keeps higher-Power upgrades eligible until all three retained slots reach the same cap, while equal/lower duplicates are rejected before wallet lookup or purchase dispatch.
- Reuses Darktide's authoritative profile/gear snapshot and retains only bounded per-pass Power lists; no additional backend request, persistent item cache, or idle work is introduced.
- Explains the owned-Curio target in a panel-native hover tooltip whose widget data is released with the inventory view.
- Limits ownership materialization to selected operatives, reads Curio filters once per scan, and maintains each bounded best set with allocation-free insertion instead of repeated sorting.
- Completes a v2.9.0-v2.9.3 performance/lifetime pass: custom-tier modifier filtering no longer allocates per item or queries DMF enabled state per card, Curio offer filters are snapshotted once per pass, and unchanged Mod Options disabled-reason lists are reused.
- Confirms the new v2.9 English UI has complete Simplified Chinese coverage and standardizes the new custom-tier Stamina labels on `体力`.

## 2.9.2 - 2026-08-22

- Adds a live, directly editable colour preview that stays synchronized with the custom-tier preset and RGB sliders.
- Adds a standalone custom legendary tier for qualifying Transcendent melee weapons, ranged weapons, and all four Curio primary-stat types; Red Weapons At Home is not required.
- Defaults reproduce Red Weapons At Home 1.2.6: RGB `210/30/40`, weapon Power 500, maximum Curio primary rolls, and zero minimum Curio Power.
- Adds independent melee/ranged Power, base-stat-total, per-modifier, and high-stat-count filters plus per-type Curio roll and Power filters.
- Makes BetterInventory's criteria authoritative when Red Weapons At Home is also enabled, while restoring that mod's behavior whenever BetterInventory's feature is disabled.
- Uses bounded event-refreshed settings and shared colour tables without per-frame scans, per-item retained state, or account mutations.

## 2.9.1 - 2026-08-22

- Prevents numeric or malformed dynamic texture values from reaching Darktide's UI material loader during weapon changes, including the reported `Error loading material '128'` failure shape.
- Protects BetterInventory-transformed Inventory and Character Overview cards plus native `InventoryWeaponsView` cards without a global renderer hook or per-frame widget scan.
- Preserves valid native/third-party materials, render-target atlas data, and async icon ownership; invalid references fall back to the pass's native material and emit at most one warning per widget field.
- Rejects malformed blessing and Auto Crafter trait texture metadata before it reaches material parameters.

## 2.9.0 - 2026-08-21

- Gives the Better Inventory name in Mod Options an always-on per-character gradient from bright green `#AEEF69` to aqua-blue `#62EFD8`, distinct from Alf's warm yellow-to-magenta branding.
- Uses DMF's native rich-text color markup, remains UTF-8 safe, and does not require Alf's DMF Extensions.
- Revalidates the full runtime against the updated DMF options rewrite and Alf's DMF Extensions 2.0.4, including automated external constructor, setting-identity, visibility, persistence, and reset contract checks.
- Keeps DMF's retained Mod Options template synchronized when delayed operative discovery finishes, using weak template ownership and event-driven dependency refresh without adding an idle-frame poll.
- Prefers stable setting IDs over localized titles, avoids unchanged roster writes that dirty DMF settings, and deterministically reconciles dependency, animation, diagnostic, and preset/RGB state after bulk reset.

## 2.8.6 - 2026-08-21

- Defaults Automatic Curio Buyer's Operative Selection scanning, once-per-store-rotation throttle, and idle store-refresh rescan options to On while keeping the master purchasing toggle Off.
- Updates the English and Simplified Chinese tooltips to match the new defaults.
- Translates all 46 generated weapon and Curio image-layout labels that previously fell back to English in Simplified Chinese.

## 2.8.5 - 2026-08-21

- Preserves an explicitly selected Auto Crafter dump stat when changing weapon Mark, including weapons whose Marks use different internal IDs for the same displayed stat.
- Falls back to the new Mark's first valid stat only when the saved selection is automatic or unavailable, preventing a hidden reset to Damage and wrong-weapon crafting.
- Places Mark selection before Dump stat in the Auto Crafter Helper so the final Mark is chosen before its stat target.

## 2.8.4 - 2026-08-21

- Adds a Character Overview setting for long weapon blessing names with three modes: two-line wrapping, shrink-to-one-line, and the default one-line ellipsis.
- Keeps the new policy isolated to mirrored Character Overview weapons, leaving inventory, Hadron, Armoury, and GlobalStore blessing-name controls unchanged.
- Rebuilds an already-open Character Overview when the mode changes and disables the option when mirrored weapon details or blessing text are unavailable.

## 2.8.3 - 2026-08-21

- Defers equipped/favorite-priority re-sorting until `InventoryWeaponsView` finishes its native update, preventing an equip click from replacing the item-grid widget array while Darktide is still traversing it.
- Coalesces repeated same-frame re-sort requests and quarantines a throwing third-party sort hook to the affected view instead of repeating the error every frame.
- Binds equipment-persistence state to the loadout view's stable presentation character, so InstantCharacterChange-style swaps, delayed profile events, and late backend promise settlements cannot write into a stale character view.
- Confirms Automatic Discard and Automatic Curio Buyer remain Morningstar-only, while Auto Crafter remains gated by its live Brunt/context checks; none can start account mutations from a mission lobby or Psykanium weapon switch.

## 2.8.2 - 2026-08-18

- Completes and refreshes Simplified Chinese localization using lershu's community-provided translation, replacing 212 distinct stale or English values while retaining translated coverage for 34 newer settings introduced after the reference was prepared.

## 2.8.1 - 2026-08-18

- Replaces Auto Crafter's tall phase-cost blocks with compact one-line currency rows for current resources, generous and unlucky total-cost estimates, and the resources remaining after each estimate; negative balances are highlighted in red.
- Adds the previously omitted acquisition and perk/blessing replacement costs. Target searches use transparent 100,000/300,000-docket planning heuristics bounded by the configured acquisition cap, while replacement costs come from Darktide's live recipes.
- Reduces idle Auto Crafter overhead in Brunt's Armoury by separating responsive clipboard input from slower native-selection, pivot, runtime-context, and character reconciliation; stable staged queues now perform expensive checks twice per second instead of every frame or ten times per second.
- Stops Psych Ward's queue-removal preview coordinator as soon as the remaining weapon is observably selected, even when Darktide's deferred preview adapter returns a false-negative result, avoiding redundant retries after the card is gone.
- Cancels stale native trait discovery when a Games Lantern queue is staged, preventing an unrelated 45-second timeout or late callback from replacing the imported catalogue and failure status.
- Documents a bounded six-card Games Lantern multi-import proposal and its duplicate-input, lifecycle, authority, and queue-identity requirements without changing the proven single-build runtime behavior.

## 2.8.0 - 2026-08-18

- Shows Auto Crafter's top status overlay in Psych Ward's live Brunt view while retaining the exact-view, destroyed-view, and matchmaking safety gates.
- Converts Psych Ward context loss into a bounded queue stop: no new mutations are dispatched, late backend responses settle inertly, Games Lantern ownership is released, and a retry reselects and reconfigures the interrupted job.
- Makes Craft and Stop / Interrupt mutually exclusive across manual runs, imported queues, in-flight work, quarantine, and reconciliation, with immediate panel rebuilding when workflow activity changes.
- Coalesces repeated account-mutation warnings while an interrupted backend request settles, preventing Morningstar mastery initialization from producing a notification storm without weakening the overlap guard.
- Refreshes MyFavorites' live color cache when Auto Crafter assigns its selected group, so the crafted weapon uses the chosen icon color immediately and after restart.
- Adds a working bottom-right red X to each two-weapon Games Lantern queue card, including Psych Ward; removing either card recomputes authority and runs the remaining melee or ranged weapon as a valid one-weapon queue.

## 2.7.0 - 2026-08-18

- Colours secondary Curio lines by related perk category by default, with shared Health/Toughness primary colours and a shared Max Stamina colour for all stamina and efficiency perks.
- Adds customisable categories for enemy damage resistance, corruption resistance, ability regeneration, mission rewards, and revive speed. Enemy resistance defaults to pink, corruption shares Wound purple, mission rewards use a custom soft peach, and Revive Speed uses a neutral tone distinct from Toughness; untouched preview-build colours migrate once without overwriting custom RGB choices.
- Retains the previous single-colour mode and uses its colour as a fail-safe fallback for unknown future Curio perks; regression coverage enumerates every current Darktide Curio trait.

## 2.6.3 - 2026-08-18

- Detects an equipped compound shield before the weapon-inventory base view is initialized and keeps the complete view on Darktide's known-safe three-column geometry.
- Rechecks the fetched inventory before presentation so unequipped Slab Shields and current Arbites shield families receive the same protection; ordinary weapon inventories retain their configured four- or five-column layouts.
- Adds regression coverage for both early equipped-item and later fetched-layout guards after static card-preview substitution proved insufficient to prevent the engine stall.

## 2.6.2 - 2026-08-18

- Prevents the Slab Shield engine crash/long empty-grid stall by automatically limiting an affected weapon inventory to three columns when a compound shield is present; inventories without shields retain their configured four- or five-column layout.
- Covers all four current Ogryn and Arbites shield marks across the Slab Shield, power-maul shield, and shotpistol shield families while preserving Darktide's native icon and selected-item preview ownership.
- Contains draw-time modifier projection behind a per-card error boundary and negative cache so malformed or future expertise/template records fail once instead of retrying every rendered frame.

## 2.6.1 - 2026-08-18

- Fixes Ogryn Slab Shield inventory crashes and long empty-grid stalls by resolving card modifier identities directly from bounded item/template base-stat data instead of instantiating Darktide's full action-heavy `WeaponStats` calculator for every visible weapon.
- Audits all 142 shipped weapon templates (five modifiers each, 37 display identities, no missing or duplicate identities) and adds critical regression coverage for Slab Shield plus ordered sparse, malformed, and failed future-template records.

## 2.6.0 - 2026-08-17

- Allows Auto Crafter through Psych Ward's character-selection Brunt route only while its live vendor view remains valid, retaining matchmaking and unrelated-context guards.
- Promotes the closest valid weapon at acquisition-cap or wallet exhaustion when fallback is enabled, carries immutable stat-distance proof through Phase 3/4 and Games Lantern, and rejects drifted or forged completion results.
- Scopes Ordo-docket and maximum-purchase caps to target acquisition so a frozen weapon can continue below-20 mastery fodder purchases until real wallet or inventory limits; a Damage 60-to-80 target change is not itself a failure condition.
- Replaces the base-acquisition checkbox with Disabled, buy-first-and-proceed, and target-search modes (safely migrating existing saves), and adds an exact versus lower-or-equal dump-target selector while keeping five-stat profiles exact.

## 2.5.1 - 2026-08-17

- Reduces WKC's kill-count font from 20 px to 14 px and icon from 22 px to 16 px on Brunt's native two-column weapon cards, aligns the counter's lower-left edge with the weapon-name inset, reapplies the geometry after WKC style refreshes, and leaves other listing and weapon-detail profiles unchanged.

## 2.5.0 - 2026-08-17

- Adds default-off Health (21%) and Toughness (17%) Curio roll thresholds: each enabled threshold takes precedence over item level for its matching primary type, while enabled Wound and Stamina Curios continue to use the minimum item-level rule.
- Adds independent, default-off automatic-favorite settings for confirmed Automatic Curio Buyer purchases, Armoury Exchange purchases, Sire Melk Limited Time Acquisitions, and Sire Melk Mystery Acquisitions; GlobalStore purchases inherit the corresponding Armoury or Limited Time setting, including cross-character ownership, while Brunt's Armoury and Auto Crafter purchases remain isolated.
- Adds MyFavorites color selection directly below **Automatically favorite crafted weapon** when MyFavorites is installed, previews all five configured colors, and assigns successful crafted favorites to the selected color without protecting rejected Auto Crafter rolls.
- Preserves inventory-options scroll position across conditional-row rebuilds, restores the Auto Crafter **Active Queue** collapse control, and removes duplicate WKC listing counters from weapon-information stat rows while retaining the intended detail and inventory-card counters.

## 2.4.1 - 2026-08-17

- Adds responsive Weapon Kill Counter totals to three-column, single-column, Hadron, and Character Overview weapon cards, plus an off-by-default 1,000-kill visual test that never modifies WKC statistics.

## 2.4.0 - 2026-08-16

- Perfect rolls rank fifth stats 62 > 61 > 60.
- Auto Crafter was refactored into safer, fail-closed modules.
- Weapon actions fit 7 rows, then scroll with padding.
- Tests cover marks, mastery, stat IDs, timeouts and HUD cleanup.

## 2.3.2 - 2026-08-15

- Split Auto Crafter candidate/mastery policies, Phase 3/4 workflows, inventory and imported-queue workflows, and Darktide panel blueprints out of the two oversized controller/UI files without changing their public behavior.
- Added explicit fail-closed module composition so the core can be hosted independently of BetterInventory and Darktide-specific UI modules can remain optional.
- Kept workflow generations, account-operation serialization, authoritative reconciliation, and lifecycle cleanup under the existing controller while avoiding retention of transient installer service tables.
- Enforced the 100 KB module limit across every nested Auto Crafter runtime file and documented ownership, standalone host ports, performance rules, and lifecycle invariants.

## 2.3.1 - 2026-08-14

- Counted `80/80/80/80/61` and `80/80/80/80/62` weapons as perfect rolls when **Perfect-roll weapons at the top** is enabled.
- Ordered perfect-roll weapons by their fifth attribute, placing `62` ahead of `61` and `61` ahead of `60`, while preserving the higher equipped and favorite priorities.

## 2.2.5 - 2026-08-13

- Removed the redundant runtime duplicate-setting scan from Mod Options, preventing post-processed settings from other mods being reported as BetterInventory errors. DMF startup and release verification still validate BetterInventory's source schema.

## 2.2.4 - 2026-08-13

- Fixed Alf's DMF Extensions render-time ID reconstruction being mistaken for source-schema duplicates by validating DMF's canonical per-mod settings data instead of the post-processed shared render tree.

## 2.2.3 - 2026-08-13

- Fixed foreign setting IDs from DMF's shared options template being misreported as duplicate BetterInventory settings; diagnostics now inspect only BetterInventory's category and list each genuine duplicate once.

## 2.2.2 - 2026-08-13

- Added a separate **Newly acquired item highlight** subsection at the bottom of **Card content**.
- Replaced the hard-to-see native corner dot with a green Pulsing animated dashed border at width 2 by default; Native dot only, Soft glow, Animated dashed border, and Solid border modes remain selectable.
- Added independent intensity/width controls plus shared colour presets and RGB sliders for newly acquired item highlights.
- Added configurable acknowledgement: selecting a new item clears its marker by default, while Hover mode clears it as soon as the card is hovered; controller focus also acknowledges in Hover mode.
- Reused Darktide's authoritative persisted new-item state and native removal callback, covering mission rewards, Brunt purchases, and Hadron upgrades without a second acquisition database.
- Kept drawing bounded and allocation-free during normal frames: one pass checks acknowledgement, native GPU materials animate dashes, and optional callback failures are contained.
- Added **Pulsing animated dashed border** to newly acquired and equipped item highlights. It fades from 15% to 100% opacity and back over a slow four-second cycle while retaining the existing dashed-width and colour controls.
- Used Darktide's global UI clock for synchronized pulsing, with no retained per-card timer state or per-frame allocation; new-item acknowledgement remains once-only on the first pass.
- Fixed live highlight-mode changes so only the applicable glow-intensity or border-width slider remains enabled without reopening the options menu, using one event-driven refresh per dropdown change with no per-frame polling.
- Tuned the equipped-item default to a gold Animated dashed border at width 2 while preserving existing saved choices.

## 2.2.1 - 2026-08-13

- Replaced the equipped-card highlight checkbox with Off, Soft glow, Animated dashed border, and Solid border modes while preserving existing enabled/disabled choices.
- Added shared colour presets and RGB sliders for every equipped-card highlight mode; editing any channel selects Custom colour automatically.
- Added mode-aware defaults: white for Soft glow and the Auto Crafter terminal gold for both border modes.
- Defaulted equipped cards to a gold Animated dashed border at width 3; legacy enabled checkboxes migrate to this mode while disabled checkboxes remain Off.
- Grouped all controls in a final **Equipped item highlight** subsection at the bottom of **Card content**.
- Added a 0-100% Soft glow intensity slider plus independent 1-5 width sliders for Animated dashed border and Solid border; only the control for the selected mode remains active.
- Used Darktide's native GPU-animated dashed-frame material with no Lua timer, retained animation state, or per-frame allocation.
- Bounded thicker borders to five native frame layers and replace owned layers on blueprint recomposition so repeated integrations cannot accumulate highlight passes.

## 2.2.0 - 2026-08-13

- Added independent weapon and Curio image X/Y/width/height percentage controls for Character Overview, Inventory/Hadron, Armoury Exchange, and GlobalStore.
- Added separate single-column and 2-5-column image profiles with resolution-independent card-relative scaling and zero-impact defaults.
- Replaced repeated column-profile subsections with one dropdown-driven four-slider editor while preserving five independent saved layouts per view.
- Defaulted profile editors to 3-column mode and added tuned Armoury/GlobalStore image geometry for weapons and Curios without overwriting saved settings.
- Added tuned 3-column weapon and Curio image defaults for Inventory and Hadron while preserving existing saved profiles.

## 2.1.6 - 2026-08-12

- Enabled the single-line weapon-name policy by default, with bounded font reduction, mark-preserving truncation, and strict three-column overflow protection for long standard and customized names.

## 2.1.5 - 2026-08-12

- Added optional exact five-stat Auto Crafter targets with contextual two-column controls for every selected weapon stat.
- Enforced 60-80 per-stat bounds and a hard 380 total; invalid totals are highlighted and cannot dispatch account mutations.
- Applied exact custom allocations to Brunt purchases, family-equivalent inventory resume, mastery reconciliation, and final verification.
- Games Lantern imports now preserve exact five-stat profiles; staged queue cards can be selected and edited without changing melee-first execution order.
- Closest-fallback selection now minimizes the summed absolute difference across all five requested stats, rejects incomplete profiles, and keeps the earliest equal-distance roll.
- Games Lantern queue-card selection now follows the matching melee/ranged weapon in Brunt while preserving execution order; Clear Queue restores the pre-import selection when available.
- Filtered non-displayable weapon-family prototypes and malformed localization records out of the Marks catalogue, preventing phantom `<unlocalized>` rows while preserving real marks.

## 2.1.4 - 2026-08-12

- Automatically reduce long Character Overview Curio title font sizes until titles fit within their configured two-line area.
- Removed obsolete planned/phase labels from Auto Crafter sections and experimental labels from the two Automatic Curio Buyer scheduling options.

## 2.1.3 - 2026-08-11

- Fixed Games Lantern UUID-to-slug HTTP 302 imports on Wine/Proton.
- Bounded redirects to three HTTPS hops and reject final URLs outside the original Games Lantern build UUID.
- Improved transport failure diagnostics with request generation, HTTP status, response size, and content type.

## 2.1.2 - 2026-08-11

- Released closed inventory, Character Overview, vendor, Brunt, Hadron, popup, panel, grid, and persistence references through idempotent exit/destroy paths.
- Added repeated open/close lifecycle coverage while preserving post-draw/update CPU ownership fixes.

## 2.1.0 - 2026-08-11

- Began research into importing Games Lantern build weapon targets into Auto Crafter Helper.

## 2.0.3 - 2026-08-10

- Prevented Auto Crafter from overlapping native, manual, or third-party account mutations.
- Deferred Automatic Discard and Curio Buyer passes until Auto Crafter releases ownership.
- Added critical regression coverage for purchases, upgrades, mastery, favorites, and discards.

## 2.0.2 - 2026-08-10

- Fixed Auto Crafter losing purchased weapons when inventories exceeded 1,024 records.
- Added bounded post-purchase visibility reconciliation without repeating purchase requests.
- Added large-inventory, malformed-record, delayed-visibility and interruption regression coverage.
- Quarantined timed-out/ambiguous mutations until their original promises settle, preventing overlapping retries and silent continuation after character or context changes.
- Added one shared account-operation gate across Auto Crafter, discard and Automatic Curio Buyer workflows.
- Deferred scheduled automatic discard and Curio purchases until Auto Crafter fully releases account-operation ownership.
- Guarded native/manual purchases, crafting, mastery, deletion and favorite changes: manual actions stop Auto Crafter between requests and fail closed while a request is unresolved.
- Hardened inventory reuse with exact-mark identity, equipped-item exclusion, deterministic selection and live minimum-material preflight.
- Added bounded read timeouts, frame-update crash containment, and integration coverage for resource exhaustion, full inventory, network stalls and loading transitions.

## 2.0.1 - 2026-08-09

- Added optional Character Overview dump-stat-only weapon display.
- Added horizontal offset, font scale, colour preset and RGB controls.
- Centered dump-stat labels and fixed live enable/disable states.

## 2.0.0 - Unreleased

### Fixed / Added

- Fixed Armoury Exchange/GlobalStore card construction crashing after the layout split because independently evaluated card modules could call an unset `columns_provider`. Column policy is now owned directly by the shared content domain, and customization-provider wiring is forwarded to every independently loaded layout collaborator.
- Fixed Automatic Curio Buyer showing the same successful Operative Selection purchase report again in white during the transition to the Morningstar. Dispatch status is persisted with each report so module/VM recreation cannot lose the acknowledgement, while failed notification dispatches remain eligible for Morningstar fallback.
- P0 hotfix `665801b`: prevent Character Overview composition probes from reading absent optional `window`/`canvas` scenegraph nodes through Darktide strict tables. This removes the reported `table.lua:1204` crash when opening a melee weapon card and adds a strict-scenegraph regression test.
- B42/B43 remediation: production-facing harnesses now execute the real extracted Character Overview, feature, and Curio domain modules. Automatic Curio scan continuations carry an account/context/read-generation snapshot, and mixed or missing multi-character store boundaries wait without evaluating or purchasing offers.
- B44-B46 remediation: settings metadata/localization audits are authoritative; the verifier now attributes failures to one named case, gates critical async/destructive outcomes, and rejects unassigned runtime modules; composition invalidation moved into its own production-loaded module and the unused Character Overview config-model attachment was removed.
- B48 first architecture slice: ItemSorting integration state and native-option assembly now live behind a dedicated production-loaded adapter; remaining panel, optional-integration, and discard extraction is tracked as B49.
- B50/B51: owner live testing showed that rebuilding only one empty/equipped Curio widget was incomplete. The replacement fix triggers Darktide's native complete individual-layout rebuild on a Curio presence/type mismatch, restoring coupled registrations, navigation, callbacks, and icon lifecycle in both directions. Owner testing confirms the reported empty-slot→equipped regression is fixed in-game.
- B52/B53: manual discard ownership now survives popup removal until native deletion settles; equipment persistence retries now fail closed and retry as one unit when an Items call throws or returns an invalid promise.
- B54: every Python assertion must map to exactly one named risk case. The suite now passes 14 tests, 45 cases, and 12 critical async/destructive outcome gates.
- Finalized the B40/B41 release-candidate handoff with a repeatable live stress/compatibility matrix, deterministic release fingerprint, and explicit documentation that live-engine validation remains the final release blocker.
- Fixed Automatic Curio Buyer consuming a predicted new rotation while Darktide's backend still returned the expired storefront. Rotation-triggered passes now require storefront boundary advancement and poll stale responses as a nonterminal wait without evaluating offers, showing a false failure, or suppressing the real refresh pass. A one-time ledger migration invalidates potentially poisoned pre-hotfix boundaries while preserving pending reports and account metadata.
- Hardened weapon and Curio equip persistence across rapid Character Overview exits. BetterInventory observes Darktide's native request, retries only confirmed idempotent failures with account/character guards, preserves uncommitted Y previews from delayed authoritative-X events when reopening the child inventory, and refreshes the overview after confirmed persistence.
- Fixed DMF customization-save handling: normal non-throwing no-return saves are treated as delegated instead of retried forever, while unavailable/throwing/rejected paths use bounded attempts. Manual discard now retains the shared destructive-operation lock until the native deletion promise settles, and same-gear Character Overview revisions invalidate stale detailed-card content.
- Added repository-only clean-checkout verification plus optional explicit DMF/Darktide compatibility paths. Added opt-in sampled hot-path diagnostics for UI counters, async read age, active promises, and Lua memory; diagnostics remain disabled by default.
- Reduced idle MyFavorites marker scans and panel geometry writes with dirty-generation invalidation, bounded compatibility probes, and weak-key lifecycle ownership.
- Added scoped ViewSession teardown and a generation-owned destructive-operation arbiter for discard popup/backend settlement lifecycles.
- Replaced the single pending Automatic Curio report with a bounded, deduplicated, account-scoped queue delivered oldest-first.
- Added typed guarded capability outcomes for optional integrations and conservative settings-registry refresh fallback when lookup or invocation fails.
- Extracted Character Overview item models and complete derived-content reset policy, explicit feature/Curio domain adapters, and auditable metadata for all active settings.
- Added deterministic runtime bundle manifests with source hashes and a documented DMF-safe deferral for authoring-file splitting.
- Behavior verification now reports named risk cases, checks AST-discovered local module references, and enforces risk-weighted coverage thresholds for behavior-bearing runtime modules.
- Bumped active release metadata to 2.0.0 and added the full-project audit, prioritized findings, phased remediation plan, and release gates in `docs/v2.0.0-full-project-audit.md`.
- Added bounded account-scoped Automatic Curio Buyer report history for Operative Selection, delivered oldest-first once on the matching account's next Morningstar readiness.
- Release packaging now removes unresolved temporary build archives after verification failures.
- Fixed Curio rarity colour strips on native/hybrid card lifecycles while preserving per-item custom background colours.
- Added the default-off **Use native Curio overlay** option for detailed Character Overview cards. It restores Darktide's ornate frame and portrait geometry while retaining BetterInventory's title and stat lines. See `docs/v1.9.4-curio-card-visuals-plan.md` for validation details.
- Corrected native-overlay Curio coordinate handling: the centered title now uses its width for the 19 px inset and an additive 1 px left shift, the favorite/checkmark marker stays below the full title band after runtime synchronization, and bottom-aligned item levels move higher with the correct negative Y delta.
- Fixed reused Character Overview cards retaining the previously equipped weapon/Curio background or the previous Curio's fitted secondary-stat rows after returning from equipment selection.
- Fixed manual discard transactions remaining locked when Darktide removes their confirmation popup without invoking an option callback; popup IDs are now reconciled and lifecycle cleanup is token-aware.
- Fixed sort comparators remaining wrapped after disable or hot reload; GlobalStore/vendor views without an optional sorting panel are now tracked, restored, and rebound safely.
- Fixed Automatic Discard releasing shared workflow ownership when canceled or disabled during an in-flight backend deletion; Curio Buyer and manual discard remain blocked until settlement.
- Reduced idle UI allocation churn by preserving fixed update return contracts and limiting MyFavorites marker synchronization to active marked grids and changed offsets.
- Fixed disabling BetterInventory with an open inventory/vendor view leaving controller focus ownership or Armoury input-legend actions attached to the live native view.
- Added explicit read-request ownership metrics and cancellation for Automatic Discard; Curio Buyer reports active and oldest read-only request state while purchase POSTs remain non-cancelable.
- Made customization persistence outcomes explicit: confirmed saves clear dirty state, thrown failures remain retryable as errors, and DMF-swallowed failures remain marked unknown instead of being reported durable.
- Added comparator antisymmetry coverage so malformed equipped/favorite compatibility calls degrade to ordinary priority without destabilizing native sorting.
- Extracted a small guarded capability-contract adapter used by sorting compatibility calls, establishing a behavior-neutral seam for future integration/domain extraction.
- Added a recursive active-settings registry with duplicate-ID diagnostics and declarative dependency-refresh routing, including generated character-slot settings.
- Added timeout-bounded test discovery, machine-readable JSON results, GitHub Actions verification, and module-by-module Lua line coverage reporting.
- Replaced representative implementation-text safety checks with Lua AST validation for forbidden direct class assignments, unsupported vendor requires, and render-resource ownership.
- Added focused user/architecture documentation and a reproducible settings/localization manifest with drift verification.
- Cached Character Overview Curio title/stat normalization by raw source identity so unchanged frames avoid repeated string allocations.
- Added deterministic failed-package cleanup coverage that verifies the outer packager `finally` removes temporary build archives before destination replacement.

## 1.9.3 - 2026-08-07

### Implemented

- Added optional Operative Selection scanning, default-on account-scoped Armoury rotation throttling, backend-boundary timing, and optional idle refresh rescans for the Automatic Curio Buyer. See `docs/v1.9.3-automatic-curio-buyer-plan.md` for the implementation handoff and in-game validation matrix.

## 1.9.2 - 2026-08-06

### Fixed

- Fixed Change Name silently doing nothing when Darktide's global popup handler was created before BetterInventory added its text field.
- Repair the live popup scenegraph when necessary and resolve its active text widget when opening or closing the name editor.
- Hardened failed persistence writes, Name It map reads, editor shutdown, and repeated input-legend rebuilds; expanded lifecycle regression coverage and maintenance documentation.

## 1.9.1 - 2026-08-06

### Fixed

- Added RT controller focus switching and directional navigation to BetterInventory's Armoury Exchange and GlobalStore sorting panels, including a matching input-legend entry.

## 1.9.0 - 2026-08-06

### Added

- Added controller navigation for the scalable inventory-options widget, with RT switching focus between the item grid and widget, directional navigation between rows and controls, and the normal confirm action activating the selected option.
- Added a collapsible Darktide Native Sorting section to the discard-mode widget, placed after ItemSorting when that integration is active.

### Fixed

- Positioned the scalable options widget directly below and left-aligned with Darktide's native discard-filter window, preventing overlap with item information and the Discard Items button across resolutions.
- Fixed controller right-navigation in multi-column melee and ranged inventories so it selects the next item in the current row before transferring focus to Darktide's Marks/Cosmetics/Inspect options at the row edge.
- Moved Background Color's default controller binding from R3 to LT so it no longer conflicts with Darktide's native Discard Items action, including migration of the previous default binding.
- Kept controller handling action-based and device-agnostic for Xbox, PlayStation and custom controllers mapped through Darktide's normal navigation inputs.
- Consolidated inventory update handling into one DMF hook so Ctrl+Shift+R hot reload no longer warns about rehooking `InventoryWeaponsView.update` with a different hook type.

## 1.8.0 - 2026-08-06

### Added

- Added a default-on Lantern of the Omnissiah integration that hosts Lantern's weapon recommendation window as the top section of BetterInventory's scalable inventory-options panel and suppresses the duplicate floating panel while active.
- Added a default-on option that keeps Lantern's Recommended Curios panel in its native standalone placement instead of hosting it inside BetterInventory's panel.
- Added automatic ItemSorting integration to the melee, ranged, Curio, Armoury Exchange and GlobalStore sorting panels.
- Added a collapsible `ItemSorting mod` section with its complete custom method set, including Family + Mark and both Base Rating directions, while preserving every vanilla-style method under `Darktide Native Sorting`.
- Kept ItemSorting's comparator ownership, ordering and callbacks intact without changing its saved Mod Options, and kept the expanded store panels bounded and scrollable.

### Fixed

- Moved the equipped marker lower on Character Overview cards so it no longer collides with Lantern's recommendation icon.
- Made the Character Overview marker offset follow Lantern's live enabled/recommendations state, and restore each card's original placement when inactive.
- Hid hosted Lantern recommendations during item comparison and discard management, and released stale hosted content when Lantern is disabled at runtime.

## 1.7.4 - 2026-08-06

### Added

- Added a default-on option to show or hide the complete inventory options widget without changing its saved sorting or item-management settings.
- Added signed inventory and GlobalStore width stress controls for validating responsive cards and sibling-panel positioning.

### Fixed

- Anchored the inventory options widget to the live weapon-information right edge and native button-section bottom edge across centered ultrawide workspaces.

## 1.7.3 - 2026-08-06

### Added

- Added a default-off Armoury geometry stress test with a configurable 10-100% store-width increase and proportionally resized equipment cards.

### Fixed

- Centered the combined Acquire and Quick Level Mastery Sacrifice actions on the rendered weapon-information panel, independent of the store-grid width.
- Anchored the Armoury Sorting panel to the weapon-information panel and kept it below the Ordo Dockets frame with consistent padding.
- Corrected the weapon-information scenegraph API used by the Quick Level Mastery compatibility path.

## 1.7.2 - 2026-08-05

### Added

- Added Character Overview weapon and Curio cards with configurable Curio title modes and text scaling.
- Added Visible Equipment, MyFavorites, Name It and standalone **Custom Item Names and Colors** integrations.
- Added GlobalStore Multi-Operative Supply cards and sorting controls.
- Added supported-vendor single-column mirrors for Entreat Hadron and Requisition Weapons & Curios.

### Improved

- Stabilized DMF options cardinality for Alf's DMF Extensions and fixed operative-slot discovery across cold starts.
- Added Armoury sorting, store-card footer layout, native sorting controls and safe two-to-three-column vendor limits.
- Hardened discard revalidation, Automatic Curio Buyer character targeting, wallet selection and transaction sequencing.

### Fixed

- Release packaging now discovers every runtime Lua module and independently verifies the complete archive, including `BetterInventory_item_customization.lua`.

## 1.3.0 - 2026-08-04

### Added

- Added individual saved-character targeting to the Automatic Curio Buyer, with safe fallback to class targeting when character data is unavailable.
- Added built-in maximum-potential weapon modifier stats without requiring Quick Look Card: all five modifiers in single-column mode and the lowest modifier in grid mode.
- Added a dedicated **Single-column layout** options section with controls for weapon-name font size and blessing tier-symbol placement.
- Added single-column modifier controls for font size and horizontal and vertical positioning.

### Improved

- Curio Buyer notifications now identify the character receiving each purchase, and purchases use that character's wallet.
- Reused and normalized Quick Look Card passes when that mod is installed, avoiding duplicate weapon modifier displays.
- Improved fitting of long blessing names on weapon cards.
- Refined Curio Buyer labels and character-selection behavior.

### Fixed

- Normalized Curio primary-stat roll values across localized and rich-text descriptions so valid Health, Toughness, Stamina, and Wound rolls are evaluated consistently.
- Kept Curio Buyer character selections valid after settings reloads and hot reloads.

## 1.2.0 - 2026-08-04

### Added

- Added the Automatic Curio Buyer: cross-character scans for Curios meeting configurable criteria and automatic purchase of desirable Curios.
- Added complete Simplified Chinese (`zh-cn`) localization.

### Improved

- Improved Enhanced Descriptions mod integration.
