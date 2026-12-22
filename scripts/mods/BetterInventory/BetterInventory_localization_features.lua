local localization = {
	sort_options_visibility_group = { en = "Visible sorting choices", ["zh-cn"] = "显示的排序选项" },
	sort_options_visibility_tooltip = {
		en = "All choices are on by default. Turn off choices to hide them from sorting panels and skip them with the equipment sort button. Reopen the item view to update the active sort. If every choice is off, Name A-Z remains available (or the first choice if absent). Unknown third-party choices remain visible. ItemSorting choices require that mod.",
		["zh-cn"] = "所有选项默认开启。关闭选项可在排序面板中隐藏它们，并在装备排序按钮中跳过。重新打开物品界面以更新当前排序。若所有选项均关闭，仍保留“名称 A-Z”（若不存在则保留第一个选项）。未知的第三方选项保持可见。ItemSorting 选项需要该模组。",
	},
	sort_option_level_desc = { en = "Power: highest to lowest", ["zh-cn"] = "强度：从高到低" },
	sort_option_level_asc = { en = "Power: lowest to highest", ["zh-cn"] = "强度：从低到高" },
	sort_option_rarity_desc = { en = "Rarity: highest to lowest", ["zh-cn"] = "稀有度：从高到低" },
	sort_option_rarity_asc = { en = "Rarity: lowest to highest", ["zh-cn"] = "稀有度：从低到高" },
	sort_option_name_asc = { en = "Name: A-Z", ["zh-cn"] = "名称：A-Z" },
	sort_option_name_desc = { en = "Name: Z-A", ["zh-cn"] = "名称：Z-A" },
	sort_option_price_asc = { en = "Price: lowest to highest", ["zh-cn"] = "价格：从低到高" },
	sort_option_price_desc = { en = "Price: highest to lowest", ["zh-cn"] = "价格：从高到低" },
	sort_option_category = { en = "ItemSorting: category", ["zh-cn"] = "ItemSorting：类别" },
	sort_option_category_mark = { en = "ItemSorting: category and mark", ["zh-cn"] = "ItemSorting：类别和型号" },
	sort_option_base_level_desc = { en = "ItemSorting: base rating, highest to lowest", ["zh-cn"] = "ItemSorting：基础评级，从高到低" },
	sort_option_base_level_asc = { en = "ItemSorting: base rating, lowest to highest", ["zh-cn"] = "ItemSorting：基础评级，从低到高" },
	inventory_search_group = {
		en = "Equipment Text Search",
	},
	enable_inventory_search = {
		en = "Enable Equipment Text Search",
	},
	enable_inventory_search_tooltip = {
		en = "Adds a bounded, live equipment search field to weapon and Curio inventory, Hadron, Armoury Exchange, GlobalStore, and Melk item views. Disabling this hides the field, clears its session state, and removes all search filtering and ranking. Cosmetics are not changed.",
	},
	enable_inventory_search_brunt = {
		en = "Enable search in Brunt's Armoury",
	},
	enable_inventory_search_brunt_tooltip = {
		en = "Off by default. Adds Equipment Text Search to Brunt's Armoury. Reopen Brunt's Armoury after changing this setting. Search reorders the existing weapon-family buttons without rebuilding them.",
	},
	enable_inventory_search_melk = {
		en = "Enable search in Sire Melk's Requisitorium",
	},
	enable_inventory_search_melk_tooltip = {
		en = "Adds Equipment Text Search to Limited Time Acquisitions and GlobalStore Multi-Operative Supply. Reopen the affected Melk view after changing this setting.",
	},
	inventory_search_non_match_behavior = {
		en = "Unmatched item behavior",
	},
	inventory_search_non_match_behavior_tooltip = {
		en = "Unchanged promotes matches while keeping unmatched cards fully visible. Dim promotes matches and fades unmatched cards. Hide removes unmatched cards. Every mode preserves Darktide's native tab and eligibility filters.",
	},
	inventory_search_non_match_unchanged = {
		en = "Unchanged",
	},
	inventory_search_non_match_dim = {
		en = "Dim",
	},
	inventory_search_non_match_hide = {
		en = "Hide",
	},
	inventory_search_remember_query = {
		en = "Remember searches during this game session",
	},
	inventory_search_remember_query_tooltip = {
		en = "Off by default. When enabled, only the bounded text query is remembered for this character and view family until a character change, mod reload, game exit, or mod disable.",
	},
	inventory_search_focus_keybind = {
		en = "Search focus keybind",
	},
	inventory_search_focus_keybind_tooltip = {
		en = "Optional. Off avoids conflicts by default. Choose an action to focus the current view's search field; Escape defocuses it before the next Escape can close the view.",
	},
	inventory_search_spacing_group = {
		en = "Search field spacing",
	},
	inventory_search_inventory_top_padding = {
		en = "Inventory: top padding",
	},
	inventory_search_inventory_bottom_padding = {
		en = "Inventory: bottom padding",
	},
	inventory_search_armoury_top_padding = {
		en = "Armoury: top padding",
	},
	inventory_search_armoury_bottom_padding = {
		en = "Armoury: bottom padding",
	},
	inventory_search_hadron_top_padding = {
		en = "Hadron: top padding",
	},
	inventory_search_hadron_bottom_padding = {
		en = "Hadron: bottom padding",
	},
	inventory_search_melk_limited_top_padding = {
		en = "Melk Limited Time: top padding",
	},
	inventory_search_melk_limited_bottom_padding = {
		en = "Melk Limited Time: bottom padding",
	},
	inventory_search_melk_multi_top_padding = {
		en = "Melk Multi-Operative: top padding",
	},
	inventory_search_melk_multi_bottom_padding = {
		en = "Melk Multi-Operative: bottom padding",
	},
	inventory_search_spacing_reopen_tooltip = {
		en = "Pixel spacing for the Equipment Text Search field. Top padding controls header-to-field clearance; bottom padding controls the reserved field-to-card space. Reopen the affected item view after changing this value.",
	},
	inventory_search_placeholder = {
		en = "Search: sword & uncanny & flak",
	},
	inventory_search_curio_placeholder = {
		en = "Search: toughness & health & revive",
	},
	inventory_options_controller_focus_keybind = {
		en = "Items / widget focus keybind",
	},
	inventory_options_controller_focus_keybind_tooltip = {
		en = "Switches controller focus between the inventory item grid and BetterInventory's options widget. RT is unused by Darktide's native melee, ranged and Curio inventory controls.",
	},
	inventory_options_controller_focus_keybind_rt = {
		en = "[D / RT]",
	},
	item_sorting_mod_header = {
		en = "ItemSorting mod",
	},
	inventory_manual_discard_management_inventory_label = {
		en = "Manual Item Discard Management",
	},
	inventory_automated_discard_management_inventory_label = {
		en = "Automated Item Discard Management",
	},
	experimental_quick_discard_group = {
		en = "Manual/Automated Item Discard Management",
	},
	quick_discard_mode = {
		en = "Discard mode",
	},
	quick_discard_mode_tooltip = {
		en = "Manual only discards when you press the inventory button and confirm. Automated performs one protected cleanup pass after each Morningstar entry, following a five-second readiness delay. The manual button remains available in either mode.",
	},
	quick_discard_mode_manual = {
		en = "Manual",
	},
	quick_discard_mode_automatic = {
		en = "Automated",
	},
	quick_discard_skip_automatic_confirmation = {
		en = "Skip confirmation prompts",
	},
	quick_discard_skip_automatic_confirmation_tooltip = {
		en = "Automated mode only. When enabled, the once-per-Morningstar cleanup permanently discards all currently eligible items without asking first. The manual inventory button always retains its confirmation.",
	},
	quick_discard_rarity = {
		en = "Discard rarity threshold",
	},
	quick_discard_rarity_tooltip = {
		en = "Only items at this rarity or below are considered. The compact selector in the inventory cycles through the same saved value.",
	},
	quick_discard_rarity_1 = {
		en = "Profane",
	},
	quick_discard_rarity_2 = {
		en = "Redeemed",
	},
	quick_discard_rarity_3 = {
		en = "Anointed",
	},
	quick_discard_rarity_4 = {
		en = "Exalted",
	},
	quick_discard_rarity_5 = {
		en = "Transcendent",
	},
	quick_discard_max_item_level = {
		en = "Maximum item level to discard",
	},
	quick_discard_max_item_level_tooltip = {
		en = "Items above this displayed item level are protected even when their rarity matches. Set this conservatively while testing the feature.",
	},
	quick_discard_protect_above_equipped_level = {
		en = "Do not discard higher item level than equipped",
	},
	quick_discard_protect_above_equipped_level_tooltip = {
		en = "Protects an item when its displayed item level exceeds the highest equipped item of the same category across the active and every saved loadout. Melee weapons, ranged weapons and Curios are compared separately.",
	},
	quick_discard_include_melee = {
		en = "Allow melee weapons",
	},
	quick_discard_include_ranged = {
		en = "Allow ranged weapons",
	},
	quick_discard_include_curios = {
		en = "Allow Curios",
	},
	quick_discard_protect_perfect_weapons = {
		en = "Do not discard perfect-roll weapons",
	},
	quick_discard_protect_perfect_weapons_tooltip = {
		en = "Protects weapons that already have, or Darktide's maximum-expertise preview predicts will have, four displayed attributes at 80 plus one at 60 or higher. A completed raw 380 allocation can display 381 or 382 because each attribute is rounded independently.",
	},
	quick_discard_protect_health_roll_curios = {
		en = "Only keep Curios of this minimum Health roll or higher",
	},
	quick_discard_protect_health_roll_curios_tooltip = {
		en = "For Health Curios, this threshold takes precedence over minimum item level: rolls below it remain eligible for discard even when their item level would otherwise be protected. Disabled by default.",
	},
	quick_discard_curio_health_roll = {
		en = "Minimum Health roll to keep (%%)",
	},
	quick_discard_curio_health_roll_tooltip = {
		en = "Health Curios at or above this primary-roll value are protected. The comparison is inclusive. The default is 21%%.",
	},
	quick_discard_protect_toughness_roll_curios = {
		en = "Only keep Curios of this minimum Toughness roll or higher",
	},
	quick_discard_protect_toughness_roll_curios_tooltip = {
		en = "For Toughness Curios, this threshold takes precedence over minimum item level: rolls below it remain eligible for discard even when their item level would otherwise be protected. Disabled by default.",
	},
	quick_discard_curio_toughness_roll = {
		en = "Minimum Toughness roll to keep (%%)",
	},
	quick_discard_curio_toughness_roll_tooltip = {
		en = "Toughness Curios at or above this primary-roll value are protected. The comparison is inclusive. The default is 17%%.",
	},
	quick_discard_protect_high_level_curios = {
		en = "Keep curios of a minimum item level",
	},
	quick_discard_protect_high_level_curios_tooltip = {
		en = "Protects enabled Curio types at or above the configured minimum item level, regardless of rarity. Enabled Health and Toughness roll thresholds take precedence for their matching primary type; Wound and Stamina Curios continue to use this item-level rule.",
	},
	quick_discard_curio_protection_level = {
		en = "Minimum item level to keep curios",
	},
	quick_discard_curio_protection_level_tooltip = {
		en = "Curios at or above this displayed item level are protected when their primary blessing type is enabled below, except Health or Toughness Curios governed by an enabled primary-roll threshold. This setting is available only while minimum-item-level Curio protection is enabled. The default is 410.",
	},
	quick_discard_keep_health_curios = {
		en = "Keep Health Curios",
	},
	quick_discard_keep_toughness_curios = {
		en = "Keep Toughness Curios",
	},
	quick_discard_keep_wound_curios = {
		en = "Keep Wound Curios",
	},
	quick_discard_keep_stamina_curios = {
		en = "Keep Stamina Curios",
	},
	quick_discard_keep_curio_type_tooltip = {
		en = "Selects the Curio primary blessing types eligible for protection. An enabled Health or Toughness roll threshold takes precedence for its matching type; Wound and Stamina Curios use item level. All types default to enabled; unknown future types fail safe when a roll criterion is active.",
	},
	quick_discard_show_type_breakdown = {
		en = "Show equipment-type counts in confirmation",
	},
	quick_discard_show_type_breakdown_tooltip = {
		en = "Adds melee weapon, ranged weapon and Curio counts to each rarity line in the quick-discard confirmation. This presentation option is available only in mod options and is enabled by default.",
	},
	quick_discard_show_summary_notification = {
		en = "Show automated discard notification",
	},
	quick_discard_show_summary_notification_tooltip = {
		en = "Shows a native notification after the backend confirms an automated discard, with discarded item counts colored by rarity. Manual discard completion remains owned by Darktide's native inventory flow.",
	},
	quick_discard_disable_no_eligible_notification = {
		en = "Disable notification when no eligible discard items are found",
	},
	quick_discard_disable_no_eligible_notification_tooltip = {
		en = "Suppresses the Morningstar automatic-discard notification when no items match the current filters. Successful discard notifications are unaffected.",
	},
	automatic_curio_buyer_group = {
		en = "Automatic Curio Buyer",
	},
	automatic_curio_scan_operative_selection = {
		en = "Scan and purchase from Operative Selection",
	},
	automatic_curio_scan_operative_selection_tooltip = {
		en = "Allows the Automatic Curio Buyer to run while the Operative Selection screen is open. Enabled by default when Automatic Curio Buyer is enabled. It still respects the store-rotation throttle and never waits for a selected Morningstar player.",
	},
	automatic_curio_once_per_store_rotation = {
		en = "Scan at most once per store rotation",
	},
	automatic_curio_once_per_store_rotation_tooltip = {
		en = "When enabled, Morningstar and Operative Selection share one account-scoped Armoury rotation gate. A scan at 17:06 permits the next scan after the store reset at 18:00; this is not a rolling 60-minute timer. Curio Buyer settings changed after a scan therefore apply from the next reset. To apply them sooner, turn this off and re-enter the Morningstar or Operative Selection. Enabled by default.",
	},
	automatic_curio_rescan_on_store_refresh = {
		en = "Rescan when store refreshes while idle",
	},
	automatic_curio_rescan_on_store_refresh_tooltip = {
		en = "When enabled, performs one additional pass after the next Armoury store reset if you remain in an eligible screen. A scan just before reset can therefore be followed by another scan just after reset. Enabled by default.",
	},
	automatic_curio_consecrate_transcendent = { en = "Consecrate bought Curios to Transcendent" },
	automatic_curio_consecrate_transcendent_tooltip = { en = "Spend crafting materials to automatically consecrate Curios purchased by Automatic Curio Buyer to Transcendent, one at a time. Enabled by default; requires Curio Buyer enabled. Confirmed purchases are saved and resume in the Morningstar or operative selection. Pauses when materials are insufficient or you leave these contexts. Uncertain interrupted upgrades are checked, never blindly repeated." },
	automatic_curio_consecrate_materials = { en = "Curio consecration paused: insufficient crafting materials. Pending Curios will be checked again automatically." },
	automatic_curio_consecrate_uncertain = { en = "An interrupted Curio upgrade is still unconfirmed. Automatic retry is blocked until its rarity advances; check the Curio at Hadron." },
	automatic_curio_consecrate_failed = { en = "Curio consecration paused after a backend or persistence error. Pending work is retained for reconciliation." },
	automatic_curio_favorite_purchased_curios = {
		en = "Automatically favorite purchased Curios",
	},
	automatic_curio_favorite_purchased_curios_tooltip = {
		en = "Favorites Curios after the Automatic Curio Buyer confirms their purchase. This is separate from manual Armoury purchases and is disabled by default.",
	},
	automatic_curio_min_item_level = {
		en = "Minimum curio item level to acquire",
	},
	automatic_curio_min_item_level_tooltip = {
		en = "Only Armoury Curios at or above this displayed item level are eligible. Curios must also meet their configured minimum primary roll. The owned-Curio target can then restrict purchases to upgrades. The default is 410.",
	},
	automatic_curio_owned_target_per_stat = {
		en = "Owned Curio target per primary stat",
	},
	automatic_curio_owned_target_per_stat_tooltip = {
		en = "Tracks the best N qualifying Curios separately for each operative and primary stat. Once N are owned, only a Curio with Power strictly above the lowest of that best set is bought. Older Curios are not deleted, so earlier tiers remain in inventory. Set to 0 to disable. Default: 3.",
	},
	automatic_curio_diagnostic_logging = {
		en = "Enable detailed diagnostic logging",
	},
	automatic_curio_diagnostic_logging_tooltip = {
		en = "Writes per-character, per-Curio and revalidation details to Darktide's shared session log during each scan. Disabled by default to minimize disk-log growth; failures are still logged.",
	},
	automatic_curio_disable_no_eligible_notification = {
		en = "Disable notification when no eligible Curios are found",
	},
	automatic_curio_disable_no_eligible_notification_tooltip = {
		en = "Suppresses the Automatic Curio Buyer notification when no Curios match the current filters. Purchase, insufficient-funds and failure notifications are unaffected.",
	},
	automatic_curio_target_mode = {
		en = "Curio acquisition targets",
	},
	automatic_curio_target_mode_tooltip = {
		en = "Characters is the default and lets each discovered operative be enabled independently. Classes applies each class checkbox to every operative of that class. New characters are enabled automatically; an empty character scan buys nothing and keeps your chosen mode. After Reset to default, tick your characters again.",
	},
	automatic_curio_target_mode_classes = {
		en = "Classes",
	},
	automatic_curio_target_mode_characters = {
		en = "Characters",
	},
	automatic_curio_target_mode_inventory_suffix = {
		en = "to acquire curios:",
	},
	automatic_curio_types_group = {
		en = "Curio types we are looking for:",
	},
	automatic_curio_buy_health = {
		en = "Health",
	},
	automatic_curio_min_health = {
		en = "Minimum Health (%%)",
	},
	automatic_curio_min_health_tooltip = {
		en = "A Health Curio must meet both this primary-roll threshold and the minimum item level. The comparison is inclusive. The default is 21%%.",
	},
	automatic_curio_buy_toughness = {
		en = "Toughness",
	},
	automatic_curio_min_toughness = {
		en = "Minimum Toughness (%%)",
	},
	automatic_curio_min_toughness_tooltip = {
		en = "A Toughness Curio must meet both this primary-roll threshold and the minimum item level. The comparison is inclusive. The default is 17%%.",
	},
	automatic_curio_buy_stamina = {
		en = "Stamina",
	},
	automatic_curio_min_stamina = {
		en = "Minimum Stamina",
	},
	automatic_curio_min_stamina_tooltip = {
		en = "A Stamina Curio must meet both this primary-roll threshold and the minimum item level. The comparison is inclusive. The default is +3.",
	},
	automatic_curio_buy_wounds = {
		en = "Wound",
	},
	automatic_curio_classes_group = {
		en = "Classes to acquire curios:",
	},
	automatic_curio_characters_group = {
		en = "Characters to acquire curios:",
	},
	automatic_curio_characters_discovering_inventory = {
		en = "Discovering characters...",
	},
	automatic_curio_character_slot_placeholder = {
		en = "Character",
	},
	automatic_curio_character_slot_unavailable = {
		en = "(not currently found)",
	},
	automatic_curio_character_slot_empty_reason = {
		en = "No operative is currently assigned to this slot. BetterInventory refreshes the roster after entering the Morningstar and periodically while in the hub.",
	},
	automatic_curio_class_veteran = {
		en = "Veteran",
	},
	automatic_curio_class_zealot = {
		en = "Zealot",
	},
	automatic_curio_class_psyker = {
		en = "Psyker",
	},
	automatic_curio_class_ogryn = {
		en = "Ogryn",
	},
	automatic_curio_class_adamant = {
		en = "Arbites",
	},
	automatic_curio_class_broker = {
		en = "Hive Scum",
	},
	automatic_curio_class_cryptic = {
		en = "Skitarii",
	},
	automatic_curio_class_dauntless = {
		en = "Dauntless",
	},
	automatic_curio_buyer_inventory_label = {
		en = "Automatic Curio Buyer",
	},
	automatic_curio_types_inventory_label = {
		en = "Curio types we are looking for:",
	},
	automatic_curio_health = {
		en = "Health",
	},
	automatic_curio_toughness = {
		en = "Toughness",
	},
	automatic_curio_stamina = {
		en = "Stamina",
	},
	automatic_curio_wounds = {
		en = "Wound",
	},
	automatic_curio_purchased_title = {
		en = "Automatic Curio Buyer - Purchased Curios:",
	},
	automatic_curio_insufficient_title = {
		en = "Automatic Curio Buyer - Insufficient Ordo Dockets for:",
	},
	automatic_curio_currency_spent_label = {
		en = "Spent:",
	},
	automatic_curio_none_title = {
		en = "No eligible Curios found",
	},
	automatic_curio_none_description = {
		en = "The Armoury scan found no Curios matching the current automatic-buyer filters.",
	},
	automatic_curio_near_miss_header = {
		en = "These matched your primary-stat filters but were skipped:",
	},
	automatic_curio_near_miss_hint = {
		en = "Changed Curio Buyer settings apply after the next hourly Armoury refresh.",
	},
	automatic_curio_skip_low_level = {
		en = "item level is below your minimum",
	},
	automatic_curio_skip_owned = {
		en = "owned Curio target already met with equal or better ones",
	},
	automatic_curio_failed_title = {
		en = "Automatic Curio Buyer could not finish",
	},
	automatic_curio_failed_description = {
		en = "The Armoury or wallet backend could not be validated. No failed or ambiguous purchase was retried automatically.",
	},
	automatic_curio_partial_failure = {
		en = "- The remaining queue stopped after a backend validation failure.",
	},
	quick_discard_inventory_prefix = {
		en = "Discard all",
	},
	quick_discard_inventory_mode = {
		en = "Mode",
	},
	quick_discard_inventory_suffix = {
		en = "and below",
	},
	quick_discard_inventory_action = {
		en = "CLICK TO DISCARD",
	},
	quick_discard_inventory_max_level = {
		en = "Maximum item level to discard",
	},
	quick_discard_inventory_item_types_label = {
		en = "Types of items to discard:",
	},
	quick_discard_inventory_melee = {
		en = "Melee",
	},
	quick_discard_inventory_ranged = {
		en = "Ranged",
	},
	quick_discard_inventory_curios = {
		en = "Curios",
	},
	quick_discard_inventory_curio_level = {
		en = "Minimum item level to keep curios",
	},
	quick_discard_inventory_protect_above_equipped_level = {
		en = "Do not discard higher item level than equipped",
	},
	quick_discard_inventory_keep_curio_types_label = {
		en = "Keep curios of this type:",
	},
	quick_discard_inventory_protect_weapons = {
		en = "Do not discard perfect-roll weapons",
	},
	quick_discard_inventory_protect_health_roll_curios = {
		en = "Only keep Curios of this minimum Health roll or higher",
	},
	quick_discard_inventory_curio_health_roll = {
		en = "Minimum Health roll to keep",
	},
	quick_discard_inventory_protect_toughness_roll_curios = {
		en = "Only keep Curios of this minimum Toughness roll or higher",
	},
	quick_discard_inventory_curio_toughness_roll = {
		en = "Minimum Toughness roll to keep",
	},
	quick_discard_inventory_protect_curios = {
		en = "Keep curios of a minimum item level",
	},
	quick_discard_inventory_keep_health_curios = {
		en = "Health",
	},
	quick_discard_inventory_keep_toughness_curios = {
		en = "Toughness",
	},
	quick_discard_inventory_keep_wound_curios = {
		en = "Wounds",
	},
	quick_discard_inventory_keep_stamina_curios = {
		en = "Stamina",
	},
	quick_discard_automatic_confirmation_title = {
		en = "Confirm automated discard",
	},
	quick_discard_confirmation_title = {
		en = "Confirm quick discard",
	},
	quick_discard_confirmation_description = {
		en = "non-favorited, non-equipped item(s) from the enabled equipment types will be permanently discarded. Protected items are excluded.",
	},
	quick_discard_summary_melee_singular = {
		en = "melee weapon",
	},
	quick_discard_summary_melee_plural = {
		en = "melee weapons",
	},
	quick_discard_summary_ranged_singular = {
		en = "ranged weapon",
	},
	quick_discard_summary_ranged_plural = {
		en = "ranged weapons",
	},
	quick_discard_summary_curio_singular = {
		en = "Curio",
	},
	quick_discard_summary_curio_plural = {
		en = "Curios",
	},
	quick_discard_summary_and = {
		en = "and",
	},
	quick_discard_confirmation_warning = {
		en = "This action cannot be undone.",
	},
	quick_discard_confirmation_yes = {
		en = "Yes, discard items",
	},
	quick_discard_confirmation_no = {
		en = "No, keep items",
	},
	quick_discard_nothing_title = {
		en = "No eligible items",
	},
	quick_discard_nothing_description = {
		en = "No items in this inventory match the current quick-discard filters. Favorited, equipped and protected items are always excluded.",
	},
	quick_discard_automatic_nothing_notification_title = {
		en = "No items found to discard",
	},
	quick_discard_automatic_nothing_notification_description = {
		en = "The automated Morningstar scan found no eligible items.",
	},
	quick_discard_notification_title = {
		en = "Discarded items:",
	},
	quick_discard_notification_items = {
		en = "items",
	},
	quick_discard_close = {
		en = "Close",
	},
	myfavorites_integration_group = {
		en = "Mod Integration: MyFavorites",
	},
	enable_lantern_inventory_section = {
		en = "Show Lantern recommendations in the inventory panel",
	},
	enable_lantern_inventory_section_tooltip = {
		en = "When Lantern of the Omnissiah is installed, places its recommendation window in the top section of BetterInventory's scalable inventory-options panel and hides Lantern's duplicate floating weapon panel. Curio recommendations remain separate by default.",
	},
	keep_lantern_curio_panel_separate = {
		en = "Keep Lantern's Curio panel separate",
	},
	keep_lantern_curio_panel_separate_tooltip = {
		en = "Leaves Lantern's Recommended Curios window in its native standalone placement instead of hosting it inside BetterInventory's inventory-options panel. Enabled by default because Lantern's Curio layout already fits beside BetterInventory's panel.",
	},
	option_requires_lantern_of_the_omnissiah = {
		en = "Requires Lantern of the Omnissiah.",
	},
	myfavorites_show_favorite_letter = {
		en = "Show F below favorite icon",
	},
	myfavorites_show_favorite_letter_tooltip = {
		en = "Adds a compact F beneath the coloured MyFavorites icon. Disabled by default.",
	},
	custom_item_name_and_colors_group = {
		en = "Custom Item Names and Colors",
	},
	enable_custom_item_name_and_colors = {
		en = "Enable custom item names and colors",
	},
	enable_custom_item_name_and_colors_tooltip = {
		en = "Enables BetterInventory's standalone per-item name, name-color and background-color editor. Does not require Name It.",
	},
	custom_item_name_keybind = {
		en = "Change Name keybind",
	},
	custom_item_name_keybind_tooltip = {
		en = "Opens the name editor directly. The default uses I / View / Touchpad to avoid Darktide's controller Favorite action. BetterInventory replaces Name It's duplicate inventory action while this editor is enabled.",
	},
	custom_item_name_color_keybind = {
		en = "Name Color keybind",
	},
	custom_item_name_color_keybind_tooltip = {
		en = "Opens the item-name RGB selector directly.",
	},
	custom_item_background_color_keybind = {
		en = "Background Color keybind",
	},
	custom_item_background_color_keybind_tooltip = {
		en = "Opens the item-background RGB selector directly.",
	},
	custom_item_editor_keybind_e = {
		en = "[E]",
	},
	custom_item_editor_keybind_i_view = {
		en = "[I / View / Touchpad]",
	},
	custom_item_editor_keybind_q = {
		en = "[Q]",
	},
	custom_item_editor_keybind_v = {
		en = "[V]",
	},
	custom_item_editor_keybind_r = {
		en = "[R]",
	},
	custom_item_editor_keybind_lt = {
		en = "[A / LT]",
	},
	custom_item_editor_keybind_off = {
		en = "Off",
	},
	custom_item_skip_confirmation_prompts = {
		en = "Skip confirmation prompts",
	},
	custom_item_skip_confirmation_prompts_tooltip = {
		en = "Immediately applies reset actions instead of asking for confirmation. Enabled by default.",
	},
	custom_item_preserve_card_shading = {
		en = "Preserve Darktide Equipment Card Shading",
	},
	custom_item_preserve_card_shading_tooltip = {
		en = "Uses Darktide's dark base layer beneath custom background colors. Disable this to paint the entire card with the selected color. This is the default for newly painted backgrounds; each item retains the choice confirmed in its Background Color prompt.",
	},
	custom_item_override_weapon_information_color = {
		en = "Apply custom color to weapon information",
	},
	custom_item_override_weapon_information_color_tooltip = {
		en = "Uses an item's custom background color for the weapon-information header. Darktide's native dark base and gradient shading are always preserved in this panel.",
	},
	custom_item_override_weapon_rarity_keyword_color = {
		en = "Apply custom color to rarity keyword",
	},
	custom_item_override_weapon_rarity_keyword_color_tooltip = {
		en = "Uses an item's custom background color for its rarity keyword in the weapon-information panel.",
	},
	custom_item_override_weapon_information_name_color = {
		en = "Apply custom name color to weapon information",
	},
	custom_item_override_weapon_information_name_color_tooltip = {
		en = "Uses an item's custom name color for its name in the weapon-information panel.",
	},
	name_it_force_curio_name_in_detailed_mode = {
		en = "Show Curio name with all four attributes",
	},
	name_it_force_curio_name_in_detailed_mode_tooltip = {
		en = "Shows every Curio name in a reserved two-line title area above the primary attribute and three secondary attributes. Works with or without Name It. Reopen the current view after changing this option.",
	},
	curio_content_name_it_curio_name = {
		en = "Show Curio name with all four attributes",
	},
	curio_content_name_it_curio_name_tooltip = {
		en = "Shows every Curio name in a reserved two-line title area above the primary attribute and three secondary attributes. Works with or without Name It. Reopen the current view after changing this option.",
	},
	auto_crafter_group = {
		en = "Auto Crafter Helper",
	},
	auto_crafter_enable = {
		en = "Enable Auto Crafter Helper",
	},
	auto_crafter_enable_tooltip = {
		en = "Enables the Brunt's Armoury Auto Crafter panel. Account changes begin only after an explicit Craft click and current authoritative validation.",
	},
	auto_crafter_read_only_probe = {
		en = "Run read-only Brunt probe",
	},
	auto_crafter_read_only_probe_tooltip = {
		en = "Reads current Brunt offers, wallets, and gear once after entering the Armoury view. Disabled automatically when Auto Crafter Helper is disabled.",
	},
	auto_crafter_show_probe_notifications = {
		en = "Show Auto Crafter status notifications",
	},
	auto_crafter_show_probe_notifications_tooltip = {
		en = "Enabled by default. Shows native notification status for probes, plans, purchase search, and mastery synchronization. Notification errors cannot affect game data.",
	},
	auto_crafter_target_dump_stat = {
		en = "Auto Crafter target dump stat",
	},
	auto_crafter_target_dump_stat_tooltip = {
		en = "Choose the dump stat from the selected weapon's base stats. When you change weapons, the choice is kept if the new weapon has that stat; otherwise its first stat is selected.",
	},
	auto_crafter_dump_stat_damage = {
		en = "Damage",
	},
	auto_crafter_dump_stat_mobility = {
		en = "Mobility",
	},
	auto_crafter_dump_stat_finesse = {
		en = "Finesse",
	},
	auto_crafter_dump_stat_penetration = {
		en = "Penetration",
	},
	auto_crafter_dump_stat_first_target = {
		en = "First Target",
	},
	auto_crafter_dump_stat_defenses = {
		en = "Defenses",
	},
	auto_crafter_dump_stat_target = {
		en = "Dump stat target",
	},
	auto_crafter_dump_stat_target_tooltip = {
		en = "Dump-stat percentage used by the guarded serialized purchase search. Choose an exact match or accept rolls at or below this value. Unknown stat shapes stop the run.",
	},
	auto_crafter_dump_stat_comparison = {
		en = "Dump target comparison",
	},
	auto_crafter_dump_stat_comparison_tooltip = {
		en = "Exactly matches preserves the original behavior. Is lower or equal to accepts the first authoritative weapon whose projected level-500 dump stat is at or below the target. Custom five-stat profiles always remain exact.",
	},
	auto_crafter_dump_stat_comparison_exact = {
		en = "exactly matches",
	},
	auto_crafter_dump_stat_comparison_at_most = {
		en = "is lower or equal to",
	},
	auto_crafter_custom_stats = {
		en = "Custom stats",
	},
	auto_crafter_custom_stats_tooltip = {
		en = "Replace the single dump-stat target with an exact five-stat allocation. Every stat is limited to 60-80 and crafting requires an exact total of 380.",
	},
	auto_crafter_custom_stat_1 = { en = "Custom stat 1" },
	auto_crafter_custom_stat_2 = { en = "Custom stat 2" },
	auto_crafter_custom_stat_3 = { en = "Custom stat 3" },
	auto_crafter_custom_stat_4 = { en = "Custom stat 4" },
	auto_crafter_custom_stat_5 = { en = "Custom stat 5" },
	auto_crafter_custom_stat_value_tooltip = {
		en = "Saved value for the corresponding selected-weapon stat. The in-game Auto Crafter panel provides the contextual stat name and guarded arrows.",
	},
	auto_crafter_cap_by_dockets = {
		en = "Cap perfect-roll weapon acquisition by Ordo dockets",
	},
	auto_crafter_cap_by_dockets_tooltip = {
		en = "Enable the Ordo dockets cap for the perfect-roll weapon acquisition search. The numeric cap stays saved when this option is disabled.",
	},
	auto_crafter_docket_cap_includes_mastery = {
		en = "Include mastery leveling purchases in Ordo dockets cap",
	},
	auto_crafter_docket_cap_includes_mastery_tooltip = {
		en = "Also stop buying mastery fodder once the Ordo dockets cap is reached, even after the target weapon was found. Off: the cap bounds only the target weapon search.",
	},
	auto_crafter_docket_cap = {
		en = "Ordo dockets cap",
	},
	auto_crafter_docket_cap_tooltip = {
		en = "Maximum dockets the serialized purchase search may spend. The controller stops before dispatching a purchase that would cross this cap.",
	},
	auto_crafter_cap_by_max_purchases = {
		en = "Cap perfect-roll weapon acquisition by max purchases",
	},
	auto_crafter_cap_by_max_purchases_tooltip = {
		en = "Enable a configurable maximum-purchases cap for the perfect-roll weapon search. With deferred mastery processing enabled, misses are processed in bounded fodder batches while acquisition continues to this cap.",
	},
	auto_crafter_max_purchases = {
		en = "Auto Crafter maximum purchases",
	},
	auto_crafter_max_purchases_tooltip = {
		en = "Configured upper bound for the serialized purchase search. No additional hidden purchase limit is applied.",
	},
	auto_crafter_best_candidate_fallback = {
		en = "Use closest fallback candidate weapon if exact stat match weapon is not found",
	},
	auto_crafter_best_candidate_fallback_tooltip = {
		en = "If an exact weapon is not found before the configured purchase or Ordo-docket cap, use the closest valid roll. Custom stats minimize the sum of absolute differences across all five requested stats; single dump-stat mode minimizes that selected stat's difference. Equal-distance custom rolls keep the earliest purchase.",
	},
	auto_crafter_workflow_group = {
		en = "Crafting workflow",
	},
	auto_crafter_myfavorites_color = {
		en = "MyFavorites color",
	},
	auto_crafter_myfavorites_color_tooltip = {
		en = "When Automatically favorite crafted weapon is enabled, assigns the favorite to one of MyFavorites' five configured color groups. Each option previews its current color.",
	},
	auto_crafter_myfavorites_color_1 = { en = "Color 1" },
	auto_crafter_myfavorites_color_2 = { en = "Color 2" },
	auto_crafter_myfavorites_color_3 = { en = "Color 3" },
	auto_crafter_myfavorites_color_4 = { en = "Color 4" },
	auto_crafter_myfavorites_color_5 = { en = "Color 5" },
	auto_crafter_resuming_group = {
		en = "Resuming item options",
	},
	auto_crafter_buy_until_target = {
		en = "Base weapon acquisition",
	},
	auto_crafter_buy_until_target_tooltip = {
		en = "Disable automatic acquisition, buy the first authoritative Brunt weapon and proceed, or search until the configured stat policy is met. Existing checkbox saves migrate safely: On becomes target search and Off becomes disabled.",
	},
	auto_crafter_acquisition_disabled = {
		en = "Disabled",
	},
	auto_crafter_acquisition_first_weapon = {
		en = "Automatically buy first weapon and proceed",
	},
	auto_crafter_acquisition_target_search = {
		en = "Automatically buy until target stats weapon is found",
	},
	auto_crafter_level_mastery_20 = {
		en = "Automatically level weapon mastery to 20",
	},
	auto_crafter_level_mastery_20_tooltip = {
		en = "Runs the guarded serialized buy, Redeem, sacrifice, claim and synchronization loop until authoritative mastery reaches level 20. Also unlocks Rank IV perk planning.",
	},
	auto_crafter_allocate_mastery_points = {
		en = "Automatically allocate mastery points",
	},
	auto_crafter_allocate_mastery_points_tooltip = {
		en = "After mastery reaches level 20, allocates the mastery points required by the selected crafting targets.",
	},
	auto_crafter_consecrate_transcendent = {
		en = "Automatically consecrate weapon to Transcendent",
	},
	auto_crafter_consecrate_transcendent_tooltip = {
		en = "Consecrates the final candidate through only its missing rarity tiers until it reaches Transcendent.",
	},
	auto_crafter_upgrade_expertise_500 = {
		en = "Automatically upgrade weapon item level to 500",
	},
	auto_crafter_upgrade_expertise_500_tooltip = {
		en = "Upgrades the final candidate to weapon level 500 after the required mastery rewards are available.",
	},
	auto_crafter_change_perks = {
		en = "Change perks",
	},
	auto_crafter_change_perks_tooltip = {
		en = "Requires mastery level 20 so Rank IV perks are unlocked, then safely applies the selected compatible perk targets.",
	},
	auto_crafter_change_blessings = {
		en = "Change blessings",
	},
	auto_crafter_change_blessings_tooltip = {
		en = "Requires mastery level 20 and the necessary allocated points, then safely applies the selected compatible blessing targets.",
	},
	auto_crafter_trait_targets_group = {
		en = "Perk and blessing targets",
	},
	auto_crafter_perk_1_target = {
		en = "Perk target 1",
	},
	auto_crafter_perk_2_target = {
		en = "Perk target 2",
	},
	auto_crafter_show_perk_grid = {
		en = "Show perk grid",
	},
	auto_crafter_show_perk_grid_tooltip = {
		en = "Shows every compatible Rank IV perk in four columns. Left click assigns target 1 (yellow); right click assigns target 2 (green). Duplicate targets are prevented.",
	},
	option_requires_auto_crafter_mastery_20 = {
		en = "Enable Automatically level weapon mastery to 20 to unlock Rank IV perk selection.",
	},
	option_requires_auto_crafter_change_perks = {
		en = "Enable Change perks.",
	},
	option_requires_auto_crafter_blessing_workflow = {
		en = "Enable mastery allocation and Change blessings.",
	},
	auto_crafter_blessing_1_target = {
		en = "Blessing target 1",
	},
	auto_crafter_blessing_2_target = {
		en = "Blessing target 2",
	},
	auto_crafter_show_blessing_grid = {
		en = "Show blessing grid",
	},
	auto_crafter_show_blessing_grid_tooltip = {
		en = "Shows compatible blessings with icons in three columns. Left click assigns target 1 (yellow); right click assigns target 2 (green). Duplicate targets are prevented.",
	},
	auto_crafter_defer_bad_weapon_processing = {
		en = "Only process bad weapons after finding perfect-rolled weapon",
	},
	auto_crafter_defer_bad_weapon_processing_tooltip = {
		en = "Keep purchased misses untouched until an exact target is confirmed. Then use them for mastery and discard any leftovers after mastery reaches level 20. Requires mastery-to-20.",
	},
	auto_crafter_favorite_result = {
		en = "Automatically favorite crafted weapon",
	},
	auto_crafter_favorite_result_tooltip = {
		en = "Favorite an exact matching weapon after authoritative inventory verification.",
	},
	auto_crafter_notification_title = {
		en = "Auto Crafter Helper",
	},
	auto_crafter_probe_started = {
		en = "Read-only Brunt probe started.",
	},
	auto_crafter_probe_failed = {
		en = "Read-only Brunt probe failed",
	},
	auto_crafter_phase_search_purchase = {
		en = "Buying weapons",
	},
	auto_crafter_phase_phase3_search_purchase = {
		en = "Buying weapons",
	},
	auto_crafter_phase_purchase = {
		en = "Buying a weapon",
	},
	auto_crafter_phase_search_complete = {
		en = "Target weapon found",
	},
	auto_crafter_phase_search_fallback_selected = {
		en = "Closest weapon selected",
	},
	auto_crafter_phase_mastery_upgrade_batch = {
		en = "Upgrading mastery fodder",
	},
	auto_crafter_phase_mastery_sacrifice_batch = {
		en = "Sacrificing weapons for mastery",
	},
	auto_crafter_phase_phase4_consecrate = {
		en = "Consecrating to Transcendent",
	},
	auto_crafter_phase_phase4_expertise = {
		en = "Upgrading weapon level",
	},
	auto_crafter_phase_phase4_switch_mark = {
		en = "Switching weapon mark",
	},
	auto_crafter_phase_phase4_final_reconcile = {
		en = "Verifying final weapon",
	},
	auto_crafter_phase_phase4_complete = {
		en = "Crafting complete",
	},
	auto_crafter_phase_user_stopped = {
		en = "Stopped by user",
	},
	auto_crafter_phase_search_docket_cap = {
		en = "Stopped: Ordo dockets limit",
	},
	auto_crafter_phase_search_max_purchases = {
		en = "Stopped: purchase limit",
	},
	auto_crafter_phase_search_insufficient_dockets = {
		en = "Stopped: not enough Ordo dockets",
	},
	auto_crafter_phase_selected_weapon_changed = {
		en = "Stopped: weapon selection changed",
	},
	auto_crafter_phase_operation_failed = {
		en = "Operation failed",
	},
	auto_crafter_fallback_accepted = {
		en = "No exact match was found. Crafting the closest weapon instead: %%s",
	},
	auto_crafter_first_weapon_accepted = {
		en = "Bought the first weapon as the crafting base: %%s",
	},
	auto_crafter_hud_searching_target = {
		en = "Searching Brunt's Armoury for a weapon matching the target stats",
	},
	auto_crafter_hud_buying_first_weapon = {
		en = "Buying the first Brunt's Armoury weapon as the crafting base",
	},
	auto_crafter_import_already_current = {
		en = "This Games Lantern build is already in the queue.",
	},
	auto_crafter_import_english_only = {
		en = "Games Lantern uses English weapon and perk names, so importing needs the game language set to English.",
	},
	auto_crafter_import_store_changed = {
		en = "Brunt's Armoury changed after this build was imported. Clear the queue, then paste the build again to refresh its weapon offers.",
	},
	auto_crafter_queue_job_skipped = {
		en = "Skipped %%s weapon (%%s): you already own a perfectly crafted family-equivalent weapon (%%s). Switch its mark if you want a different one.",
	},
	auto_crafter_stop_selected_weapon_changed = {
		en = "Crafting stopped because a different weapon was selected in Brunt's Armoury. Keep the crafting weapon selected while a run is active.",
	},
	auto_crafter_panel_title = {
		en = "Auto Crafter Helper",
	},
	auto_crafter_panel_status = {
		en = "Status",
	},
	auto_crafter_panel_offers = {
		en = "Offers",
	},
	auto_crafter_panel_gear = {
		en = "Gear",
	},
	auto_crafter_panel_inventory = {
		en = "Inventory",
	},
	auto_crafter_panel_target = {
		en = "Target",
	},
	auto_crafter_panel_no_target = {
		en = "no target selected",
	},
	auto_crafter_panel_selected_weapon = {
		en = "Selected weapon",
	},
	auto_crafter_panel_select_weapon = {
		en = "Select a weapon in Brunt's list.",
	},
	auto_crafter_panel_planner = {
		en = "Planner configuration",
	},
	auto_crafter_panel_marks = {
		en = "Marks",
	},
	auto_crafter_panel_estimates = {
		en = "Estimates",
	},
	auto_crafter_panel_planner_target = {
		en = "Planner target",
	},
	auto_crafter_panel_dump_stat = {
		en = "Dump stat",
	},
	auto_crafter_panel_dump_target = {
		en = "Dump target",
	},
	auto_crafter_panel_custom_stat_total = {
		en = "Total stat sum",
	},
	auto_crafter_panel_active_queue = {
		en = "Active Queue",
	},
	auto_crafter_panel_docket_cap = {
		en = "Ordo dockets cap",
	},
	auto_crafter_panel_max_purchases = {
		en = "Max purchases",
	},
	auto_crafter_panel_best_fallback = {
		en = "Use closest fallback candidate weapon if exact stat match weapon is not found",
	},
	auto_crafter_panel_current_resources = {
		en = "Current resources",
	},
	auto_crafter_panel_generous_cost = {
		en = "Generous cost estimate",
	},
	auto_crafter_panel_unlucky_cost = {
		en = "Unlucky cost estimate",
	},
	auto_crafter_panel_remaining_generous = {
		en = "Remaining (generous)",
	},
	auto_crafter_panel_remaining_unlucky = {
		en = "Remaining (unlucky)",
	},
	auto_crafter_panel_preview = {
		en = "> CLICK HERE TO CRAFT <",
	},
	auto_crafter_panel_stop = {
		en = "> CLICK HERE TO STOP / INTERRUPT <",
	},
	auto_crafter_panel_waiting = {
		en = "waiting for probe",
	},
	auto_crafter_panel_workflow = {
		en = "Crafting workflow",
	},
	auto_crafter_panel_trait_targets = {
		en = "Perk and blessing targets",
	},
	auto_crafter_panel_resuming = {
		en = "Resuming item options",
	},
	auto_crafter_panel_option_unavailable = {
		en = "Enable prerequisite options",
	},
	auto_crafter_value_on = {
		en = "On",
	},
	auto_crafter_value_off = {
		en = "Off",
	},
	auto_crafter_reuse_inventory_base = { en = "Resume matching dump stat weapon from inventory" },
	auto_crafter_reuse_inventory_base_tooltip = { en = "Before buying, use the best matching weapon already in inventory. Favorited weapons are used too unless Include favorited inventory weapons when resuming is off." },
	auto_crafter_include_favorite_inventory_bases = { en = "Include favorited inventory weapons when resuming" },
	auto_crafter_include_favorite_inventory_bases_tooltip = { en = "Allow an already-favorited matching weapon to become the final crafting base. Favorited Transcendent level-500 weapons count as finished builds; only this session's interrupted run or a Games Lantern queue job resumes them." },
	auto_crafter_craft_duplicate_completed_queued_weapons = { en = "Craft duplicates of already completed queued weapons" },
	auto_crafter_craft_duplicate_completed_queued_weapons_tooltip = { en = "When no incomplete weapon can be resumed, craft a new copy instead of skipping a completed family-equivalent queued weapon." },
	auto_crafter_show_status_hud = { en = "Show top crafting HUD" },
	auto_crafter_show_status_hud_tooltip = { en = "Show active Auto Crafter objectives at the top of Morningstar store and inventory views. Hidden during missions and mission matchmaking." },
	custom_tier_group = { en = "Custom legendary tier" },
	custom_tier_enabled = { en = "Enable automatic custom-tier colouring" },
	custom_tier_enabled_tooltip = { en = "Give qualifying Transcendent melee weapons, ranged weapons, and Curios a configurable rarity colour and the native tier-6 rarity name. On first detection, compatible Red Weapons At Home settings are imported before Better Inventory takes ownership." },
	custom_tier_god_stat_checker_background_owner = { en = "Background colour owner" },
	god_stat_checker_integration_group = { en = "Mod Integration: God Stat Checker" },
	god_stat_checker_background_owner = { en = "Background colour owner" },
	god_stat_checker_background_owner_tooltip = { en = "Choose exactly one mod to colour qualifying weapon and Curio backgrounds in both item cards and the detail panel. Custom legendary tier is the default. God Stat Checker's preferred card style is saved and restored automatically. If God Stat Checker is unavailable or disabled, Custom legendary tier safely takes over. Custom item names and colours continues to override Custom Tier; GSC-owned backgrounds follow GSC's selected card style." },
	god_stat_checker_background_owner_custom_tier = { en = "Custom legendary tier" },
	god_stat_checker_background_owner_god_stat_checker = { en = "God Stat Checker" },
	god_stat_checker_vendor_action_row_compatibility = { en = "Keep Acquire below extended item details" },
	god_stat_checker_vendor_action_row_compatibility_tooltip = { en = "Keep Acquire at Darktide's fixed vanilla height while the item-details panel is shorter. If God Stat Checker extends the panel into that slot, move Acquire just below the panel instead." },
	custom_tier_color_group = { en = "Custom-tier colour" },
	custom_tier_color_preset = { en = "Colour preset" },
	custom_tier_color_preset_reference_red = { en = "Reference red" },
	custom_tier_color_preview = { en = "Colour preview" },
	custom_tier_color_preview_tooltip = { en = "Shows the current custom-tier colour. You can also click it to edit the colour directly; the preset and RGB sliders stay synchronized." },
	custom_tier_color_r = { en = "Red" },
	custom_tier_color_g = { en = "Green" },
	custom_tier_color_b = { en = "Blue" },
	custom_tier_melee_group = { en = "Melee weapon criteria" },
	custom_tier_ranged_group = { en = "Ranged weapon criteria" },
	custom_tier_melee_enabled = { en = "Classify qualifying melee weapons" },
	custom_tier_ranged_enabled = { en = "Classify qualifying ranged weapons" },
	custom_tier_weapon_enabled_tooltip = { en = "Apply the custom tier to this weapon category when every enabled filter below passes." },
	custom_tier_melee_min_power = { en = "Minimum melee Power" },
	custom_tier_ranged_min_power = { en = "Minimum ranged Power" },
	custom_tier_weapon_min_power_tooltip = { en = "Minimum displayed weapon Power. The reference behavior uses 500." },
	custom_tier_melee_min_base_stat_total = { en = "Minimum melee base-stat total" },
	custom_tier_ranged_min_base_stat_total = { en = "Minimum ranged base-stat total" },
	custom_tier_weapon_min_base_stat_total_tooltip = { en = "Require the sum of all base modifiers to reach this value. Zero disables this filter." },
	custom_tier_melee_min_modifier = { en = "Minimum value for every melee modifier" },
	custom_tier_ranged_min_modifier = { en = "Minimum value for every ranged modifier" },
	custom_tier_weapon_min_modifier_tooltip = { en = "Require every base modifier to reach this value. Zero disables this filter." },
	custom_tier_melee_required_high_stats = { en = "Required high melee modifiers" },
	custom_tier_ranged_required_high_stats = { en = "Required high ranged modifiers" },
	custom_tier_weapon_required_high_stats_tooltip = { en = "Number of base modifiers that must reach the high-stat threshold. Zero disables this filter." },
	custom_tier_melee_high_stat_threshold = { en = "Melee high-stat threshold" },
	custom_tier_ranged_high_stat_threshold = { en = "Ranged high-stat threshold" },
	custom_tier_weapon_high_stat_threshold_tooltip = { en = "A modifier at or above this value counts as a high stat." },
	custom_tier_curios_group = { en = "Curio criteria" },
	custom_tier_curio_health_group = { en = "Health Curios" },
	custom_tier_curio_toughness_group = { en = "Toughness Curios" },
	custom_tier_curio_stamina_group = { en = "Stamina Curios" },
	custom_tier_curio_wounds_group = { en = "Wound Curios" },
	custom_tier_curio_health_enabled = { en = "Classify qualifying Health Curios" },
	custom_tier_curio_toughness_enabled = { en = "Classify qualifying Toughness Curios" },
	custom_tier_curio_stamina_enabled = { en = "Classify qualifying Stamina Curios" },
	custom_tier_curio_wounds_enabled = { en = "Classify qualifying Wound Curios" },
	custom_tier_curio_enabled_tooltip = { en = "Apply the custom tier to this Curio primary-stat type when its roll and Power filters both pass." },
	custom_tier_curio_health_min_roll = { en = "Minimum Health roll (%%)" },
	custom_tier_curio_toughness_min_roll = { en = "Minimum Toughness roll (%%)" },
	custom_tier_curio_stamina_min_roll = { en = "Minimum Stamina roll" },
	custom_tier_curio_wounds_min_roll = { en = "Minimum Wound roll" },
	custom_tier_curio_min_roll_tooltip = { en = "Minimum displayed value for this Curio's primary stat. Defaults reproduce Red Weapons At Home's maximum-roll criteria." },
	custom_tier_curio_health_min_power = { en = "Minimum Health Curio Power" },
	custom_tier_curio_toughness_min_power = { en = "Minimum Toughness Curio Power" },
	custom_tier_curio_stamina_min_power = { en = "Minimum Stamina Curio Power" },
	custom_tier_curio_wounds_min_power = { en = "Minimum Wound Curio Power" },
	custom_tier_curio_min_power_tooltip = { en = "Minimum displayed Curio Power. Zero reproduces Red Weapons At Home's default rating threshold." },
	option_requires_auto_crafter_inventory_reuse = { en = "Requires inventory-base reuse" },
	option_requires_myfavorites = { en = "Requires the MyFavorites mod" },
	option_requires_auto_crafter_myfavorites_color = { en = "Enable Automatically favorite crafted weapon" },
	option_requires_curio_health_roll_protection = { en = "Enable minimum-Health-roll Curio protection to set its threshold." },
	option_requires_curio_toughness_roll_protection = { en = "Enable minimum-Toughness-roll Curio protection to set its threshold." },
	account_guard_title = { en = "BetterInventory" },
	account_guard_blocked = { en = "Paused while BetterInventory finishes a purchase or upgrade. Try again in a few seconds." },
	account_guard_auto_crafter_stopped = { en = "Auto Crafter stopped so this could go ahead." },
	account_guard_kind_purchase = { en = "Purchase" },
	account_guard_kind_crafting = { en = "Crafting" },
	account_guard_kind_blessing = { en = "Blessing purchase" },
	account_guard_kind_mastery_claim = { en = "Mastery level claim" },
	account_guard_kind_mark = { en = "Mark change" },
	account_guard_kind_discard = { en = "Discard" },
	account_guard_kind_favorite = { en = "Favorite change" },
}

return localization
