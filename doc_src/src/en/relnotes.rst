
Release notes
==============

.. contents::

1.5.3.5
-------

**Fixed: StarCraft 2 larva morphs are now gated by the original tech buildings, duplicate Viper entry removed, StarCraft 1 zerglings need a Spawning Pool**

- **Fixed**: in StarCraft 2 the ``larva`` could previously morph into almost any Zerg unit (``zergling``, roach, hydralisk, mutalisk, ...) as soon as resources allowed, with no tech building required, because those units declared no ``requirements``; the same units were also listed under ``can_train`` on their tech buildings, so the ``viper`` appeared twice in the menus — once as an ungated larva morph and once as a Hive-trained unit. Every larva-morphable unit now declares its canonical gate (``spawning_pool``, ``baneling_nest``, ``roach_warren``, ``hydralisk_den``, ``lurker_den``, ``infestor_pit``, ``spire``, ``ultralisk_cavern``, ``greater_spire``), larva ``can_upgrade_to`` is the sole production path and the duplicate building ``can_train`` entries are removed (the Hive keeps drone training). The ``ravager`` joins the larva morph list behind ``roach_warren``.
- **Fixed**: StarCraft 1 was audited the same way — every other Zerg unit already had a building gate, but the ``zergling`` now declares ``requirements spawning_pool`` and the ``hatchery`` no longer trains zerglings directly.
- **Fixed**: Warcraft 1/2/3 were audited for the same defect — advanced units declared no ``requirements`` and could train as soon as resources allowed. WC1/WC2 archers (``archer``/``spearman``) now need a Lumber Mill, knights/raiders/ogres (``knight``/``raider``/``ogre``) now need a Blacksmith, and the ``catapult`` now needs Lumber Mill + Blacksmith; in WC3 the ``knight`` now needs Castle + Lumber Mill + Arcane Vault, the ``priest`` trains at the Arcane Sanctum, Orc ``raider``/``shaman`` move to the Beastiary/Spirit Lodge, ``troll_headhunter``/``troll_berserker`` now need a Lumber Mill (the berserker also a tier-2 hall), Undead ``abomination``/``necromancer`` join banshee/gargoyle/frost_wyrm at the single Slaughterhouse producer (the Crypt trains ghouls only), and ``druid_of_the_claw`` moves to the Ancient of Lore — advanced units no longer also appear at low-tier producers (``lumber_mill``, ``blacksmith``, ``arcane_vault``, ``arcane_sanctum``, ``beastiary``, ``spirit_lodge``, ``slaughterhouse``, ``ancient_of_lore``).
- **Fixed**: building upgrades in Warcraft 1/2/3 and StarCraft 2 were previously free — the upgrade order charges (target total cost - current total cost), but the rules stored the bare upgrade fee (usually less than the current building's total), so the difference clamped to 0. Town-hall chains now store cumulative totals, so the difference equals the original fee: WC3 ``keep``/``castle``, ``stronghold``/``fortress``, ``halls_of_the_dead``/``black_citadel``, ``tree_of_ages``/``tree_of_eternity``; WC2 ``keep``/``castle``/``fortress``; WC1 ``keep``/``stronghold``; SC2 ``orbital_command``/``planetary_fortress``, ``warp_gate``, ``hatchery``->``lair``->``hive`` and ``greater_spire`` now all charge correctly; the WC2 ``tower`` now requires ``blacksmith``, as in the original. Tier-1 buildings (Necropolis, Crypt, Altar, Ziggurat, ...) have no prerequisites in the original either and are unchanged; unit form-changes (Ranger, Paladin, ...) are likewise free in the original and unchanged.
- **Note**: Hatchery larva spawning (cap 3, every 11 seconds, same at Lair/Hive) already matched the original StarCraft 2 and is unchanged; this release only adds the tech gates and removes the duplicates.
- **Verified**: ``soundrts/tests/test_classic_rts_mods.py`` pins the SC2 larva gate table, the single producer for ``viper`` (larva only), the SC1 Zerg gates and the WC1/2/3 unit gates/single producers; ``soundrts/tests/test_changelog_1535.py`` checks these notes against the rules and the building-upgrade fee table.
- **Scope**: ``mods/starcraft2/rules.txt``, ``mods/starcraft1/rules.txt``, ``mods/warcraft1/rules.txt``, ``mods/warcraft2/rules.txt``, ``mods/warcraft3/rules.txt``, ``soundrts/tests/test_classic_rts_mods.py``, ``soundrts/tests/test_changelog_1535.py``.

1.5.3.4
-------

**Fixed: all five classic RTS mods now enforce the original building prerequisites**

- **Fixed**: workers in Warcraft 3 (all four races), Warcraft 1, Warcraft 2, StarCraft 1 and StarCraft 2 could previously build any structure as soon as they could pay, because advanced buildings declared no ``requirements``. Every roster building now declares its canonical original tech-tree gate (for example Warcraft 3 Castle needs Altar of Kings, Warcraft 2 Castle needs Keep, Barracks, Lumber Mill, Blacksmith and Stable, StarCraft 2 Starport needs Factory, Zerg Spire/Infestor Pit need Lair and Hive needs Infestation Pit).
- **Fixed**: Warcraft 3 tier-2/3 town halls (Tree of Ages/Eternity and their Human/Orc/Undead equivalents via ``is_a`` upgrade chains) and StarCraft 2 Lair/Hive/Greater Spire are morph/upgrade-only and are no longer directly buildable; SC2 Hatchery gained ``can_upgrade_to lair`` so the Zerg evolution chain stays reachable.
- **Verified**: ``soundrts/tests/test_classic_rts_mods.py`` pins the canonical requirement table for all five mods and checks every listed prerequisite exists in that mod.
- **Scope**: ``mods/warcraft3/rules.txt``, ``mods/warcraft1/rules.txt``, ``mods/warcraft2/rules.txt``, ``mods/starcraft1/rules.txt``, ``mods/starcraft2/rules.txt``, ``soundrts/tests/test_classic_rts_mods.py``.

1.5.3.3
-------

**Added: synthesized sound effects for the five classic RTS mods, wired into every style slot**

- **Added**: newly synthesized original ``.ogg`` effects in ``mods/starcraft1/ui/effects/``, ``mods/starcraft2/ui/effects/``, ``mods/warcraft1/ui/effects/``, ``mods/warcraft2/ui/effects/`` and ``mods/warcraft3/ui/effects/`` covering unit weapons and hits, spells, building work, gathering, returning resources to the base, selection, movement and ambience.
- **Added**: movement sounds now cover different locomotion types (boots, hooves, wheels, treads, wings and heavy steps), so infantry, cavalry, vehicles and aircraft no longer share one generic step.
- **Added**: StarCraft mineral and vespene-gas gathering, gas extraction and resource-return sounds are bound in both StarCraft mods, and gathering/ambient repeat noises play from the first strike instead of staying silent for a whole trip.
- **Fixed**: every effect file in the five classic mods is now referenced from that mod's ``ui/style.txt``; the previously orphaned sounds (54 files) are bound to attack, hit, gather, store, build or movement slots.
- **Scope**: ``mods/starcraft1/ui/``, ``mods/starcraft2/ui/``, ``mods/warcraft1/ui/``, ``mods/warcraft2/ui/``, ``mods/warcraft3/ui/``, ``tools/gen_classic_rts_sfx.py``, ``soundrts/tests/test_classic_rts_mods.py``.

**Fixed: StarCraft maps always contain vespene gas, and Warcraft 2 oil rigs produce oil**

- **Fixed**: StarCraft 1 and StarCraft 2 multiplayer maps now include vespene gas geysers alongside mineral fields, so gas-based unit lines are actually available in normal play.
- **Fixed**: Warcraft 2 multiplayer maps include ``oil_patch`` deposits; a completed ``oil_rig`` now actually produces oil. The rig carries ``is_an_extractor 1``, ``is_gather 1`` and ``auto_production 1`` with ``production_type resource3``, so automatic extraction starts on completion and debits the oil patch it was built on.
- **Scope**: ``mods/starcraft1/multi/``, ``mods/starcraft2/multi/``, ``mods/warcraft2/multi/``, ``mods/warcraft2/rules.txt``, ``soundrts/tests/test_classic_rts_mods.py``.

**Fixed: Warcraft 3 heroes can level up in normal play and revive at a sane price**

- **Problem**: the nine Warcraft 3 heroes (``paladin``, ``archmage``, ``mountain_king``, ``blade_master``, ``far_seer``, ``death_knight``, ``lich``, ``demon_hunter``, ``keeper_of_the_grove``) defined ``xp_thresholds`` and hero attributes, but every ordinary unit had ``xp_reward 0``, so killing enemies granted no experience and heroes effectively never leveled.
- **Problem**: five heroes charged ``revival_cost 100000 0`` — an unpayable price — while the other four charged nothing at all.
- **Fix**: all 44 Warcraft 3 units now carry a cost-scaled ``xp_reward`` (basic units 25, advanced units 50–80, heroes 150), and all nine heroes share ``revival_cost 150 50`` with ``revival_time 40``.
- **Fix**: ``increase_xp`` in ``soundrts/worldunit/world_status_update.py`` now loops instead of granting a single level, so one large award applies every crossed level's stat and attribute bonuses in order (a ``level_up_reset_xp`` unit still stops after its first level, as before).
- **Verified**: a level 1 ``paladin`` gaining 600 XP reaches level 3 with its attributes grown; after dying it revives at its altar after 40 seconds, pays 150 gold and 50 lumber, and keeps its level.
- **Scope**: ``mods/warcraft3/rules.txt``, ``soundrts/worldunit/world_status_update.py``, ``soundrts/tests/test_level_skills.py``, ``soundrts/tests/test_changelog_1533.py``.

1.5.3.2
-------

**Added: five classic RTS mods — StarCraft 1, StarCraft 2, Warcraft 1, Warcraft 2 and Warcraft 3**

- **Added**: five standalone, rule-driven total conversions. Set ``mods = starcraft1``, ``mods = starcraft2``, ``mods = warcraft1``, ``mods = warcraft2`` or ``mods = warcraft3`` in ``SoundRTS.ini`` to play them. Each mod ships 96 multiplayer maps and complete UI/TTS sets in 13 languages.
- **Added**: ``starcraft1`` (Brood War, title 776001) and ``starcraft2`` (Legacy of the Void, 776002) use a minerals and vespene gas economy with the shared StarCraft mechanics — shields, creep and psionic fields, addons, lift-off, burning buildings and gas extracting — plus their own unit rosters, skills and AI scripts.
- **Added**: ``warcraft1`` (Orcs & Humans, 776003) has Human and Orc factions with a gold and lumber economy and simple spellcasters. ``warcraft2`` (Beyond the Dark Portal, 776004) adds oil, naval units and mage/cleric spellcasters. ``warcraft3`` (Reign of Chaos, 776005) has four factions (Human, Orc, Undead, Night Elf) with gold and lumber, upkeep taxation, heroes and spellcasters.
- **Added**: generic combat and economy sounds are reused from the base game where suitable; every spell-specific sound in the new mods is a newly synthesized original kept in each mod's ``ui/effects/``.
- **Scope**: ``mods/starcraft1/``, ``mods/starcraft2/``, ``mods/warcraft1/``, ``mods/warcraft2/``, ``mods/warcraft3/``, ``soundrts/tests/test_classic_rts_mods.py``.

**Added: generic engine mechanics — hero attributes, upkeep, extractor buildings, skill effects and combat statuses**

- **Added**: rules-driven hero primary attributes: ``attribute`` rows (base value and per-level gain), ``attr_bonus`` rows that convert each attribute point into derived stats, ``xp_thresholds`` level gates, and ``is_revivable`` heroes whose corpse resurrects only after paying ``revival_cost``. No attribute name is hardcoded.
- **Added**: ``upkeep_tiers`` / ``upkeep_resources`` income tax: once a player's used population passes a percentage threshold, the matching percentage is deducted from gathered income on the listed resource slots only.
- **Added**: extractor buildings with ``is_an_extractor``, ``deposit_volume`` and ``depleted_production_qty`` (an extractor swallows its deposit's stock, depletes with production, then continues at the depleted rate), plus gather pacing: ``gather_slots`` (workers extracting at once), ``gather_max_workers`` (workers the AI assigns in total) and ``gather_trip_interval_ms`` — Warcraft 3 gold mines use 1 / 5 / 1000 so one mine can never exceed one trip per second.
- **Added**: ``hp_regen_out_of_combat_delay`` / ``mana_regen_out_of_combat_delay`` so regeneration can wait until a unit has been out of combat for a while.
- **Added**: rule-driven buff statuses — ``stop_actions``, ``invulnerable``, ``rooted``, ``block_ranged``, ``block_regen``, ``invisible``, ``attack_slow_percent``, ``speed_slow_percent``, ``spell_vuln_percent``, ``damage_taken_percent``, ``miss_chance_percent`` and expiring ``explode_harm`` / ``explode_radius`` — and new skill effects settling through heal / emp / purge / cleanse / blink / pull / chain / burn_mana / consume / steal / dark_ritual / debuffs_area paths.
- **Added**: new combat mechanics — ``lifesteal_percent`` / ``lifesteal_flat``, melee ``bash_chance_percent`` (with ``bash_damage_bonus``, ``bash_stun_ms`` and ``bash_stun_buff``), ``cleave_percent`` / ``cleave_radius``, ``true_sight`` detection, auras through ``aura_buff`` / ``aura_buffs`` / ``aura_enemy`` / ``aura_include_self``, burning buildings, morphing, unit merging through ``can_merge_into`` / ``MergeIntoOrder`` (for example two High Templar into an Archon), and packable units that unpack / pack with ``unpack_time`` / ``pack_time``.
- **Added**: every new parameter above now appears in the attributes interface, with spoken labels in all 13 UI languages.
- **Scope**: ``soundrts/world_hero_attributes.py``, ``soundrts/world_upkeep.py``, ``soundrts/definitions.py``, ``soundrts/worldbuff.py``, ``soundrts/worldskill.py``, ``soundrts/world_extractor.py``, ``soundrts/worldresource.py``, ``soundrts/msgparts.py``, ``soundrts/tests/test_classic_rts_engine.py``, ``soundrts/tests/test_classic_skill_settlement.py``, ``soundrts/tests/test_new_mechanic_attributes_ui.py``.

**Changed: performance work on perception, AI decisions and the per-tick unit update**

- **Changed**: the hottest reflection lookups (``getattr`` / ``hasattr``) were removed from target selection, ``decide`` / ``can_attack``, perception (``known_enemies``, ``_update_perception``, ``_update_memory``), actual-speed calculation and rule lookups, replaced by direct attribute reads with ``try`` / ``except AttributeError`` fallbacks for duck-typed objects. On the internal ``cw1`` bench (15 beginner AIs, 5 in-game minutes) the average tick dropped from about 235 ms to about 92 ms, and ``getattr`` calls in the same window fell from about 61 million to about 40 million.
- **Scope**: ``soundrts/combat/targeting.py``, ``soundrts/combat/damage_calculation.py``, ``soundrts/definitions.py``, ``soundrts/worldplayerbase/perception.py``, ``soundrts/worldplayerbase/resources.py``, ``soundrts/worldunit/world_ai_decision.py``, ``soundrts/worldunit/worldcreature.py``, ``soundrts/worldunit/worldworker.py``, ``soundrts/world/world_game.py``.

**Fixed: the attributes screen remembers left/right focus when you return from a detail**

- **Problem**: in the attributes screen, drilling into a sub-item (train / research / use / upgrade) with Enter and pressing Esc jumped back to the first sub-item instead of the one you came from, because the terrain-driven refresh rebuilt the list and reset the horizontal (left/right) focus index to 0. Nested drill-in lost the outer level too.
- **Fix**: entering a detail now pushes the current focus (``push_saved_attributes_state``) onto a stack keyed by the sub-item itself, and Esc restores it by identity, so focus stays on the same item even when the rebuilt list reorders it. Nested details unwind one level at a time.
- **Scope**: ``soundrts/attributes/utils.py``, ``soundrts/attributes/key_bindings.py``, ``soundrts/attributes/display_interface.py``, ``soundrts/tests/test_attributes_focus_restore.py``.

**Fixed: gathering and ambient loop sounds no longer stay silent for a whole trip**

- **Problem**: repeat gather noises (``RepeatNoise``) waited a random first-hit delay of up to one interval (~1.5 s) before the first strike sound, while gather phases in the WC/SC mods can be as short as 2 s — so a whole mining/chopping trip often played no sound at all. Sounds that were still decoding (or had no free channel) also burned a full interval slot on silence, and gather/building/repair loop sounds were not prefetched at all.
- **Fix**: the first hit of a repeat noise now plays immediately; if the sound is not decoded yet or no channel is free, it retries after 0.15 s instead of waiting a full interval. The deferred-SFX prefetcher now also loads ``noise``, ``noise_when_building``, ``noise_when_repairing`` and every ``noise_when_exploiting_<type>`` gather loop for the unit type.
- **Scope**: ``soundrts/animation.py``, ``soundrts/clientgameentity/sfx_deferred.py``.

**Fixed: The Legend of Raynor chapter 28 — Assassin Alley is passable and Envoy Cross is friendly**

- **Problem**: the nine ``demo_marker_footman`` targets at Assassin Alley spawned on mountain / high_grounds squares (``ad30``) and drowned on the first tick, and delivering the short sword to the third messenger at Envoy Cross triggered retaliation from the neutral camp there.
- **Problem**: in solo play the co-op de-intensification step also shrank the ``ad30 3 demo_marker_footman`` puzzle targets from 3 footmen to 2, so the ``killed_target 3`` objective could never work as authored.
- **Fix**: the mountain and high_grounds squares moved from ``ad30`` to ``31,30`` so Assassin Alley is passable, and the neutral camp at ``o15`` is now named ``envoy_camp`` with alliance 1, so Envoy Cross no longer attacks you. The Chinese and English objective texts were clarified to match.
- **Fix**: chapter 28 now carries the ``; solo: do not deintensify`` marker, so the solo adapter no longer divides its ``computer_only`` counts by 1.5: ``ad30 3 demo_marker_footman`` stays 3 footmen in solo instead of quietly becoming 2. The ``; solo: keep pinned start`` marker likewise keeps ``random_starts 0`` so the pinned start and its spawn-specific triggers stay reachable in solo.
- **Fix**: pressing Tab to inspect these NPCs now also announces their number: when several units of the same type exist, the spoken title reports the number matching the trigger's ``map_select_index`` (within the same square) or ``map_select_global_index`` (otherwise), numbered from 1 — the same numbering the ``killed_target`` / ``npc_has_item`` selectors use. A type that only spawned once stays unnumbered.
- **Scope**: ``res/single/The Legend of Raynor/28.txt``, ``res/single/The Legend of Raynor/ui/tts.txt``, ``res/single/The Legend of Raynor/ui-zh/tts.txt``, ``soundrts/campaign_map_mode.py``, ``soundrts/clientgameentity/properties.py``, ``soundrts/tests/test_give_item_to_npc.py``.

**Fixed: cyclic or self-referencing ``is_a`` rule definitions no longer crash the loader**

- **Fix**: rule inheritance lookup (``_val`` in ``soundrts/definitions.py``) now tracks visited definitions, so a self-referencing ``is_a`` chain (for example ``def footman`` / ``is_a footman`` in a mod style file) terminates instead of recursing until ``RecursionError``.
- **Scope**: ``soundrts/definitions.py``.


**Fixed: classic RTS map deposits now contain enough resources to run an economy**

- **Problem**: the Warcraft III, StarCraft I and AoE2 multiplayer maps inherited the vanilla 75-unit deposit scale, while their workers carry 5-15 units per trip (AoE2 villagers carry 10), so a starting gold mine or forest was exhausted after only a handful of trips.
- **Fix**: gold mine, forest and mineral-field quantities in the Warcraft III, StarCraft I and AoE2 multiplayer maps are scaled x10 (261 maps in total). In AoE2 only the lines inherited verbatim from the vanilla maps were scaled; its campaign maps and its stone and berry deposits were already at the correct scale and are unchanged.
- **Documentation**: ``mod/modding.rst`` (all five languages) gained a classic RTS mechanics reference covering hero attributes and revival, upkeep tax, bash/cleave/lifesteal, buff percentages, status flags, auras, merging, transports, gather pacing, building add-ons and related parameters, so mod developers can use the new keywords without reading the engine source.
- **Scope**: ``mods/warcraft3/multi/``, ``mods/starcraft1/multi/``, ``mods/aoe2/multi/``, ``doc_src/src/en/mod/modding.rst``.

1.5.3.1
-------

**Fixed: AoE2 units and buildings now have combat sound effects**

- **Problem**: many AoE2 units and buildings lacked launch and impact sounds. The clearest case was the castle, which fired and hit with no sound at all; several DLC units, defensive buildings and war elephants had the same issue. Empty ``mdg_hit`` / ``rdg_hit`` entries in the base style acted as terminal values and blocked inheritance from reaching usable sounds.
- **Fix**: generic combat fallbacks were added to the shared style roots, and explicit sounds were added for castles, towers, cannon towers, castle-trained units, DLC units and elephants. Twenty short sound effects and the missing falling sounds were added. All 381 armed AoE2 units and buildings now resolve launch, hit and death sounds.
- **Scope**: ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui/sounds/``, ``soundrts/tests/test_aoe2_combat_sfx.py``.

**Fixed: numeric login names are no longer replaced by sound or TTS text**

- **Problem**: entering a login name that matched a sound filename or a numeric ``tts.txt`` entry (for example ``4228``) caused the server-side name to be replaced by the corresponding spoken text.
- **Fix**: login names no longer pass through the sound/TTS numeric lookup path; the typed name is preserved.
- **Scope**: login-name handling and related regression tests.

**Fixed: Barbarossa objectives no longer complete at startup**

- **Problem**: Barbarossa chapter 1 used ``(has npc_barbarossa)`` for the protect-the-crown objective. The hero starts in the player's army, so the objective completed immediately. Chapter 6 had the same issue with ``(has npc_emperor_body)`` for protecting the emperor's body.
- **Fix**: both invalid startup conditions were removed; the objectives now advance through the proper victory and defeat triggers. Regression tests prevent the same mistake from returning.
- **Scope**: ``mods/aoe2/single/Barbarossa/1.txt``, ``mods/aoe2/single/Barbarossa/6.txt``, ``soundrts/tests/test_barbarossa_campaign.py``.

**Changed: broader AoE2 data, campaigns, translations and engine fixes**

- **Change**: this build also includes the accumulated AoE2 civilization, technology, campaign, localization and map-name work, together with the associated engine, UI and test fixes that were already present in the source tree.
- **Validation**: the full test suite passes; the only skips are the expected English-only localisation tests.

1.5.3.0
-------

**Fixed: TTS text IDs no longer collide with the 6000-6010 number sounds**

- **Problem**: ``res/ui/actor/6000.ogg`` ... ``6010.ogg`` are recordings of the numbers 0 to 10, but the ranked-match result texts were also stored under IDs 6000-6002. The collision made the sound-cache loader skip those OGGs and print ``didn't load 6000.ogg (text exists)`` even though the files were present.
- **Fix**: the three result texts moved to free IDs 6025-6027 in every language's ``tts.txt``, and ``WIN_NOT_COUNTED`` / ``RANKED_LOSS_RECORDED`` / ``RANKED_DRAW_RECORDED`` were updated to match. No sound-loading rule was changed.
- **Scope**: ``soundrts/msgparts.py``, ``res/ui*/tts.txt``, ``soundrts/tests/test_tts_sound_id_conflict.py``.

**Fixed: screen-reader key echo no longer interrupts game play when TTS is the speaker**

- **Problem**: with a screen reader running and the in-game speaker set to TTS, every letter/number pressed as a game hotkey (movement, shortcuts, menus) was read aloud by the reader, interrupting play.
- **Fix**: pressing a letter or digit (A-Z, 0-9, keypad digits) in the game window silences the reader's current utterance for a brief moment. Ctrl/Alt combinations and text-entry boxes are left alone, so reader commands and typing in chat/name fields still work. When the screen reader is the speaker, its speech is never cancelled.
- **Scope**: ``soundrts/lib/tts.py``, ``soundrts/lib/voice.py``, ``soundrts/clientgame/game_input_handler.py``, ``soundrts/clientmenu.py``, ``soundrts/clientmain.py``, ``soundrts/tests/test_sr_owns_primary.py``.

**Changed: debug output is available again**

- **Change**: the debug logs that were suppressed in the previous build are back: the ``didn't load NNNN.ogg (text exists)`` sound-cache messages, the console debug level (not just warnings), and the unit-detail ``DEBUG: ...`` traces. They are useful again when diagnosing sound, TTS and attribute issues.
- **Scope**: ``soundrts/lib/sound_cache.py``, ``soundrts/clientmain.py``, ``soundrts/attributes/unit_detail.py``.

1.5.2.9
-------

**Added: online players, private chat, friends and an official ladder result**

- **Added**: the lobby now has an **online players list** (a "players" entry): who is connected, their status (in the lobby, in a room, playing, idle, invisible), their relation to you (friend / blocked), and a **player details** screen with their profile and record.
- **Added**: **private chat** (``whisper``) with any online player, and the server keeps a list of **friends** and a list of **blocked** players (``friend`` / ``block``). Adding a friend is immediate -- no request to accept -- because on a server without accounts a two-way request proves nothing; the other player keeps the final word through the blocked list. A blocked player cannot whisper you.
- **Added**: an **invisible** mode (``invisible``) -- you do not show up in other players' lists.
- **Added**: the server now decides the **official result of a multiplayer match**. It does not simulate anything: each client sends its own ``match_result`` (win / loss / draw) when the match ends, the server compares the reports, and when they agree it records one win for the winner and one loss for the loser in the players' records, then sends both of them the official result. When the reports **disagree** (two players each claim a win), nobody is credited a win. The result is also shown on a ladder rank title.
- **Scope**: ``soundrts/serverroom.py``, ``soundrts/servermain.py``, ``soundrts/serverclient.py``, ``soundrts/clientservermenu.py``, ``soundrts/player_records.py``, ``soundrts/player_social.py``, ``soundrts/player_text.py``, ``soundrts/tests/test_online_players.py``, ``soundrts/tests/test_official_match_result.py``.

**Added: the chat panel (F7)**

- **Added**: **F7** opens a chat panel over the game: an input box and the list of messages it shares the screen with (Tab switches between the two, Esc closes). Public and private messages are marked as such, and older messages can be scrolled back.
- **Fixed**: in a match the F7 message list could stay **empty** while the chat was spoken aloud, because the chat of the other players arrives as an important message and only the plain notices were filed in the list. Both paths are kept now (alliance notices still stay out of it), and Tab keeps browsing the list.
- **Fixed**: Tab could stop working in the in-game chat panel after the alliance channel was added (an undefined key constant in the native window). Tab browses the message list, and Ctrl+Tab switches the channel.
- **Added**: an **alliance channel** in a match. **Ctrl+Tab** switches the panel between the public chat and the alliance chat, and **Shift+F7** opens it directly on the alliance channel: a message sent there only reaches the players of your alliance, never the other ones. With no human ally the channel falls back to the public chat (and says so). Alliance lines are spoken with an "(alliance)" marker and filed under their own kind, so the window can show them again.
- **Scope**: ``soundrts/msgparts.py`` (``CHAT_*``), ``soundrts/serverroom.py``, ``soundrts/serverclient.py``, ``soundrts/worldplayerbase/commands.py``, ``soundrts/clientgame/game_audio.py``, ``soundrts/clientmenu.py``, ``soundrts/native_input.py``, ``soundrts/tests/test_chat_panel.py``, ``soundrts/tests/test_team_chat_channel.py``, ``soundrts/tests/test_say_team_allowed_states.py``.

**Fixed: menus opened on top of each other in the lobby**

- **Problem**: leaving the friends menu landed in the online players list instead of the lobby ("an empty place where no key does anything"), and the players menu opened another players menu from inside its own loop, so Esc never got back to the lobby.
- **Fix**: the friends menu returns to the lobby, and the players menu refreshes in place.
- **Problem**: lines read between menus were dropped: after a match, the refreshed invitations line was lost (an invitation to a room that no longer existed) and the players answer was lost (the players menu opened empty).
- **Fix**: the lines read while polling for the official result are kept instead of discarded.
- **Scope**: ``soundrts/clientservermenu.py``, ``soundrts/tests/test_friends_menu.py``, ``soundrts/tests/test_server_menu_line_polling.py``.

**Fixed: finished multiplayer rooms stayed in the server's game list**

- **Fix**: a game that has ended leaves the server's ``games`` / ``list_games``.
- **Scope**: ``soundrts/serverroom.py``, ``soundrts/tests/test_server_game_cleanup.py``.

**Fixed: the F7 chat panel**

- **Problem**: in a match, opening the chat panel paused the game: the pygame panel ran its own loop and blocked the game loop, so nothing advanced until it was closed.
- **Fix**: in a match the pygame panel is now stepwise: the game loop feeds it the typed keys while the game keeps running (timers, units, server updates). In the menus and the lobby the panel keeps its old blocking behaviour.
- **Problem**: in the lobby, a message sent from the pygame panel was only spoken after the panel was closed (the server echo was read by the menu loop, which the panel blocked).
- **Fix**: the panel reads the chat lines itself while it is open, so the echo and the other players' messages are spoken immediately.
- **Change**: sending a message no longer announces "sent": the echo of the message is enough.
- **Scope**: ``soundrts/clientmenu.py``, ``soundrts/clientgame/game_input_handler.py``, ``soundrts/clientgame/game_audio.py``, ``soundrts/clientgame/game_interface_base.py``, ``soundrts/tests/test_chat_panel.py``.

1.5.2.8
-------

**Added: the speaker setting (screen reader, TTS or automatic)**

- **Added**: the voice library settings now have a **speaker** option: choose **screen reader**, **TTS** or **automatic** (whichever is available). It is saved in ``SoundRTS.ini`` as ``speaker``.
- **Scope**: ``soundrts/clientmain.py``, ``soundrts/msgparts.py`` (``VOICE_SPEAKER*``).

**Fixed: TTS did not read the history (F5), and skipped the opening objective**

- **Problem**: in TTS mode, F5 did not replay the previous message.
- **Cause 1**: when nothing had been said yet (a fresh game, ``current`` at the end of the list), ``previous()`` stepped back from the first entry instead of starting from the last one.
- **Cause 2**: the parts of the interrupted line that were still queued were mistaken for the end of the replayed line, so playback advanced past it and F5 could never walk back.
- **Fix**: ``previous()`` now starts from the last message when nothing was said yet, and the queue is cleared when a line is replayed.
- **Problem**: clicking Start skipped the opening objective and jumped straight into the match, and the queued messages after an F5 replay did not play on their own.
- **Cause 3**: the TTS stop ran on the speech worker thread a moment late and cleared the "still speaking" state of a **newer** line, so the objective was considered finished immediately.
- **Cause 4**: the Enter key that confirmed the menu item stayed in the event queue and was read as "skip" by the scrolling objective.
- **Fix**: the stop is now tagged with a generation counter and only clears the state of the line it stopped; the leftover Enter/Esc events are dropped when the objective starts; and queued messages resume normally after a replay.
- **Scope**: ``soundrts/lib/voice.py``, ``soundrts/lib/voicechannel.py``, ``soundrts/lib/game_tts.py``.

1.5.2.7
-------

**Fixed: a "ghost" player was left on the server after a network interruption**

- **Problem**: while waiting for people in somebody else's server lobby, if the network drops (the cable is unplugged, the Wi-Fi goes away), the client eventually says "connection interrupted". When the network comes back and you log in again, the **original player is still listed on the server** -- so your name is taken and you are renamed to "player2".
- **Cause 1 (the client never closed its socket)**: ``connect_and_play()`` closed the connection only on the happy path, so a connection that ended with "connection interrupted" stayed open until the garbage collector happened to run. An open socket keeps the server listing the player as online.
- **Cause 2 (the server had no way to notice)**: a client that waits in the lobby sends no game data at all. If its network dies, the TCP connection does not necessarily close -- no FIN and no RST arrive, and the connection becomes *half-open*. The server sees nothing and keeps the player in its lists for good.
- **Cause 3 (the sweep never ran)**: the server only cleaned up its lists when something happened. A server whose lobby is full of idling players sees very little activity, so the cleanup never ran at all.
- **Fix**: a **heartbeat** was added. The client sends a ``ping`` every 20 seconds and the server answers with a ``pong``.
    - **Server side**: the server records when it last heard from each client. A client that has been silent for more than 60 seconds is disconnected -- its packets no longer reach the server. The server now also sweeps **on a timer**, instead of waiting for something to happen.
    - **Client side**: writing to a dead socket *succeeds* (the data goes into the OS send buffer and is lost on the way), so the client cannot tell that the server is gone by writing; it can only tell by **waiting for an answer**. When the server stops answering the heartbeat, the client reports "connection interrupted" instead of leaving the player in a frozen menu.
    - **The heartbeat also keeps NAT gateways at bay**: their probes are traffic too, so the idle connection is not dropped as easily -- and that dropped idle connection is the commonest cause of the half-open connection described above.
- **Waiting players are never kicked**: this is **not** an "idle for 15 minutes, get kicked" timeout.
    - The client **keeps** sending heartbeats, so waiting in the lobby for an hour is fine.
    - Only a client that has **actually sent a heartbeat** is judged. An older build (1.5.2.6) or a third-party client never sends a ``ping``, and for such a client "silent" is the normal state -- so it is **never judged and never kicked**. It stays fully compatible with the other players in the lobby.
    - The limit is generous (several heartbeat intervals), so a client that is merely busy for a moment (a huge map, a slow disk, a momentary lag) is never dropped.
- **New**: ``ping`` is accepted in **every** state -- the lobby, the room setup, the waiting-for-the-game screen, playing, spectating, and before logging in. A client stuck on the login screen can now prove it is alive too.
- **Scope**: ``soundrts/liveness.py`` (new), ``soundrts/serverclient.py``, ``soundrts/serverroom.py``, ``soundrts/servermain.py``, ``soundrts/clientserver.py``, ``soundrts/clientservermenu.py``, ``soundrts/worldclient.py``, ``soundrts/tests/test_lobby_ghost_disconnect.py`` (new), ``soundrts/tests/test_client_ghost_disconnect.py`` (new).

**Verification**

- ``soundrts/tests/test_lobby_ghost_disconnect.py`` -- new tests: the heartbeat keeps a client alive; an old client that never pings is never kicked; the server disconnects an unresponsive client over real sockets; the name is free again once the ghost is swept (the reconnect is not renamed to ``tester2``); and, with a **freezable proxy that really cuts the network** (the connection stays ESTABLISHED, with no FIN and no RST -- exactly what a ghost is made of), the server forgets the client and the name is released.
- ``soundrts/tests/test_client_ghost_disconnect.py`` -- new tests: the socket is closed on the normal exit, the aborted exit and the unexpected-error exit; when the heartbeat is due; that the client reports the broken connection when the server stops answering; and that a server that **never** answers the heartbeat is never declared dead (older servers keep working).

1.5.2.6
-------

**Fixed: building a building cost twice, and the second charge used the undiscounted price**

- **Problem**: with 10 gold in the feudal age, ordering a town hall announced "10 gold" and then left the player with **-2 gold**. The town hall's rules cost is ``cost 12 16``, and the feudal age gives a 2 gold discount (``phase bonus ... cost -2 0 ...``), so the price that was *shown* (10) was not the price that was *charged* (12).
- **Cause 1 (the resources were taken twice)**: the build order reserved the **discounted** cost (10) up front, and refunded it when the worker reached the site. The ``BuildingSite`` then charged the **raw rules cost** (12) again. The building was billed twice, and the second bill was at the undiscounted price -- which is why the player ended up with 12 spent out of 10.
- **Cause 2 (the refund used the current price, not the price that was paid)**: the reservation refund recomputed the order cost instead of remembering what had actually been charged. If the cost changed between the reservation and the refund (an age-up, a technology, a civ bonus), the difference silently created or destroyed resources.
- **Fix**: the build order now passes the amount it actually charged to the building site, and the site charges exactly that amount (``paid_cost``) -- the price the player was shown. The reservation records the charged amount as a snapshot (``reserved_cost``), and the refund gives back precisely that snapshot.
- **Fix**: cancelling a building under construction (``cancel_building``) now also refunds exactly the amount that was charged, instead of the raw rules cost.
- **Scope**: ``soundrts/worldunit/worldcreature.py``, ``soundrts/worldorders/production.py``, ``soundrts/worldorders/base.py``, ``soundrts/worldorders/immediate.py``, ``soundrts/worldplayerbase/resources.py``, ``soundrts/tests/test_build_cost_not_double_charged.py``.

**Verification**

- ``soundrts/tests/test_build_cost_not_double_charged.py`` -- new tests: reserving and then freeing a project gives back exactly what was taken, a cost change between reservation and refund does not leak resources, and an end-to-end feudal-age scenario -- 10 gold in, town hall ordered, 0 gold left -- never drives the player into negative gold.
- The same scenario replayed against the old behaviour reproduces the reported **-2 gold** exactly; with the fix the player finishes at **0 gold**.

1.5.2.5
-------

**Added: expiry times for hunt carcasses and ground items**

- **Added**: the harvestable carcass left on the ground when an animal (deer / sheep / boar) is killed now **disappears after a while**. The new keyword is ``deposit_decay`` (written on a ``class deposit``, in **seconds**; ``0`` means "never disappears"). In the AoE2 mod both ``food_carcass`` and ``food_livestock`` are set to ``deposit_decay 120`` (two minutes); ordinary map deposits such as gold mines and forests are unaffected.
- **Added**: items dropped on the ground now **disappear after a while** as well. The new keyword is ``item_decay`` (written on a ``class item``, in **seconds**; ``0`` means "never disappears"). The timer only runs **while the item lies on the ground** -- picking it up stops the countdown, and dropping it again restarts it.
- **Fixed**: ground items used to **never be updated at all** -- the ``Item`` class had no ``update`` / ``slow_update`` method, so ``world.register_entity`` did not add it to ``active_objects`` and the world loop never called it. That was the actual root cause of "things on the ground never disappear". Both methods are now implemented, so items are registered as active objects and the timer really runs.
- **Note**: the AoE2 mod's ``relic`` deliberately has **no** ``item_decay`` -- campaigns treat relics as required objectives (e.g. chapter 12 of *The Legend of Raynor* expects the player to hand a ``gold_coin`` to the trader, and chapter 22 expects a ``gold_coin`` to still be lying on the ground); if such an item expires, the campaign cannot be completed. ``treasure_chest`` / ``gold_pile`` / ``gold_coin`` in ``res/rules.txt`` likewise stay at ``0``. Write ``item_decay <seconds>`` in your own mod if you want a limited lifetime.
- **Scope**: ``soundrts/worldresource.py``, ``soundrts/worlditem.py``, ``soundrts/worldunit/world_order.py``, ``soundrts/worldunit/world_status_update.py``, ``soundrts/definitions.py``, ``mods/aoe2/rules.txt``, ``res/rules.txt``, ``soundrts/tests/test_ground_item_decay.py``.

**Fixed: a claimed sheep was announced as a lost soldier, and a killed sheep as a neutralized enemy**

- **Problem**: a sheep the player had claimed (taken ownership of) was a **military unit** as far as the statistics and the voice were concerned. When an enemy scout cavalry killed it, the game announced "sheep neutralized at 2 , 1" and "sheep lost at 2 , 1", and the post-game statistics read "4 units produced, 1 lost, 0 neutralized" -- one phantom loss that also dragged the survival score down. Killing a sheep on the other hand counted as "neutralizing an enemy", inflating the combat score.
- **Cause**: the sheep spawned by the neutral wildlife player carries a stale ``_stats_counted_produced`` flag from that moment, and the ownership transfer did not clear it. Livestock also went through the same ``lost`` / ``killed`` counters as soldiers.
- **Improvement (statistics)**: livestock (herdable / claimable animals) is now excluded from the unit counters altogether -- it is never counted as produced, lost or neutralized, whichever way it dies. Transferring the ownership of a unit clears the stale production flag. The end-of-game statistics now read "4 units produced, 0 lost, 0 neutralized" for the same scenario.
- **Improvement (announcements)**: an animal death has its own announcement: the game says "1 sheep slaughtered at 2 , 1" instead of the military "neutralized" / "lost" wording. The count is spoken as usual (several killed at once merge into "2 sheep slaughtered" / "20 sheep slaughtered"), just like "N enemies neutralized" -- the AoE2 sheep / deer / boar carry ``no_number 1`` in the rules (no index when only one of that type is around), which applies to the usual herd announcements but not to the death announcement. **One of your own units (yours or an ally's) killing a sheep you own is no longer announced** -- you do not need to be told about your own handiwork; killing a neutral (not yet claimed) sheep is still announced, since that is hunting. Military units keep their old announcements.
- **Scope**: ``soundrts/worldplayerbase/base.py``, ``soundrts/worldunit/world_attributes.py``, ``soundrts/worldunit/worldbase.py``, ``soundrts/worldunit/worldcreature.py``, ``soundrts/clientgameentity/events.py``, ``soundrts/clientgame/game_interface_base.py``, ``soundrts/clientgame/game_unit_control.py``, ``soundrts/msgparts.py``, ``res/ui*/tts.txt`` (13 languages), ``soundrts/tests/test_livestock_kill_stats.py``, ``soundrts/tests/test_livestock_death_announcement.py``.
**Added: respawning a whole faction (the garrison comes back as a whole)**

- **Added**: on top of the per-unit respawn, a **whole faction** can now come back after being defeated — like a boss spawn point in an RPG. The map's ``computer_only`` line accepts the new ``respawn_group <seconds>`` syntax: ``computer_only 0 0 b3 20 footman 20 archer respawn_group 60`` means the clock starts the moment **every unit of that faction is destroyed**, and 60 seconds later its **original garrison** is back in place — the same unit types, the same numbers, on the same squares (buildings included).
- **Added**: everything that comes back is **brand new**: full health, no leftover buffs, no carried-over level or XP. While the faction waits it does **not** count as defeated — it is about to be back. The garrison that returns can be wiped out again, which queues another respawn; it repeats.
- **Note**: ``respawn_group`` and the per-type ``respawn <type> <seconds>`` are **mutually exclusive**. If a slot has both, ``respawn_group`` wins and the per-type settings are dropped (the map loader warns about it). The reason is simple: per-unit respawn means the faction is never really defeated. In a slot that uses ``respawn_group``, the rules' ``respawn_time`` does not apply either.
- **Example**: the b3 garrison of the "zombie planet" map (``res/multi/z5.txt``) now uses ``respawn_group 60`` — the 140 enemies (20 footmen, 20 archers, 20 knights, 20 catapults, 20 dragons, 20 mages, 20 priests) come back to b3 sixty seconds after being wiped out. The neutral wildlife on the same square (deer / sheep / boar) does not respawn.


**Verification**

- ``soundrts/tests/test_ground_item_decay.py`` -- new tests: both new keywords are parsed as seconds, a hunt carcass expires on time, a deposit or item without a configured limit never expires, an item starts counting down once dropped and stops once picked up.
- ``soundrts/tests/test_livestock_kill_stats.py`` and ``soundrts/tests/test_livestock_death_announcement.py`` -- livestock deaths are not counted as losses or kills, the animal-death announcement carries the count, and friendly fire on your own sheep is silent.

**Added: enemy respawn (RPG-style monster revival)**

- **Added**: units and buildings can now **come back after they are destroyed** — like the endless monster packs of an RPG. The new rules keyword is ``respawn_time <seconds>`` (written in a ``class`` definition; ``0`` means "never respawn"). A destroyed unit reappears **on the square where it fell**, a set number of seconds later, as a **brand new** unit: full health, no leftover buffs, and no carried-over level or XP.
- **Added**: the ``computer_only`` map line accepts a new ``respawn <type> <seconds>`` syntax, so the respawn delay can be set **per unit type**. For example ``computer_only 0 0 b3 20 footman 20 archer respawn footman 20 respawn archer 30`` means the footmen in that slot come back after 20 seconds and the archers after 30; ``respawn <type> 0`` means that type never comes back. The map setting wins over the rules' ``respawn_time``.
- **Added**: a **respawning army never loses** — wiping it out does not make the game declare that computer defeated, because its units are about to come back. The check also covers the older hero revival (``is_revivable`` + ``revival_time``): a unit **waiting to be revived keeps its side alive** too. This used to be a bug: a computer whose only unit could be revived was declared defeated the moment that unit died, even though it was about to come back.
- **Improvement**: if the square is full when the timer runs out (a player is standing there), the respawn is **postponed** to the next tick instead of stacking units on top of each other.
- **Example**: the b3 garrison of the "zombie planet" map (``res/multi/z5.txt``) now respawns — footmen and archers after 20 seconds, knights after 25, catapults after 40, dragons after 45, mages and priests after 30. The neutral wildlife on the same square (deer / sheep / boar) does not respawn.
- **Scope**: ``soundrts/world_respawn.py``, ``soundrts/worldunit/worldcreature.py``, ``soundrts/worldunit/world_attributes.py``, ``soundrts/worldplayerbase/base.py``, ``soundrts/worldplayerbase/triggers.py``, ``soundrts/world/world_map.py``, ``soundrts/world/world_core.py``, ``soundrts/world/world_objects.py``, ``soundrts/world/world_game.py``, ``soundrts/definitions.py``, ``res/multi/z5.txt``.

**Verification**

- ``soundrts/tests/test_respawn.py`` and ``soundrts/tests/test_respawn_end_to_end.py`` -- new tests: ``respawn_time`` is parsed as seconds, the map's ``respawn`` syntax is stripped out of the unit list and overrides the rules value, a killed unit is queued for respawn, a full-health new unit grows on the old square when the timer runs out, the respawn queue survives a save / load and still respawns afterwards, neither a respawning army nor a pending hero revival makes the enemy lose, and a  normal player who is wiped out still loses.
- ``soundrts/tests/test_respawn_group.py`` and ``soundrts/tests/test_z5_group_respawn.py`` -- the group respawn tests: ``respawn_group`` is stripped out of the unit list, it is mutually exclusive with the per-type ``respawn`` (with a warning), the garrison comes back as a whole after being wiped out, it does not count as defeated while waiting, and the garrison that returns can be wiped out again.

**Improved: the AI no longer runs a full path search just to ask whether a unit can walk somewhere**

- **Problem**: the AI only ever asked a yes/no question -- "can this unit walk to that square?" -- but it paid for the complete pathfinding A* to find out. That search inserts the start square and the destination square into the shared world graph, explores it, and then reconstructs the whole path through the ``came_from`` chain. Both the graph surgery and the reconstruction are wasted work for a question whose answer is a single boolean.
- **Improvement**: a dedicated reachability search (``Square.can_reach``) now answers the question over the exit graph without touching the shared graph and without reconstructing anything, and it stops the moment the destination is reached. The answers are also memoised in a 1500 ms bucket -- the same window the path cache already uses, so one bucket spans two ticks.
- **Improvement**: the AI also stopped copying its whole perception-and-memory set on every scan. Walking the two sets directly visits the same entities without materialising a copy of several thousand objects each time.
- **Scope**: ``soundrts/worldroom.py``, ``soundrts/worldplayercomputer.py``, ``soundrts/tests/test_square_can_reach.py``.

**Verification**

- ``soundrts/tests/test_square_can_reach.py`` -- new tests: the reachability search agrees with the full path search on directly linked squares, disconnected squares, multi-hop chains, blocked passages and forest-blocked exits, the self-target and the ``None`` destination, and the 1500 ms memo answers a repeated query without searching again.
- Differential test against ``shortest_path_to(places=True)`` -- 230,162 live calls during a 10-minute match, 0 mismatches; and 142,191 square pairs across all players, 0 mismatches.
- Both implementations replayed over the *same* frozen world and the *same* queries (so the comparison is not affected by the engine's inherent nondeterminism): the reachability search costs 1.6 to 7.4 percent less per query, averaging about 4 percent.
- The full 40-minute cw1 benchmark (15 beginner computers) went from 2319.9 s to 2273.6 s of wall clock, while the pathfinding function itself dropped from 338.4 s of cumulative time over 358,578 calls to 243.3 s over 200,176 calls -- and the optimised build ended the match with 1474 units instead of 1197, so it did more work in less time.

1.5.2.4
-------

**Added: a shield layer (Protoss plasma shields / SC2 shields)**

- **Added**: a unit may now carry a **shield pool** in front of its hit points. Incoming damage is subtracted from the shield first; only the overflow reaches the HP. The new rules keywords are ``shield_max`` (pool size), ``shield_start`` (the shield the unit spawns with), ``shield_regen`` (points restored per tick), ``shield_regen_cd`` (delay between two ticks), ``shield_regen_ready`` (wind-up before the first tick) and ``shield_pierce`` (damage that ignores the **defender's** shield pool entirely -- a psi storm, for example).
- **Added**: the shield regenerates **out of combat**. Taking damage resets the regeneration timer, so a unit only recovers its shield after ``shield_regen_ready`` + ``shield_regen_cd`` seconds without being hit -- exactly the StarCraft plasma shield behaviour.
- **Added**: an upgrade may raise the pool with the existing ``effect bonus shield_max N`` row. The bonus scales the **current** shield as well, so a unit that already carries a shield is not left with a stale, smaller pool after the research.
- **Scope**: ``soundrts/combat/damage_effects.py``, ``soundrts/worldunit/world_status_update.py``, ``soundrts/worldunit/worldcreature.py``, ``soundrts/worldupgrade/attribute_effects.py``, ``soundrts/definitions.py``.

**Added: warp-in and the nydus canal (instant unit summoning)**

- **Added**: a building can now teleport units onto a remote square. The Protoss **warp gate** and the Zerg **nydus canal** are the same engine primitive, and neither of them is hardcoded -- the building declares what it may summon.
- **Added**: the new rules keywords are ``warp_in_types`` (the unit types it may summon), ``warp_in_charge`` (how many units before a recharge is needed), ``warp_in_recharge`` (the recharge time in seconds), ``warp_in_needs_field`` (the build field the destination square must carry -- ``psi`` for the warp gate, ``creep`` for the nydus), ``warp_in_field_radius_m`` (the radius of the field the building projects), ``warp_in_effect`` (an effect class deployed at the destination) and ``warp_in_skill`` (the order keyword, ``warp_in`` or ``nydus_in``).
- **Added**: a building that declares ``warp_in_types`` automatically gets the matching order in its command menu -- right-click the building, pick the unit type, then pick the destination square. The destination must carry the required build field and lie inside ``warp_in_field_radius_m``.
- **Scope**: ``soundrts/world_warp_in.py``, ``soundrts/worldorders/warp_in.py``, ``soundrts/definitions.py``.

**Added: burning structures (low-HP buildings catch fire)**

- **Added**: a building whose hit points fall below a threshold now catches fire and keeps losing hit points until it explodes -- the StarCraft 1 / 2 "burning building" behaviour. The new rules keywords are ``burn_hp_threshold_pct`` (the percentage of the maximum HP below which the fire starts; 33 by default), ``burn_damage`` (the HP lost per tick) and ``burn_interval`` (the seconds between two ticks).
- **Scope**: ``soundrts/world_building_burn.py``, ``soundrts/worldunit/world_status_update.py``, ``soundrts/definitions.py``.

**Improved: the StarCraft mod now supports both StarCraft 1 and StarCraft 2**

- **Added**: the StarCraft mod rules file now carries **plasma shields** on the Protoss units and buildings, and the ``protoss_plasma_shields`` upgrades 1 to 3 raise the shield pool.
- **Added**: the SC2 roster is filled in -- Orbital Command, MULE, Reaper, Banshee, Raven, Cyclone, Sentry, Stalker, Immortal, Void Ray, Baneling, Infestor, Ravager, Viper and Brood Lord.
- **Added**: the warp gate and the nydus buildings, wired into the command menu.
- **Changed**: the combat units no longer body-block each other (``collision 0`` on the light / armored / massive base classes), which is the StarCraft movement model. Buildings still block.
- **Changed**: the Zerg soldiers and workers get natural out-of-combat regeneration (``hp_regen 0.5``, ``hp_regen_cd 5``, ``hp_regen_ready 8``) through a new ``zerg_unit`` base class.
- **Scope**: ``mods/starcraft/rules.txt``, ``res/ui/style.txt``, ``res/ui*/tts.txt``.

**Added: the new keywords are documented**

- The modding guide gained a **"StarCraft modding primitives"** section covering the shield layer, warp-in / nydus, burning structures, out-of-combat regeneration and unit collision, with a table and a rules example for each. It was written in **all 5 documentation languages** (English, Chinese, Spanish, Italian and Brazilian Portuguese).
- **Added**: regression tests for every new primitive: ``test_starcraft_shields.py``, ``test_starcraft_warp_in.py`` and ``test_starcraft_building_burn.py``, plus the release-note audit ``test_changelog_1524.py``.
- **Scope**: ``doc_src/src/*/mod/modding.rst``.

**Fixed: with a formation, units announced "attacking" without attacking, and some stalled halfway**

- **Problem**: after giving the army a formation, an order to move or attack made the interface announce "attacking XXX" over and over while the units neither fought nor advanced. Sometimes a few units simply stopped half-way and never caught up with the main force -- e.g. in the ``测试2`` save, of 28 combat units marching to a1, **exactly 3 archers always stalled in d2**. Without a formation this never happened.
- **Cause 1 (the formation slot test ran out of bounds)**: a formation slot is turned into a zoom sub-square target (``ZoomTarget``). ``zoom_cell_contains()`` decided "is this point in the same sub-square?" by folding the coordinates into a cell index and clamping it to the grid, **without first checking that the point really lies inside the target square**. A unit still in d2 (four squares away from a1) was therefore folded onto the **edge cell** of a1, ``contains()`` reported "arrived", and the ``go`` order completed -- the unit stopped for good. A line formation squeezes the slots against the square border, so every unit landing on the same corner cell was hit at once.
- **Cause 2 (stand ground refused to cross squares)**: ``formation_stand_ground()`` only looked at whether the unit was in ``guard`` mode and ignored an **explicit cross-square order** from the player. Ordering a melee unit to attack a castle in the next square was vetoed by the "never leave this square" rule, so the unit stood still while the interface announced "attacking castle".
- **Cause 3 (the slot was further from the target than the weapon range)**: the units at the ends of a wide line can be more than ten metres from the target (a castle) -- further than their own weapon range. Holding the slot for ever meant never getting into range: again "attacking" on screen, no damage in reality.
- **Cause 4 (the counterattack action starved the other orders)**: a stand-ground unit hit by a distant attacker built an ``AttackAction`` against an attacker it could **never reach**. That action never finishes, and ``update()`` skips ``_execute_orders()`` while an ``AttackAction`` runs, so the unit's own move / attack orders were starved for good.
- **Fix**: ``zoom_cell_contains()`` and ``ZoomTarget.contains()`` now require the queried point to **lie inside that square's own bounds** and reject anything outside; ``formation_stand_ground()`` takes a ``target`` argument, so an explicit cross-square order lifts the "never leave the square" veto; the new ``_slot_can_reach_target()`` and ``_close_in_on_target()`` make a unit close the distance when its slot lies beyond its weapon range instead of holding the slot; the new ``_can_reach_attacker()`` stops an unreachable attacker from creating a dead-end action (and clears ``last_attacker``), so being hit again re-arms it.
- **Scope**: ``soundrts/worldroom.py``, ``soundrts/world_formation.py``, ``soundrts/worldunit/world_movement.py``, ``soundrts/worldunit/world_ai_decision.py``, ``soundrts/worldorders/movement.py``.

**Fixed: loading a save put the camera back on the spawn square**

- **Problem**: the player was looking at a given square (say ``d1`` or ``10,5``) when saving; loading that save snapped the camera back to the spawn point (the town centre on a1).
- **Cause**: ``_Savable.__getstate__()`` strips the whole ``interface`` from the pickle (it carries the pygame surface and the thread state, so it cannot be serialized), and **the square the view is on is ``interface.place``** -- it went with it. On load, ``set_obs_pos()`` fell back to ``_initial_observer_place()``, which returns the square of the first controllable unit, i.e. the spawn point.
- **Improvement**: the new ``soundrts/clientgame/focus_persistence.py`` snapshots the focus into **plain data** (the square id, plus the optional zoom sub-square coordinates) and stores it in the save's ``_saved_focus`` field; on load the square is looked up by id and ``interface.place`` is restored, with the free camera re-centred on it. Older saves have no such field, so the restoration is simply skipped for them and nothing breaks.
- **Scope**: ``soundrts/clientgame/focus_persistence.py``, ``soundrts/game.py``.

**Fixed: the restored square was announced as "unknown" after loading a save**

- **Problem**: with the focus restored, loading a save whose focus was on ``10,5`` made the client announce "10 , 5 , unknown" first.
- **Cause**: the announcement happened before the server's first fog-of-war data (``voila`` event) had arrived, so ``scouted_squares`` was still empty and the square was reported as unexplored.
- **Improvement**: ``GameInterface`` gained a ``_fog_synced`` flag, set when the first ``voila`` arrives; the restored focus is no longer announced immediately but queued in the pending-announcement slot the client main loop drains every frame, flagged "wait for the fog". ``flush_pending_square_announce()`` only speaks once the fog data is in; if the player has already moved to another square by then, the announcement is dropped.
- **Scope**: ``soundrts/clientgame/game_interface_base.py``, ``soundrts/clientgame/game_navigation.py``, ``soundrts/clientgame/focus_persistence.py``.

**Fixed: the neutral camp of AoE2 DE "Joan of Arc" chapter 2 attacked the player**

- **Problem**: the Orleans h7 outpost (militia + watch tower) of chapter 2 was drawn as **neutral** in the interface yet attacked the player on sight; as soon as the player hit it, it turned into "Franks".
- **Cause 1 (the map slots were off by one)**: the Blois camp was split over **three** ``computer_only`` lines while the map only declared nine ``trigger computerN`` lines. ``trigger computerN`` binds by **file order** to the N-th ``computer_only`` line, so the extra line shifted every later slot by one: Orleans h7 received the **enemy** alliance (while still carrying the ``neutral`` keyword, hence drawn as neutral but behaving as an enemy), the Burgundy f3 outpost received the player's own alliance (so it never attacked), the Blois monastery received the enemy alliance, and the English l6 outwork had no trigger at all and stayed on the default ``ai`` alliance.
- **Cause 2 (aliases were resolved by position)**: even with a name on the slot, the engine looked the player up by **position** in the ``world.players`` list. A defeated computer is removed from that list, so the list shrinks and every **later** alias silently points at the **wrong** slot -- chapter 2 has a "no enemy left" defeat trigger, so wiping out the small f3 outpost was enough to make ``orleans_h7`` resolve to the English k5, and objective 2's ``transfer_units orleans_h7 player1`` handed the **English castle and army** to the player.
- **Cause 3 (faction and alliance are different things)**: ``note_combat_with`` clears the ``neutral`` flag once the camp has been struck, so the player saw "Franks" -- the Frankish *faction* and "alliance 1 / alliance 2" are independent, and two Frankish factions can easily be enemies.
- **Improvement (engine)**: the ``computer_only`` line accepts a new ``name <alias>`` keyword, so a map can write ``trigger <alias> ...`` directly and the alias survives inserting or removing a ``computer_only`` line; the engine binds each slot to the Player it created **by object identity** (``world.computer_slot_players`` / ``world.human_slot_players``), so aliases no longer depend on the position in a list that shrinks; map loading gained two **diagnostics** -- a warning when a ``trigger computerN`` mentions a square owned by another slot, and a warning when a slot's alliance contradicts its own ``neutral`` nature (a neutral camp on the enemy alliance, a hostile camp on the player's alliance).
- **Improvement (map)**: ``mods/aoe2/single/Joan of Arc/2.txt`` merges the two Blois lines into one, restoring the nine slots; every slot now carries an alias and every trigger refers to it by alias.
- **Scope**: ``soundrts/world/world_map.py``, ``soundrts/world/world_core.py``, ``soundrts/world/world_objects.py``, ``soundrts/worldplayerbase/triggers.py``, ``mods/aoe2/single/Joan of Arc/2.txt``.

**Fixed: Joan of Arc chapter 2, objective 3 "advance to Castle Age" was impossible**

- **Problem**: the player reported "my main objective 3 -- advance to Castle Age -- cannot be completed, because there is no Town Center".
- **Cause**: the chapter started the player with **not a single building**. Only ``town_center`` and ``townhall`` declare ``can_advance feudal_age castle_age imperial_age``, so without a Town Center the age-up menu had **no "advance to Feudal Age" entry at all**, there was no warehouse for the peasants to deposit what they gathered, and no build menu for a house, a mill or a farm. The only way to own a Town Center was to finish objective 2 (escort the trade carts from Blois to Orleans, about fifteen squares of walking) -- and by then the player still had to afford 500 food for Feudal plus 800 food and 200 gold for Castle, from a map whose only food was a **finite** 200-food orchard, with no mill and no farm either (a mill needs a Town Center, a farm needs a mill). The chapter was **unwinnable by construction**.
- **Improvement (engine)**: ``soundrts/world_build_rules.py`` gained ``_auto_enable_farm_cultivation()``: a gathering building that declares ``auto_cultivate`` (a farm) enters automatic cultivation as soon as it exists. Previously a farm's ``current_production_mode`` was ``None``, a case ``world_status_update.py`` had no branch for, so once the 175 food were harvested the farm was **never replanted**: the player had to click "start automatic cultivate" on every single farm by hand, and any forgotten farm produced no more food for ever.
- **Improvement (map)**: Chinon now starts as a real French town, like the other Joan chapters: a Town Center, 4 peasants, 4 houses, a mill, 3 farms and 300 gold / 300 wood / 1000 food / 150 stone; Orleans h6 gets a mill and 2 farms, h7 gets a market (Castle Age requires "two different feudal-age buildings", and the market completes the pair with the watch tower); the map also gains two orchards (g6 / h5, 300 food each).
- **Scope**: ``soundrts/world_build_rules.py``, ``mods/aoe2/single/Joan of Arc/2.txt``.

**Fixed: Joan of Arc chapter 2, objective 4 "destroy one English Castle" completed for free**

- **Problem**: right after objective 2, objective 4 completed on its own -- the player had not destroyed any English castle; the English castle and army had ended up belonging to the player because of the slot misalignment described above.
- **Cause**: ``enemy_building_destroyed <square> <type>`` means "there is no **enemy** building of this type on that square any more", so it also becomes true when the building merely **changes owner** (hand-over / capture): the building is no longer an enemy building, but it was not destroyed either.
- **Improvement**: the condition of objective 4 now also requires ``(killed_target k5 1 aoe_castle enemy)`` (and the same for l5), so the castle must actually have been **destroyed** by the player's side.
- **Scope**: ``mods/aoe2/single/Joan of Arc/2.txt``.

**Verification**

- ``soundrts/tests/test_formation_slot_and_save_focus.py`` -- new tests: a formation slot must not mistake another square's coordinates for "inside the slot", a whole line formation reaches the far square, the focus survives a save round trip, no square is announced while the fog is unknown, and the pending announcement is dropped when the player moved on.
- ``soundrts/tests/test_joan_ch2_computer_slots.py`` and ``soundrts/tests/test_joan_ch2_computer_slots_runtime.py`` -- new tests: the square / alliance / neutral flag of all nine slots of chapter 2 are checked one by one, aliases resolve correctly at runtime, the neutral h7 camp does not treat the player as an enemy while the hostile f3 outpost does, and both engine diagnostics do fire.
- ``soundrts/tests/test_joan_ch2_objective3_reachable.py`` -- new test: builds the real chapter 2 world and asserts step by step that the player starts with a Town Center, with population headroom, with a mill and farms, that the farms replant themselves when harvested empty, that after the Orleans hand-over the player owns two different feudal-age buildings, and that both age-ups can be paid for.
- ``soundrts/tests/test_joan_ch2_objective4_requires_destruction.py`` and ``soundrts/tests/test_joan_ch2_full_flow.py`` -- new / extended tests: objective 4 must **not** complete when the castle merely changed owner, and must complete when it is really destroyed.

1.5.2.3
-------

**Added: scenario content that branches on the difficulty**

- **Added**: the engine can now branch the *content* of a scenario on the difficulty the player picked, exactly like the AoE2 Definitive Edition original. The new trigger condition is ``(difficulty <level>)``: ``(difficulty standard)`` is true only on the standard tier, ``(difficulty >= hard)`` is true from the hard tier upwards (and therefore also on the extreme tier), and ``(difficulty != easy)`` is true on everything but the easy tier. A trigger takes exactly **one** condition, so compound tests use the boolean combinators ``(and ...)`` and ``(or ...)`` -- for example ``(and (difficulty >= hard) (timer 30))`` is "from the hard tier upwards **and** after 30 timer ticks".
- **Added**: the ``story`` **semantic tier**. ``(difficulty story)`` is true on **easy and standard** -- the two tiers that get the DE "standard tier bonus". The easy tier is the equivalent of the DE's Story mode and is even more generous than standard, so both tiers receive the bonus. ``story`` has no ordering, so ``(difficulty >= story)`` is always false; only equality and inequality work with it. The exact comparison ``(difficulty standard)`` keeps its old meaning: it matches the standard tier only.
- **The five tiers**: the difficulty keys of the single-player campaign are ``easy``, ``standard``, ``moderate``, ``hard`` and ``extreme``, in that order (``easy < standard < moderate < hard < extreme``). That is what a map script writes, for example ``(difficulty standard)``, ``(difficulty moderate)``, ``(difficulty >= hard)`` or ``(difficulty extreme)``.
- **Added**: the trigger action ``(remove_unit <square> <type> [count])``. It deletes units or buildings of that type standing on that square, using the same ``is_a`` matching as the rest of the engine (so ``man_at_arms`` is deleted by ``militia``), and it really deletes them: the object is removed from its owner's roster and its population is given back, which also unblocks paths deterministically. Until now the engine could only remove *items* from the ground (``remove_ground_item``), so "on Standard there are no Guard Towers in the Burgundian town" could not be expressed at all.
- **Scope**: ``soundrts/worldplayerbase/triggers.py``, ``soundrts/coop_difficulty.py``.

**Improved: the single-player campaign difficulty is back to five tiers**

- **Changed**: the single-player campaign offers **five** difficulty tiers again -- easy, standard, moderate, hard and extreme -- and the extreme tier is kept. The DE campaigns only have three difficulties, but that must not cost the player the two extra tiers.
- **Changed**: the DE "standard tier bonus" is expressed with the new ``story`` semantic tier, which covers **easy + standard**, so the bonus is not silently lost now that easy is selectable again.
- **Scope**: ``soundrts/coop_difficulty.py``, ``soundrts/campaign.py``.

**Added: the AoE2 campaigns' difficulty differences, chapter by chapter**

All three AoE2 campaigns -- **19 chapters** in total -- now follow the AoE2 Definitive Edition original's documented "Differences between difficulty levels". The differences are implemented with the new trigger conditions and the new ``remove_unit`` action; where the DE's effect has no direct counterpart in a local chapter, the mapping is documented in the map file itself.

- **El Cid** (``mods/aoe2/single/El Cid/``), 6 chapters: chapter 1 *Brother against Brother* (the player begins with Murder Holes on the story tier), chapter 2 *The Enemy of my Enemy* (no difference), chapter 3 *The Exile of the Cid* (the player is given a Trebuchet for the GATA camp on the story tier), chapter 4 *Black Guards* (King Alfonso's base has a Castle and the player begins with Murder Holes on the story tier), chapter 5 *King of Valencia* (no difference), chapter 6 *Reconquista* (the starting fleet differs per tier: 3 war galleys / 3 fast fire ships / 2 siege rams / 4 pikemen on the story tier, 3 war galleys / 3 fire ships / 2 capped rams / 4 pikemen on moderate, 2 war galleys / 2 fire ships / 2 battering rams on hard and extreme).
- **Joan of Arc** (``mods/aoe2/single/Joan of Arc/``), 6 chapters: chapter 1 *An Unlikely Messiah* (no Guard Towers in the English outposts on the story tier), chapter 2 *The Maid of Orleans* (Murder Holes from the hard tier upwards), chapter 3 *The Cleansing of the Loire* (no Scorpion on the story tier, one Capped Ram on moderate, one Capped Ram plus one Battering Ram on hard and extreme), chapter 4 *The Rising* (no difference), chapter 5 *The Siege of Paris* (no Onager or Trebuchet in the central fortress and no Onager in the ambush on the story tier; a Keep, a Bombard Tower and two Monks on hard and extreme), chapter 6 *A Perfect Martyr* (the player gets 2 trebuchets and 6 bombard cannons, halved to 1 trebuchet and 3 bombard cannons on hard and extreme; the English siege ring gets 3 bombard cannons and a Guard Tower on hard and extreme; the English build a second Town Center after 15 minutes on hard and extreme, expressed as ``(and (difficulty >= hard) (timer 30))``).
- **William Wallace** (``mods/aoe2/single/William Wallace/``), 7 chapters: chapter 4 *Research and Technology* (above Standard the English militia that attack are replaced with Men-at-Arms); the other six chapters have no documented difference and are unchanged.
- **Scope**: ``mods/aoe2/single/El Cid/``, ``mods/aoe2/single/Joan of Arc/``, ``mods/aoe2/single/William Wallace/``.

**Fixed: a trigger-granted tech now really reaches the units the player owns**

- **Fixed**: ``(add_units <tech>)`` used to only append the tech name to ``player.upgrades``; the buildings and units the player already owned kept their unmodified stats. The tech is now actually applied to the existing units -- Murder Holes really removes the minimum range of the watchtowers and castles the player inherits, instead of merely being "recorded".
- **Scope**: ``soundrts/worldplayerbase/triggers.py``.

**Fixed: the AoE2 campaign scripts had silent failures and stale text**

The Joan of Arc and William Wallace campaigns were audited against the AoE2 Definitive Edition original chapter by chapter. Several defects were found that made the chapters behave differently from the original — or not behave at all — and they are all fixed now.

- **Fixed**: in *William Wallace* chapter 7 (the castle chapter) a ``(victory)`` was fired the moment the player finished building a castle, which ended the chapter long before its second objective could be reached. The victory now comes from the objective manager, like in every other chapter.
- **Fixed**: in *Joan of Arc* chapter 4 the loss condition used ``(campaign_defeat)``, which is **not** an action the engine knows. The trigger looked like it worked but did nothing at all, so the chapter could not be lost. It is now ``(defeat)``, so losing the Dauphin really ends the chapter.
- **Fixed**: in *Joan of Arc* chapter 2 the trade-cart deadline was written ``(timer 600)``, but that timer is multiplied by the map's ``timer_coefficient 40`` — the deadline was therefore 24 000 game seconds (400 minutes), i.e. dead code. It is now ``(timer 15)``, which is exactly the intended 600 seconds.
- **Fixed**: *Joan of Arc* chapter 1 had a single objective for what the original splits into two distinct tasks: reaching Robert's garrison at Vaucouleurs, and then delivering the holy letter to the Dauphin at Chinon. The chapter now registers both, as objective 1 (text id ``8820``) and objective 2 (text id ``8821``).
- **Fixed**: *Joan of Arc* chapter 2's introduction text still described the chapter's *old* design (militia and watch towers) instead of what the chapter actually is now — leading the convoy to Blois, ferrying it across the Loire to Orleans and raising your own town to the Castle Age. The text (id ``8811``) was rewritten in **all 13 languages** of the campaign. The chapter's population cap was also set to the Castle Age limit of 125 with ``global_population_limit 125``.
- **Fixed**: *Joan of Arc* chapter 4's second objective used the text of a different chapter's "defeat the ambush" objective, and the cut scene played when the relic was delivered was the *Orleans* castle cut scene. Both are now dedicated entries: objective 2 uses id ``8904`` ("escort the Dauphin to the Reims cathedral") and the cut scene uses id ``8905`` ("the consecration of the Reims altar"), written in **all 13 languages**.
- **Fixed**: in the *William Wallace* chapters 1, 4, 5, 6 and 7 the English were trigger-only computers: they had a starting force but **no AI at all**, so they stood still and never attacked. They now get a real AI (``(ai intermediate)``) and — in the chapters where they need one — a town center, houses, a farm, a barracks, an archery range and starting resources, so the English can actually build and assault.
- **Fixed**: *William Wallace* chapter 6 had no trade economy: the player had no market, no mill and no trade cart, and the Scottish ally's payment for the relics was never scripted. The chapter now provides the market, the mill and the trade cart, and the ally pays the player a tribute when each relic is delivered.
- **Scope**: ``mods/aoe2/single/Joan of Arc/``, ``mods/aoe2/single/William Wallace/``.

**Added: unknown trigger keywords now warn instead of failing silently**

- **Added**: a trigger action whose keyword the engine does not know used to be dropped without a word. A misspelled action such as ``(campaign_defeat)`` therefore looked like it worked while doing nothing. The engine now logs a warning naming the unknown keyword. The warning is emitted once per keyword and trigger owner, so a trigger that fires every second does not flood the log.
- **Scope**: ``soundrts/worldplayerbase/triggers.py``.

**Added: scriptable camera, highlights, fog reveal and tribute**

Four new trigger actions give a campaign script control over what the player *sees* and over the flow of resources between allies. They are engine primitives and work in any mod, not only in the AoE2 campaigns.

- **Added**: ``(camera <square>)`` moves the player's view to a square and selects it. It is a purely client-side effect — the server only sends the square id — so it can never desynchronise the game.
- **Added**: ``(flash <square> [r,g,b])`` draws a temporary expanding ring on a square, to pull the player's attention to a place. The colour is optional and defaults to a warm yellow ``255,220,90``.
- **Added**: ``(reveal_map)`` lifts the fog of war over the whole map, and ``(reveal_area <square> [radius])`` lifts it over a neighbourhood of *radius* squares (default 1, i.e. the square itself; omit the square to reveal everything). Revealed terrain becomes *explored* terrain, exactly like the cheat-mode "show whole map"; it does not change the win/lose conditions.
- **Added**: ``(tribute <resource> <amount> <target>)`` moves resources from the trigger's owner to the *target*. The resource is named either by its engine-internal name (``resource1`` … ``resourceN``) or by one of the names the mod declares in ``parameters resource_names`` (``gold``, ``wood``, ``food``, ``stone`` in AoE2). Two extra forms make the direction explicit when the trigger's owner is *not* the payer: ``(tribute from <payer> <resource> <amount> <receiver>)`` and ``(tribute to <payer> <resource> <amount> <receiver>)``. Nothing is transferred when the payer does not have enough — the amount is clamped to what is actually there.
- **Scope**: ``soundrts/worldplayerbase/triggers.py``, ``soundrts/clientgame/game_resources.py``, ``soundrts/clientgame/game_visual_fx.py``, ``soundrts/clientgamegridview.py``.

**Documentation**

- The map-making documentation now describes the ``(difficulty ...)`` trigger condition and the ``(remove_unit ...)`` trigger action, in all five documented languages: ``doc_src/src/zh/mod/mapmaking.rst``, ``doc_src/src/en/mod/mapmaking.rst``, ``doc_src/src/es/mod/mapmaking.rst``, ``doc_src/src/it/mod/mapmaking.rst``, ``doc_src/src/pt-BR/mod/mapmaking.rst``.
- The map-making documentation now also describes the new ``(camera ...)``, ``(flash ...)``, ``(reveal_map ...)``, ``(reveal_area ...)`` and ``(tribute ...)`` trigger actions, and the warning the engine now logs for an unknown trigger keyword, in the same five languages.

**Verification**

- ``soundrts/tests/test_campaign_difficulty_tiers.py`` -- the new test loads all **19 chapters** on all five difficulty levels and asserts chapter by chapter that the story tier really gets the standard-tier bonus, that the harder tiers really get the extra enemies, and that the chapters the DE lists as "no difference" do not branch at all.
- ``soundrts/tests/test_difficulty_trigger.py`` -- updated for the five tiers and the ``story`` semantic tier, plus new tests for the ``(remove_unit ...)`` action (type matching through the ``is_a`` chain, the count argument, the square name, and the deterministic deletion order).
- ``soundrts/tests/test_changelog_1523.py`` -- the audit test: it checks that all five languages' release notes name every topic of this release, and that the engine really behaves as described.
- ``soundrts/tests/test_campaign_script_primitives_and_fixes.py`` -- the new test for this batch of fixes: it exercises the ``(camera ...)``, ``(flash ...)``, ``(reveal_map ...)``, ``(reveal_area ...)`` and ``(tribute ...)`` actions (including the ``from`` form and the clamping at zero), asserts that an unknown trigger keyword is warned about and warned about only once, checks the eight fixed map defects chapter by chapter, verifies the Wallace tribute really reaches the player's purse, checks the new Joan text ids in **all 13 languages**, and builds all 6 Joan and all 7 Wallace chapters.

1.5.2.2
-------

**Added: the AoE2 DE story campaign "El Cid"**

- **Content**: a sixth AoE2 campaign, taken from the "El Cid" campaign of *Age of Empires II: The Conquerors* (Definitive Edition). It has six chapters, each written from the real scenario facts on the Age of Empires Series Wiki: chapter 1, *Brother against Brother* (1072 — the tournament where the Cid, on foot, wins his trial by combat, then rides out again on Babieca); chapter 2, *The Enemy of my Enemy* (1081 — Toledo has rebelled, and the Cid must buy the iman's help with four holy relics); chapter 3, *The Exile of the Cid* (1082–1084 — the Cid is in exile and walks into the city of Tahar alone); chapter 4, *Black Guards* (1086–1089 — escort King Alfonso home while destroying the six Black Guard docks); chapter 5, *King of Valencia* (1087–1094 — Denia cannot be held, so the Cid flees south across the Ebro towards Valencia); chapter 6, *Reconquista* (1094 — Ximena Díaz holds Valencia while the Wonder must be finished before the siege ends).
- **Civilization switching**: this campaign changes civilization between chapters — Spanish in chapters 1, 2, 5 and 6, Saracens in chapters 3 and 4. The map files therefore support a new ``player_faction <faction>`` keyword: ``campaign.txt``'s ``default_faction`` applies to the whole campaign, but a map's own ``player_faction`` wins for that chapter. The engine previously only had the campaign-wide default and could not express "switch civilization halfway through".
- **Trigger comparison operators**: the map parser used to warn about ``>=`` in ``(var x >= 3)`` as if it were an unknown unit type. The comparison operators (``==`` ``!=`` ``<=`` ``>=`` ``<`` ``>``) are now recognised as operators and no longer misreported.
- **Companion files**: a campaign-local ``rules.txt`` (the Cid himself, the mounted El Cid Campeador, the Cid's body, the castle of Valencia and the other ``npc_*`` units), ``campaign.txt``, ``ui/style.txt`` (place and person names), and ``ui*/tts.txt`` in **13 languages** (English, German, Spanish, French, Italian, Brazilian Portuguese, Polish, Czech, Slovak, Russian, Ukrainian, Belarusian, Vietnamese and Chinese).
- **Scope**: ``mods/aoe2/single/El Cid/``, ``soundrts/game.py``, ``soundrts/world/world_map.py``, ``soundrts/tests/test_el_cid_campaign.py``.
- **Verification**: new ``soundrts/tests/test_el_cid_campaign.py`` — chapter by chapter it checks that the maps parse, that the grid size is right, that no path wraps around, that the objective bookkeeping (primary / secondary) is coherent, that the chapter's civilization matches the DE original, that every ``npc_*`` unit has a name in ``ui/style.txt`` (without one it can neither be selected nor targeted), that every referenced TTS id exists in the English file and in all 12 localised folders, and that the Cid's TTS ids do not collide with the other two AoE2 campaigns.

**Fixed: civ-unique techs leaking onto other civs' units**

- **Problem**: the Briton trebuchet offered "First Crusade", a Sicilian unique tech. ``first_crusade`` is researched by the Sicilian donjon, but the donjon is not a race-table skin of any civ (the Sicilians raise it through ``sicilian_villager``'s ``can_build``), so ``is_tech_researchable_by_player()`` skipped the race check and fell back to inspecting ``donjon.can_research`` directly. That authorized the tech for every one of the 42 civs.
- **Fix**: the fallback now also checks that the civ can actually reach the maker: either the race table maps the maker for this civ, or one of the civ's own units lists it in ``can_build``. A civ that cannot raise a building can never research what that building researches.
- **Measured**: against an independent ground truth derived from the mod data (race table + ``can_build`` + ``can_research``) for all 42 civs x 249 techs: 207 mismatches fixed, 0 introduced. At the attribute-panel level the filter now removes 11460 leaked entries and shows 0 techs the civ cannot research.
- **Scope**: ``soundrts/attributes/utils.py``, ``soundrts/definitions.py``, ``soundrts/tests/test_can_use_tech_civ_filter.py``.

**Fixed: the 0.txt prologue never showed up in the campaign menu and the first mission could not be unlocked**

- **Problem**: the single-player campaign menu had three overlapping defects that made it impossible to start a campaign. First, the menu loop used ``continue`` to skip every ``CutSceneChapter``, so the 0.txt prologue did not appear in the menu at all and the player had no way to play it. Second, the "currently playable" branch was dead code: the menu used ``ch_idx <= bookmark`` for "completed" and ``ch_idx == bookmark`` for "currently playable", and ``chapters[0]`` was precisely the skipped prologue — so "currently playable" never matched a mission chapter and the first mission stayed "locked" forever. Third, ``unlock_next()`` stored the index of the chapter that had just been completed, so the chapter you had just finished was shown as "currently playable" and the real next chapter fell behind the bookmark as "locked", and the campaign could not advance.
- **Fix**: the bookmark now means one thing everywhere: "the index of the next playable chapter in ``chapters``", matching the existing co-op campaign path (``unlock_next_coop`` / ``_available_coop_chapters``): index < bookmark -> completed, index == bookmark -> currently playable, index > bookmark -> locked. ``unlock_next()`` advances to the next playable chapter and skips cut-scene chapters (a cut scene does not occupy a playable slot). The 0.txt prologue now shows up and can be selected (cut scenes do not count towards the bookmark; they are only an entry point).
- **Also fixed**: five file-handle leaks in the ``campaigns.ini`` read/write path — the objects returned by ``open()`` were neither closed by ``configparser`` nor by us, which exhausts handles quickly on Windows and made pytest escalate ``ResourceWarning`` into an error. Using ``with`` also matches the ``encoding="utf-8"`` style already used in ``campaign_hero.py``.
- **Verification**: new ``soundrts/tests/test_campaign_chapter_unlock.py`` — it builds the real campaign menu and checks it chapter by chapter. On a fresh save 8800 (the prologue) is selectable and 1–6 are all "locked"; after playing 0.txt, 8800 is "completed", chapter 1 is selectable and "continue" points at chapter 1; after finishing chapter 1, chapter 1 is "completed", chapter 2 is selectable and "continue" advances to chapter 2. All six campaigns (Joan of Arc, William Wallace, Raynor, nathan tech, crazyMod, sc_campaign) were checked chapter by chapter, including mid-campaign cut scenes (nathan ch13) and random-map chapters (Raynor ch29).
- **Scope**: ``soundrts/campaign.py``, ``soundrts/tests/test_campaign_chapter_unlock.py``.

**Fixed: the attributes screen announced "damage bonus" for hit-rate bonuses**

- **Problem**: the label for an ``*_vs`` row in the attributes screen was guessed from the attribute name -- "does it contain ``mdg`` or ``rdg``?". ``rdg_hit_rate`` (ranged hit rate) obviously contains ``rdg``, so its label was set to ``RDG_VS`` (``4406`` "ranged damage bonus") -- a **hit rate** was announced as a **damage bonus**. In the trebuchet's attributes screen (``rdg_hit_rate_vs building 65``) the player heard "ranged damage bonus versus building 65", while the correct wording is "ranged hit bonus versus building 65".
- **Blast radius**: the guess mislabelled **every** ``rdg_`` / ``mdg_`` attribute whose meaning is not damage -- hit rate, dodge rate, attack interval, range, crit rate, armour pierce, charge damage. Thirty labels were all announced as "melee/ranged damage bonus".
- **Fix**: the label is no longer guessed. ``STAT_TTS_NAMES`` in ``soundrts/attributes/utils.py`` already holds the authoritative mapping for every ``*_vs`` attribute (``mdg_hit_rate_vs`` -> ``MDG_COVER_VS``, ``rdg_hit_rate_vs`` -> ``RDG_COVER_VS``, ...), and ``VsHandler._vs_msg_for_attr()`` now looks there first, only falling back to the old guess for attributes the table does not know.
- **Scope**: ``soundrts/attributes/vs_handler.py``.
- **Verification**: new ``soundrts/tests/test_vs_handler_hit_rate_labels.py`` -- asserts that the ``*_vs`` labels of hit rate / dodge rate are **not** the damage labels, that the damage labels themselves are unchanged, that ``_bonus`` variants still carry the word "bonus", and builds the Chinese spoken text from the real ``res/ui-zh/tts.txt`` to confirm it says "ranged hit" and not "ranged damage".

**Improved: the test suite no longer depends on import order**

- **Problem**: ``soundrts/lib/resource.py`` builds the global ``res`` singleton at *import* time, and that construction calls ``load_rules_and_ai()`` -> ``rules.load(<base rules>)``. The ``rules`` object is a process-wide singleton, so importing the module **replaces** whatever rules a test module had loaded. When that import happened lazily -- inside a fixture -- it could land after a module-scoped fixture had already installed the AoE2 mod rules, and the AoE2 tables were silently replaced by the base ones: the ``scorpion`` class disappeared from the rules and ``rules.get("scorpion", "can_use_tech")`` returned nothing.
- **Fix**: the resource stack is now imported at *conftest import time*, which makes the base-rules load a one-off event that happens during collection, before any fixture can install mod rules. The test suite is now order-independent with respect to this import.
- **Scope**: ``soundrts/tests/conftest.py``.

1.5.2.1
-------

**Changed: the rollback snapshot netcode is gone, the game is back to deterministic lockstep**

- **Problem**: rollback is an architecture designed for fighting games (and later for a handful of RTS games), and the measurement on this project showed that it cost more than the problem it solved. Measured against a real server, real clients and real sockets: the snapshot costs **48.4 ms per frame** on the large map ``cw1`` -- 16% of the 300 ms frame budget permanently occupied -- while it is only 1.95 ms per frame on ``jl1``; keeping a 64-frame history costs 27 MB on ``jl1`` and **260 MB** on ``cw1``. And the problem it was meant to solve ("a long pause can still be rolled back") **cannot be reached** on ``cw1``: one snapshot is about 4.1 MB, so a 256-frame window means about 1 GB of memory, and re-simulating a 58-second pause (193 frames) extrapolates to **10.9 seconds of freeze**. The rollback depth is not a free parameter -- the map size locks it down on both memory and CPU.
- **Decision**: go back to **deterministic lockstep** -- the server waits until every player has handed in the orders for the turn and then broadcasts them to everyone. That is what the classic real-time strategy games have always done (Age of Empires 1/2/4, StarCraft 1/2 -- see the 1.5.1.9 release notes). The "wait for the slowest player" price is not as bad as it sounds: the server scales ``fpct`` with the ping, so a 200 ms ping means a 2-frame turn (600 ms) and 300 ms or more means 3 frames (900 ms). At low latencies lockstep hides itself quite well.
- **Fix**: the whole ``soundrts/net/`` package (``rollback.py``, ``snapshot.py``, ``session.py``, ``input_stream.py``, ``headless.py``) is gone, together with the protocol negotiation and the protocol revision numbers (``negotiate_protocol``), the ``input`` command, the client-prediction and snapshot-rollback loop, and the ``use_rollback_netcode`` setting. The multiplayer data path is back to the ``Orders`` barrier plus the ``all_orders`` broadcast. **There is no snapshot, no history window and no re-simulation, so the state "the world diverged and cannot be rolled back" does not exist any more** -- under lockstep a late client merely slows everyone down, it never forks the world.
- **Kept**: all three replay-format fixes (one line per order, monotonic timestamps, a reader that sorts the records by time and buffers them) are **kept** -- they are protocol-independent and a lockstep replay benefits from them just as much. ``replay_read_line()`` tells a blank line from the end of the file, and a multi-line order no longer kills the replay halfway through. The 1.5.1.9 and 1.5.2.0 release notes stay as the historical record of what those releases shipped.
- **Scope**: ``soundrts/net/`` (the whole package), ``soundrts/version.py``, ``soundrts/serverroom.py``, ``soundrts/serverclient.py``, ``soundrts/clientserver.py``, ``soundrts/clientservermenu.py``, ``soundrts/game.py``, ``soundrts/worldclient.py``, ``soundrts/clientgame/game_interface_base.py``, ``soundrts/clientgame/game_input_handler.py``, ``soundrts/config.py``.
- **End-to-end verification**: a new ``soundrts/tests/test_net_lockstep_end_to_end.py`` drives the **real server** and **real clients** over **real loopback sockets**: the two clients log in with the plain ``<version> <login>`` line, the host creates the room, the guest registers for it, the host starts the game, both sides rebuild their world from the bytes the server sent, and then they answer communication turn after communication turn, receive ``all_orders``, and advance the simulation. At the end it asserts that the two worlds have the **same digest** (the digest covers every player's resources and every unit's id and position) -- that is, that the two simulations really do agree. It is the only test that can prove that this surgery did not break the wire format.

**Added: a netcode regression test for the lockstep path**

- **Fix**: ``soundrts/tests/test_net_protocol.py`` now covers the pure lockstep path: the login line is still parsed as ``<version> <login>``, and the ``Orders`` barrier still waits for **every** player's orders before it lets the turn through.
- **Scope**: ``soundrts/tests/test_net_protocol.py``.

**Fixed: the attributes screen announced "damage bonus" for hit-rate bonuses**

- **Problem**: the label for an ``*_vs`` row in the attributes screen was guessed from the attribute name -- "does it contain ``mdg`` or ``rdg``?". ``rdg_hit_rate`` (ranged hit rate) obviously contains ``rdg``, so its label was set to ``RDG_VS`` (``4406`` "ranged damage bonus") -- a **hit rate** was announced as a **damage bonus**. In the trebuchet's attributes screen (``rdg_hit_rate_vs building 65``) the player heard "ranged damage bonus versus building 65", while the correct wording is "ranged hit bonus versus building 65".
- **Blast radius**: the guess mislabelled **every** ``rdg_`` / ``mdg_`` attribute whose meaning is not damage -- hit rate, dodge rate, attack interval, range, crit rate, armour pierce, charge damage. Thirty labels were all announced as "melee/ranged damage bonus".
- **Fix**: the label is no longer guessed. ``STAT_TTS_NAMES`` in ``soundrts/attributes/utils.py`` already holds the authoritative mapping for every ``*_vs`` attribute (``mdg_hit_rate_vs`` -> ``MDG_COVER_VS``, ``rdg_hit_rate_vs`` -> ``RDG_COVER_VS``, ...), and ``VsHandler._vs_msg_for_attr()`` now looks there first, only falling back to the old guess for attributes the table does not know.
- **Scope**: ``soundrts/attributes/vs_handler.py``.
- **Verification**: new ``soundrts/tests/test_vs_handler_hit_rate_labels.py`` -- asserts that the ``*_vs`` labels of hit rate / dodge rate are **not** the damage labels, that the damage labels themselves are unchanged, that ``_bonus`` variants still carry the word "bonus", and builds the Chinese spoken text from the real ``res/ui-zh/tts.txt`` to confirm it says "ranged hit" and not "ranged damage".

1.5.2.0
-------

**Fixed: the game froze for good when a rollback rewound to the very first frame**

- **Problem**: the rollback netcode snapshots the world every frame, and restores it when the server contradicts a prediction. The snapshot of frame 0 was taken *before* the simulation had ever run, so a few counters did not exist yet -- they are created on demand by ``World.update()``. The snapshot captured them as ``None`` because the fallback it used (reading the class attribute) returned ``None`` for an attribute that exists on neither the instance nor the class.
- **The crash**: on restore, that ``None`` was written into the world's instance dictionary, which *shadows* the class attribute and defeats the lazy initialisation. The next simulation step then evaluated ``self.time - None`` and raised ``TypeError: unsupported operand type(s) for -: 'int' and 'NoneType'``. The world thread catches and only logs that exception, so the world stopped advancing while the client kept running: **a frozen game, with no error shown to the player**. The counters were ``_last_full_terrain_update`` (the periodic terrain sweep) and ``_last_perception_cleanup`` (the periodic perception cleanup).
- **Fix**: a missing attribute is no longer captured at all, so the lazy initialisation simply runs again after a restore, exactly as it does on a fresh world. The restore side filters out the ``None`` values too, so a snapshot written by an older version cannot poison the world either. On top of that, the lazily-initialised counters now have class-level defaults (``_last_full_terrain_update = 0``, ``_last_perception_cleanup = 0``, ``previous_previous_state``), so the snapshot and the simulation agree on their value.
- **Scope**: ``soundrts/net/snapshot.py``, ``soundrts/world/world_core.py``.

**Fixed: the client drifted away from the other players without telling anybody**

- **Problem**: the rollback netcode can only rewind as far as its history window reaches (64 frames, i.e. 19.2 s of virtual time). A client that falls further behind -- for instance because it was paused with F10 for a long time -- cannot rewind to the dirty frame any more. Its world then holds a prediction the server has just contradicted, and that world is *provably wrong* for the rest of the match.
- **The bug**: the rollback manager flagged this (``unrecoverable_desync``) and counted it, but **nothing read the flag**. The client simply carried on playing with the wrong world, silently diverging from every other player and from the server. No error, no message, nothing -- the match just quietly stopped making sense.
- **Fix**: the coordinator exposes the flag, and the game interface checks it before every frame it simulates. When it fires, the player is told what happened ("out of sync with your opponent: too far behind to roll back, the match has ended"), the statistics are reported along with it (how many rollbacks happened, and how deep the deepest one was), and the match is ended instead of playing on with a bogus world.
- **Scope**: ``soundrts/worldclient.py``, ``soundrts/clientgame/game_interface_base.py``, ``soundrts/clientgame/game_input_handler.py``.

**Fixed: the replay of a rollback match could not be played at all**

- **Problem**: the replay writer wrote a multi-line order string as *one* physical line. An order string can hold several orders (a *control* order plus the *order* it triggers, for instance), and writing them together put a raw newline in the replay file. The reader reads *lines*, so it met a continuation line without a time and without a player index, and parsing it raised ``ValueError: invalid literal for int() with base 10: 'order'``. The replay died on the first such line.
- **Fix**: every order now gets its own physical line, each with its own time and player index. A replay of a rollback match can therefore be played from beginning to end.
- **Scope**: ``soundrts/worldclient.py``.

**Fixed: the replay of a rollback match stalled on the first rollback**

- **Problem**: the replay writer stamped each record with the world's time. A rollback rewinds the world and re-simulates the frames it rewound over, so the world's time goes *backwards* for a moment. The replay's timestamps were therefore not monotonic -- a record written *after* a later one -- and the reader, which waited for the timestamp to match the world's time exactly, stalled on the first record that went backwards and never played the rest of the replay.
- **Fix**: on the writing side, the timestamp is derived from the *frame* number (``frame * 300`` ms) instead of being read from the world. The frame number is monotonic by construction, so the replay is monotonic by construction. On the reading side, the reader now applies every record whose time is *at or before* the world's time (instead of waiting for an exact match), it keeps the records that are not due yet in a buffer, and it applies the whole file in chronological order -- so a record that went backwards is applied at the right moment instead of being lost. A record whose timestamp is not a multiple of 300 ms no longer blocks the records behind it either.
- **Backwards compatibility**: replays written by the old writer still play. The continuation lines are recognised and turned back into orders of the same player at the same moment, and a new ``replay_read_line()`` tells an empty line apart from the end of the file.
- **Scope**: ``soundrts/worldclient.py``, ``soundrts/game.py``.

**Added: regression tests for this release**

- **Scope**: ``soundrts/tests/test_rollback_defects_regression.py``.


1.5.1.9
-------

**Added: the rollback netcode -- the match no longer waits for the slowest player**

- **Problem**: the legacy lockstep protocol makes the server wait for *every* player before it broadcasts a turn. On a slow connection the whole match stalls on the slowest player, even though that player is doing nothing interesting.
- **Fix**: a new host-authoritative protocol. The server does not simulate the world; it stamps every incoming input with a sequential authoritative frame id and broadcasts it immediately. The client applies its own orders straight away and *predicts* the other players' inputs; when the server confirms an input that contradicts the prediction, the client restores the snapshot of the first diverging frame and re-simulates forward to the present. The wait-for-the-slowest barrier is gone.
- **Default**: the rollback protocol is now the default. It can be switched off in the configuration file (``use_rollback_netcode = 0``).
- **Both protocols still coexist**: a client that does not announce the rollback protocol plays the legacy lockstep, and the server falls back to lockstep when the players of a match do not all speak rollback -- so an old client can still play against a new host.
- **Verified over real sockets**: the whole chain -- a real TCP socket, the real server, the real wire format, two clients simulating at the same time -- is exercised by ``soundrts/tests/test_net_rollback_live.py``, with four scenarios: baseline convergence (bit-exact, zero rollbacks), high latency (the client predicts, rolls back, re-simulates and still converges), a mid-match disconnect (the survivor stays consistent with a reference run in which nobody left) and a mid-match spectator catch-up.
- **Scope**: ``soundrts/net/input_stream.py``, ``soundrts/net/rollback.py``, ``soundrts/net/session.py``, ``soundrts/net/headless.py``, ``soundrts/serverroom.py``, ``soundrts/worldclient.py``, ``soundrts/game.py``, ``soundrts/config.py``, ``soundrts/version.py``.

**Added: where the rollback architecture stands in this genre**

- **Background**: the classic real-time strategy games (Age of Empires 1/2/4, StarCraft 1/2) have always used deterministic lockstep: every client runs the full simulation on its own and only commands travel over the network, at the cost that any network hiccup makes the whole match wait for the slowest connection. Rollback comes from the fighting game scene (the GGPO family) and only reached the real-time strategy genre in recent years: Mushroom Wars 2 shipped in 2016 with a hybrid of lockstep and rollback, and Stormgate enabled rollback in its closed alpha in October 2023, widely reported as the first real-time strategy game to do so.
- **This project**: starting with 1.5.1.9 SoundRTS uses a host-authoritative architecture with client prediction and snapshot rollback, which is the same technical line as the two games above. The classic titles can only compare checksums and then kick the player whose simulation drifted; under a rollback architecture the server holds the authority, so it can repair the drift automatically inside the history window, and when the drift is too old to repair it says so and ends the match cleanly instead of leaving behind a silently diverging world.
- **The history window**: rollback has to keep a stretch of world snapshots it can rewind to -- a concept that does not exist in lockstep at all, because there a late client never diverges, it merely slows everyone down. The window in this project is 64 frames of 300 milliseconds each, i.e. 19.2 seconds of game time; a client that falls behind inside that window is silently rolled back and re-simulated, and the player never notices.
- **Scope**: documentation only, no code change.

**Added: the layered world snapshots and the strong digest**

- **Problem**: the rollback netcode has to rewind the simulation to an arbitrary frame and replay it, which needs both the capture and the exact restore of the whole mutable world state -- and a way to *prove* that a restore reproduced the state exactly.
- **Fix**: ``soundrts/net/snapshot.py`` captures the world in layers -- L0 the scalars and the RNG state, L1 the player state, L2 the hot entities plus copies of the containers they live in, L3 the structure changes, L4 the collision maps and the state of the scheduled-event closures. The restore is the exact inverse, and ``strong_digest()`` hashes the result (resources, population, upgrades, every unit's id / position / angle / hit points and the RNG state -- not a shallow hash), so a restored world can be compared against a freshly simulated one. The tests assert bit-exact equality after a round trip.
- **Scope**: ``soundrts/net/snapshot.py``.

**Added: the protocol negotiation and the protocol revisions**

- **Problem**: until now the only thing a client announced was the protocol *name*, so there was no way to tell "a client that speaks the same netcode" from "a client that speaks the same netcode but a different version of it". The second case is the dangerous one: the two sides would disagree on what a frame is, or on the order in which the inputs are applied, and the match would corrupt silently -- no error, just a world that slowly diverges.
- **Fix**: a *revision* was added next to the protocol name. The client announces ``<protocol>/<revision>`` in the login line, and the server announces the negotiated protocol before ``start_game`` and before ``start_spectating``. ``negotiate_protocol()`` uses the rollback protocol only when every player speaks it *and* they all speak the same revision of it; a mismatch falls back to lockstep, which every client understands, and is logged. A bare protocol name is still accepted and means revision 1, so an old client keeps working unchanged.
- **Scope**: ``soundrts/version.py``, ``soundrts/serverroom.py``, ``soundrts/servermain.py``, ``soundrts/clientservermenu.py``, ``soundrts/clientserver.py``.

**Added: the live spectator mode under the rollback protocol**

- **Problem**: under the lockstep protocol a spectator rebuilds the match by replaying the communication turns the server kept in its order history. Under the rollback protocol there are no communication turns: the match is a sequence of frames, each frame a set of per-player inputs, so a spectator had nothing to replay.
- **Fix**: the server sends the whole input history to a spectator that joins a rollback match, and keeps broadcasting the live inputs to the spectators -- without that, a spectator would freeze at the frame it had caught up to. The spectator session (``SpectatorSession``) does not predict and does not speculative-step: it waits for the authoritative inputs of the frame it is about to replay and then applies them.
- **Scope**: ``soundrts/net/session.py``, ``soundrts/serverroom.py``, ``soundrts/worldclient.py``, ``soundrts/game.py``, ``soundrts/tests/test_net_rollback_spectator.py``.

**Fixed: the client drifted away from the server after a player quit**

- **Problem**: three related bugs made the client drift away from the server -- and from every spectator -- after a player quit or after a spectator joined the match. No error was raised: the worlds simply stopped matching.
- **Fix**: four changes. The server no longer broadcasts an *empty* input for the frames the quitter had already answered, because such an input contradicts the authoritative record of that frame. The quitter is moved to a "departed" list and stays in the input vector of the frames it answered, so re-simulating those frames does not apply one order less than the server did. A retransmission can no longer overwrite a frame's input: the *first* confirmation wins, even when a later copy differs. And the server now sends the spectator the partial frames too, instead of dropping the inputs that arrived before the spectator joined and would never be sent again.
- **Scope**: ``soundrts/net/input_stream.py``, ``soundrts/net/rollback.py``, ``soundrts/serverroom.py``.

**Fixed: "error during connection to server" when a host created a game**

- **Problem**: ``soundrts/clientservermenu.py`` did ``from ..version import ...``. That file lives directly in the ``soundrts`` package, so ``..`` means "one level above soundrts" -- which does not exist. The import sits inside a function, so it was only evaluated when the server actually sent the "protocol" line, which happens when a host creates a game. The client then died with ``ImportError: attempted relative import beyond top-level package`` and the menu reported "error during connection to server".
- **Fix**: the same mistake existed in four other places, all of them latent runtime bombs (``soundrts/worldaction.py``, ``soundrts/attributes/key_bindings.py``, ``soundrts/worldunit/world_status_update.py``). They are all repaired, and a new test scans the whole package with the AST and fails on any relative import that goes above the package it lives in, so this class of bug cannot come back.
- **Scope**: ``soundrts/clientservermenu.py``, ``soundrts/worldaction.py``, ``soundrts/attributes/key_bindings.py``, ``soundrts/worldunit/world_status_update.py``, ``soundrts/tests/test_net_protocol.py``.

**Fixed: the map text file was never closed**

- **Problem**: ``_load_from_text_file`` kept the file object alive after reading it, leaking a ``ResourceWarning`` on every map load.
- **Fix**: a context manager closes the handle as soon as the map is parsed. This matters more than usual now: the headless multi-client netcode test loads the map repeatedly and the leaked handles accumulated.
- **Scope**: ``soundrts/mapfile.py``.

**Fixed: the hotkey test passed or failed depending on the machine's keyboard**

- **Problem**: ``key_event_to_binding_string()`` asks Windows which *physical* shift key is held, so that it can tell LSHIFT and RSHIFT apart -- the layered hotkeys need that distinction. The test asserted the generic "CTRL SHIFT d", so it passed only when neither shift key happened to be down at that instant. In a terminal, where text is selected with shift all the time, that was a coin flip: the same commit would be green on one run and red on the next.
- **Fix**: the test now neutralises the physical-key query, so it checks the *logic* and not the state of the machine it runs on.
- **Scope**: ``soundrts/tests/test_hotkey_editor.py``.

**Added: the AI keeps several production buildings busy at the same time**

- **Problem**: the AI trained its army through a *single* production building: the first factory that could build the unit got the order, and every other factory stood idle. With two barracks that meant half of the production capacity was wasted, and the army grew at half the speed the player expects.
- **Fix**: ``_maintain_multi_queue_production()`` opens a second, third, ... queue, one per owned production building, for the difficulties that are allowed to do so. It is deliberately rules-driven: the buildings are found through ``effective_can_train`` and not by type name, so an AoE2 barracks, a StarCraft factory and a CrazyMod garage are all handled the same way; the units are the ones the *plan* asks for and the plan's quota is respected, so the AI never builds more than the build order wanted; the cost comes from the rules, so a mod's own economy is respected; and the type is compared through ``equivalent()``, because a mod may name its soldier ``militia`` while the building lists the civilisation skin. The least loaded building gets the next order, so the production is balanced instead of always hitting the first factory.
- **Difficulty grading**: ``beginner`` / ``timers`` keep a single queue (unchanged behaviour), ``intermediate`` may open one extra queue, ``advanced`` two, ``expert`` three, ``nightmare`` four.
- **Scope**: ``soundrts/worldplayercomputer.py``, ``soundrts/world_ai_economy.py``, ``soundrts/tests/test_ai_economy_scheduling.py``.

**Added: the AI spreads its workers over the food sources**

- **Problem**: every villager standing on the same square was sent to the *same* gather target, so the whole economy ran on one farm while the orchard next to it stayed empty.
- **Fix**: two changes. The gather target is memoized per *worker* and not per square (the candidate *scan* is still shared between the workers of one turn, so spreading the workers costs one cheap pick each instead of one full scan each). And the load balancing happens at the *selection* level: the candidates are bucketed by their current load, only the least loaded bucket is considered, and the nearest target of that bucket is picked. The first worker goes to the nearest source, the second one sees that somebody is already there and goes to the next source. The load is counted with the engine's generic unit counter, so it works for every mod.
- **Difficulty grading**: ``beginner`` / ``timers`` keep the workers bunched up (an easy AI should be easy to beat), ``intermediate`` spreads them over the sources of the resource they are needed for, ``advanced`` and above spread them over every source, including the second best one.
- **Scope**: ``soundrts/worldplayercomputer.py``, ``soundrts/world_ai_economy.py``, ``soundrts/tests/test_ai_economy_scheduling.py``, ``soundrts/tests/test_ai_gather_target_determinism.py``.

**Added: the AI manages the number of main bases automatically**

- **Problem**: the AI used to open extra main bases only when ``ai.txt`` said "expand N". Most maps never say that, so the AI stayed with one base until it was stuck.
- **Fix**: ``_maintain_expansions()`` now has two sources for the target number. ``ai.txt``'s "expand N" still wins when it is present; otherwise ``_automatic_base_target()`` decides from the difficulty tier (``expansion_headroom()``: a beginner AI never expands on its own, an expert may open three extra bases), the population pressure (the housing must be 75 % full) and the base's own rules attribute ``ai_base_worth_expanding``, so a mod can forbid expansion for a particular base. Two safeguards keep the automatic expansion from breaking the build order: the base's cost must be affordable, and the wood the plan is saving for its next building is not spent on the base. All of it is rules-driven: the base type is found through the primary worker, so a mod with a hatchery or a command center works the same way.
- **Scope**: ``soundrts/worldplayercomputer.py``, ``soundrts/world_ai_economy.py``, ``soundrts/tests/test_ai_economy_scheduling.py``.

**Added: a rules-driven AI economy policy module**

- **Change**: ``soundrts/world_ai_economy.py`` is a mod-agnostic policy layer for the computer player. It holds the difficulty grading helpers (``balancing_tier``, ``balances_workers``, ``balances_strictly``), the base expansion policy (``expansion_headroom()``, ``population_is_pressured()``, ``expansion_is_worthwhile()``), the rules introspection helpers (``read_bool_attr`` / ``read_int_attr``, which read custom ``ai_*`` attributes off a rules class without spamming debug warnings, plus ``base_supplies()`` and ``base_is_worth_expanding()``) and the multi-queue policy (``multi_queue_limit()``, ``production_queue_depth()``, ``can_queue_on_host()``, ``balanced_production_key()``, ``extra_queue_budget()``).
- **Mod agnostic**: nothing here references any unit or building by name; every capability is derived from the loaded rules, so the same policy works for AoE2, StarCraft, CrazyMod, orc, wuxia and prismalab.
- **Scope**: ``soundrts/world_ai_economy.py``.

**Fixed: the population-pressure check never fired**

- **Problem**: the automatic base expansion compared the AI's housing against ``world.population_limit``. That limit is the *global* cap shared by every player (the AoE2 cw1 map uses 1999), so the AI's own housing -- 140 slots on cw1 -- was always far below 75 % of it and the expansion never triggered.
- **Fix**: the player's own housing is ``player.population`` (what its buildings provide) and ``player.used_population`` (what its units consume), so ``population_is_pressured()`` now takes those two numbers and reports pressure when the headroom runs out. The world limit is deliberately not used any more: it says nothing about the AI's own housing.
- **Scope**: ``soundrts/world_ai_economy.py``, ``soundrts/worldplayercomputer.py``.

**Fixed: the multi-queue limit counted the total instead of the extra queues**

- **Problem**: ``multi_queue_limit()`` is documented as the number of *extra* production queues a difficulty may open, but ``extra_queue_budget()`` subtracted one from the limit as if it were a *total*. The caller in ``_maintain_multi_queue_production()`` subtracted the already-busy hosts again, so an intermediate AI (limit 1) could never open a second queue: the regular plan path's queue already consumed the whole budget.
- **Fix**: the limit now counts the extra queues directly, and the budget is ``min(limit, idle_hosts)``. An intermediate AI may now open one extra queue as soon as it owns a second production building, which is what the policy table promises.
- **Scope**: ``soundrts/world_ai_economy.py``, ``soundrts/worldplayercomputer.py``.

**Fixed: the computer never attacked when it had never seen the enemy**

- **Problem**: on ``res/multi/jl1.txt`` the intermediate computer attacked at ~8 min when its villagers explored, but only at ~13-15 min when they did not. That was not randomness: ``constant_attacks 1`` makes the AI attack ``_enemy_presence`` every tick, and that list only holds the squares where the AI has *seen* an enemy. With no scout the list stayed empty, ``_eventually_attack([])`` assigned the whole army to the home guard, and the army idled in its base until something wandered into its line of sight.
- **Fix**: ``_blind_attack_targets`` now falls back to the enemy starting squares, so an army that cannot see the enemy goes looking for it. The squares are resolved per *player* (``Player._map_start_square``) rather than per start slot, because ``world.players_starts`` and ``world.players`` do not line up once ``random_starts`` has shuffled them, and only hostile players are considered so the AI never marches onto an ally's town. ``_ensure_housing`` now also asks the workers for the resources a house is missing: the AI used to pay for a barracks and then be unable to afford either the next villager or the next house, leaving the population capped for minutes with nothing happening.
- **This is what produced the ~13-15 minute band**: measured on jl1 with this fix and the next one switched off in turn, turning this one off brings the gap between "exploring" and "not exploring" back to 3-7 minutes, while with it the gap stays under one minute.
- **Scope**: ``soundrts/worldplayercomputer.py``, ``soundrts/worldplayerbase/base.py``, ``soundrts/tests/test_ai_jl1_blind_attack.py``, ``soundrts/tests/test_ai_jl1_attack_attribution.py``.

**Fixed: the AI's opening plan was re-rolled by the scouting decision**

- **Problem**: ``goto_random`` used to draw its branch from ``world.random`` -- the *shared* simulation stream. How many numbers that stream had already consumed when the draw happened depended on what the AI did in the preceding seconds: a villager sent on ``auto_explore`` burns two extra draws (measured: exactly two on all 20 seeds), which shifts the shared stream by exactly two positions and makes the AI pick a *different* opening branch -- ``very_early_rush`` (3 villagers + 1 footman), ``early_rush`` (4 + 5 footmen), ``rush`` (9 + 5 footmen) or ``phase2`` (9 villagers + 15 archers). Each branch needs a different army before its ``attack`` line can complete, so exploring or not exploring substantially changed how the AI opened: an unrelated decision must not decide the opening.
- **Fix**: the branch is drawn from the AI's own stream, seeded from the match seed and the player's identity, so it depends on neither the scouting decision nor anything else the simulation did earlier. The stream is kept as a plain integer (and not as a ``random.Random`` object) so that the rollback snapshot machinery, which captures the player attributes by value, can rewind it correctly. Measured on jl1 over 20 seeds, the opening branch is now identical with and without exploring in 20/20 seeds (it was 5/20 before).
- **This is a separate problem from the one above**: the draw itself follows the rule and was never a bug; the bug was that the *timing* of the draw was moved by an unrelated decision. Measured with the opening branch held constant, exploring or not exploring moves the first attack by under one minute -- so this entry on its own was **not** what produced the ~13-15 minute band. That band comes from the blind-attack fallback in the entry above.
- **Scope**: ``soundrts/worldplayercomputer.py``, ``soundrts/tests/test_ai_plan_rng_decoupled.py``, ``soundrts/tests/test_ai_jl1_attack_attribution.py``.

**Added: two headless benchmarks**

- **Change**: ``bench_ai_features.py`` runs a real headless match (SDL dummy driver, no game window) and measures what the three new AI features actually do: how many extra-queue orders are placed and how they are spread over the production buildings, how many gather targets the workers use and how big the biggest one is, and the number of main bases over time. ``--ab`` runs the same AI twice, once with the multi-queue disabled, to measure what the multi-queue is worth. ``bench_jl1_sweep.py`` sweeps the seeds of ``res/multi/jl1.txt`` and reports the minute at which the intermediate AI first marched its army off its home base, with and without the AI's villagers exploring; ``--old-rng`` restores the pre-fix behaviour so the bug can be reproduced on demand, ``--seed-list`` replays an explicit list of seeds, and ``--force-branch`` pins the opening branch (``very_early_rush`` / ``early_rush`` / ``rush`` / ``phase2``) so that the question "is the branch itself the main cause of the delay?" can be answered.
- **Scope**: ``bench_ai_features.py``, ``bench_jl1_sweep.py``.

**Added: the rollback netcode architecture document**

- **Change**: ``_NET_ROLLBACK_PLAN.md`` records the measured snapshot costs that justified the layered design, the layered snapshot plan, the compatibility strategy, the phase breakdown and the risk list.
- **Scope**: ``_NET_ROLLBACK_PLAN.md``.

**Added: regression tests for this release**

- **Scope**: ``soundrts/tests/test_net_protocol.py``, ``soundrts/tests/test_net_input_stream_server.py``, ``soundrts/tests/test_net_rollback.py``, ``soundrts/tests/test_net_rollback_session.py``, ``soundrts/tests/test_net_rollback_spectator.py``, ``soundrts/tests/test_net_rollback_wiring.py``, ``soundrts/tests/test_net_rollback_live.py``, ``soundrts/tests/test_ai_economy_scheduling.py``, ``soundrts/tests/test_ai_jl1_blind_attack.py``, ``soundrts/tests/test_ai_plan_rng_decoupled.py``, ``soundrts/tests/test_ai_jl1_attack_attribution.py``.

1.5.1.8
-------

**Fixed: siege units showed no "unpacking" status during a forced attack**

- **Problem**: with a trebuchet, a forced attack (``ctrl`` + backspace) first unpacks the unit and then fires, but the interface never mentioned the unpacking - neither "unpacking" nor any state on the progress bar. Only clicking "unpack" in the command menu produced that feedback.
- **Cause**: clicking "unpack" queues an ``unpack`` order, so the interface can tell the unit is unpacking by reading the order queue. The automatic unpack of a forced attack happens inside ``soundrts/combat/attack_action.py`` (``ensure_unpacked``); the order queue only ever holds the attack, so the interface had no way to know.
- **Fix**: the interface now reads the unit's siege state (``_siege_mode``) directly, so the unit shows and announces **unpacking** (``siege_unpacking``) whether the transition was started by a manual order or by an attack. Three display sites are wired up: the spoken order summary (``orders_txt``), the status line of the selection panel at the bottom left, and the "special states" row of the attribute screen.
- **Non-intrusive**: the state is announced **only when the player queries the unit** (for example, using the hotkey to take control of a trebuchet says "you control the trebuchet 1 at a1, unpacking"). Packing and unpacking no longer announce anything by themselves when they start, and their completion no longer says "packed" / "unpacked".
- **De-duplicated**: when the order queue already holds the matching pack / unpack command, "packing" / "unpacking" is no longer followed by a repeated "pack" / "unpack".
- **Scope**: ``soundrts/clientgameentity/base.py``, ``soundrts/clientgameentity/properties.py``, ``soundrts/clientgameentity/events.py``, ``soundrts/clientgame/game_hud.py``, ``soundrts/attributes/unit_detail.py``, ``soundrts/tests/test_siege_forced_attack_unpack_status.py``.

**Added: the attribute screen's gathering rate now follows the technologies**

- **Problem**: the mining-camp and lumber-mill technologies (the AoE2 mod's Gold Mining, Stone Mining, Double Bit Axe, ...) did work, but the villager's attribute screen always showed the static rules value. Researching Gold Mining really makes the villager ~15% faster at gold, yet the screen still reported 0.38 per second, so the player could not tell whether the technology had any effect.
- **Improvement**: the attribute screen now shows the **effective** gathering rate. After Gold Mining the gold-mine row reads 0.44 per second, after Double Bit Axe the wood row reads 0.47 per second; without any technology the original value is still shown. The live simulation and the attribute screen now share one bonus-resolution implementation (``soundrts/gather_rate.py``), so the screen can no longer drift from the real speed. The hotkey announcement reports the effective rate too.
- **Also fixed**: gathering bonuses written with a **resource name** (``gold`` / ``wood`` / ``food`` / ``stone``) never took effect at all - the engine only looked the bonus up by resource slot (``resource1``) and by deposit type (``goldmine``). The Ethiopians' "50% faster gold from Castle Age", the Romans' "5% faster at everything" and the Sicilians' "23% faster food" therefore all landed nowhere. These bonuses now work.
- **Rules-driven**: the engine no longer hardcodes resource names. A rules file declares what its resources are called with ``parameters resource_names resource1 gold resource2 wood resource3 food resource4 stone``, and the engine resolves them from that declaration. **Both** spellings are supported: the **resource slot** (``gather_time_resource1``) for a whole resource (the mining-camp and lumber-mill techs, the Romans' everything bonus) and the **deposit type** (``gather_time_goldmine``) for one specific deposit (the Britons' shepherd bonus). The AoE2 mining and lumber technologies were switched to the resource-slot spelling, so they no longer name a single deposit type.
- **Fixed: the attribute screen disagreed with the live simulation**: bonuses were looked up in two different orders - the simulation checked the resource slot first, the attribute screen checked the deposit type first. When the Romans' "5% faster at everything" (``gather_time_resource1``) and the mining-camp tech (``gather_time_resource1 -13%``) were both active, the two sides picked *different* bonuses, so the screen reported a rate the worker never achieved. Both now share one order: the **most specific key wins** (deposit type -> resource slot -> resource name -> ``all``).
- **Fixed: a technology bonus and a civilization phase bonus could erase each other**: both were stored in one flat dict, so the mining-camp tech (``gather_time_resource1``) and the Ethiopians' "50% faster gold from Castle Age" (``gather_time_resource1``) wrote the same key, and whichever was applied last silently deleted the other — an Ethiopian's gold mining tech simply stopped working at Castle Age. The two sources are now stored apart and **both apply**: the percentages multiply (a -13% tech plus a -50% civ bonus is -56.5% of the time). Each source still resolves its own most specific key, so a narrow civ bonus (``goldmine``) no longer hides a broad one (``resource1``) from the other source.
- **Scope**: ``soundrts/gather_rate.py``, ``soundrts/worldunit/worldworker.py``, ``soundrts/attributes/gather_rate_display.py``, ``soundrts/attributes/gather_handler.py``, ``soundrts/worldmarket.py``, ``soundrts/definitions.py``, ``soundrts/worldphase.py``, ``soundrts/worldupgrade/attribute_effects.py``, ``mods/aoe2/rules.txt``, ``res/rules.txt``, ``soundrts/tests/test_gather_rate_dynamic_attributes.py``.

**Added: attacking breaks stealth (AoE3-style reveal)**

- **Problem**: The engine had no way to make a stealthed unit give itself away. An invisible or cloaked unit could keep attacking forever without ever being spotted, so stealth was strictly better than being a visible unit with the same stats.
- **Fix**: Two new rules fields plus the engine support. ``reveal_stealth_on_attack 1`` (int, default 0) makes a stealthed unit expose itself when it attacks, and ``stealth_reveal_time N`` (precision-scaled seconds, default 3) says for how long it stays exposed (``0`` = forever). The reveal fires on melee, ranged and charge attacks, and attacking again while exposed refreshes the timer. While the window is open the unit's ``is_invisible`` / ``is_cloaked`` / ``is_cloakable`` are overridden at the instance level, so the unit is visible to everybody and a nearby cloaker cannot re-hide it; when the window closes the natural state is restored. This is the Age of Empires III spy / ninja / jaguar stalker behaviour.
- **Scope**: ``soundrts/definitions.py``, ``soundrts/worldentity.py``, ``soundrts/world/world_game.py``, ``soundrts/combat/attack_action.py``, ``soundrts/combat/damage_effects.py``, ``soundrts/tests/test_stealth_reveal_on_attack.py``.

**Added: the Undead Knight, a unit that is exposed when it attacks**

- **Problem**: The base game had no unit that showed the new mechanic, so the feature could never be seen in action.
- **Fix**: A new ``undead_knight`` in ``res/rules.txt``: an invisible imperial-age knight trained by the necropolis (20 food / 20 gold, 55 HP, 8 melee damage). It is invisible while it rests and exposed for 3 seconds after every attack, so it can strike from the shadows but has to slip away before the next one. It got a style entry and a TTS title in all 13 locales.
- **Scope**: ``res/rules.txt``, ``res/ui/style.txt``, ``res/ui*/tts.txt``, ``soundrts/tests/test_res_undead_knight.py``.

**Fixed: only the Burgundian villager can be upgraded to Flemish Militia**

- **Problem**: The AoE2 mod put ``can_upgrade_to flemish_militia`` on the shared ``peasant`` base class, so every civilization whose villager inherits from it -- the Vietnamese included -- offered a manual upgrade to Flemish Militia, even though the Flemish Revolution is a Burgundian research.
- **Fix**: The upgrade line moved from ``peasant`` to ``burgundian_villager``. The research still morphs the Burgundian villagers as DE prescribes, and the other 41 civilizations no longer see the button.
- **Scope**: ``mods/aoe2/rules.txt``, ``soundrts/tests/test_aoe2_flemish_militia_upgrade.py``.

**Fixed: the Magyar castle offered a technology that does not exist**

- **Problem**: The Magyar Castle listed a technology named ``mercenaries`` in its ``can_research`` list, but no ``def mercenaries`` exists in the ruleset. Selecting that entry in the technology menu crashed with ``AttributeError: 'NoneType' object has no attribute 'cost'``.
- **Fix**: The dangling name is removed, and a test now requires every technology a building offers to resolve to a real rules class.
- **Scope**: ``mods/aoe2/rules.txt``, ``soundrts/tests/test_aoe2_castle_research_defs_exist.py``.

**Fixed: the DE units and technologies that had no announcement**

- **Problem**: Eleven AoE2 DE units and technologies were defined in the rules but had no entry in the style file, so they had neither a title nor a hotkey, and the voice never announced them.
- **Fix**: The missing style definitions (``ordonnance_companies``, ``cranequins``, ``pirotechnia``, ``mounted_crossbowman``, ``heavy_mounted_crossbowman``, ``flemish_militia``, ``flaming_camel``, ``warrior_priest``, ``dragon_ship``, ``savar``, ``bulgarian_mill``) were added together with their TTS announcements in the 9122-9131 ID range, for all 13 locales.
- **Scope**: ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui*/tts.txt``, ``soundrts/tests/test_aoe2_de_unit_announcements.py``.

**Fixed: the AI now destroys cloaked enemy bases**

- **Problem**: In the crazyMod the computer wiped out every visible unit but never attacked the player's cloaked hatchery, so the match deadlocked.
- **Fix**: Four layers make the hidden base reachable. A mobile detector (``is_a_detector`` / ``detection_range``) is recruited and sent to sweep the suspect squares, and its order survives the ordinary combat routine's ``cancel_all_orders()``. A unit that has been detected once stays in the detector owner's memory, so it can still be attacked after the detector has moved away. Upgrading a cloaked building re-binds the hidden-building notes to the new entity. And the attack is bound to the unit handle, so it is not dropped when the cloaked perception flickers.
- **Scope**: ``soundrts/worldplayercomputer.py``, ``soundrts/world/world_game.py``, ``soundrts/worldplayerbase/base.py``, ``soundrts/worldplayerbase/perception.py``, ``soundrts/worldplayerbase/perception_fast.pyx``, ``soundrts/combat/targeting.py``, ``soundrts/combat/combat_fast.pyx``, ``soundrts/worldroom.py``.

**Fixed: the AoE2 jl3 AI never reached feudal**

- **Problem**: On the AoE2 jl3 map the three intermediate AIs never attacked: the 500-food feudal click slipped past 24 minutes. Several independent defects added up. The gather request ping-ponged between the food pass and the wood pass, so neither resource ever accumulated. The farm was never built because the mill it needs is not a food producer itself. The replant cost was charged against the reserve for the next production building, which pinned every lumberjack to the trees. And the gold planner only ever saw buildings as gold sinks, so nobody ever mined, while 4 militia + 8 archers need 440 gold.
- **Fix**: The "already collecting" guard now knows the cap of every resource, a full crew is skipped up-front, a worker that carries cargo is never re-tasked, and a worker that already gathers from the same target keeps its running order. The mill is now put up before the farm. The replant counts as a demand rather than a reserve, and any positive reserve counts. The gold planner prices the get line's soldiers as well.
- **Scope**: ``soundrts/worldplayercomputer.py``, ``soundrts/tests/test_ai_aoe2_jl3_no_wood_food_pingpong.py``, ``soundrts/tests/test_aoe2_farm_is_not_a_warehouse.py``.

**Fixed: the res jl1 scout oscillated between two squares forever**

- **Problem**: The AI scout probed ``player.strictly_observed_squares`` -- the squares seen *this frame* -- instead of the cumulative ``strictly_observed_before_squares``, so it kept re-picking the same square forever. First discovery on jl1 happened anywhere between 8m07s and 16m59s instead of a uniform ~3m32s.
- **Fix**: The scout now uses the monotonic cumulative set. The castle-age units also moved to their own wave, so the first military wave is no longer blocked behind them.
- **Scope**: ``soundrts/worldunit/worldcreature.py``, ``res/ai.txt``, ``mods/aoe2/ai.txt``, ``soundrts/tests/test_ai_res_jl1_attack_timing.py``, ``soundrts/tests/test_ai_aoe2_dark_age_eco.py``.

**Fixed: the unit status report did not list the effect_bonus_targets techs**

- **Problem**: A tech whose reach is defined by ``effect_bonus_targets`` (the AoE2 Horse Collar / Heavy Plow / Crop Rotation, whose target is ``farm``) applies to the target unit even though the unit does not repeat the tech in ``can_use_tech``. The status readout (the ``v`` key) only listed the classic ``can_use`` / ``can_use_tech`` techs, so the farm never mentioned Horse Collar after the mill had researched it.
- **Fix**: The status readout now also lists the researched techs whose filtered effect rows name this unit's type. The classic path stays authoritative, a tech is never listed twice, and the research order is preserved.
- **Scope**: ``soundrts/worldunit/world_attributes.py``, ``soundrts/worldupgrade/effect_bonus_parse.py``, ``soundrts/tests/test_effect_bonus_targets_status_report.py``.

**Fixed: the spectator rebuild shared the perception and AI decision caches with the live match**

- **Problem**: A live match and a spectator rebuild run side by side in the same process hand out the *same* player ids and the *same* unit ids. The perception caches and the AI decision cache were class attributes keyed by those ids, so the two worlds read each other's state and their simulations forked: in one world a unit decided to attack, in the other the same cache key returned early and the unit never chose a target; and a cached menace value made one world attack where the other fled.
- **Fix**: The perception caches move to the world instance, reached through the new ``PerceptionCachesMixin``, and the AI decision cache lives on the world as well (with the class attribute kept only as a fallback for world-less test stubs). A pure spectator never fights and has no units, so it no longer reads ``.menace`` on anyone.
- **Scope**: ``soundrts/worldplayerbase/perception_caches.py``, ``soundrts/worldplayerbase/perception.py``, ``soundrts/worldplayerbase/perception_fast.pyx``, ``soundrts/worldplayerbase/base.py``, ``soundrts/world/world_core.py``, ``soundrts/worldunit/world_ai_decision.py``.

**Fixed: the game did not leave the match immediately on defeat**

- **Problem**: Being defeated did not exit the game right away: the match waited until the whole voice queue (30+ queued combat alerts) had been recited before the statistics screen appeared.
- **Fix**: The pending voice messages are discarded without speaking them (``Voice.discard_pending()``), so the passive combat backlog cannot delay the transition; the defeat alert itself is still spoken synchronously. The "progress saved" notice uses the primary voice library, which survives the teardown.
- **Scope**: ``soundrts/lib/voice.py``, ``soundrts/clientgame/game_interface_base.py``, ``soundrts/clientgame/game_resources.py``.

**Performance: the hot path, rounds 4 to 7**

- **Problem**: The 40-minute cw1 profile kept pointing at the same handful of functions.
- **Fix**: Eight targeted changes. The hot-path attribute defaults are declared on the ``Entity`` base class instead of being looked up with ``getattr``. The world's aura buildings are kept in a registry instead of a full scan of every unit of every player (1.2e8 calls in one match). The partner ``Exit`` is held directly and the blocked check short-circuits when neither side has a blocker (44M and 56.4M calls in the same match). The A* blocker check and the heuristic are inlined instead of going through a closure and a lambda (240M + 82M + 55.6M calls). The grid view merges its icon-size memo and inlines its one-line helpers. And the generated Cython sources are regenerated so that the checked-in C matches the checked-in ``.pyx``.
- **Scope**: ``soundrts/worldentity.py``, ``soundrts/world_aura.py``, ``soundrts/worldexit.py``, ``soundrts/worldroom.py``, ``soundrts/clientgamegridview.py``, ``soundrts/clientgame/game_navigation.py``, ``soundrts/worldplayerbase/base.py``, ``soundrts/worldplayerbase/perception.py``, ``soundrts/worldplayerbase/resources.py``, ``soundrts/worldplayercomputer.py``, ``soundrts/worldunit/world_ai_decision.py``, ``soundrts/worldunit/world_attributes.py``, ``soundrts/worldunit/world_status_update.py``, ``soundrts/worldunit/worldcreature.py``, ``soundrts/world/world_ecs.py``, ``soundrts/world_formation.py``, ``soundrts/combat/damage_calculation.py``, ``PERF_ROUND7_SUMMARY.md``.

**Map: the z5 computer-only army was rebalanced**

- **Change**: The computer player on z5 now gets a real siege-and-magic roster instead of five knights and four dragons, and the human player starts with a flying machine alongside the existing army.
- **Scope**: ``res/multi/z5.txt``.

**Added: the stealth mechanic is documented in the modding guide**

- **Problem**: The modding guide never mentioned the stealth subsystem, so modders had no way to learn about ``is_invisible``, ``is_cloakable``, ``is_a_cloaker``, ``cloaking_range``, ``is_a_detector`` or ``detection_range``, let alone the new attack-reveal mechanic.
- **Fix**: All five locales (``en``, ``zh``, ``es``, ``it``, ``pt-BR``) of ``doc_src/src/*/mod/modding.rst`` gained a new *stealth* section that explains the whole subsystem -- ``is_invisible``, ``is_cloakable``, ``is_a_cloaker`` with ``cloaking_range``, ``is_a_detector`` with ``detection_range`` -- and the new *breaking stealth by attacking* mechanic with ``reveal_stealth_on_attack`` and ``stealth_reveal_time``, including a worked spy example.
- **Scope**: ``doc_src/src/*/mod/modding.rst``.

**Added: the stealth fields are now announced in the attributes screen**

- **Problem**: The attributes screen read ``mp.CLOAKING_RANGE`` and ``mp.DETECTION_RANGE``, but neither constant was ever defined in ``msgparts.py``. The resulting ``AttributeError`` was swallowed by the ``try/except`` around every attribute step, so the cloaking range and the detection range were never announced at all -- not for a cloaker, not for a detector.
- **Fix**: The stealth subsystem now has a place in the attributes screen. ``cloaking_range`` and ``detection_range`` are announced for the units that actually have them, and the new reveal fields are announced as well: ``reveal_stealth_on_attack`` (yes / no) and ``stealth_reveal_time`` (the number of seconds the unit stays exposed, "stays revealed forever" for ``0``). The rows only appear for units that are stealthed or that break their stealth, so ordinary units are not cluttered. All 13 interface languages got the five new TTS entries (5869-5873).
- **Scope**: ``soundrts/msgparts.py``, ``soundrts/attributes/basic_attributes.py``, ``soundrts/attributes/display_interface.py``, ``res/ui*/tts.txt``, ``soundrts/tests/test_stealth_attributes_ui.py``.

**Added: regression tests for this release**

- **Scope**: ``soundrts/tests/test_changelog_1518.py``, ``soundrts/tests/test_stealth_reveal_on_attack.py``, ``soundrts/tests/test_res_undead_knight.py``, ``soundrts/tests/test_aoe2_flemish_militia_upgrade.py``, ``soundrts/tests/test_aoe2_castle_research_defs_exist.py``, ``soundrts/tests/test_aoe2_de_unit_announcements.py``, ``soundrts/tests/test_ai_hidden_enemy_detector.py``, ``soundrts/tests/test_ai_gather_target_determinism.py``, ``soundrts/tests/test_ai_stalled_plan_fallback.py``, ``soundrts/tests/test_ai_aoe2_jl3_no_wood_food_pingpong.py``, ``soundrts/tests/test_aoe2_farm_is_not_a_warehouse.py``, ``soundrts/tests/test_ai_res_jl1_attack_timing.py``, ``soundrts/tests/test_ai_aoe2_dark_age_eco.py``, ``soundrts/tests/test_effect_bonus_targets_status_report.py``, ``soundrts/tests/test_defeat_immediate_stats_exit.py``, ``soundrts/tests/test_end_game_voice_flush.py``, ``soundrts/tests/test_resume_saved_voice_notice.py``, ``soundrts/tests/test_incremental_buckets.py``.

1.5.1.7
-------

**Changed: the 42 civilization blurbs now use the official AoE2 DE wording**

- **Problem**: The civilization blurbs in ``mods/aoe2/ui*/tts.txt`` (unique unit, unique technologies, civ bonuses, team bonus) were hand-maintained copies that had drifted away from DE: some civs were missing their unique technologies, some listed AoE1-era units, and the numbers and wording did not match the official text.
- **Fix**: A new official-DE reference-data pipeline (``_build_de_civ_data.py`` and ``_build_de_civ_names.py``) parses the civilization blurbs straight out of the official DE string tables (``_de_strings/``) and the official per-civ tech trees (``_de_trees/``), and every one of the 13 shipped locales (``ui.txt`` plus ``ui-be/cs/de/es/fr/it/pl/pt-BR/ru/sk/vi/zh.txt``) is rewritten with the DE wording. ``_gen_civ_intros.py`` regenerates them and ``_verify_de_civs.py`` checks them entry by entry (0 problems across the 13 locales). The string tables and tech trees come from the SiegeEngineers/aoe2techtree dataset and are vendored with the repository, so the pipeline is reproducible from a fresh clone.
- **Scope**: ``mods/aoe2/ui*/tts.txt``, ``_build_de_civ_data.py``, ``_build_de_civ_names.py``, ``_gen_civ_intros.py``, ``_verify_de_civs.py``, ``_de_strings/``, ``_de_trees/``, ``_de_civ_data.json``, ``_de_civ_names.json``, ``_ut_canonical.json``, ``soundrts/tests/test_aoe2_civ_intro_de_alignment.py``, ``soundrts/tests/test_aoe2_civ_intro_i18n.py``.

**Added: the DE unique units and unique technologies the blurbs promised but that did not exist**

- **Problem**: The civilization blurbs advertised a set of units and technologies that the rules file did not define at all: the Bohemian Houfnice (``houfnice`` -- in DE it is a Siege Workshop upgrade of the Bombard Cannon, not a separate unit), the Spanish Missionary (``missionary`` -- a mounted monk with no Elite version and no inventory), the Armenian Fereters (``fereters``), the Khmer tusk swords, the Romanian ballistas, the Malay thalassocracy and forced levy, the Malay Karambit Warrior and so on. The reference table also carried AoE1 and fan-invented technologies (``boiling_oil``, ``mahouts``, ``atikulu``, ``obsidian_arrows``, ``el_dorado``, ``frontier_defense``, ``fogarasi_mercenaries``) while missing the real DE ones (``citadels``, ``kamandaran``, ``atheism``, ``hulche_javelineers``, ``holcans``, ``grand_trunk_road``, ``recurve_bow``).
- **Fix**: Define every missing DE unique unit and unique technology with its DE data, and give each of them the matching style definition in ``mods/aoe2/ui/style.txt`` (without a style definition a unit has neither a title nor a hotkey). The fan-invented entries are dropped and the real DE entries are added.
- **Scope**: ``mods/aoe2/rules.txt``, ``mods/aoe2/ui/style.txt``, ``soundrts/tests/test_aoe2_14_civs_full_uu_ut.py``, ``soundrts/tests/test_aoe2_tech_effect_engine.py``.

**Fixed: ``can_use_tech`` declared on several lines was overwritten by the last one**

- **Problem**: ``can_use_tech`` used to be a plain string-list property, so several declarations on the same unit overwrote each other instead of adding up: with the civ-specific techs on one line and the generic upgrade line on another, the first line was silently dropped, and the militia lost ``bagains``, ``forced_levy`` and ``first_crusade``.
- **Fix**: ``can_use_tech`` is now an additive string-list property, so several declaration lines are merged.
- **Scope**: ``soundrts/definitions.py``.

**Fixed: the Citadels effect rows were silently dropped and the Houfnice train time was never read**

- **Problem**: Both were silent data loss -- the rules loader warned and then dropped the offending data. The Citadels row ``effect bonus mdg_vs siege_ram capped_ram battering_ram 3`` named three targets on one row, but ``effect bonus <stat> <target> <value>`` takes exactly one target per row, so the parser could not tell where the bonus ended and dropped the whole row; and the castle attacks *ranged* (``rdg 11``, ``mdg 0``), so an ``mdg`` row would never have fired even if it had parsed. The Houfnice's ``train_time`` was never registered as a rules property, so it was dropped too and the unit trained in its 140 s *research* time instead of the DE 56 s.
- **Fix**: The Citadels rows are now ``rdg`` / ``rdg_vs`` with one target each (a single ``battering_ram`` key covers the whole ram line, because the lookup walks the ``expanded_is_a`` chain), and DE's "receive -25% bonus damage" is modelled as armor (mdf + rdf), the same convention the Sicilian bonus already uses. ``train_time`` is now declared on the ``Creature`` base class and registered as a precision property, so the Houfnice trains in the DE 56 s while every other unit still falls back to its line-root duration.
- **Scope**: ``mods/aoe2/rules.txt``, ``soundrts/definitions.py``, ``soundrts/worldunit/worldcreature.py``, ``soundrts/world_build_rules.py``, ``soundrts/tests/test_aoe2_rules_load_warnings.py``.

**Added: the AoE2 DE team bonuses are really applied now**

- **Problem**: A DE team bonus applies to the player *and all of their allies*, but in the engine these bonuses were either missing or wrong.
- **Fix**: Seven new rule fields plus the matching engine support: building repairs cost -25% (Georgians, ``team_repair_cost_pct``), military buildings except castles provide +5 population (Slavs, ``team_military_building_pop``), outposts cost no stone (Ethiopians, ``team_free_stone_buildings``), start with a free llama (Incas, ``team_start_free_llama``), relics also generate food (Burgundians, ``team_relic_food``), relics are visible at the start (Burmese, ``team_relic_visible``), mounted archers and gunpowder units train 25% faster (Magyars and Turks, ``team_train_speed_pct``). Every helper takes the *strongest* value among the player and their allies (a negative discount counts as the most negative one), so no discount is lost when the player has several allies.
- **Scope**: ``mods/aoe2/rules.txt``, ``soundrts/definitions.py``, ``soundrts/world_civ_bonuses.py``, ``soundrts/worldplayerbase/base.py``, ``soundrts/worlditem.py``, ``soundrts/worldorders/base.py``, ``soundrts/worldorders/production.py``, ``soundrts/worldunit/world_attributes.py``, ``soundrts/tests/test_aoe2_team_bonuses_alignment.py``.

**Fixed: ``can_train`` effects leaked their target names as trainable units**

- **Problem**: The filter targets of an ``effect bonus can_train ...`` row showed up in the production menu as if they were units that could be trained; at the same time every matching unit appended another copy of the same ``research_cost_tech_discount`` entry, and the duplicates compounded multiplicatively when the research cost was computed (75 food became roughly 4x). The storage of the ``can_train`` override also had a ``None`` crash.
- **Fix**: Filter target names no longer leak into the production menu, only one copy of each research-cost entry is kept, and the override storage handles the ``None`` case explicitly.
- **Scope**: ``soundrts/worldupgrade/effect_bonus_parse.py``, ``soundrts/worldupgrade/attribute_effects.py``, ``soundrts/world_build_rules.py``.

**Fixed: units unlocked by a research were not merged into the host building**

- **Problem**: A unit unlocked by a research only existed in the override, and the merge filtered it against the building's *base* train list, so the unlock was silently dropped -- the Goths' Anarchy Huskarl and the Sicilians' First Crusade Serjeant could not be trained at all.
- **Fix**: The merge now takes the override's own keys into the train list as well.
- **Scope**: ``soundrts/world_build_rules.py``.

**Fixed: the trade reward percentage was inflated 250x**

- **Problem**: ``trade_reward_bonus_pct`` used to be a precision property, so it was multiplied by 1000 at load time: the rules value 25 became 25000, and the market settlement (``amount * (1 + bonus / 100)``) paid out 250x too much.
- **Fix**: The field is a raw percent again (25 means +25%), it moved to the integer properties, and it stays a legal ``effect bonus`` / ``on_phase`` stat.
- **Scope**: ``soundrts/definitions.py``, ``mods/aoe2/rules.txt``.

**Changed: the Chinese tech names are aligned with the DE string table**

- **Problem**: The Chinese tech names were hand-copied and did not match the official DE string table, so players following an official guide could not find the tech.
- **Fix**: The Chinese tech names are corrected entry by entry against the official DE string table.
- **Scope**: ``mods/aoe2/ui-zh/tts.txt``.

**Fixed: the unique-unit icons and the Monaspa unit class were wrong**

- **Problem**: A number of unique units pointed at the wrong icon, and the Monaspa was declared as the wrong unit class.
- **Fix**: The icons and the unit class are corrected according to the DE data.
- **Scope**: ``mods/aoe2/ui/style.txt``, ``mods/aoe2/rules.txt``.

**Fixed: the mill techs only reached farms built afterwards**

- **Problem**: Horse Collar, Heavy Plow and Crop Rotation only raised the food capacity of farms built *after* the research, while AoE2:DE grants the farms that already stand a proportionally smaller food amount.
- **Fix**: Completing the tech now refreshes the farms the player already owns: a full farm gets the full bonus, a partly empty one gets the reduced bonus DE prescribes, and the farm capacity (``resource_volume_max``) and the reseed yield stay in sync.
- **Scope**: ``soundrts/worldupgrade/base.py``, ``soundrts/world_build_rules.py``, ``soundrts/world_extractor.py``, ``soundrts/tests/test_aoe2_farm_food_retroactive.py``.

**Added: the Sicilian Donjon**

- **Problem**: The Sicilian blurb promised a Donjon that can be built in the Dark Age and replaces the watch tower line, but the game offered the watch tower line instead.
- **Fix**: A new ``donjon`` (2x2, buildable from the Dark Age, 625 HP, 175 stone, trains Serjeant / Spearman / Pikeman / Halberdier, researches First Crusade / Hauberk / Elite Serjeant / Hoardings); the Sicilian villagers build the Donjon and no longer build the watch tower line. The Donjon's per-age HP and armor use *flat* deltas (625 / 1250 / 1500 / 2250), because a percentage row compounds across the ages. The per-age bonuses now reach buildings as well (a building has no weapon / armor instances, so its ``update_weapons()`` / ``update_armors()`` returned early and the bonus was dropped).
- **Scope**: ``mods/aoe2/rules.txt``, ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui*/tts.txt``, ``soundrts/worldphase.py``, ``soundrts/attributes/utils.py``, ``soundrts/tests/test_aoe2_sicilians_donjon.py``.

**Added: the nine missing DE unique / regional buildings and a data-driven building aura**

- **Problem**: Nine DE unique / regional buildings were missing entirely: the Bulgarian ``krepost``, the Persian and Hindustani ``caravanserai``, the Polish ``folwark``, the Armenian and Georgian ``mule_cart`` and ``fortified_church``, and the Inca ``settlement``. Without them these civs had neither their own economic building nor DE's replacement relationships.
- **Fix**: All nine are implemented with the DE data: the Krepost is a castle-like fortification with a 20-unit garrison that trains the Konnik and the Petard, the Folwark inherits the Mill (``is_a mill``), the Mule Cart inherits the Lumber Camp and the Mining Camp, the Fortified Church inherits the Monastery, and the Settlement inherits the Mill, the Lumber Camp and the Mining Camp -- the multi-inheritance keeps requirements such as "needs a mill" (the Farm, the Market, the farming techs) working along the ``expanded_is_a`` chain. The Caravanserai's aura is **data-driven**: the new ``soundrts/world_aura.py`` reads the five rule fields ``aura_radius``, ``aura_heal_level``, ``aura_heal_cd``, ``aura_speed_bonus_pct`` and ``aura_target_types``, and is hooked into the movement, the resource and the status-update paths, so the official DE wording "heals and increases the speed of trade carts in an 8 tile radius" is rules data instead of hard-coded engine logic.
- **Scope**: ``mods/aoe2/rules.txt``, ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui*/tts.txt``, ``soundrts/world_aura.py``, ``soundrts/definitions.py``, ``soundrts/worldunit/worldcreature.py``, ``soundrts/worldunit/world_movement.py``, ``soundrts/worldplayerbase/resources.py``, ``soundrts/worldunit/world_status_update.py``, ``soundrts/tests/test_aoe2_unique_buildings_alignment.py``.

**Fixed: the armored elephant line upgrade was not wired**

- **Problem**: The Hindustani Armored Elephant declared ``can_upgrade_to elite_armored_elephant``, but the Elite form carried neither ``line_upgrade 1`` nor ``no_auto_upgrade 1``, so researching it unlocked no train slot, did not morph the elephants on the field and did not remap the queued train orders.
- **Fix**: The Elite form now carries ``line_upgrade 1`` and ``no_auto_upgrade 1``; when the research completes, ``apply_unit_line_upgrade`` unlocks the train slot, morphs the living units of that line and rewrites the queued production orders. Following the DE tech tree, the Armored Elephant is a Siege Workshop unit rather than a Castle unit -- the Castle keeps only the Ghulam, the Trebuchet and the Petard.
- **Scope**: ``mods/aoe2/rules.txt``, ``soundrts/world_build_rules.py``, ``soundrts/worldorders/production.py``, ``soundrts/worldplayerbase/resources.py``.

**Changed: the target list of a filtered effect row is now its only authorisation**

- **Problem**: A row carrying ``effect_bonus_targets`` had two independent notions of "reach": the unit either listed the tech in ``can_use_tech`` or it matched the row's target list. The two had to be kept in sync by hand, and once they drifted the effect either did not apply or leaked onto other units -- the Goths' Anarchy named the base class ``barracks`` in its target list (the ancestor of all 41 civ Barracks), so a bonus meant for the Goth Barracks reached everybody.
- **Fix**: The target list of a filtered row is now the sole definition of its reach: a unit that matches the target list enjoys the effect without repeating the tech in ``can_use_tech``. This is exactly how the filtered cost rows already behaved. The upgrade layer, the order layer's cost / population / time aggregation, the attribute panel and the keyboard navigation now share the same authorisation helpers, so the tech list shown in the panel and the list reachable by keyboard stay aligned.
- **Scope**: ``soundrts/worldupgrade/effect_bonus_parse.py``, ``soundrts/worldupgrade/base.py``, ``soundrts/worldorders/base.py``, ``soundrts/attributes/utils.py``, ``soundrts/attributes/equipment_abilities.py``, ``soundrts/attributes/key_bindings.py``, ``soundrts/worldunit/world_attributes.py``, ``soundrts/tests/test_effect_bonus_self_authorize.py``, ``soundrts/tests/test_effect_bonus_target_redundancy.py``.

**Added: regression tests for this release**

- **Scope**: ``soundrts/tests/test_aoe2_civ_intro_de_alignment.py``, ``soundrts/tests/test_aoe2_civ_intro_i18n.py``, ``soundrts/tests/test_aoe2_rules_de_alignment.py``, ``soundrts/tests/test_aoe2_rules_load_warnings.py``, ``soundrts/tests/test_aoe2_team_bonuses_alignment.py``, ``soundrts/tests/test_aoe2_sicilians_donjon.py``, ``soundrts/tests/test_aoe2_unique_buildings_alignment.py``, ``soundrts/tests/test_aoe2_unique_unit_marker_alignment.py``, ``soundrts/tests/test_aoe2_conscription_target_alignment.py``, ``soundrts/tests/test_aoe2_mounted_crossbowman.py``, ``soundrts/tests/test_aoe2_goth_anarchy_huskarl.py``, ``soundrts/tests/test_aoe2_farm_food_retroactive.py``, ``soundrts/tests/test_effect_bonus_self_authorize.py``, ``soundrts/tests/test_effect_bonus_target_redundancy.py``.


1.5.1.6
-------

**Fixed: the late-added AoE2 civ buildings had no title and no hotkey**

- **Problem**: ``rules.txt`` gives every civ its own building shell (``barracks roman_barracks``) and unit skin (``knight japanese_knight``), but ``mods/aoe2/ui/style.txt`` only had style definitions for ``britons``..``turks``. A shell with no style def inherits nothing, so it had no spoken title (the building was silent) and no keyboard slot (the W / soldier hotkeys never reached it) -- the reported bug was the Romans (骡马) barracks not being announced when pressing W.
- **Fix**: Add ``def <shell>`` + ``is_a <semantic base>`` for all 142 missing civ shells, so the generic building name and the hotkey slot are inherited from the base.
- **Scope**: ``mods/aoe2/ui/style.txt`` (142 new style definitions), ``soundrts/tests/test_aoe2_civ_building_shell_titles.py`` (8 regression tests auditing every civ shell in the race table).

**Fixed: test modules leaked the mod / map / campaign state into each other**

- **Problem**: Several test modules switched the global resource manager to another mod and never restored it: ``test_aoe2_age_rewards.py`` and ``test_faction_age_cost_discounts.py`` set ``config.mods = "aoe2"`` and left it there, while ``test_build_rules.py`` loaded the StarCraft mod together with its map (three tests) and left both active. A later fixture that used ``config.mods`` as its restore baseline then kept the AoE2 rules loaded for the rest of the session, so every later module read the wrong rules -- 28 tests failed in ``test_bridge_terrain.py`` and friends.
- **Fix**: Each leaking test now restores what it changed (``try/finally``), and ``conftest``'s ``_isolate_resource_mods`` fixture additionally restores ``config.mods``, the map layer and the campaign layer as a safety net for the remaining modules that switch mods.
- **Scope**: ``soundrts/tests/conftest.py``, ``soundrts/tests/test_aoe2_age_rewards.py``, ``soundrts/tests/test_build_rules.py``, ``soundrts/tests/test_faction_age_cost_discounts.py``.

**Fixed: unit-filtered cost / time effects leaked onto every unit**

- **Problem**: A cost effect carrying an ``effect_bonus_targets`` filter was folded into the player-level bonuses, so a discount or a training-time change meant for one named unit type (for example ``scorpion``) also applied to every unit the player owned.
- **Fix**: Filtered cost effects are now stored separately together with their own target list, and the order layer matches them against the unit type before they take effect. Effects without a filter keep working as player-wide bonuses.
- **Scope**: ``soundrts/worldupgrade/base.py``, ``soundrts/worldupgrade/cost_effects.py``, ``soundrts/worldorders/base.py``, ``soundrts/worldorders/production.py``.

**Fixed: only the first row of a multi-row tech effect was applied**

- **Problem**: The de-duplication key was just ``"<tech>:<level>"``. A tech may declare several ``effect`` rows (for example ``magyar_raid`` has a ``kill_resource_vs`` row *and* a ``time_cost`` row), so the first row marked the key and every later row was silently skipped -- multi-row effects kept only their first row.
- **Fix**: The key is now ``"<tech>:<level>:<row index>"``, so every row applies exactly once.
- **Scope**: ``soundrts/worldupgrade/base.py``.

**Added: allies of an Italian can train the Condottiero**

- **Problem**: The Italians only had ``race_grants_team_free_unit``, which made the Condottiero free for every ally -- but an ally's own Barracks never offered the unit in the first place, so the team bonus amounted to nothing.
- **Fix**: A new rule field ``team_share_train <unit> <building…>`` (one row per line) is read by ``world_civ_bonuses.team_share_train_entries`` and offered by ``world_build_rules.effective_can_train``: a player allied with an Italian can train the Condottiero at their own Barracks (Imperial Age), and it is free for them as well.
- **Scope**: ``soundrts/definitions.py``, ``soundrts/world_civ_bonuses.py``, ``soundrts/world_build_rules.py``.

**Fixed: the race build-speed bonus was never applied**

- **Problem**: The race field ``build_speed_pct N`` (AoE2 DE: Romans +5%, Spanish +30%) was never read by the engine. ``Building.time_cost`` reads ``player.build_speed_pct``, but nothing ever set that attribute, so the whole race bonus was a no-op.
- **Fix**: The player now reads the ``build_speed_pct`` of their race at creation time and stores it in ``player.build_speed_pct``; races without the field keep the neutral value 0.
- **Scope**: ``soundrts/worldplayerbase/base.py``.

**Changed: the Romans are aligned with AoE2 DE (Return of Rome)**

- **Problem**: The Roman tech tree, unit stats and civ bonuses did not match DE: the Barracks had no late unit, the buildings offered several techs DE does not give the Romans, the Archery Range had no Crossbowman, the Castle had no Centurion, and the civ bonuses were an outdated "all buildings -15% wood" variant.
- **Fix**: The whole Roman tree is rebuilt from the DE data. Barracks: ``militia -> man_at_arms -> long_swordsman -> legionary`` -- the Legionary is an Imperial Age *barracks* unit that replaces Two-Handed Swordsman and Champion, so the Romans have neither -- plus ``pikeman`` and ``halberdier``. Archery Range: ``aoe_archer -> crossbowman``, ``skirmisher -> elite_skirmisher``, ``cavalry_archer -> heavy_cavalry_archer``. Stable: ``scout_cavalry -> light_cavalry -> aoe_knight -> cavalier``. Castle: ``centurion`` (Castle Age) and ``elite_centurion`` (Imperial Age, researched), ``trebuchet``, ``conscription``, ``sappers``, ``spies``. Two unique techs: ``ballistas`` (Castle Age: Scorpions attack 33% faster, Galley line +2 attack) and ``comitatenses`` (Imperial Age: Militia line, Knight line and Centurions train 50% faster). Added ``centurion`` (85 gold 75 food, 24s) and ``elite_centurion`` (900 gold 1100 food, 60s research); ``legionary`` now inherits from ``long_swordsman`` so the line's train cost and time apply to it. The civ bonuses were rewritten to DE as well: 5% faster gathering and building, double effect of the Blacksmith armour upgrades on infantry, -50% gold for Scorpions, +1/+1 armour for the Galley line, and a team bonus that reduces the Scorpion's minimum range by 1.
- **Scope**: ``mods/aoe2/rules.txt`` (Roman tech tree, ``centurion`` / ``elite_centurion`` / ``legionary``, ``ballistas`` / ``comitatenses``, civ and team bonuses), ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui*/tts.txt`` (13 languages).

**Changed: the DE Konnik replaces the non-existent "Bulwark"**

- **Problem**: The mod defined a ``bulwark`` unit that does not exist in AoE2, while the real DE ``konnik`` was defined as a mounted archer -- neither matched the original.
- **Fix**: ``bulwark`` / ``elite_bulwark`` are removed and replaced by the DE heavy-cavalry Konnik: 70 gold 60 food, 16s, HP 100, Atk 12, Arm 2, speed 1.35; the Elite Konnik is researched at the Castle (750 gold 1000 food, 70s). The Konnik fighting on as infantry when felled is not modelled. The Bulgarian Castle now trains and researches the Konnik.
- **Scope**: ``mods/aoe2/rules.txt``, ``mods/aoe2/ai.txt``, ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui*/tts.txt`` (13 languages).

**Added: the Hindustanis get the Ghulam**

- **Problem**: The Hindustanis had no unique unit of their own.
- **Fix**: Added ``ghulam`` (anti-archer spear infantry: 45 gold 30 food, 12s, trained at the Castle, +5 vs archers, +2 vs standard buildings) and ``elite_ghulam`` (Imperial Age Castle research: 575 gold 950 food, 45s, +6 vs archers). Per DE (Dynasties of India) the Elephant Archer line was removed from the Hindustanis -- it is a regional unit for the Bengalis / Dravidians / Gurjaras only -- and the Stable now offers ``imperial_camel_rider`` instead.
- **Scope**: ``mods/aoe2/rules.txt``, ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui*/tts.txt`` (13 languages).

**Changed: the Inca Kamayuk and Slinger are aligned with DE**

- **Problem**: The Kamayuk and the Slinger had the wrong stats, cost and unlock location: the Kamayuk was a Castle Age unit that sat in the Archery Range, and the Slinger was a Castle Age archer that sat in the Castle.
- **Fix**: The Kamayuk now has the DE values (30 gold 70 food, 10s, HP 70, Atk 7, +8 vs cavalry, +6 vs camels, +20 vs war elephants), is trained at the Castle and researches ``elite_kamayuk`` in the Imperial Age (500 gold 900 food, 45s). The Slinger (``slinger``) became the Archery Range unique (25 wood 50 food, 25s, +4 vs infantry, +1 vs spearmen, +4 vs monks, +3 vs siege) and keeps its "cannot attack at close range" minimum range of 2.
- **Scope**: ``mods/aoe2/rules.txt``, ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui*/tts.txt`` (13 languages).

**Fixed: the Italian Condottiero had the wrong stats**

- **Problem**: The Condottiero (``condottiero``)'s attack was 12 instead of DE's 10, and it only had bonus damage against hand cannoneers -- nothing against cannons, organ guns or buildings.
- **Fix**: The DE values are used now: 35 gold 50 food, 18s, HP 80, Atk 10, Melee armour 1; +10 vs hand cannoneers, bombard cannons, cannon galleons and organ guns, and +2 vs standard buildings. The Condottiero has no elite version. The Italian Barracks can train it.
- **Scope**: ``mods/aoe2/rules.txt``.

**Added: the Dromon is offered by the Return of Rome shipyards**

- **Problem**: The ``dromon`` was defined but no civ could train it from a shipyard, and its stats were off.
- **Fix**: The Dromon was rebuilt from the DE data (150 gold 175 wood, 65s, Imperial Age, HP 125, Atk 8, Melee armour 1, Pierce armour 6, range 12, minimum range 3 -- a long-range anti-building blast ship that cannot attack at close range) and its bonus damage against siege units, walls, gates and castles was filled in. The Armenian, Byzantine, Gothic, Hunnic and Roman shipyards now train it.
- **Scope**: ``mods/aoe2/rules.txt``.

**Fixed: the Saracen building slots pointed at base classes that do not exist**

- **Problem**: The Saracen race defined its Barracks, Archery Range, Stable, Blacksmith, University, Workshop, Shipyard and Monastery slots as ``aoe_barracks`` / ``aoe_archery`` / ``aoe_stables`` / ``aoe_blacksmith`` / ``aoe_university`` / ``aoe_workshop`` / ``aoe_dock`` / ``aoe_monastery``, but none of those classes exist in ``rules.txt``. The inheritance chain was broken, so those buildings got none of the base class attributes.
- **Fix**: All of them now point at the real base classes (``barracks`` / ``archery_range`` / ``stables`` / ``blacksmith`` / ``university`` / ``workshop`` / ``shipyard`` / ``monastery``), like every other civ.
- **Scope**: ``mods/aoe2/rules.txt``.

**Added: regression tests for the new civ units, the Roman tree and the tech-effect engine**

- **Problem**: The newly added unique units and techs (Konnik, Condottiero, Kamayuk, Slinger, Ghulam, Dromon, the whole Roman tree, the two Roman unique techs, filtered cost effects and multi-row tech effects) had no regression coverage.
- **Fix**: Four new test modules -- ``test_aoe2_civ_unique_units_alignment.py`` (36 tests), ``test_aoe2_romans_alignment.py`` (47 tests), ``test_aoe2_tech_effect_engine.py`` (15 tests) and ``test_aoe2_civ_building_shell_titles.py`` (8 tests).
- **Scope**: ``soundrts/tests/test_aoe2_civ_unique_units_alignment.py``, ``soundrts/tests/test_aoe2_romans_alignment.py``, ``soundrts/tests/test_aoe2_tech_effect_engine.py``, ``soundrts/tests/test_aoe2_civ_building_shell_titles.py``.


1.5.1.5
-------

**Added: quantity-first item placement in maps (``<qty> <item> <squares…>``)**

- **Problem**: The map parser only understood ``<item> [<qty>] <squares…>`` — the quantity had to sit *between* the item type and the coordinates. Placing one item type across several squares therefore read awkwardly, and the quantity-first form that map makers naturally reach for was not recognized at all: a line like ``4 joan_relic a1 b1 d2`` was taken as a command named ``4``, logged ``unknown command: 4``, and placed nothing on the map.
- **Fix**: Add ``expand_item_qty_first()`` in ``soundrts/lib/map_tokens.py``, next to the existing ``expand_deposit_plurals()`` (which does the same kind of rewrite for ``goldmines`` → ``goldmine``). It rewrites any line of the form ``<number> <item_type> <rest…>`` into the engine's native ``<item_type> <number> <rest…>`` before parsing, so the existing item branch handles it unchanged. Each listed coordinate receives that quantity, so ``4 joan_relic a1 b1 d2`` places 4 relics on a1, 4 on b1 and 4 on d2. The item type names are read from ``rules`` at runtime (``item_names()``, same approach as ``deposit_plural_names()``) rather than hardcoded, because they differ per mod and campaign — the Joan of Arc campaign defines ``joan_relic``, ``mods/aoe2/rules.txt`` defines ``relic``, and ``res/rules.txt`` defines ``treasure_chest`` / ``gold_pile`` / ``gold_coin``. Both orderings stay valid and may be mixed in the same map; the quantity may still be omitted entirely (one item per square). Only lines that begin with a number immediately followed by a known item name are rewritten, so no existing map line can be captured (a scan of ``mods/`` found no such collisions).
- **Scope**: ``soundrts/lib/map_tokens.py`` (new ``item_names()`` + ``expand_item_qty_first()``), ``soundrts/world/world_map.py`` (``_parse_map`` calls the rewrite right after ``expand_deposit_plurals``), ``soundrts/tests/test_player_start.py`` (5 regression tests: rewrite correctness, native order left untouched, per-square quantity, quantity-first ≡ native order, omitted quantity still yields one per square).

**Fixed: AoE2 unit ``space`` capacity limit (completes the 1.5.0.5 change)**

- **Problem**: Version 1.5.0.5 announced that unit ``space`` lines would be commented out in both ``mods/aoe2/rules.txt`` and ``res/rules.txt``, so that large armies could stack on one square. The stock ``res/rules.txt`` was updated as promised, but ``mods/aoe2/rules.txt`` was not — all 73 ``space`` lines there were still active. Because unit ``space`` is an *abstract* per-alliance square capacity (``square_width`` is the budget), a large AoE2 army could be refused entry to a square it should occupy, and the training cap ``_max_train_count_for_square_space`` could silently limit how many units a building could produce.
- **Fix**: Comment out all 73 ``space`` lines in ``mods/aoe2/rules.txt`` as ``;space``, exactly as 1.5.0.5 specified. An omitted ``space`` still defaults to ``0`` (no abstract occupancy), so the constraint is disabled for the AoE2 mod while remaining available for any mod that wants it — uncomment a line to restore the limit for that unit. **Physical collision and formation slots are unchanged**; this only turns off the abstract per-alliance square capacity. The audit test ``test_changelog_15.py::test_aoe2_and_res_rules_comment_out_unit_space`` now passes for both rule files.
- **Scope**: ``mods/aoe2/rules.txt`` (73 ``space`` lines → ``;space``), ``soundrts/tests/test_changelog_15.py`` (existing audit test now green).

**Fixed: ``monk`` / ``missionary`` reported a bogus ranged attack**

- **Problem**: Both units had ``rdg 0`` (no ranged weapon), yet the rules still set ``rdg_cd 1.6`` / ``rdg_range 9`` (and ``rdg_range 7`` for the missionary). The unit attribute screen therefore showed misleading "ranged cooldown 1.6 / ranged range 9" lines for a unit that cannot shoot, and the AI treated monks as ranged units. The missionary's values also overrode the ones it inherited from ``is_a monk``, for no benefit.
- **Fix**: Set ``rdg_cd 0`` / ``rdg_range 0`` on ``monk`` and ``missionary``. Their "ranged" operations are driven by their own cooldowns and ranges (``a_conversion`` with ``time_cost 6``; ``heal_*`` with ``heal_cd 0.4`` and ``effect_range 9`` / ``heal_range 8``), which are unaffected.
- **Scope**: ``mods/aoe2/rules.txt`` (``def monk`` and ``def missionary``).

**Fixed: non-transport buildings showed transport attributes**

- **Problem**: ``passenger_attack_types`` was assigned to the shared base class ``Building`` rather than to the individual class, so buildings that do not define it — ``mining_camp``, ``lumbermill``, ``mill``, ``market``, ``house`` — inherited it through the MRO from whichever building was processed last (usually ``aoe_castle``). The attribute screen of a mining camp consequently listed the Town Center's "container attackable units: archer_unit, peasant".
- **Fix**: Two layers. The root cause is in ``CreatureAttributes.interpret``: an explicitly defined ``passenger_attack_types`` is now written back into the class's own ``d`` dict instead of onto ``cls = Building``, so the per-class ``type(name, (base,), v)`` copy owns it. As a belt-and-braces guard, the display layer (``DisplayInterface._add_transport_container_attributes``) now returns early unless the unit actually has ``transport_capacity > 0``. Genuine transport containers (town center, castle, watch tower) still show the attributes.
- **Scope**: ``soundrts/worldunit/world_attributes.py`` (root cause), ``soundrts/attributes/display_interface.py`` (display guard), ``soundrts/tests/test_transport_attributes_screen.py`` (2 regression tests: non-transport buildings show nothing, real transports still show everything).

**Fixed: a computer slot with a not-yet-resolved unit was treated as a wildlife slot**

- **Problem**: ``computer_start_is_wildlife_only()`` collected the resolvable unit classes of a ``computer_only`` slot and returned ``all(...)``. When the slot's unit class was still an unresolved string token (as in the campaign's ``npc_dauphin`` / ``npc_baudricourt`` starts), the collected list was empty — and ``all([])`` is ``True`` in Python. The slot was therefore misclassified as wildlife-only, so it skipped ``init_alliance``, its alliance stayed ``None``, and ``relation_to`` kept returning "neutral" or "enemy" — the slot could never receive ``accept_from ally``.
- **Fix**: An empty ``unit_classes`` list is now explicitly treated as "not a confirmed wildlife slot" and returns ``False``, so ``populate_map`` takes the normal ``alliance = "ai"`` path.
- **Scope**: ``soundrts/worldplayerbase/base.py``.

**Fixed: enemy-threat (menace) calculation could raise on a not-yet-initialized player**

- **Problem**: The menace computation walked ``p.units`` for every enemy player. On a few code paths an enemy ``Player`` had not had its units initialized yet, so the attribute was missing and the loop raised.
- **Fix**: Use ``getattr(p, "units", None) or ()`` — the same defensive form already used in ``worldplayercomputer.py``.
- **Scope**: ``soundrts/worldplayerbase/perception.py``.

**Changed: AoE2 campaigns rebalanced and retitled to match the DE missions**

- **Joan of Arc**: chapter titles 8802–8807 now use the official AoE2 DE mission names (An Unlikely Messiah, The Maid of Orleans, The Cleansing of the Loire, The Rising, The Siege of Paris, A Perfect Martyr) in all 13 interface languages; chapter 4 gained the missing mission title ``8805`` (The Rising) instead of falling back to the chapter number. The three ``joan_relic`` placement lines now use the engine's native ``<item> <qty> <squares…>`` order.
- **William Wallace**: starting resources retuned per chapter (3: 100/200/500/0, 4: 250/200/450/200, 5: 500/400/500/400, 6: 500/500/500/500, 7: 200/200/800/200) so each lesson is playable and the Castle Age chapter can actually afford its castle. Chapter 5 now also wins when the English watch tower is destroyed, and chapters 5 and 7 declare their victory explicitly alongside the completed objective.
- **Scope**: ``mods/aoe2/single/Joan of Arc/4.txt``; ``mods/aoe2/single/Joan of Arc/ui*/tts.txt`` (13 languages); ``mods/aoe2/single/William Wallace/{3,4,5,6,7}.txt``.

**Fixed: Joan of Arc chapter 6 (A Perfect Martyr) rewritten as a real defence mission**

- **Problem**: the chapter contradicted itself and could not be won. The objective said "Hold Compiègne until Charles VII is crowned", yet the map: (1) declared the English siege ring as ``alliance 1`` — an **ally**, not an enemy, so the player was guarding friendly forces; (2) was only 6x5, with the player base one tile from the English; (3) started without ``npc_joan`` or ``npc_dauphin``, so neither story protagonist was on the field; (4) had no attack triggers at all, so the enemy never advanced and "hold" was a joke; and (5) had no mechanic behind "wait until Charles VII is crowned" — just objective text.
- **Fix**: the chapter is now a **10x8 defence of Compiègne**. The player commands the French garrison at the **citadel on e6** (castle, watch towers, 10 militia, 6 archers); the Oise runs along row 4 with the **bridge on e4** as the only crossing, so the English siege ring (c2), the Burgundian camp (h1) and the English outpost (a1) all sit on the south bank and must funnel across the bridge to reach the player. ``npc_joan`` and ``npc_dauphin`` are back in the starting force, and both are key units — losing either one loses the chapter. The coronation is now a **concrete mechanic**: a ``(timer 12)`` countdown (``timer_coefficient 30``, i.e. 6 minutes) that sets the ``crowned`` flag and completes objective 1; objective 2 then requires escorting Joan onto the bridge square e4 to win. Three announcements (``8897``/``8898``/``8899``) tell the player how much of the siege is left, so the wait is legible instead of silent.
- **The besiegers really attack**: a ``computer_only`` slot defaults to a **trigger-only, do-nothing** AI (see ``doc_src/src/en/mod/mapmaking.rst``, "Switch to another AI"), so the attackers must explicitly declare ``(ai intermediate)`` to pick up ``mods/aoe2/ai.txt``'s attacking scripts with real ``attack`` lines and ``attack_ratio 120``. That alone is not enough: the besiegers need **their own economy** — a farm (without one they burn through their starting food, hit food = 0 and stall on their get-line forever after a single wave), barracks / archery range / stables / workshop, and **their own gold mines** (the map's only gold mine was the player's at e6, so the besiegers' gold never grew and they could never train knights).
- **Scope**: ``mods/aoe2/single/Joan of Arc/6.txt`` (chapter rewritten), ``mods/aoe2/single/Joan of Arc/ui*/tts.txt`` (13 languages, IDs 8893-8899 added), ``soundrts/tests/test_joan_ch2_full_flow.py`` (chapter 6 regression tests rewritten), ``soundrts/tests/test_joan_no_wrap.py`` (green again after the map's boundary path fix).

**Fixed: Joan of Arc chapter 5's primary objective 2 was a cut_scene line, not a mission goal**

- **Problem**: ``mods/aoe2/single/Joan of Arc/5.txt`` declared ``(add_objective 2 8830)``, but text ID ``8830`` is the **chapter 1 cut_scene** line ("The Dauphin reads the letter and falls to his knees. France shall rise again. The war for the realm has truly begun, and Joan rides at its head."). The F9 objective list therefore showed a piece of narration instead of a goal the player could complete. The root cause was a text-ID collision: ``8830`` originally held the chapter 5 objective text and was later repurposed as a cut_scene line by ``_tools/update_ch1_tts.py``, while ``5.txt`` kept referencing it.
- **Fix**: Objective descriptions now have their own text IDs and are never shared with cut_scene dialogue. Chapter 5's three goals use ``8856``-``8858`` ("Capture Meung-sur-Loire" / "Capture Beaugency" / "Capture Jallains"), matching the three English bridge towns the chapter actually asks for — the old objective 1 / 3 used ``8829`` / ``8831``, which describe a different set of goals ("Destroy the English outpost on the lower Loire" / "Destroy every English tower and castle") and did not match the actual gameplay. The chapter 2 objective IDs (``8839`` / ``8853``-``8855``) were also added to **all 13 interface languages**: they previously existed only in ``ui-zh/tts.txt``, so players in every other language read the chapter 2 objectives as the English fallback text.
- **Scope**: ``mods/aoe2/single/Joan of Arc/5.txt`` (objective IDs changed to 8856-8858), ``mods/aoe2/single/Joan of Arc/ui*/tts.txt`` (objective text added for 13 languages), ``soundrts/tests/test_joan_objective_tts_ids.py`` (new regression tests).

**Fixed: a neutral holder no longer starts the victory countdown**

- **Problem**: After the three relics were handed to the Reims cathedral, the neutral computer player (`Neutral 1`) ended up holding all victory items, so the engine treated it as the winning side and announced "Neutral 1's victory countdown has started, 16 minutes 40 seconds remaining". Neutral creeps and campaign trigger computers are not participants in the match and must never win by picking up victory items.
- **Fix**: `soundrts/world_inventory_victory.py` gained `_holder_can_win` , which `controlling_team` now consults for every holder before declaring a winner: neutral players (`neutral`), campaign NPCs (`is_campaign_npc`) and non-human players on campaign maps are all excluded. Ordinary computer opponents on skirmish maps are unaffected, so the AoE2 relic victory still works there.
- **Scope**: `soundrts/world_inventory_victory.py` (new `_holder_can_win` , fixed `controlling_team` ), `soundrts/tests/test_inventory_victory.py` (new regression tests).

**Added: dynamic progress for mission objectives (`0/3` → `1/3` → `3/3`)**

- **Problem**: Objectives were a single static description with no way to show that part of them was already done. Joan of Arc chapter 4's objective 1 is "Deliver the three relics to the Reims cathedral"; pressing F9 only showed the sentence, not how many relics had already been handed over.
- **Fix**: The engine now looks up the completion trigger behind an objective, recognises **counting** conditions and evaluates them live, appending the progress as a literal text fragment after the objective text. The three recognised counting conditions are `npc_has_items` , `has_item` and `has_brought_item` ; an objective gains a progress display as soon as a counting condition's action contains `objective_complete` . The F9 voice narration and the HUD narrative display are updated in step, and the progress needs no changes to any static localisation string table. `Objective.progress` additionally keeps an entry point for setting the progress explicitly.
- **Scope**: `soundrts/worldplayerbase/triggers.py` (new `objective_progress` and `_counting_progress` ), `soundrts/objective_announce.py` (new `objective_progress_parts` ), `soundrts/worldplayerbase/base.py` (the `Objective.progress` field), `soundrts/tests/test_objective_progress.py` (new regression tests).

**Fixed: Joan of Arc chapter 4 registered two non-existent objectives**

- **Problem**: `mods/aoe2/single/Joan of Arc/4.txt` declared `register_objective 1 2 3 4` , but the chapter only has two primary objectives, so the extra 3 and 4 left empty entries in the objective list.
- **Fix**: The declaration is now `register_objective 1 2` , matching the two objectives that actually exist in this chapter; a `square_name` reference in the same map that pointed at a non-existent text ID was corrected as well.
- **Scope**: `mods/aoe2/single/Joan of Arc/4.txt` .

**Changed: the AoE2 architecture sets finally have their own colours**

- **Problem**: the high-res art pass that shipped with the 1.4.9 line installed the *same* trial sprite into every ``mods/aoe2/ui/map/<set>/`` and ``mods/aoe2/ui/icons/<set>/`` directory, so all eight DE architecture sets (western European, central European, east Asian, Mediterranean, central Asian, south-east Asian, Mesoamerican, African) rendered identically and the ``mods/aoe2/ui/architecture.txt`` palettes had no visible effect at all. Every player saw one blue-and-grey art set no matter which architecture set the map asked for.
- **Fix**: the installed art is now re-graded per set. A new tool, ``tools/tint_aoe2_arch_sets.py``, rotates the hue of the opaque pixels toward the set's accent colour and nudges the saturation, so each architecture set reads as its own colour scheme while keeping the real AoE2 artwork's shading and detail. The eight sets' target hues are spread around the colour wheel, and the result is reproducible: re-running the tool on the pre-re-grade art yields exactly the committed art again.
- **Scope**: ``tools/tint_aoe2_arch_sets.py`` (new tool), ``mods/aoe2/ui/icons/<set>/*.png`` and ``mods/aoe2/ui/map/<set>/*.png`` (4496 files re-graded across the eight sets), ``soundrts/tests/test_aoe2_arch_set_art.py`` (new regression tests: the eight sets are no longer pixel-identical, and each one has its own dominant colour).


1.5.1.4
-------

**Added: ``research_cost_tech_discount`` rules field (per-tech + per-slot research cost discount)**

- **Problem**: In 1.5.1.3 the engine only had two research-cost granularities: (1) ``research_cost_discount <phase> <pct>`` — a per-age global discount that affects **all** research (e.g. Chinese feudal -5%); (2) ``research_cost_zero_slot <slot> <tech>…`` — zeroes the named resource slot for the named techs (e.g. Vietnamese eco techs). To express "Bulgarians Mills techs -50% food cost" (only ``horse_collar / heavy_plow / crop_rotation``, **only** the food slot 0, **not** wood/gold/stone) one had to use a hack — write ``research_cost 0 -50% 0`` and re-wrap with ``can_train`` — which is roundabout and not phase-friendly.
- **Fix**: Add one new rules field ``research_cost_tech_discount`` recorded as a 4-tuple ``(slot, pct, flat, [tech_names…])`` and stacked at the tail of ``apply_research_cost_modifiers``: for every entry whose ``tech_name`` (or any ``is_a`` parent of it) the player researches, multiply the cost in the named ``slot`` by ``1 + pct`` (``-50%`` ⇒ ×0.5) and **then** subtract ``flat``; it is additive with the existing ``research_cost_zero_slot``. Format: ``research_cost_tech_discount <slot> <pct> <flat> <tech>…``; it may appear on any ``on_phase`` chain, on an ``upgrade`` ``def``, or on a race ``def <race>`` block; ``pct`` accepts the ``-33%`` style string (``pct * 100`` parsed by ``effect_bonus_parse``). It does **not** collide with ``research_cost_discount`` (per-age global): both apply independently, the final cost is ``base × (1 + age_discount_pct) × (1 + tech_discount_pct) − zero_slot_value − tech_flat``.
- **Scope**: ``soundrts/definitions.py`` (field declaration, optional), ``soundrts/worldupgrade/effect_bonus_parse.py`` (``_EXTRA_EFFECT_STATS`` list + ``is_effect_bonus_stat`` parse path), ``soundrts/worldupgrade/attribute_effects.py`` (``AttributeEffectsMixin`` parses and writes ``player.research_cost_tech_discount_entries``), ``soundrts/world_civ_bonuses.py`` (``apply_research_cost_modifiers`` consumes entries); ``doc_src/src/zh/mod/modding.rst`` (appended the field write-up after the ``on_phase`` field table + a Bulgarians ``def`` example); ``mods/aoe2/rules.txt`` (``def bulgarians`` block landing: ``on_phase dark_age research_cost_tech_discount 0 -50% 0 horse_collar heavy_plow crop_rotation``).

**Added: 14 more AoE2 DE civilizations (Bulgarians → Romans), completing the full DE roster of 42**

- **Problem**: In 1.5.1.3 ``mods/aoe2/rules.txt`` shipped 14 late-DE civilizations (Goths, Persians, Slavs, Cumans, Huns, Koreans, Mayans, Hindustanis, Spanish, Magyars, Poles, Italians, Bohemians, Turks), which plus the original 13 + Saracens gave 28 civilizations; the remaining 14 DE civs (Bulgarians, Lithuanians, Tatars, Berbers, Ethiopians, Khmer, Malays, Burmese, Burgundians, Sicilians, Armenians, Georgians, Incas, Romans) had only scattered field overrides in ``res/rules.txt`` — no full ``def`` blocks, no unique units, no unique techs, no AI plans. Saracens' ``def`` block has been in place since 1.5.1.0, but ``mods/aoe2/ai.txt`` was missing all 5 difficulty AI defs, so picking Saracens fell back to the default AI.
- **Fix**: In ``mods/aoe2/rules.txt``, complete the 14 civilizations (Bulgarians / Lithuanians / Tatars / Berbers / Ethiopians / Khmer / Malays / Burmese / Burgundians / Sicilians / Armenians / Georgians / Incas / Romans) with full ``def`` blocks (buildings / units / techs / faction voice) per the DE design: ``on_phase`` bonuses (dark / feudal / castle / imperial / team), ``can_research``, ``can_train``, ``is_a`` relations; the Bulgarians Mill -50% food cost lands via the new ``research_cost_tech_discount`` field. ``mods/aoe2/ai.txt`` sync: (1) delete the 260-line dead duplicate of ``incas + romans`` at the tail; (2) add ``saracens_beginner / intermediate / advanced / expert / nightmare`` 5 full-difficulty AI (Britons-style, ``longbowman`` swapped for ``mameluke``); (3) the existing 41 civs × 5 difficulties = 205 defs + saracens 5 defs = 210 defs all present. ``soundrts/tests/test_aoe2_ai_get_aliases.py``'s ``_VIL`` set is bumped from 5 villager names to 19 (covering the 14 dedicated villager type-names of the 21 dedicated-villager civs); the previously-failing ``test_aoe2_ai_txt_dark_vil_targets_above_de_start`` is now 10/10 green.
- **Scope**: ``mods/aoe2/rules.txt`` (14 civ full ``def`` blocks + Bulgarians Mill ``research_cost_tech_discount`` landing), ``mods/aoe2/ai.txt`` (drop 260-line dup + add saracens 5 difficulties), ``soundrts/tests/test_aoe2_ai_get_aliases.py`` (``_VIL`` 5→19), ``soundrts/world_civ_bonuses.py`` (``apply_research_cost_modifiers`` consumes ``research_cost_tech_discount_entries``), ``soundrts/worldupgrade/attribute_effects.py`` (parse path), ``soundrts/worldupgrade/effect_bonus_parse.py`` (``_EXTRA_EFFECT_STATS`` field declaration), ``doc_src/src/zh/mod/modding.rst`` (``research_cost_tech_discount`` field write-up + Bulgarians ``def`` example).

1.5.1.3
-------

**Added: 14 late-added AoE2 Definitive Edition civilizations**

- **Problem**: The 14 civilizations added later to AoE2 DE (Goths, Persians, Slavs, Cumans, Huns, Koreans, Mayans, Hindustanis, Spanish, Magyars, Poles, Italians, Bohemians, Turks) had only scattered field overrides in ``res/rules.txt`` in 1.5.1.2 — no complete ``def`` blocks, no tech tree, no unique units, no unique techs, no faction voice. Players picking them in DE-style campaigns or random maps would immediately notice missing units, missing techs, and silent voice.
- **Fix**: In ``mods/aoe2/rules.txt``, fully implement the 14 civilizations (38 def blocks total: 14 civ identity + 9 shared building/tech defs) with all ``on_phase`` bonuses (dark/feudal/castle/imperial/team), ``can_research``, ``can_train``, ``is_a`` relations per the DE design. Unique units (Huskarl, War Elephant, Boyar, Kipchak, Tarkan, War Wagon, Plumed Archer, Conquistador, Magyar Huszar, Winged Hussar, Genoese Crossbowman, Hussite Wagon, Janissary) live in ``mods/aoe2/ui/style.txt`` as ``def <unit>`` + ``title 9014+``, fully aligned with the original 13 civs' "unit + elite unit sharing title 8000+" design. Villagers take the "``def <civ>_villager`` independent def + ``title 8159`` shared villager label" approach: the 14 civs' ``def`` blocks give ``rules.txt``'s ``peasant <civ>_villager`` / ``on_phase`` references their own type_name, but voice playback uniformly uses 8159 ("villager"). ``mods/aoe2/ai.txt`` +2086 lines covers the 14 civs' dark/feudal/castle/imperial AI plans (villager allocation, military squads, research priorities). All 13 ``ui-xx/tts.txt`` mirror the 14-civ intros (IDs 8700-8713) and unique-unit/elite shared labels (IDs 8334-8345).
- **Scope**: ``mods/aoe2/rules.txt``, ``mods/aoe2/ai.txt``, ``mods/aoe2/ui/style.txt``, ``mods/aoe2/ui/tts.txt``, 13 ``mods/aoe2/ui-xx/tts.txt`` files.

**Added: 5 new rules-driven fields (end-to-end from engine to modding docs)**

- **Problem**: In 1.5.1.2 the engine had no rules-driven entry point for these 5 DE / late-added mechanics — modders had to write hardcoded workarounds in ``mods/aoe2/rules.txt`` (e.g. ``peasant_mod`` + ``worldaction`` subclassing), which were brittle and not reusable across mods: (1) DE Kipchak / Conquistador-style "fire while moving"; (2) DE guard units counterattack on sight (without auto-chasing across squares); (3) Cuman Mercenaries unique tech "build a 2nd Town Center in Feudal Age"; (4) Huns Atheism "relics never lost when monastery destroyed"; (5) DE trade-cart reward bonus (Silk Road-style percentage civilization effects).
- **Fix**: 5 new rules-driven fields, all following the "``definitions.py`` declaration + engine consumer + ``mods/aoe2/rules.txt`` landing + ``modding.rst`` doc sync" full chain:
    - ``can_fire_on_move`` (``int`` 0/1, default 0): when a ranged unit on a ``MoveAction`` encounters an enemy inside ``rdg_range``, it does **not** stop to aim; it keeps closing the gap while auto-aiming at the nearest hostile in range. Implemented in ``world_movement.py`` (move-collision branch) + ``worldaction.py`` (new ``_fire_on_move_if_applicable``). DE Kipchak / Conquistador use this field.
    - ``agro_on_sight`` (``int`` 0/1, default 1, on a unit ``def``): a guard unit (``ai_mode == "guard"``) with ``formations 1`` that spots an enemy takes ``_stand_ground_target()`` then ``_attack``, but does **not** chase across squares on its own; the ``last_attacker`` counterattack fallback is preserved. DE Goths / Teutons and other "stand ground on contact" civs use this field. (Already documented in 1.5.0.x modding.rst hunting section; this release only re-uses it.)
    - ``allow_extra_town_center`` (``int`` 0/N, default 0, on an ``upgrade`` ``def``): after research, ``Upgrade.upgrade_player`` bumps ``player.town_center_max`` by N (default 1). Future TC build-gating reads ``player.town_center_max``; default 1 (unchanged). DE Cuman Mercenaries uses this field.
    - ``relic_loss_immunity`` (``int`` 0/1, default 0, on an ``upgrade`` ``def``): after research, ``Upgrade.upgrade_player`` sets ``player.relic_loss_immunity = 1``; the monastery-loss path in ``world_relic.py`` consults this flag and keeps relics on hit. DE Huns Atheism uses this field.
    - ``trade_reward_bonus_pct`` (``float``, percentage, on an ``upgrade`` ``def`` or ``on_phase`` chain): ``attribute_effects.AttributeEffectsMixin`` parses it as a per-player ``player.trade_reward_bonus_pct`` list (additive), consulted at market / trade-cart settlement. DE Italians Silk Road and similar trade-bonus civ effects use this field.
- **Scope**: ``soundrts/definitions.py`` (declarations), ``soundrts/worldunit/world_movement.py``, ``soundrts/worldunit/world_ai_decision.py``, ``soundrts/worldaction.py``, ``soundrts/worldupgrade/base.py``, ``soundrts/worldupgrade/attribute_effects.py``, ``soundrts/worldupgrade/effect_bonus_parse.py``; ``doc_src/src/zh/mod/modding.rst`` (4 new field write-ups with 4 ``def`` examples); ``mods/aoe2/rules.txt`` (14-civ field landings).

**Fix: Treaty-mode opening alerts "Treaty X minutes / Treaty in effect, no attacking" got cut off**

- **Problem**: In 1.5.1.2, ``srv_quit`` called ``voice.silent_flush()`` on exit, and ``silent_flush`` semantics is "drop the queue but do **not** wait for the remaining speech to finish" — which caused two visible bugs: (1) in treaty-mode openings, "Treaty 5 minutes / Treaty in effect, no attacking" was silently dropped by the silent-flush path right after the ``objective`` / faction voice, so players never heard the treaty alert before entering the game; (2) when players quit a game (saving progress), the "progress saved" alert was likewise swallowed, and the stats screen that follows ``_record_stats`` arrived on the audio device just as the world was tearing down, so the order of voice became garbled.
- **Fix**: (1) ``srv_quit`` now uses ``voice.flush()`` (drain the queue synchronously) before exiting, so the "progress saved" alert finishes in quit-with-save flows; (2) treaty-mode openings in ``srv_start_game`` synchronously enqueue the treaty alert ``TREATY + minutes + MINUTES + TREATY_ACTIVE`` and call ``voice.flush(interruptible=True)`` after the ``objective`` / faction voice but before ``world.loop`` starts — the player can press any key to skip but by default hears the full "Treaty X minutes, no attacking" announcement; (3) after ``game._record_stats`` and before ``game.post_run()``, call ``voice.flush()`` so the last segment (quit-saved or post-game voice) finishes before the world tears down.
- **Scope**: ``soundrts/clientgame/game_interface_base.py`` (``srv_quit``, ``srv_start_game``, ``post_run`` paths).

1.5.1.2
-------

**Change: Python upgraded to 3.12.8 for a small performance gain**

- **Issue**: The release was previously shipped on Python 3.11.8. CPython 3.12 introduced a specializing adaptive interpreter that warms up hot inlined call sites, which suits SoundRTS' tight per-tick loops in perception, AI decision, and targeting. Running on the 3.11 interpreter left a few percent of headroom on the table, most clearly visible on long cw1 matches with ~1500 units where tick p95 and large-army TPS are already the bottleneck.
- **Change**: The supported Python runtime is bumped to 3.12.8. Windows builds and CI already target 3.12 (``.github/workflows/build-game.yml``); ``README.txt``, ``soundrts.bat`` and the MSVC build scripts are aligned with 3.12. The cx_Freeze bundle is repackaged on 3.12.8 so end users get the new interpreter without an extra install step. On the cw1 20-minute headless run the per-tick median drops from ~44 ms (3.11.8) to ~41 ms (3.12.8) — about a 7 % win — and p95 drops from ~135 ms to ~95 ms (~30 % win). Late-game large-army TPS rises by roughly 30 %. No code changes were needed; the speedup comes from the interpreter itself.
- **Scope**: ``README.txt``, ``soundrts.bat``, ``build_msvc.cmd``, ``.github/workflows/build-game.yml``, and the 1.5.1.2 cx_Freeze bundle.


1.5.1.1
-------

**Change: Ctrl+F2 minimap no longer stutters on huge maps**

- **Issue**: On huge maps such as ``ms1000`` (1000×1000), opening the Ctrl+F2 minimap caused the tick average to spike from 9 ms to 635 ms (p95 up to 1746 ms). ``cProfile`` located two hot spots: ``clientgamegridview._display()`` iterated ``for xc in range(cols): for yc in range(rows)`` over all one million cells every frame (including ``grid[(xc,yc)]`` and one million ``pygame.draw.rect`` calls per frame); and the terrain cache key in ``_draw_minimap`` contained ``len(obs)/len(before)``, so the fog set invalidating by as little as one cell per tick forced a full one-million-cell rebuild.
- **Change**: The minimap is now drawn in two stages. The terrain base layer (which depends only on ``square.type_name`` + ``high_ground`` and never changes after the map loads) is cached independently and only rebuilt when ``(cols, rows, cell)`` actually change. The fog overlay uses ``id(obs)/id(before)`` as a snapshot key: when the set reference is unchanged the previous surface is reused, and only when ``update_perception`` swaps the set (roughly every 4 ticks in practice) does the diff ``prev_obs ^ obs`` repaint only the cells whose state actually flipped. The main map ``_display()`` and the grid-line pass now iterate only the ``xc/yc`` range visible in the current camera viewport instead of sweeping the whole map. On ``ms1000`` the per-tick average of Ctrl+F2 drops from 635 ms to 3.5 ms (~180x speedup); p95 drops from 1746 ms to 5 ms. No regressions on ``ms500`` or ``cw1``.
- **Scope**: ``soundrts/clientgamegridview.py`` (``_display``, ``_draw_minimap``, ``__init__``).


1.5.1.0
-------

**Change: Save now works on huge maps without exhausting the C stack**

- **Issue**: Game saves used ``cloudpickle`` to serialize the entire ``World`` object graph. On very large maps (e.g. 500x500, 1000x1000), the ``World.g`` path graph, ``Square.neighbors`` neighbor caches, battle ``last_attacker`` reference chains, and ECS buckets formed tens of thousands of levels of object recursion. Cloudpickle's depth-first traversal exhausted the C call stack, causing saves to fail or the program to crash.
- **Change**: Added ``soundrts/save_pickle.py``. The module strips rebuildable indices and transient references (``World.g``, ``Square.neighbors``, ``last_attacker``, ECS buckets, etc.) from ``__getstate__`` before serialization, preserving only essential game state. ``__setstate__`` reconstructs everything on load. 500x500 and 1000x1000 maps now save and load correctly.
- **Scope**: ``soundrts/save_pickle.py``; ``soundrts/worldroom.py``; ``soundrts/world/world_core.py``; ``soundrts/worldaction.py``; ``soundrts/worldplayerbase/base.py``; ``soundrts/tests/test_save_resume_pickle.py``.

**Change: huge maps no longer wrap around the edges as shortcuts**

- **Issue**: The procedurally-generated `ms200`, `ms500`, and `ms1000` maps included 1-based `(N, row)` / `(col, N)` boundary entries in their `west_east_paths` / `south_north_paths` lines. After the engine's `_normalize_square_token` rewrites them to 0-based coordinates, these entries become `(N-1, row)` and trip the `cx+1 == nb_columns` portal branch in `_create_we_passage`, which silently wraps them back to `(0, row)`. The result was a hidden toroidal ring around the border: a player could reach the opposing corner in 1-2 steps by walking along the edge, bypassing every choke point in the centre of the map.
- **Change**: Removed all `(N, row)` / `(col, N)` / `(0, row)` / `(col, 0)` boundary entries from the three maps. `tools/gen_ms500.py` now uses `range(1, n)` for main corridors (instead of `range(1, n+1)`) and drops secondary branches whose random anchor lands on the 0 / N boundary, so a re-run with the same seed cannot reintroduce wrap. Shortest paths between starting corners are now "through the map" (adjacent corners ~160 / 400 / 800 steps, diagonals ~320 / 800 / 1600), with no border shortcut.
- **Scope**: `res/multi/ms200.txt`; `res/multi/ms500.txt`; `res/multi/ms1000.txt`; `tools/gen_ms500.py`; `soundrts/tests/test_ms_maps_no_wrap.py`.

**Change: Performance of perception hot path**

- **Issue**: ``_update_perception_and_memory`` unconditionally rebuilt the full ``current_unit_positions`` dict and overwrote ``_last_unit_positions`` every tick, even when no unit had moved. On huge maps such as ``ms500`` the function is called tens of thousands of times per second, and the repeated dict allocation and copy wasted the main-thread budget.
- **Change**: Compute an aggregate fold (sum of unit position ``pos_hash``) first; only allocate and populate ``current_unit_positions`` when the aggregate differs from the previous tick. The overwrite ``self._last_unit_positions = current_unit_positions`` is gated on ``position_changed``; unchanged ticks skip the assignment entirely. Wall-clock cost of ``_update_perception_and_memory`` drops sharply on ms500 and similar huge maps.
- **Scope**: ``soundrts/worldplayerbase/perception.py`` (``_update_perception_and_memory``, ``_last_unit_positions``, ``current_unit_positions``, ``position_changed``).


1.5.0.9
-------

**Change: Tab prioritizes animal carcasses on a square**

- **Issue**: After killing an animal, the dropped ``food_carcass`` / ``food_livestock`` is a one-shot food deposit, but ``_priority`` sorted by ``resource_id`` (gold → stone → food). When the drop landed near a gold or stone mine, Tab skipped the carcass on the first cycle and it was awkward to locate.
- **Change**: Added a carcass branch in ``_priority`` between pickup (0.25) / enemy (0.5) and other deposits (≥1.0) at fixed priority ``p = 0.75``. Tab now lands on the food carcass regardless of what other deposits share the square.
- **Scope**: `soundrts/clientgame/game_unit_control.py`; `soundrts/tests/test_tab_target_carcass_priority.py`.

1.5.0.8
-------

**Change: no AI auto-attack during treaty in any mode**

- **Issue**: ``AttackOrder.execute`` already had a treaty gate, but AI decisions (``_attack()``) and ongoing ``AttackAction.update()`` could still issue/continue attacks on enemy units. Once the guard mode was fixed, switching farmers to chase/defensive/attack mode would let them auto-engage and kill enemies during treaty.
- **Change**: Added a ``treaty_until_time`` check at the top of both ``AttackActionMixin._attack()`` and ``AttackAction.update()``. Player enemies are blocked (``is_wildlife_unit`` is exempt), and ongoing ``AttackAction`` on enemies is completed. Every AI mode (guard/chase/defensive/attack) can no longer auto-attack enemies during treaty.
- **Scope**: ``soundrts/combat/attack_action.py``; ``soundrts/worldaction.py``.

**Change: defensive mode does not retreat during treaty**

- **Issue**: Defensive mode fled via a ``go`` order whenever the balance was poor. During treaty, an enemy approaching shouldn't make our units retreat automatically — that doesn't match AoE2 DE's Treaty mode design.
- **Change**: Added a treaty exemption to the defensive-mode retreat condition in ``decide()``. No AI unit may flee from a threat while ``treaty_until_time`` is in effect.
- **Scope**: ``soundrts/worldunit/world_ai_decision.py``.

1.5.0.7
-------

**Change: wildlife can be hunted during treaty**

- **Issue**: AoE2 DE's Treaty mode allows hunting, but the ``treaty_until_time`` checks in the five treaty gates blocked attack orders, damage application, AOE damage, single-target damage, and AI target selection, so deer could not be hit during treaty.
- **Change**: Added an ``is_wildlife_unit`` exemption to all five treaty gates. In ``AttackOrder.execute``, ``receive_hit``, AOE, single-target damage, and ``can_attack``, if either the attacker or the target is ``is_huntable`` / ``herdable`` wildlife, the action is allowed. True player-vs-player enemy attacks are still blocked.
- **Scope**: ``worldorders/movement.py``; ``combat/damage_effects.py``; ``worldunit/world_status_update.py``; ``worldunit/world_ai_decision.py``; ``test_changelog_1422_treaty_coop.py``.

**Change: Ctrl+F2 square info shows ally occupancy**

- **Issue**: The square info panel (Ctrl+F2) showed a player's own units' square-space usage on a square, but did not surface ally usage. Players could not tell, without trial and error, why a square rejected their orders — was it them, or was it an ally who had crowded the square?
- **Change**: When the looked-up square has ally units consuming square space, an extra ``Space (ally): X / Y`` line is appended below the existing own-units line. The capacity (``Y``) is the square's ``square_space``; the count (``X``) is the portion occupied by allies (rounded up to whole units). Lines with zero ally usage are skipped to keep the panel quiet in the common case. The line is visual only — it is never spoken by TTS.
- **Scope**: ``soundrts/clientgamegridview.py``.

**Change: patrol announces "no space" when destination and exit squares are full**

- **Issue**: ``_on_square_space_blocked`` only fired when the unit reached the *destination* square and found it full. On a patrol path (e.g. 1 → 2 → 3 → 1), if the unit was already standing on the destination square and a *neighbour* square on the path became full, the order silently stalled with no announcement, leaving the player wondering why the unit stopped.
- **Change**: Added a second branch to ``_on_square_space_blocked``: if the unit is already on the destination square and any adjacent ``new_place`` along the path has insufficient square space, the order is also marked impossible with ``not_enough_space`` and the unit stops, with the same single-announcement throttle (``_notified_square_space``). The order still speaks only once per order, regardless of how many squares are blocked.
- **Scope**: ``soundrts/worldunit/world_movement.py``; ``soundrts/tests/test_unit_square_space.py``.

1.5.0.6
-------

**Change: Town Bell range is the building you clicked**

- **Issue**: Ringing any ``town_bell`` building unioned every bell's ``town_bell_range``. Ringing a1 pulled villagers who were only inside b3's two-square radius into b3.
- **Change**: ``ring_town_bell`` measures ``town_bell_range`` from the clicked building only (AoE2 still uses ``24`` meters as the local stand-in for about 25 tiles). Workers in that radius still enter the nearest garrisonable building with space. ``workers_to_garrison`` requires that building.
- **Scope**: ``world_town_bell.py``; ``worldorders/immediate.py``; ``test_town_bell.py``; ``test_changelog_15.py``.

1.5.0.5
-------

**Change: headless hot-path speed**

- **Issue**: With many AIs, ``known_enemies`` scanned every inside unit and called ``container_visible_from_place`` per square; boar lure, water/amphibious, and ``can_reach`` recomputed each play turn; ``update`` re-imported ``VIRTUAL_TIME_INTERVAL``.
- **Change**: ``index_inside_units_visible_from_places`` indexes inside units per square. ``known_enemies`` uses ``_enemy_inside_index``. Boar lure, water/air transports, and ``can_reach`` use ``_play_memo_get``. Land maps skip water workers and amphibious landings. ``menace_versus`` uses ``getattr``. ``VIRTUAL_TIME_INTERVAL`` is imported at module level.
- **Scope**: ``open_container.py``; ``worldplayerbase/perception.py``; ``worldplayerbase/base.py``; ``save_pickle.py``; ``combat/targeting.py``; ``worldplayercomputer.py``; ``world/world_game.py``; ``worldunit/world_ai_decision.py``; ``test_attack_inside_chance.py``; ``test_ai_naval_skip.py``; ``test_changelog_15.py``.

**Change: AoE2 and stock rules comment out unit space**

- **Issue**: Unit ``space`` used abstract square capacity per alliance, so large armies could not stack on one square.
- **Change**: Unit ``space`` lines in ``mods/aoe2/rules.txt`` and ``res/rules.txt`` are commented as ``;space``. Omitted ``space`` still defaults to ``0`` (no abstract occupancy). Physical collision and formation slots are unchanged. Uncomment to restore capacity limits.
- **Scope**: ``mods/aoe2/rules.txt``; ``res/rules.txt``; ``test_changelog_15.py``.

**Change: timed summons that expire are not casualties**

- **Issue**: When ``time_limit`` ran out, effect units called ``die()`` and counted as ``lost``. Ordinary summons used ``on_disappear``, but ``lang_add_units`` still added them to ``produced``, so survival and enemy production were skewed by temporary troops.
- **Change**: Expiry ``on_disappear`` does not add ``lost``; ``uncount_expired_unit_produced`` reverses ``produced``. Effect timeout also uses ``on_disappear``. Combat deaths still count ``lost`` / ``killed``.
- **Scope**: ``worldplayerstats.py``; ``worldunit/world_status_update.py``; ``worldunit/worldeffect.py``; ``worldunit/world_attributes.py``; ``worldunit/worldcreature.py``; ``test_score_breakdown.py``; ``test_changelog_15.py``; ``score-grading-system.rst`` and ``score-and-grades.rst`` in all five languages.

1.5.0.4
-------

**Change: hit-chance fields renamed to mdg_hit_rate / rdg_hit_rate**

- **Issue**: Hit chance in rules was ``mdg_cover`` / ``rdg_cover`` (0 means 100%), easy to confuse with terrain concealment ``cover`` / ``cover_vs``.
- **Change**: Renamed to ``mdg_hit_rate`` / ``rdg_hit_rate``, plus ``*_hit_rate_vs``, ``*_hit_rate_on_terrain``, ``*_hit_rate_bonus``. No ``*_cover`` aliases. Terrain ``cover`` / ``cover_vs`` unchanged. TTS ids stay ``MDG_COVER``; gettext ``msgid`` is now ``mdg_hit_rate_vs`` / ``*_hit_rate_on_terrain``.
- **Scope**: ``combat/hit_miss.py``; ``definitions.py``; ``worldunit``; ``mods/aoe2/rules.txt``; ``i18n/tts.pot``; ``tts-*.po``; ``test_unit_vs_params_runtime.py``; ``test_changelog_15.py``; ``modding.rst`` in all five languages.

**Change: dodge-chance fields renamed to mdg_dodge_rate / rdg_dodge_rate**

- **Issue**: Dodge chance in rules was ``mdg_dodge`` / ``rdg_dodge``, easy to confuse with style dodge sounds ``mdg_dodge`` / ``rdg_dodge`` and terrain ``dodge_vs``.
- **Change**: Renamed to ``mdg_dodge_rate`` / ``rdg_dodge_rate``, plus ``*_dodge_rate_vs``, ``*_dodge_rate_on_terrain``, ``*_dodge_rate_bonus``. No attribute aliases. Terrain ``dodge_vs`` and style dodge sounds unchanged. TTS ids stay ``MDG_DODGE``; gettext ``msgid`` is now ``mdg_dodge_rate_vs`` / ``*_dodge_rate_on_terrain``.
- **Scope**: ``combat/hit_miss.py``; ``definitions.py``; ``worldunit``; ``worldweapon.py``; ``i18n/tts.pot``; ``tts-*.po``; ``test_unit_vs_params_runtime.py``; ``test_changelog_15.py``; ``modding.rst`` in all five languages.

**Change: formation ranks are fully rule-driven**

- **Issue**: Rank names were hardcoded as ``melee`` / ``ranged`` / ``siege``. ``formation_rank_*`` lookup, the range fallback, combat front, and spoken labels could not be renamed or given a fourth rank.
- **Change**: ``def parameters`` lists ranks in ``formation_ranks`` (if omitted, names are inferred from existing ``formation_rank_<name>`` keys). Each name has an ``is_a`` table ``formation_rank_<name>``. Optional ``formation_default_rank``, ``formation_range_rank`` (when ``rdg_range`` is greater than ``mdg_range``), and ``formation_front_rank``. Combat standoff uses the first rank of the current formation's ``ranks``. A ``class formation`` with no ``ranks`` uses ``formation_ranks``. Custom names use a style ``title``; ``melee`` / ``ranged`` / ``siege`` still have built-in TTS. The AoE2 mod writes ``formation_ranks melee ranged siege`` explicitly.
- **Scope**: ``world_formation.py``; ``definitions.py``; ``mods/aoe2/rules.txt``; ``test_world_formation.py``; ``test_changelog_15.py``; ``modding.rst`` in all five languages.

1.5.0.3
-------

**Change: formation combat bonuses apply only after units reach their slots**

- **Issue**: Switching formation bound ``_formation_combat_spec`` immediately. Units still walking to new slots already used the new ``mdg`` / ``speed`` and formation ``mdg_vs``, so the bonus swapped with no reform time.
- **Change**: ``formation_ranks_formed`` uses the same arrive radius as combat stand (``FORMATION_SLOT_ARRIVE_MM``, or ``radius + 50``, whichever is larger). Flats, speed, and formation-name counters apply only on the slot; not while walking. ``keep_pace`` still applies during the walk. Breaking ranks, chase, and focus fire still grant no bonus.
- **Scope**: ``world_formation.py``; ``worldunit/world_attributes.py``; ``worldunit/world_movement.py``; ``test_world_formation.py``; ``test_changelog_15.py``.

**Change: boar aggro rule ``agro_on_sight`` (AoE2 DE)**

- **Issue**: With ``formations 1``, ``guard`` is stand ground and fires at enemies in range. Boars then bit units on the same square without being hit, and nearby boars packed in.
- **Change**: Integer rule ``agro_on_sight`` (default ``1``). ``0`` skips ``formation_stand_ground`` / ``unit_agro_on_sight``, fights only ``last_attacker``, and ``_notify_units_in_place`` does not share aggro to that unit. Deer / sheep / boar set ``agro_on_sight 0``; predators set ``1`` or omit it. After a hit, ``pursue_attacker`` still lures to the town center.
- **Scope**: ``definitions.py``; ``world_formation.py``; ``worldunit/world_ai_decision.py``; ``worldunit/worldcreature.py``; ``res/rules.txt``; ``test_hunting.py``; ``test_world_formation.py``; ``test_changelog_15.py``.

**Change: formation mdg_vs–rdf_vs can counter another formation**

- **Issue**: ``mdg_vs`` / ``rdg_vs`` / ``mdf_vs`` / ``rdf_vs`` on ``class formation`` only looked up unit types, so a line could not counter a wedge by formation.
- **Change**: While ranks are held, those vs keys also match the other unit's current ``class formation`` name (e.g. ``formation_wedge``) and shape (``cone`` / ``wedge`` / ``arc``, …). Unit-type vs and formation vs stack; if several shape keys match, only the most specific applies (type name, then alias, then canonical ``shape``). Write identifiers, not translated titles. No bonus if the other unit has broken ranks, is chasing, or is focus-firing. The AoE2 four types still have no counters.
- **Scope**: ``world_formation.py``; ``damage_calculation.py``; ``formation_detail.py``; ``test_world_formation.py``; ``test_changelog_15.py``.

1.5.0.2
-------

**Change: treaty length matches Age of Empires II DE, with a custom option**

- **Issue**: Pre-game treaty only offered 0/5/10/15/20 minutes; 20 was too short for slow boom games, and values such as 12 or 75 had to be rounded to the nearest preset.
- **Change**: Choices match AoE2 DE: ``TREATY_MINUTE_CHOICES`` is 5-minute steps through 60, plus 90. Under the presets, “treaty custom” accepts an integer from 5 to 90 (``parse_custom_treaty_minutes``); out-of-range or non-integer input beeps and returns to the treaty menu, and Esc cancels the same way. The protocol still converts minutes to milliseconds; values above 90 clamp to 90.
- **Scope**: ``treaty.py``; ``clientservermenu.py``; ``clientmain.py``; ``randommap_menu.py``; ``game.py``; ``serverroom.py``; ``msgparts.py`` ``ENTER_TREATY_MINUTES``; ``test_changelog_1422_treaty_coop.py``; ``test_changelog_15.py``.

**Change: rule-driven formations (generic class formation)**

- **Issue**: A selected military group moved as a pile of independent units. There was no line / box / staggered / flank layout, and mixed melee, ranged, and siege units were not ranked. New geometry hardcoded in the engine would force an engine patch for every player-defined type.
- **Change**: Enable with ``formations 1`` under ``def parameters``. The menu lists every ``class formation`` in the rules (the AoE2 mod's ``formation_line`` / ``formation_box`` / ``formation_staggered`` / ``formation_flank`` are examples a mod may change or extend). ``shape`` is cartesian line / box / staggered / flank, or polar ``ring`` / ``arc`` (aliases ``circle`` / ``round``, ``wedge`` / ``cone``). An unknown name with ``radius`` / ``arc_span`` / ``rings`` still uses polar packing — no engine patch. Distances (``spacing``, ``rank_gap``, ``flank_gap``, ``radius``) are meters; ``arc_span`` is degrees. ``ranks`` is rank order. ``formation_units`` and ``formation_rank_melee`` / ``formation_rank_ranged`` / ``formation_rank_siege`` use ``is_a``; a unit may also set ``use_formation 1`` or ``formation_rank``. Group ``go`` writes per-unit ``ZoomTarget`` slots in the destination square, facing the move; ``keep_pace`` matches the slowest unit. The menu lists named ``set_formation`` types only (picking the current type reforms in place). ``cycle_formation`` stays out of the spoken menu and is bindable (default ``CTRL SHIFT f``). The AoE2 mod defaults to line.
- **Scope**: ``world_formation.py``; ``worldorders/immediate.py``; ``definitions.py``; ``mods/aoe2/rules.txt``; ``hotkey_catalogs.py``; ``test_world_formation.py``.

**Change: keep Age of Empires II-style ranks while fighting**

- **Issue**: Formations only laid slots on ``go``. ``offensive`` units then each ran ``AttackAction`` into the target, so back-rank archers walked into melee and a line fought like a blob. ``keep_pace`` set ``_formation_speed_cap`` but walking used uncapped ``actual_speed``, so cavalry still arrived first.
- **Change**: A group ``attack`` (or a move onto an enemy) faces the threat with melee in front and ranged/siege behind (``apply_combat_formation``). Units that are in range fire in place; units that are not walk to their own slot instead of piling onto one target. ``chase`` still closes in. ``actual_speed`` / ``current_speed`` apply the keep-pace cap when read.
- **Scope**: ``world_formation.py``; ``worldunit/world_movement.py``; ``worldunit/world_attributes.py``; ``combat/attack_action.py``; ``worldorders/movement.py``; ``test_formation_combat.py``; ``test_world_formation.py``.

**Change: formations closer to AoE2 blocking, focus fire, and stand ground**

- **Issue**: Ranks had no collision wall, so units walked through an enemy line to the back rank. Clicking a specific enemy kept slots instead of piling in. With formations on, ``guard`` neither shot in range nor stayed planted — combat formation still pressed forward.
- **Change**: A formed enemy on the walk segment is the intercept (``formation_blocker``). Group ``go`` to a square keeps ranks; ``go`` / ``attack`` on a unit calls ``break_formation_hold`` and piles in. Idle ``offensive`` auto-engage still holds ranks. ``guard`` with ``formations 1`` is stand ground: shoot if ``_near_enough_to_aim``, never walk.
- **Scope**: ``world_formation.py``; ``worldunit/world_movement.py``; ``worldunit/world_ai_decision.py``; ``worldorders/movement.py``; ``test_world_formation.py``; ``test_formation_combat.py``.

**Change: changing formation with the whole army selected reforms in place per square**

- **Issue**: After Ctrl+S, picking line (or another type) ran ``apply_idle_rearrange`` around the army centroid, so units on distant squares walked into one square.
- **Change**: Reforming idle units groups by the square they stand on (``_units_grouped_by_place``). Each square lines up locally; other squares stay put. Units already on ``go`` are clustered by destination, so marches to different squares are not merged.
- **Scope**: ``world_formation.py``; ``test_world_formation.py``.

**Change: class formation combat stats and speed (absolute or percent)**

- **Issue**: Formations were layout only, with no melee/ranged damage, armor, or speed tradeoff. Absolute ``mdg 2`` / ``speed -1.5`` gave infantry and cavalry the same points.
- **Change**: ``class formation`` may set ``mdg`` / ``rdg`` / ``mdf`` / ``rdf`` and ``mdg_vs`` / ``rdg_vs`` / ``mdf_vs`` / ``rdf_vs``, plus ``speed`` (may be negative). Absolute values such as ``mdg 2`` and ``speed -1.5``, or percents such as ``mdg 20%`` and ``speed -30%`` of that unit's own stat. Applied only while holding slots (``speed`` after the ``keep_pace`` cap, on ``actual_speed``); lost on ``break_formation_hold`` / focus fire. Defaults are 0.
- **Scope**: ``world_formation.py``; ``combat/damage_calculation.py``; ``worldunit/world_attributes.py``; ``test_world_formation.py``.

**Change: Alt+V attributes show formation types and effects**

- **Issue**: The unit properties screen did not list the current formation, available types, or ``class formation`` shape and combat/speed effects.
- **Change**: Units that can form show the current formation, available formations (left/right, Enter for details), and the unit's formation rank. The detail screen lists shape, spacing, keep pace, and bonuses such as ``mdg`` / ``speed`` (absolute or percent).
- **Scope**: ``formation_detail.py``; ``AVAILABLE_FORMATIONS``; ``class formation``; ``test_formation_attributes_ui.py``.

**Change: civ age HP bonuses raise current HP with the max**

- **Issue**: Frank ``on_phase feudal_age hp_max 20% cavalry`` only raised the ceiling. A full scout 45/45 became 45/54 after Feudal; newly trained cavalry spawned the same way.
- **Change**: Unit HP civ bonuses use ``hp 20% cavalry`` (same as Bloodlines ``effect bonus hp 20`` and Great Wall ``hp 30%``): max and current grow by the same delta. A full scout 45/45 → 54/54. Same fix for Mongol scouts, Viking infantry, Vietnamese archers, Portuguese ships, and Japanese fishing ships.
- **Scope**: ``mods/aoe2/rules.txt``; ``test_hp_max_bonus_current_hp.py``.

1.5.0.1
-------

**Change: trigger variables, if/else, loops, and repeatable triggers**

- **Issue**: Campaign triggers fired once only; ``if`` / ``do`` were not enough for counters and branching waves. Without a second language, authors had to split many trigger lines.
- **Change**: Integer variables ``set_var`` / ``add_var`` / ``var`` (player) and ``set_global`` / ``add_global`` / ``global`` (world). ``or``, ``true``, ``false``; ``repeat N``, ``while`` (``trigger_loop_limit``, default 32). ``trigger … repeat`` re-fires on a rising edge; ``repeat 30`` is a cooldown in seconds. Rules keywords ``on_death_add_var`` and skill ``effect add_var`` share the same variables.
- **Scope**: ``trigger_script.py``; ``worldplayerbase/triggers.py``; ``world/world_map.py``; ``worldskill.py``; ``definitions.py``; ``test_trigger_script.py``.

**Change: classic hotkeys are the default scheme**

- **Issue**: Options → Hotkey scheme defaulted to layered; many players prefer the classic single-file layout.
- **Change**: ``layered_hotkeys`` defaults to ``0`` (classic); mods without an override also default to classic. Layered (``1``) remains available in Options.
- **Scope**: ``config.py``; ``hotkey_editor.py``; ``user/SoundRTS.ini``.

1.5
---

**Issue: wild-animal attack warning did not match DE**

- **Issue**: ``attack_warning_wild_animal`` was on deer / sheep / boar ``alert``. The engine plays the **victim's** ``alert`` when your unit is wounded, so a boar biting a villager used ``attack_warning_general``.
- **Change**: The victim style may set ``alert_<attacker type>``, walking the attacker's ``is_a`` chain (specific first). AoE2: ``def animal``, boar / deer / sheep ``is_a animal``, peasant ``alert_animal attack_warning_wild_animal``; ``alert_boar`` / ``alert_wolf`` also work. Civ villagers ``is_a peasant`` inherit it. Buildings still use ``alert`` (``attack_warning_base``). The map-wide 10-second cooldown is unchanged.
- **Scope**: ``clientgameentity/combat.py``; ``mods/aoe2/ui/style.txt``; ``test_wild_attack_alert.py``.

**Change: signal flare hotkey, speech, and rules-driven name / SFX**

- **Issue**: After the AoE2 overlay, ``CTRL+SHIFT+N`` did nothing and schemes had no ``flare``. SFX-only ``parameters.signal_flare`` did not speak the square. The name and sound were hardcoded, so other mods could not turn it off or replace them.
- **Change**: Enable with ``signal_flare 1`` in ``rules.txt`` ``def parameters``. Style ``parameters.signal_flare`` is the SFX; ``signal_flare_title`` is the spoken name (default TTS ``SIGNAL_FLARE`` / 5842). Allies hear “signal flare at <square>” (another player's name is prefixed). AoE2 layered / classic / RPG bind ``CTRL SHIFT n: flare``; map browse still has ``N``. Hotkey schemes list it only when enabled.
- **Scope**: ``flare_announce.py``; ``hotkey_editor.py``; ``hotkey_catalogs.py``; ``mods/aoe2/rules.txt``; ``mods/aoe2/ui/style.txt``; ``mods/aoe2/ui/*_bindings.txt``; ``test_flare_announce.py``; ``test_changelog_15.py``.

**Issue: units without a backpack still heard empty-bag / empty-gear prompts**

- **Issue**: A unit with no ``inventory_capacity`` has no backpack or equipment bar. Layered ``F3`` or classic ``Shift+V`` still spoke “empty backpack” and similar lines.
- **Change**: When ``inventory_capacity`` is 0 (the default if omitted), the command only beeps; it does not open the screens or speak ``EMPTY_BACKPACK`` / empty equipment. A unit that has capacity but an empty bag still hears those empty prompts.
- **Scope**: ``attributes/inventory_screen.py`` ``unit_has_inventory``; ``equipment_screen.py``; ``game_gear_hud.py``; ``test_inventory_backpack.py``.

1.4.9.9
---------

**Issue: age-up did not play age_advance**

- **Issue**: The AoE2 pack kept ``age_advance.mp3`` in ``ui/music/``. Age-up uses the ``upgrade_complete`` SFX cache, which previously indexed only ``.ogg`` under ``ui/`` and never treated ``ui/music/`` as short SFX, so the fanfare was silent.
- **Change**: The SFX cache indexes ``.ogg`` / ``.wav`` (``.ogg`` wins on the same stem) and still skips ``ui/music/`` (looping BGM, mp3 allowed). Put short SFX in ``ui/sounds/``. ``age_advance`` and ``wolf`` are converted to ``.ogg``. Town Center ``upgrade_complete age_advance`` is unchanged.
- **Scope**: ``sound_cache.py``; ``mods/aoe2/ui/sounds/age_advance.ogg``; ``test_ui_sfx_stem.py``; ``test_changelog_1499.py``.


1.4.9.8
---------

**Change: rule-driven Town Bell**

- **Issue**: AoE2 Town Centers can send nearby villagers into buildings and later send them back to work. The engine had no such order, so ``town_bell1`` / ``town_bell2`` had nothing to play on.
- **Change**: Buildings with ``town_bell 1`` get ring / return-to-work commands. Range is Euclidean meters (``town_bell_range``, PRECISION mm internally; ``0`` = map-wide), not square BFS. By default it calls land workers (not boats); ``town_bell_units`` can filter types. The first ring sends nearby workers into the nearest garrisonable building with space and stores their previous orders; villagers already inside are tagged too. The second ring ungarrisons those villagers and restores gather/build (manually garrisoned soldiers stay). After you load villagers into a Town Center you can still ring; Return to Work then sends them out. AoE2 Town Centers default to ``24`` meters (about two squares). SFX: ``town_bell1`` / ``town_bell2``.
- **Scope**: ``world_town_bell.py``; ``worldorders/immediate.py``; ``definitions.py``; ``worldunit/worldcreature.py``; ``mods/aoe2/rules.txt``; ``test_town_bell.py``.

**Change: other-player defeat, diplomacy, objective, flare, rally, and pop-cap SFX**

- **Issue**: Interface pack stems ``playerdefeated``, ``diplomacy_change``, ``objective_change``, ``signal_flare``, ``gather_point``, and ``population_limit`` had no events. A full population still used generic ``error``.
- **Change**: When another player resigns or is eliminated, play ``parameters.player_defeated`` (your own win/loss still uses ``victory`` / ``defeat``). Forming or breaking an alliance plays ``diplomacy_change``. Adding, completing, or abandoning a campaign objective plays ``objective_change``. ``CTRL+SHIFT+N`` on the current square (``N`` in map browse) pings allies. Setting a rally point plays ``rallying_point`` (AoE2: ``gather_point``). A full population plays ``population_limit``. Each mod maps these in ``style`` ``parameters``; they do not clash with the res pack.
- **Scope**: ``worldplayerbase``; ``clientgame``; ``mods/aoe2/ui/style.txt``; ``test_changelog_1498.py``.


1.4.9.7
---------

**Change: flying peasants still count as land-economy workers**

- **Issue**: CrazyMod elemental ``fee`` units fly. The computer only listed ground peasants in ``_workers``, so it treated the first ground villager in the rules (``serf``) as the primary worker and ``get`` recursed through ``keep`` / ``castle``, logging ``AI has trouble getting: 1 ['castle']``.
- **Change**: Land-economy workers include ground and flying peasants, still excluding boats. With no living peasants, prefer the worker type an owned hall can train.
- **Scope**: ``worldplayercomputer.py`` ``is_land_economy_worker`` / ``_primary_worker_type_name``; ``test_crazymod_pra1_ai.py``.

**Change: computers still train after the current production building is up**

- **Issue**: After the earth tower finished, the computer held ``get elemental_de_terre`` forever for a later-line ``tour_du_feu``, leaving the tower idle while stock piled up.
- **Change**: Blanket gold/wood holds apply only when the current ``get`` line still needs a production building (AoE2 same-line siege). Later-line buildings defer a train only if that one unit would spend the stash.
- **Scope**: ``worldplayercomputer.py`` ``_current_get_line_has_unpaid_production_building`` / ``_defer_plan_get_token``; ``test_crazymod_pra1_ai.py``.

**Change: wall-walk teleport no longer crashes on allies already at the destination**

- **Issue**: Dark ``a_passe_muraille`` (``effect teleportation``) called ``move_to(dest, None, None)`` on nearby allies. Units already in that square hit ``None - int`` in the charge-distance check, so the whole skill failed.
- **Change**: Skip the charge-distance math when the same-square move has ``None`` coords. Teleport skips units already at the destination.
- **Scope**: ``worldunit/worldcreature.py`` ``move_to``; ``worldskill.py`` ``_execute_teleportation``; ``test_teleport_skill.py``.

**Change: standalone defeat no longer logs a false admin warning**

- **Issue**: After a solo defeat the local player is removed from ``world.players`` (or ``client.player`` is cleared). The next ``is_admin`` check then failed and logged ``couldn't be sure if this client is the admin of the game``.
- **Change**: If the player is gone or the list is empty, treat the client as admin and do not warn.
- **Scope**: ``clientgame/game_interface_base.py`` ``is_admin``; ``test_is_admin_after_defeat.py``.

**Change: AoE2 monk conversion uses interval rolls (rules-driven)**

- **Issue**: A finished conversion channel always succeeded, with no Definitive Edition-style warmup, per-interval miss, or guaranteed convert at max time.
- **Change**: If a skill sets ``conversion_interval``, each interval rolls ``conversion_chance`` after ``conversion_min_intervals``. Misses continue the chant (``conversion_miss``). Success is guaranteed at ``conversion_max_intervals`` unless ``conversion_fail_at_max 1`` (then ``conversion_fail``). Targets may override intervals, chance, and resist; Faith and the Teuton team bonus add intervals. Skills without ``conversion_interval`` still succeed when the channel ends.
- **Scope**: ``world_conversion.py`` ``conversion_roll_params`` / ``conversion_roll_after_interval``; ``worldorders/skills.py``; ``mods/aoe2/rules.txt``; ``test_conversion_interval_roll.py``.

**Change: multi-race computers no longer chase another race's town hall**

- **Issue**: CrazyMod insect workers (``ouvriere_marcheuse``) have no ``can_build`` (buildings come from hatchery skills). The computer unioned every villager's build list, then tried technique ``elevage`` / ``mairie``, logging ``AI has trouble getting: 1 ['point_de_depart', 'townhall', 'travailleur']``.
- **Change**: Living workers keep only their own ``can_build`` (even if empty). With no living workers, use the faction table ``peasant`` only — do not scan every race.
- **Scope**: ``worldplayercomputer.py`` ``_worker_buildable_type_names`` / ``_faction_peasant_type_name``; ``test_crazymod_pra1_ai.py``.


1.4.9.6
---------

**Change: computer scripts can use an adaptive brain**

- **Issue**: The computer only ran ``get`` lines top to bottom, so seeing knights did not make it train counters first; authors could not branch the script on scouting.
- **Change**: ``brain plan|adaptive``. ``adaptive`` still completes every token on the current ``get`` line, but trains better ``mdg_vs`` / ``rdg_vs`` counters first against scouted enemies. New jumps: ``if_enemy`` / ``if_not_enemy`` / ``if_attacked``. Vanilla expert and nightmare default to ``brain adaptive``. Beginner through advanced stay on ``plan``.
- **Scope**: ``soundrts/ai_brain.py``; ``worldplayercomputer.py`` ``_follow_plan``; ``res/ai.txt``; ``mod/aimaking.rst``.

**Change: adaptive brain injects a trainable counter; expert defaults on**

- **Issue**: ``adaptive`` could only reorder types already on the ``get`` line. AoE2 expert feudal is militia + archers, so seeing cavalry never added spearmen; most mod expert scripts never set ``brain adaptive``.
- **Change**: On a military ``get`` line, add at most one extra type from owned trainers' ``can_train`` that counters scouted fighters (not villager-only openers). Expert and nightmare default to ``adaptive`` in ``set_ai``; scripts can still ``brain plan``. Vanilla ``res/ai.txt`` expert/nightmare jump with ``if_attacked`` / ``if_enemy dragon|flyingmachine|knight`` after the first wave.
- **Scope**: ``soundrts/ai_brain.py`` ``inject_counter_pairs``; ``worldplayercomputer.py`` ``set_ai`` / ``_follow_plan``; ``res/ai.txt``; ``mod/aimaking.rst``.

**Change: adaptive brain picks a hand by utility**

- **Issue**: Even with ``adaptive``, each tick still followed the script, pushed attacks, and clicked age at once; a raid at home could still ``constant_attacks`` outward, and a short villager count still trained army first.
- **Change**: ``adaptive`` / ``utility`` scores defend, age, eco, produce, and attack each tick and uses only that hand (gathering unchanged). Raids or enemies on the town hall square defend; banking for age turtles and clicks age; too few villagers boom first. ``brain plan`` still runs every hand.
- **Scope**: ``soundrts/ai_brain.py`` ``choose_utility_goal``; ``worldplayercomputer.py`` ``_play_body``; ``mod/aimaking.rst``.

**Change: the computer splits attacks only when the second front still beats ratio**

- **Issue**: Attacks sent the whole idle blob to the first sorted square and returned, so a second threat was ignored; naively splitting could leave both fronts under ``attack_ratio``.
- **Change**: ``assign_attack_groups`` opens a front only when its menace is strictly greater than enemy menace × ``attack_ratio``. Leftovers that cannot cover another front fold back into the first. At most two fronts. A unit is never sent to two places.
- **Scope**: ``soundrts/ai_brain.py`` ``assign_attack_groups``; ``worldplayercomputer.py`` ``_eventually_attack``; ``test_ai_attack_split.py``.

**Change: the computer picks this tick's hand with a selector tree**

- **Issue**: Utility scores were five numbers with a max, so defend-vs-opening-eco priority was hard to read and harder to extend with ordered steps such as scout-then-train.
- **Change**: ``tick_behavior_tree`` is a fixed selector: raid or enemy on the town-hall square → defend; fewer than 6 villagers → eco; banking for age → age; under worker target → eco; ``constant_attacks`` with known enemies → attack; else produce. ``brain tree`` shares this tree with ``adaptive``. Gathering is unchanged.
- **Scope**: ``soundrts/ai_brain.py`` ``BEHAVIOR_TREE``; ``worldplayercomputer.py`` ``brain``; ``mod/aimaking.rst``.

**Change: attacks peel a home garrison first**

- **Issue**: After the tree picked Attack, idle fighters went to the highest-menace enemy square first. A quiet home (menace 0) ranked last, leftovers folded into the raid, and the base emptied. Defend only fired after a raid was already perceived.
- **Change**: ``peel_home_guard`` peels a home group whenever town halls exist. The guard must beat home enemy menace × ``attack_ratio`` (a quiet home keeps one unit with menace > 0 as a token). If the army cannot hold home, everyone stays and there is no raid. With a guard, at most one raid front (home + raid = two destinations); raid leftovers fold into the raid, not the guard.
- **Scope**: ``soundrts/ai_brain.py`` ``peel_home_guard`` / ``assign_attack_groups_with_home``; ``worldplayercomputer.py`` ``_home_base_places`` / ``_eventually_attack``; ``test_ai_attack_split.py``.

**Change: the home sentry is not replaced by a new recruit next tick**

- **Issue**: The garrison re-peeled idle fighters by id every tick. A newly trained lower-id unit became the sentry and the unit already on the town hall marched out, leaving home empty until the recruit walked back.
- **Change**: ``_sticky_guard_order`` keeps units already on (or walking to) home first, then last tick's ``_home_guard_ids``, then other idle fighters. Extra stationed units can still sortie once home is covered.
- **Scope**: ``soundrts/ai_brain.py`` ``_sticky_guard_order`` / ``peel_home_guard``; ``worldplayercomputer.py`` ``_home_guard_ids``; ``test_ai_attack_split.py``.

**Change: the adaptive brain scouts before training army**

- **Issue**: The tree could run military ``get`` before any enemy fighter was seen. Counter inject and ``if_enemy`` need a scout; explorers already went out each tick, but production did not wait.
- **Change**: After 6 villagers, if no combat enemy is known, the selector uses ``scout``: keep booming and sending the explorer, skip the script ``get``, and do not raid. After a sighting, or ``SCOUT_THEN_PRODUCE_MS`` (60 s), it returns to boom / attack / produce. Defend, opening eco, and age still win first.
- **Scope**: ``soundrts/ai_brain.py`` ``_tree_scout`` / ``SCOUT_THEN_PRODUCE_MS``; ``worldplayercomputer.py`` ``_scout_sequence_started`` / ``_play_body``; ``mod/aimaking.rst``.

**Change: AoE2 expert/nightmare scripts jump on scouting**

- **Issue**: The engine already had ``if_enemy`` / ``if_attacked``, and vanilla ``res/ai.txt`` expert/nightmare used them; ``mods/aoe2/ai.txt`` was still one age line, so seeing cavalry or archers did not change the feudal train.
- **Change**: Every civ's expert and nightmare, after the first feudal ``attack``: ``if_attacked`` builds scout towers and spears; ``if_enemy cavalry`` trains spears; ``if_enemy archer_unit`` trains skirmishers. Then they rejoin the castle-age line. Beginner through advanced stay linear.
- **Scope**: ``mods/aoe2/ai.txt``; ``mod/aimaking.rst``.

1.4.9.5
---------

**Change: auto-explore is no longer an imperative order**

- **Issue**: Marking explore as an imperative queue head meant a normal move or attack often queued and never ran; that fought the “resume when idle” design.
- **Change**: ``AutoExploreOrder`` is not imperative; other orders take over immediately. The ``auto_explore`` flag stays on; ``decide()`` issues explore again when idle. Computer AI still stops before requisition.
- **Scope**: ``worldorders/computer.py``; queue comments.

**Change: Enter for ordinary auto-explore, Ctrl+Enter for imperative**

- **Issue**: After explore stopped being imperative, there was no way to keep a scout exploring until told otherwise.
- **Change**: Enter on enable auto-explore starts ordinary explore (replaced at once; resume when idle). Ctrl+Enter starts imperative explore (normal orders queue behind until stop, disable, or another imperative order). Idle re-issue keeps that mode (``auto_explore_imperative``).
- **Scope**: ``enable_auto_explore`` / ``disable_auto_explore``; ``decide()`` re-issue; order queue.

**Fix: AoE2 Auto Scout on scout/eagle lines, not Mangudai**

- **Issue**: The eagle scout line had no Auto Scout; Mangudai incorrectly had it.
- **Change**: ``eagle_scout`` line (including the Aztec Dark Age eagle) ``can_auto_explore 1``; ``mangudai`` ``can_auto_explore 0``. Scout cavalry line unchanged. This mod has no Camel Scout unit; camel riders stay off.
- **Scope**: ``mods/aoe2/rules.txt``.

**Fix: AoE2 Franks/Britons had archery upgrades on the stable**

- **Issue**: Crossbowman, arbalester, elite skirmisher (and stray heavy cavalry archer) appeared on stable ``can_research``; the archery range list was empty.
- **Change**: Moved back to the range; stables keep husbandry and the cavalry line. Franks/Britons still have no Thumb Ring and no Heavy CA (DE).
- **Scope**: ``mods/aoe2/rules.txt`` Frank and Briton range/stable.


1.4.9.4
---------

**Fix: Options speed change did not apply until restart**

- **Issue**: ``Game.run(speed=config.speed)`` froze the value at import. Changing Options from custom 6 to 1 wrote ``SoundRTS.ini``, but solo/campaign ``run()`` still used 6 from process start.
- **Change**: Read ``current_game_speed()`` when the match starts.
- **Scope**: ``game.py`` ``run``; ``game_interface_base.py`` ``GameInterface``.

**Fix: joining after the host started only beeped**

- **Issue**: Opening a waiting room's action menu, waiting until the host started, then choosing Join still sent ``register`` from the stale snapshot. The server replied ``register_error``; the client only beeped.
- **Change**: If the match has already ``started``, the server sends ``game_already_started`` and the client says the game has already started. Spectate is unchanged.
- **Scope**: ``serverclient.py`` ``cmd_register``; ``clientservermenu.py`` ``srv_game_already_started``; ``GAME_ALREADY_STARTED`` (5834).

**Fix: room list warned on lobby maps / invitations**

- **Issue**: While in the room list (or its action submenu), host start still sent lobby ``maps``, ``invitations``, and ``update_menu``. The room list is not ``ServerMenu``, so the first two logged WARNING; ``update_menu`` rebuilt from the stale snapshot and still offered Join.
- **Change**: Nested menus ignore ``maps`` / ``invitations``; the room list requests ``list_rooms`` on ``update_menu``.
- **Scope**: ``clientservermenu.py`` ``_ServerMenu`` ``srv_maps`` / ``srv_invitations``; ``RoomListMenu.srv_update_menu``.

**Change: set default game speed from Options**

- **Issue**: Solo and campaign starts used ``SoundRTS.ini`` ``speed``, but Options could not change it, so it stayed at 1.
- **Change**: Options → **Default game speed**: 1, 1.5, 2, 2.5, 3, 3.5, 4, then **Custom** to type 0.1–10. Saved as ``speed``; solo/campaign use it. Multiplayer still picks speed when creating a room.
- **Scope**: ``config.py`` ``game_speed_type``; ``clientmain.py`` ``default_game_speed_menu``; ``DEFAULT_GAME_SPEED`` (5835–5837).

**Change: accessibility voice and display toggles in Options**

- **Issue**: Accessibility TTS was only in the game menu / menu F4, and the map display was only Ctrl+F2; Options had neither.
- **Change**: Options now has **Accessibility voice** and **Display**; Enter toggles them. Same config (``speech_enabled``, ``display_enabled``). Ctrl+F2 and menu F4 still work.
- **Scope**: ``clientmain.py`` ``options_menu``; ``DISPLAY_TOGGLE`` (5838).


1.4.9.3
---------

**Fix: multiplayer spectating stole entity ids**

- **Issue**: Creating the spectator player consumed ``world.get_next_id()``, so later trained or built units had ids one higher than the live match. Human orders select by id, so replayed ``all_orders`` hit the wrong targets; ``active_objects`` sort-by-id could also fork.
- **Change**: After creating the spectator, restore the numeric id sequence and tag the spectator ``pure_spectator``. Still consumes no ``world.random`` and takes no player slot.
- **Scope**: ``game.py`` ``_create_spectator_player``; headless ``test_multiplayer_spectate.py``.

**Fix: spectating kept saying "you are spectating", then stayed silent**

- **Issue**: Catch-up backlog oscillating around the threshold replayed ``YOU_ARE_SPECTATING``. Unmuting only at queue length 1 left live spectators muted (queue often sits at 2–3), so arrows/Tab/F10 seemed dead until leaving for the lobby.
- **Change**: Announce once and restore audio when backlog is within the catch-up threshold; silently drop a late lobby ``spectate_success``. In-game ``spectator_joined`` / ``spectator_left`` are spoken instead of a WARNING.
- **Scope**: ``game_interface_base.py``, ``worldclient.py``.

**Fix: spectator started with no square, so arrow keys did nothing**

- **Issue**: Pure spectators have no units, so ``interface.place`` stayed empty until PageUp / PageDown picked a square.
- **Change**: Open the camera on a real player's spawn square.
- **Scope**: ``game_navigation._initial_observer_place``.

**Change: one lobby room list, optional password for join and spectate**

- **Issue**: Public vs private was confusing, and spectating lived in a separate menu. "Public" used to mean auto-invite everyone; private rooms were invite-only.
- **Change**: Creating a game no longer asks public/private — after map/speed/treaty you set a password or skip. The lobby has a single **room list**: waiting rooms can be joined or spectated (spectators still wait for the host to start), started matches can be spectated. Password rooms stay on the list (announced as protected); join and spectate both require the password. Invited players skip it when joining. Hosts can still invite someone from the room menu.
- **Scope**: ``serverroom.py``, ``serverclient.py``, ``clientservermenu.py``, ``room_password.py``; headless ``test_open_rooms_lobby.py``.

**Fix: waiting-to-spectate screen had no quit, Esc did nothing**

- **Issue**: The wait-for-host spectator menu never applied ``make_menu()``, so choices were empty. Esc only confirms the last item, so there was no quit and Esc did nothing.
- **Change**: Apply the "quit / leave this game" row when entering the wait screen; Esc confirms it the same way as the guest wait menu.
- **Scope**: ``clientservermenu.py`` ``WaitingToSpectateMenu``.

**Fix: "you are spectating" was cut off by square/ops speech**

- **Issue**: Catch-up used ``voice.info()`` to queue ``YOU_ARE_SPECTATING``, then the next ``voice.item()`` (square or orders) preempted it.
- **Change**: Speak it with ``voice.alert()`` so it finishes before later items; still announced only once.
- **Scope**: ``game_interface_base.py`` ``_update_catch_up_audio``.


1.4.9.2
---------

**Change: rules-driven bounce (StarCraft Mutalisk glaive)**

- **Issue**: The engine had circular splash and line pierce, but no hop-to-nearby-enemies-with-decaying-damage keyword, so Mutalisks were single-target.
- **Change**: Added ``rdg_bounce`` / ``mdg_bounce`` (extra hops), ``*_bounce_range`` (0 = attack range), ``*_bounce_decay`` (percent kept per hop; 0 defaults to 33, i.e. 9→3→1). Bounce runs only after a primary hit; allies are skipped; a unit is not hit twice in the same chain; filters follow ``rdg_targets``.
- **Scope**: ``combat/bounce.py`` and combat resolution; StarCraft Mutalisk ``rdg_bounce 2``, range 3, decay 33.

**Change: StarCraft Lurker and Colossus line pierce**

- **Issue**: AoE2 scorpion-style ``rdg_pierce_line`` existed, but the StarCraft mod had no Lurker (spine line) or Colossus (thermal lances).
- **Change**: Zerg Lurker Den + Lurker / burrowed Lurker (width 0.5); Protoss Robotics Facility / Robotics Bay + Colossus (width 0.6). Hydralisks morph and larva can upgrade; expert / nightmare AI builds them.
- **Scope**: ``mods/starcraft/rules.txt``, UI, AI.

**Change: AoE2 scorpion extras deal 50% after armor**

- **Issue**: Pierce extras used full damage, unlike original (aimed unit full, others half after armor — same as a stray arrow).
- **Change**: ``rdg_pierce_decay`` / ``mdg_pierce_decay`` is the percent kept on extras after armor; 0 = 100%. Scorpion / Heavy Scorpion use 50. Lurker / Colossus omit it and stay full along the line.
- **Scope**: ``combat/pierce_line.py``, ``receive_hit`` ``hit_scale``; ``mods/aoe2/rules.txt``.

**Change: attributes screen shows line pierce, bounce, and pasture fields**

- **Issue**: Line pierce, bounce, and AoE2 pasture spawn only existed in rules; the attributes screen did not list them.
- **Change**: When the rules are set, the screen lists the fields (omits empty ones):

  - Pierce: ``rdg_pierce_line`` / ``mdg_pierce_line``, ``*_pierce_width``, ``*_pierce_max``, ``*_pierce_decay`` (0 shows 100%)
  - Bounce: ``rdg_bounce`` / ``mdg_bounce``, ``*_bounce_range``, ``*_bounce_decay`` (0 shows 33%)
  - Pasture / spawn: ``spawns_unit``, ``larva_spawn_time``, ``larva_cap``, ``spawn_player_cap``, ``spawn_immediate``; storable ``storable_resource_types``; sheep ``claimable``; herders ``can_herd``

- **Scope**: attributes screen, ``msgparts`` 5800–5821.

**Change: line upgrades remap the production queue (AoE2 DE)**

- **Issue**: Researching Onager only morphed field Mangonels; units still queued at the Siege Workshop came out as Mangonels.
- **Change**: Completing the research rewrites same-line ``train`` orders to the new form; spawn also resolves to the highest unlocked tier. Cost and remaining time already paid stay unchanged.
- **Scope**: ``apply_unit_line_upgrade``, ``TrainOrder.complete``.

**Fix: Aztec Eagle Scouts did not become Eagle Warriors**

- **Issue**: The militia line had ``can_upgrade_to man_at_arms``; Eagle Scout's ``can_upgrade_to`` was empty. Researching Eagle Warrior unlocked the tech but left field ``aztec_eagle_scout`` unchanged.
- **Change**: ``eagle_scout`` → ``eagle_warrior`` → ``elite_eagle_warrior``; Jaguar Warrior → Elite. Dark Age Aztec eagles ``is_a eagle_scout`` and inherit the chain.
- **Scope**: ``mods/aoe2/rules.txt``.


1.4.9.1
---------

**Fix: CrazyMod pra1 computers froze on the hall opener**

- **Issue**: Lines like ``get chatelet 10 serf`` never finished: an owned hall was treated as a soldier held for later barracks, and workers who can make halls counted as an already-owned barracks, so AIs only printed ``vermine_nm_loop`` and built nothing.
- **Change**: Owned-building ``get`` lines complete; worker-made halls are not barracks; soldier-holds skip buildings. Skill summons (``can_use_skill`` → ``termitiere``) count as makers.
- **Scope**: Computer plan parsing and makers; CrazyMod zerg AI dropped extra ``get larve`` (hatchery spawns larvae).

**Fix: untargeted skills (larva) did nothing**

- **Issue**: Empty ``effect_target`` left ``UseOrder`` with no target, so CrazyMod ``a_larve`` and similar skills no-op'd.
- **Change**: Missing / ``self`` targets apply to the caster.
- **Scope**: ``worldorders/skills.py``.

**Change: CrazyMod ranged units get projectile speed**

- **Issue**: Long-range units/buildings lacked ``rdg_projectile_speed``, so shots hit instantly.
- **Change**: Added ``rdg_projectile`` / ``rdg_projectile_speed`` from range.
- **Scope**: ``mods/crazyMod9beta10/rules.txt``.

**Change: StarCraft AI uses this mod's unit names**

- **Issue**: ``ai.txt`` still asked for vanilla ``peasant`` / ``footman`` / ``townhall``, so computers never trained.
- **Change**: Terran/Protoss/Zerg scripts use SCV, probe, drone, marine, etc. Addon ``addon_grants_train`` counts as a maker so ``get tank`` builds a factory.
- **Scope**: ``mods/starcraft/ai.txt`` and maker lookup.

**Change: StarCraft maps use minerals/vespene; start peasants spawn**

- **Issue**: Maps still listed ``goldmines`` / ``woods``; start ``peasant`` is undefined in this mod (``couldn't create an initial unit``).
- **Change**: Multi maps use ``mineral_field`` / ``geyser``; the faction table maps map ``peasant`` to SCV / probe / drone even when peasant has no class.
- **Scope**: StarCraft multi maps, ``equivalent_type``, start parsing.

**Change: StarCraft times and gather match SC2 Faster**

- **Issue**: Train, upgrade, research times and gather yields were still closer to SC1.
- **Change**: Align with SC2 Faster (5 minerals, 4 gas / 2 depleted, geyser 2250); ranged units get ``rdg_projectile_speed``.
- **Scope**: ``mods/starcraft/rules.txt``.

**Fix: jl1 beginner computers ping-ponged gold and wood**

- **Issue**: When feudal needed both gold and wood, every AI turn stole the same peasants from gold to wood and back, so trips never finished and beginners idled.
- **Change**: Do not steal a worker from another missing resource that is still at or under its cap.
- **Scope**: Computer ``_send_workers_toward_resources``.

**Fix: feudal ``time_cost -5`` skipped proportion 2 and 8**

- **Issue**: Phase ``time_cost -5`` applied on the player and again from ``_phase_bonus_pool``, so a 12s footman became 2s; 300ms ticks skipped 2/5/8 on the bar.
- **Change**: The pool keeps combat stats only; train duration is snapshotted and skipped ``completeness`` 0–10 values are filled.
- **Scope**: Phase pool and ``ProductionOrder`` progress.

**Fix: first achievement unlock also announced a repeat**

- **Issue**: ``evaluate_new_unlocks`` wrote ``once_keys`` before ``evaluate_repeat_completions``, so a first unlock was also treated as a recompletion.
- **Change**: Evaluate repeats first, then new unlocks. Private still has 0 loadout slots (lieutenant gets 1); that is by design.
- **Scope**: ``process_game_end_achievements``.

**Fix: console terrain palette painting**

- **Issue**: Forest lacked ``is_dynamic 1``, so painting locked the square and chopping trees did not revert. The goldmine brush dropped the wood after the mine took the free tile. Painting forest after a lake still searched for space as water, so trees never spawned.
- **Change**: Forest is dynamic; the palette sets land/water before placing resources; mines and trees use collision-off arrange.
- **Scope**: Palette apply, ``ensure_resources``; ``forest`` in base / AoE2 / StarCraft / CrazyMod.


1.4.9.0
---------

**Change: splash ``*_vs`` applies to the unit that is hit**

- **Issue**: ``mdg_splash_vs`` / ``mdg_splash_decay_min_vs`` used the aimed unit to resize the whole splash pool, so a knight next to an aimed archer shared the archer bonus.
- **Change**: Base ``mdg_splash`` / ``rdg_splash`` is still randomly split; ``*_splash_vs`` and ``*_splash_decay_min_vs`` apply to **each splashed unit**. Charge splash matches.
- **Scope**: ``combat/splash.py`` and charge splash.

**Balance: restore DE mangonel-line damage**

- **Issue**: 1.4.8.7 cut ~25% assuming no friendly fire plus full per-target splash; splash is a shared pool, so the extra cut stacked.
- **Change**: Mangonel / Onager / Siege Onager back to 40 / 50 / 75; ``mdg_splash`` matches melee.
- **Scope**: ``mods/aoe2/rules.txt`` mangonel line.

**Balance: AoE2 splash pools match main attack**

- **Issue**: Mangonel already used ``mdg_splash`` = melee; bombard cannon, cannon galleons, dromon, turtle ships, Warwolf, elephant/ram trample, and bombard towers still had splash ``1`` as a flag, so the shared pool was empty.
- **Change**: Splash pool equals main ``mdg`` / ``rdg``; Logistica trample 9/12; bombard tower gets 120 splash and 0.5 radius. Petards and demolition ships were already correct.
- **Scope**: ``mods/aoe2/rules.txt``.


1.4.8.9
--------

**Fix: computer crash requisitioning fishing ships for land scaffolds (``KeyError: deep_fish()``)**

- **Issue**: Forgotten-site repair requisitioned any ``Worker``, including fishing ships on ``deep_fish``. ``_gathered_deposits`` only counts land peasants, so decrementing crashed.
- **Change**: Water workers are not pulled onto land scaffolds; gather counts decrement only after the new order is allowed and only if the deposit was tracked.
- **Scope**: Computer ``order()`` repair requisition.

**Fix: scorpion pierce rules dropped on load**

- **Issue**: ``rdg_pierce_line`` / ``rdg_pierce_width`` were in rules and the parser tables, but ``Soldier``/``Creature`` lacked class attributes, so load warned and stripped them; pierce never applied.
- **Change**: Pierce fields exist on ``Creature`` and are copied onto instances; aoe2 scorpion / heavy scorpion keep the flags.
- **Scope**: Unit attributes and aoe2 scorpions.

**Fix: gathering fog-memory shore fish warned about moving the real object**

- **Issue**: When the water square was out of vision, gather targeted a ``shore_fish`` memory copy; emptying it ``delete()``'d the copy and logged ``Will move the real object instead of its memorized version``.
- **Change**: ``extract_resource`` on a memory copy debits the live deposit.
- **Scope**: Deposit gathering (shore fish, etc.).

**Fix: unit menu crash when ``player`` is None (mage, etc.)**

- **Issue**: ``EnableAutoExplore.is_allowed`` read ``unit.player.is_human``; fog memory, corpses, and unowned units have ``player is None`` and raised ``AttributeError``. ``_menu`` aborted the whole loop, dropping later commands.
- **Change**: Treat a missing ``player`` as non-human and return False; same guard on disable auto-explore and computer auto-explore.
- **Scope**: Unit command menu.

**Fix: command menu crash on EnableAutoExplore when ``player`` is None (mage)**

- **Issue**: ``EnableAutoExplore.is_allowed`` read ``unit.player.is_human``; fog memory, corpses, and unowned units have ``player is None`` and raised ``AttributeError``. ``_menu`` caught the whole loop, so later commands were dropped.
- **Change**: Return False when ``player`` is None or not human; same guard on disable auto-explore and computer auto-explore.
- **Scope**: Command menu (auto-explore toggle).


1.4.8.8
--------

**Change: revert “0 melee attack vs negative armor”**

- **Issue**: Allowing ``mdg 0`` to melee negative ``mdf`` made “0 attack” feel wrong.
- **Change**: ``mdg == 0`` (non-explode) cannot start melee again; ``max(1, attack−armor)`` stays for real hits. aoe2 archers no longer get a free melee ``mdg_range``.
- **Scope**: Attack gates / AI attack-capability cache / aoe2 archers. Scorpion pierce and mangonel nerf from 1.4.8.7 remain.

**Improvement: attribute “usable techs” filtered to civ-researchable**

- **Issue**: Unit ``can_use_tech`` lists often include foreign unique techs for effect targeting, so attributes read out rocketry etc. for the wrong civ.
- **Change**: The list shows only techs this civ can research (plus ally ``team_share_research`` and already researched). Actual upgrade application and allied ``_update_allied_upgrades`` sharing are unchanged. Base / crazyMod archer techs on the shared lumber mill still appear.
- **Scope**: Attribute list and left/right navigation indexes.


1.4.8.7
--------

**Improvement: rules-driven projectile line pierce (scorpion)**

- **Issue**: AoE2 scorpions should pierce units along the shot line; the engine only had circular splash.
- **Change**: Added ``rdg_pierce_line`` / ``mdg_pierce_line``, ``*_pierce_width``, ``*_pierce_max``. Projectiles deal extra hits along the aim segment (excluding the primary target; pierce still applies if the primary misses). aoe2 scorpion / heavy scorpion enable ``rdg_pierce_line 1``.
- **Scope**: Combat resolution and aoe2 scorpions; splash remains enemies-only.

**Balance: mangonel line damage nerf (no friendly splash)**

- **Issue**: Splash already skips allies; keeping DE-level base damage made mangonels too strong.
- **Change**: Mangonel / Onager / Siege Onager melee damage cut ~25% (40→30, 50→38, 75→56).
- **Scope**: ``mods/aoe2/rules.txt`` mangonel line.

**Improvement: 0 melee attack can hit negative-armor targets (rams)**

- **Issue**: ``mdg 0`` was gated out before armor, so rams with ``mdf -3`` never took ``max(1, 0−(−3))=3``.
- **Change**: Units with ``mdg_range`` (or explode) may melee when post-armor damage would be > 0; units without melee range (e.g. monks) stay blocked. Archers / skirmishers / cavalry archers gain ``mdg_range 1``. 0 attack vs 0 armor still floors at 1 (AoE2-like).
- **Scope**: Attack gates / melee range / aoe2 archers and rams.


1.4.8.6
--------

**Fix: aoe2 Hand Cannoneer trainable at the Archery Range**

- **Issue**: Hand Cannoneers did not appear in the Archery Range train list; some civs listed them under ``can_research``, and the unit only required Imperial Age (not Chemistry).
- **Change**: ``hand_cannoneer`` requires ``imperial_age chemistry``; generic Archery Range and civ shells that have the unit list it under ``can_train`` (Byzantines, Japanese, Franks, Teutons, Portuguese, Malians, …). Britons, Chinese, Mongols, Vikings, Vietnamese, Aztecs, and Celts still lack them (DE tech tree).
- **Scope**: ``mods/aoe2/rules.txt`` Archery Range and Hand Cannoneer definitions.

**Fix: villager “can build” detail resolves civ building shells**

- **Issue**: The build menu keeps semantic names (e.g. ``aoe_castle``). Drilling into details used the generic shell, so a Briton castle preview showed only the Trebuchet until the real castle was built (Longbowman).
- **Change**: ``_show_unit_detail`` uses ``resolve_buildable_type`` for the current faction shell (``aoe_castle`` → ``briton_castle``, etc.) so train/research lists match the built building.
- **Scope**: Attribute-screen type details opened from can-build / can-train entries.

**Fix: unit type details stack age / civ bonuses**

- **Issue**: Opening Militia, Archer, etc. from a can-train list showed rules base stats only, missing Malian pierce armor, Briton archer range, and other ``on_phase`` / research-stack bonuses.
- **Change**: Detail proxies reuse ``Player._phase_bonus_pool`` via the same ``Phase.apply_pool_*`` path as ``Player.add``, so preview stats match trained units.
- **Scope**: Attribute type details (not tech/skill entries).


1.4.8.5
--------

**Improvement: box-select prefers military; crowded map sprites shrink**

- **Issue**: A drag box selected workers, soldiers, and buildings together, unlike Age of Empires II Definitive Edition. ``ui/map`` sprites are larger than the collision dot, so stacked units in one square covered each other.
- **Change**: Box-select follows DE: if the box has military (``class soldier``), keep only military; else if it has workers (``class worker``, including fishing ships), keep only workers; else buildings. Click-select is unchanged. Map sprites shrink when many units share a square, with a team-color pip at the true position.
- **Scope**: Ctrl+F2 / F8 mouse box-select and map painting. Keyboard selection and TTS unchanged.

**Improvement: starter unit spritesheet anims (optional Spine)**

- **Issue**: ``ui/anims/`` had only docs, so Ctrl+F2 kept using static ``ui/map`` PNGs; ``go`` orders did not switch to ``walk``.
- **Change**: ``python tools/gen_unit_anims.py`` writes 4-direction sheets (idle/walk/attack/gather) for base and aoe2 mobile types. ``go``/``use`` → ``walk``; ``meta.json`` supports ``dirs: 4``; ``backend: spine`` silently falls back to a spritesheet in the same folder when no runtime is installed.
- **Scope**: ``game_unit_anim.py``, ``res/ui/anims/``, ``mods/aoe2/ui/anims/``. TTS / blind play unchanged; missing packs still fall back to map PNG / shapes.

**Fix: farm auto-replant no longer shows redundant “start auto cultivate”**

- **Issue**: While a farm was already in auto-cultivate mode (including between auto-replant cycles), the command card showed both “start auto cultivate” and “stop cultivate”.
- **Change**: When ``current_production_mode`` is already ``auto``, hide the start-auto command and keep only stop. Same for manual ``auto_produce`` / ``manual_produce`` menus.
- **Scope**: ``AutoCultivateOrder`` / ``StopCultivateOrder`` and matching production menus.

**Fix: worker default order on farms is gather, not go**

- **Issue**: With a worker selected, right-clicking a farm issued ``go`` instead of ``gather``.
- **Change**: ``Worker.get_default_order`` checks gatherable deposits/buildings (including ``can_gather_building`` farms) before the generic living-unit ``go`` fallback.
- **Scope**: Worker default right-click; depleted or forbidden targets still use ``go``.

**Fix: aoe2 Frank free farm-tech aliases did not satisfy parent requirements**

- **Issue**: After researching ``frank_horse_collar`` (``is_a horse_collar``, free), Heavy Plow / Crop Rotation still required ``horse_collar`` / ``heavy_plow``. Other civs that research the parent names worked.
- **Change**: ``player.has()`` treats researched upgrades’ ``is_a`` / ``expanded_is_a`` as satisfying the parent. Free farm techs (Frank civ bonus) unchanged.
- **Scope**: Tech requirement checks (civ tech aliases).


1.4.8.4
--------

**Performance: Ctrl+F2 map view and world simulation**

- **Issue**: With Ctrl+F2 on and many computers, map painting and world updates could not keep real time. The hot path repeatedly used EntityView ``__getattr__``, rebuilt fog every tick, and reclassified every object and sprite. Unit ``decide`` and square occupancy ran too often.
- **Change**: The map view reads kind and coordinates from the world model (``stamp_map_view_cache``, ``_map_kind``). ``display_objects`` paints in layer buckets; resources skip unit animation and hit-point bars. Fog skips unchanged objects and caches ``is_memory``, sprites, and labels. ``memory_for_display`` is cached per tick. Idle units delay ``decide`` (``_next_decide_time``). Squares cache ``used_square_space``. Combat-idle status updates take a cheap path. Viewport cell clipping (``visible_cell_range``) was tried; the object loop got slower, so it was not kept.
- **Scope**: Ctrl+F2 map view, client fog, computer updates. TTS and rules gameplay unchanged.


1.4.8.3
--------

**aoe2: HUD / map art and DE architecture sets**

- **Issue**: The Age of Empires II DE mod had no command-card or map PNGs of its own, so Ctrl+F2 fell back to the base peasant/footman art. Civilizations share type names such as ``militia``; making a unique militia per civ would not match DE (DE uses regional architecture sets, not per-civ unit IDs).
- **Change**: Later resource layers overlay same-named PNGs from the base pack. aoe2 ships ``mods/aoe2/ui/icons`` (command card / queue) and ``ui/map`` (top-down). Starter geometry: ``python tools/gen_aoe2_hud_icons.py``; custom PNGs do not need that script. ``ui/architecture.txt`` groups civs into sets such as ``western_european`` / ``east_asian``; lookup tries ``ui/map/<set>/<type>.png`` first. Civs in the same set share art (Britons and Franks use the same militia). Neutral deposits and wildlife stay at the top level. ``rim`` and other RGB values affect the generator only. StarCraft-style mods already use distinct type names per race (``marine`` / ``zergling`` / ``zealot``), so one PNG per type is enough — no architecture subfolders.
- **Scope**: Engine HUD/map PNG loading; aoe2 art and ``architecture.txt``. TTS / blind play unchanged.


1.4.8.2
--------

**aoe2: rules-driven fishing (shore fish / deep sea fish)**

- **Issue**: The DE mod only had fishing-ship fish traps. There were no shore or deep-sea fish deposits, fishing ships could not gather natural fish, and villagers could not fish from the shore. The dock and fish trap were Feudal, so Dark Age fishing was impossible unlike DE.
- **Change**: Deposits with ``gather_from_shore 1`` can be gathered by ground workers on an adjacent land square (generic engine flag). aoe2: ``shore_fish`` (200 food, villagers + ships) and ``deep_fish`` (225 food, ships only). Gillnets and the Japanese fishing-ship work-rate cover all three sources. Water maps and random lakes/rivers place fish. Dock and fish trap are Dark Age (transport / galley / trade cog stay Feudal). Computers request a dock on water maps, then train water gatherers.
- **Scope**: Engine gather/AI/random maps; aoe2 rules and water multiplayer maps.

**Fix: gather / build / repair / store sounds play at the target, not the worker**

- **Issue**: Mining, woodcutting, shore fishing, building, and repair loops were attached to the worker, so stereo played at the villager. Shore fishing sounded on land; repair hammers sat on the peasant instead of the building.
- **Change**: Gather / build / repair activity noise can still be defined on the worker (``noise_when_exploiting_*`` / ``noise_when_building``, optional ``noise_when_repairing``), but stereo coordinates come from the deposit or building. A construction site with workers no longer stacks its own hammer loop (self-constructing sites still play on the site). Store cues ``store_resource1`` … may be on the villager / fishing ship **or** the warehouse; if both are set, the worker wins. Stereo still plays at the warehouse. ``store_resource_0`` is obsolete.
- **Scope**: Gather / build / repair loops and store one-shots in all mods.

**Fix: maps with only starting_squares always used a fixed spawn**

- **Issue**: AoE2 DE multiplayer maps list ``starting_squares`` and omit ``starting_units`` (race defaults). Empty slots dropped the square, so faction town centers / villagers always used ``starting_squares[player_index]``. ``random_starts 1`` did not shuffle.
- **Change**: Each spawn slot remembers its square. Default random starts shuffle those squares, then race defaults land on the drawn one. ``random_starts 0`` still uses list order.
- **Scope**: All maps that use ``starting_squares`` without per-slot units (including aoe2).


1.4.8.1
--------

**Improvement: sheep claim range matches AoE2 DE (4 m + collision radii)**

- **Issue**: Sheep used ``claim_range 12000`` (a full 12 m square), far beyond DE’s ~4-tile search radius. The 12 m square is a navigation cell for blind play; coordinates stay continuous at about 1 m per tile. Claims compared centers only, with no collision radii.
- **Change**: Sheep use ``claim_range 4000`` (~4 m). Claim/steal is edge-to-edge: center distance ≤ ``claim_range`` + both ``radius`` values (175 mm each when collision is on).
- **Scope**: Base rules and aoe2 sheep; all ``claimable`` livestock that set ``claim_range``.

**Fix: numeric save/replay names were spoken as tts.txt IDs**

- **Issue**: Renaming a save to ``1`` said “you are” (tts.txt id 1) instead of the number 1. Replays had the same bug.
- **Change**: Player-chosen save and replay names (including delete confirm) use ``literal_text_msg``. Auto ``replayN_timestamp`` names and old long timestamp-only files still speak the time and index.
- **Scope**: Load-game and replay menus.


1.4.8.0
--------

**Fix: pickup buff TTS used millihitpoints as the spoken number**

- **Issue**: On td2, picking up a sword said melee damage +7000000. Rules ``stat mdg`` / ``v 7000`` store 7_000_000 millihp; the announcement treated that internal value as the display amount.
- **Change**: Temporary buffs divide precision stats (hp, mdg, and so on) by ``PRECISION`` before TTS. Production accumulators stay in display units.
- **Scope**: Buff-gained TTS in all mods.

**Computer: lure retaliating huntables to a food drop-off before the kill**

- **Issue**: Idle workers attacked ``is_huntable`` animals in place. Boars with ``pursue_attacker`` fight back in the field. There was no hit-once-and-drag-home behaviour.
- **Change**: A huntable that is not ``herdable`` / ``claimable`` and has ``pursue_attacker`` (aoe2 boars) is hit once, then the villager runs to a building that stores resource 3 (town center, mill, and so on) and kills it there. Non-retaliating huntables (deer) are still killed in the field. Sheep are still herded to the drop-off. No type-name checks. The runner does not turn around to fight on the way home.
- **Scope**: Computer players; mods that use those rule flags (including aoe2).

**Hotkey map: resource 4 status**

- **Issue**: aoe2 already bound stone to Shift+X, but the remap catalog only listed resources 1–3.
- **Change**: Global and classic catalogs include resource 4 status. aoe2 default remains Shift+X.
- **Scope**: Hotkey remapping; TTS id 5508.

**Classic bindings: Right Shift+C / B copy the secondary voice**

- **Issue**: Layered hotkeys could copy secondary speech to the clipboard; classic ``legacy_bindings.txt`` had no matching keys.
- **Change**: ``res/ui`` and ``mods/aoe2/ui`` ``legacy_bindings.txt`` add Right Shift+C copy and Right Shift+B append-copy of the secondary voice.
- **Scope**: Classic hotkey scheme.


1.4.7.9
--------

**Improvement: sheep claim/steal names the taker's civilization and relation**

- **Issue**: Claiming or stealing a sheep always said “sheep , claimed”, so you could not tell which civilization took it.
- **Change**: Own claims stay short. An enemy take (if you can see the claimer) says “sheep claimed Byzantines , enemy”; an ally take names the civ and “ally”. Single-faction mods omit the civ name but still say enemy/ally. No announcement in fog if you cannot see the claimer.
- **Scope**: Client TTS; all mods with ``claimable`` livestock (including aoe2 sheep).

**Improvement: capturing buildings speaks the name and count (same as death alerts)**

- **Issue**: Capture only played a sound, with no TTS for which building was taken.
- **Change**: Losing your own: “1 town hall occupied”. Taking an enemy’s: “1 town center captured”. Several of the same type in one burst: “2 barracks occupied / captured”. Count rules match death: numbered types include the count; ``no_number`` uniques omit “1”. Watching others capture still only plays the sound.
- **Scope**: Client TTS; all capturable buildings (including aoe2 walls, gates, town centers).


1.4.7.8
--------

**Fix: server still listed a match as in progress after it ended**

- **Issue**: After a multiplayer match, the client sometimes never sent ``quit_game`` (score TTS error, map load failure, or the command ran only after the recap). If anyone was still in the lobby, the room stayed on the in-progress / spectate list.
- **Change**: Unregister the room before score TTS; send ``quit_game`` again when leaving the match UI if it was not sent. Lobby commands and a server sweep close rooms with no one still playing. A duplicate ``quit_game`` from the lobby is ignored (no warning).
- **Scope**: Multiplayer server and client.

**Packaging: Windows install no longer duplicates Tcl/Tk**

- **Issue**: ``tcl8`` / ``tcl8.6`` / ``tk8.6`` existed both at the install root and under ``share/``, identical copies, about 5 MB extra.
- **Change**: Keep only the cx_Freeze copy under ``share/``; the update window prefers ``share/``.
- **Scope**: Windows package.


1.4.7.7
--------

**Engine: building garrison volley (rules-driven, weapon-agnostic)**

- **Issue**: aoe2 empty Town Centers still fired (building pierce damage), unlike DE. Teuton empty-TC +5 shots and Malian Tigui +8 could not be expressed in rules. A field named arrows would not fit a cannon building.
- **Change**: With ``garrison_shots 1``, shots = ``base_shots`` + firing garrison units, capped by ``max_garrison_shots`` (default 10). Empty buildings with ``base_shots 0`` do not fire; Teutons use ``base_shots 5``; Tigui uses existing ``effect bonus base_shots 8``. Damage type is still the building’s ``rdg`` (arrow, cannon, or other ranged). The volley is the building’s, not passenger shots. The engine does not test civilization names.
- **Scope**: All mods; aoe2 Town Centers enable it. Castles and towers still fire when empty.

**aoe2: Malians**

- **Issue**: The mod had no Malians civilization.
- **Change**: Thirteenth civ. Buildings −15% wood except farms; barracks militia/spearman lines +1/+2/+3 pierce armor Feudal/Castle/Imperial (not Gbeto); villagers drop off +10% gold; team university research 80% faster (``team_on_phase`` + ``time_cost -44%``). Unique unit Gbeto; Castle tech Tigui (200 food 300 wood, Town Center ``base_shots`` +8); Imperial tech Farimba (cavalry melee +5). Faction intro ``8532``.
- **Scope**: aoe2 mod.

**aoe2: civ building shells had no style titles**

- **Issue**: Rule shells such as ``malian_barracks`` did not inherit titles, so finished buildings were nameless. Teuton farms/Town Centers and the Byzantine monastery also lacked ``style.txt`` ``is_a``.
- **Change**: Give those shells ``is_a`` pointing at the generic building; a test requires later civ shells to have titles.
- **Scope**: aoe2 UI style.


1.4.7.6
--------

**aoe2: twelve civilization bonuses aligned to current Definitive Edition**

- **Issue**: Civ bonuses still matched a ~2022 snapshot (for example Chinese techs 10/15/20%, Town Centers 10 population), not current DE. The engine also could not express team-shared research, stealing guarded flock, or pooled age cost discounts.
- **Change**: All twelve civs (Britons, Franks, Chinese, Mongols, Byzantines, Japanese, Teutons, Vikings, Vietnamese, Portuguese, Aztecs, Celts) now use current DE bonuses and team bonuses. Where rules were not enough, the engine gained rules-driven fields with no civ type-name checks: ``team_on_phase``, ``grant_tech_on_phase``, ``team_share_research`` (tech plus optional host buildings, e.g. Vietnamese Imperial Skirmisher for allies), ``team_farm_food_pct``, ``reveal_enemy_town_centers``, ``research_cost_zero_slot`` / ``research_time_percent``, gather ``gather_byproduct``, team conversion resist, and so on.
- **Scope**: aoe2 mod; the new race fields are available to other mods.

**Engine: claim / steal herdables (rules-driven)**

- **Issue**: ``claimable`` proximity ownership was not wired into the unit loop. AoE2 “cannot steal a guarded flock / can steal an unprotected flock through guards” had no rules knobs.
- **Change**: Neutral ``claimable`` animals join a nearby non-neutral player. Owned flock can be stolen: anyone if unguarded; blocked if a living owner unit stands by; race ``herdable_steal_ignore_guards 1`` ignores that guard; ``herdable_steal_protected 1`` (default 0) blocks the ignore-guards bonus on your own animals. The engine does not test civilization names.
- **Scope**: All mods; aoe2 Celts enable both flags.

**aoe2: Dark Age start matches AoE2 (including Chinese)**

- **Issue**: Default start was 1 villager, a house, and no scout. Chinese used 4 villagers ( +3 vs a 1-vil baseline), not DE’s 6 villagers plus scout.
- **Change**: Standard civs: Town Center + 3 villagers + scout cavalry. Chinese: 6 villagers + scout (−50 wood, −200 food, TC 15 population). Aztecs: 3 villagers + eagle scout, +50 gold. No starting house (population from the Town Center). Campaign map scripts and AI difficulty extra villagers are unchanged.
- **Scope**: aoe2 race default ``starting_units`` / ``starting_resources``.

**aoe2: faction-picker intros in every locale pack**

- **Issue**: Civilization G-key blurbs existed only in English and Chinese.
- **Change**: Ids ``8520``–``8531`` are in every aoe2 UI pack (en, zh, de, fr, es, it, ru, be, pl, cs, sk, pt-BR, vi).


1.4.7.5
--------

**Fix: worker default order on a damaged building was not repair**

- **Issue**: The hunting change made any living owned target default to ``go``. Damaged friendly buildings (and unfinished sites) hit that branch, so a worker walked there instead of repairing.
- **Change**: Resolve default repair first for building sites and ``is_repairable`` targets with ``hp < hp_max`` (still requires ``can_repair`` / ``can_build``; enemies excluded). Intact buildings, wildlife, and enemies still default to ``go``.
- **Scope**: Worker default orders in all mods.


1.4.7.4
--------

**Performance: opening F-key speed (client loop)**

- **Issue**: Early-game crowds plus first-time OGG decode of footsteps/ambient could stall the client for a long frame, delaying the next world ask and dropping F-key relative speed.
- **Change**: Drain server notifies on a short time budget (leave ``voila`` for the next frame); spread unit animation across frames; decode footstep/ambient SFX (priority ≤ −10) on a background thread and never steal mixer channels for them.
- **Scope**: Local client in all mods.

**SFX rate limits: fire/hit, order ack, footsteps, looping noise**

- **Issue**: Dense combat or many units on one square still ran every notify / animate for sounds the mixer cannot stack.
- **Change**: Fire/hit at most 16 per tick (8 per square); ``order_ok`` / ``order_impossible`` 2 per tick; footsteps 8 per animation wave (4 per square); looping noise at most 3 per unit/building type (types do not share a cap; no global type ceiling). Death, falling, HP proportion, and own-unit-attacked alerts are not capped.
- **Scope**: Local client in all mods.

**Fix: hit, HP proportion, and death SFX sometimes silent**

- **Issue**: Skipping on-thread OGG decode for combat SFX avoided hitches but returned silence when the sound was not cached yet.
- **Change**: The play path never decodes on the client loop. Combat styles (hit / ``proportion_*`` / death, and so on) are prefetched in the background when a type appears; a miss is retried from a short pending queue. Event bursting is kept.

**Fix: no opening square coords or summary after the objective**

- **Issue**: The first camera refresh skipped speech to avoid TTS decode hitching animation, queued the line, and never spoke it.
- **Change**: After draining server events, speak the opening square once (coords, terrain, peasants / houses / town hall / gold mine, and so on).

**Fix: default barracks menu trained dark archers instead of archers**

- **Issue**: AoE2-style train-line resolution treated any ``can_upgrade_to`` as the next form the building should train. Vanilla archer→darkarcher (mage tower morph) was remapped onto barracks.
- **Change**: Only forms with ``line_upgrade`` / ``no_auto_upgrade`` replace the train slot (AoE2 militia→man-at-arms lives in that mod’s rules). Default barracks still train archers; dark archers remain an upgrade of existing archers. Mod features must not rewrite the base game or other mods’ menus.

**Fix: Options → secondary voice library spoke 5762 and 5778**

- **Issue**: Opening the secondary voice editor from Options read TTS ids ``5762`` / ``5778`` as literal digits instead of “secondary voice library” and the control hint.
- **Change**: Resolve msgparts before speaking. The editor is a normal submenu list; feedback uses the menu voice so a muted secondary channel does not feel like an empty screen.


1.4.7.3
--------

**Performance: computer AI turn counts and plan memo**

- **Issue**: With many computers in one game, ``Computer.play`` repeatedly full-scanned ``nb`` / ``future_nb`` and recomputed get-line building / wood-reserve helpers many times per turn, so wall time barely kept up with game time.
- **Change**: Build a per-AI-turn unit type index; drop expensive class checks in ``check_type``; memoize plan helpers (pending makers, wood reserve, and so on) for the turn and invalidate them after train/build orders. Combat throttle and perception semantics are unchanged.
- **Scope**: Computer players in all mods.

**aoe2: computer AI staged by age — trains and attacks**

- **Issue**: ``mods/aoe2/ai.txt`` still mixed multi-age army tokens on one get line (res-style). Food banking deferred the current wave’s soldiers, then watchdog skipped unfinished gets, so computers barely trained or attacked.
- **Change**: Stage aoe2 scripts by Dark / Feudal / Castle get waves; do not let watchdog skip dark-age eco banking early; keep feudal army on the current line from being held for later castle needs; after castle, bank wood for the siege workshop without freezing farms or age-appropriate troops. Civ scripts and difficulty knobs updated accordingly.
- **Note**: Age-up can share engine helpers with other mods, but aoe2’s banking / wave staging follows its own ruleset — other age-based mods need not behave the same way.

**Fix: default res computers built barracks but never trained**

- **Issue**: AoE2 “unpaid maker” wood banking treated unit→unit makers (``darkarcher`` ← ``archer``) and land-map shipyards as buildings to save for, so footmen/archers stayed deferred after barracks finished.
- **Change**: Unpaid makers must be real buildings; on land-only maps, skip water units / docks. Default res trains and attacks once barracks are up; AoE2 post-castle workshop wood banking is unchanged.

**Fix: computers stuck on feudal army get — never reach castle / rams**

- **Issue**: Plans intentionally keep the current feudal army wave from clicking Castle Age. When soldiers die at the enemy base, the get count never completes. Meanwhile ``_watchdog_should_wait`` treated later-wave workshop wood and ongoing trainer food/wood as “still progressing,” constantly resetting the stuck-line timer, so watchdog never skipped the feudal get and the later castle wave (blacksmith, Castle Age, workshop, rams) never started.
- **Change**: When the current get line no longer needs an age but a later plan wave still needs Castle, pause the timer only for unpaid current-line production buildings (barracks / range, and so on)—not for later workshop wood or trainer food/wood. Siege get lines still pause correctly while an owned workshop waits on ram wood.
- **Scope**: Computer players in all mods (not one aoe2 civ). Any aoe2 script shaped “feudal army → castle troops / siege” benefits.

**Fix: computers never walk owned sheep to the town center before slaughter**

- **Issue**: Many mods (including aoe2) leave villagers at ``can_herd 0`` and rely on ``claimable`` proximity ownership. Computers neither ordered owned sheep as controllable units to a food drop-off, nor kept them out of ``auto_explore`` / attack waves, so livestock wandered or were killed in the field instead of leaving ``food_livestock`` at the town center for gathering.
- **Change**: Owned livestock (``herdable`` / ``claimable``) ``go`` themselves to a food-storing building (town center, and so on); villagers slaughter only there, then gather. Neutral claimable sheep are approached with ``go`` to claim first. Livestock are excluded from explorers and idle fighters. Does not require ``can_herd``; the existing herd-follow path remains.
- **Scope**: Computer players in all mods; aoe2 sheep and Mongol pasture spawns benefit.


1.4.7.2
--------

**aoe2 / engine: trebuchet pack / unpack (rules-driven) + proportion progress**

- **Issue**: Packable siege units only delayed the first shot after moving; there was no real packed/unpacked state, no menu wording aligned with AoE2, and no ``proportion_*`` progress during the transition.
- **Change**: Rules ``packable``, ``unpack_time`` / ``pack_time``, optional ``packed_mdf`` / ``packed_rdf``, ``spawn_packed``. Packed = move only; unpacked = attack only; move auto-packs, attack auto-unpacks; stop cancels. Progress via ``completeness`` → ``proportion_*``. UI: pack / unpack (Chinese **打包** / **拆包**).
- **Docs**: ``mod/modding.htm`` (all locales with a modding chapter).

**aoe2: Mongols lose the mill (AoE4-like pastoral food)**

- **Issue**: Mongol herdsmen still built mills and listed farm mill techs, while pastures already replaced farms.
- **Change**: ``mongol_herdsman`` cannot build ``mill`` or research Horse Collar / Heavy Plow / Crop Rotation. ``pasture`` requires ``town_center`` only and stores food (``resource3``).
- **Docs**: ``player/hunting.htm``, ``mods/aoe2/SOURCES.md``.

**aoe2 fix: duplicate Horse Collar / Heavy Plow / Crop Rotation on villagers**

- **Issue**: Peasant ``can_use_tech`` listed both the generic mill farm techs and the Frank 0-cost aliases (``frank_horse_collar`` and so on). The aliases share titles with the generic techs, so the attributes screen spoke each name twice.
- **Change**: Non-Frank villagers keep only ``horse_collar`` / ``heavy_plow`` / ``crop_rotation``. Franks use ``frank_villager``, whose farm techs are the free aliases only.

**Fix: ``gather_byproduct`` (e.g. Paper Money) missing from the attributes screen**

- **Issue**: The effect is a triple (deposit, rate). The UI parsed it as a pair, treated the deposit name as the value, dropped the rate, and hid the row.
- **Change**: The screen shows deposit name, byproduct resource, and rate per second (Paper Money: wood deposit, gold, +0.014/s). Rules still name the deposit type (e.g. ``wood``).

**New: hear civilization bonuses while picking a faction**

- Arrow keys speak only the faction name. With an ``intro``, press **G** for a submenu and use up/down to hear one sentence at a time (Enter repeats the line; Esc returns). Mods without ``intro`` are unchanged.
- aoe2: all twelve civs have English and Chinese blurbs. Indented continuation lines in ``tts.txt`` are one menu line each.

**aoe2: shepherds vs hunters use separate carcass deposits (rules-driven)**

- **Issue**: Sheep and deer/boar both used ``food_carcass``, so Britons' shepherd bonus and Mongols' hunter bonus each sped up both jobs.
- **Change**: Herdables drop ``food_livestock``; huntables keep ``food_carcass``. Britons: ``gather_time_food_livestock -20%``. Mongols: ``gather_time_food_carcass -29%``. Engine matches ``gather_time_<deposit>`` and AI hunt ability from rules (``food_deposit`` / ``is_huntable``) — no civ-name hardcoding.
- **Docs**: ``player/hunting.htm``, ``mod/modding.htm`` (hunting summary).

**New: ``pursue_attacker`` — boar lure across squares (AoE2-style)**

- **Issue**: Boars counterattacked in ``guard`` mode but ``AttackAction`` only chased across squares in ``chase`` mode, so a villager leaving the tile dropped the chase and TC lure failed.
- **Change**: Rules flag ``pursue_attacker 1`` keeps the attack action following across squares (no diplomatic enmity required). Boars in base and aoe2 rules enable it; deer/sheep still ``flee_on_hit``.
- **Docs**: ``player/hunting.htm``, ``mod/modding.htm``.

**New: ``pursue_leash_range`` — deaggro when outrunning the boar**

- **Issue**: With ``pursue_attacker`` alone, chase stuck via ``last_attacker`` even after opening a large gap (not AoE2-like LOS deaggro).
- **Change**: Rules int ``pursue_leash_range`` (mm; ``0`` = unlimited). Beyond it, forget the attacker, stop the attack, and walk home. Boars use ``48000`` (~4 squares).
- **Docs**: ``player/hunting.htm``, ``mod/modding.htm``.

**New: ``claimable`` + pasture spawn (AoE2 claim / AoE4 pasture, rules-driven)**

- **Issue**: Herding only followed without changing ownership, so AoE2-style sheep claim and AoE4-style breeding pastures were not available as optional mod rules.
- **Change**: Neutral ``claimable`` animals join any nearby non-neutral player's units (``claim_range``; keeps ``can_herd`` separate). Buildings may use ``spawns_unit`` with ``spawn_player_cap`` / ``spawn_immediate`` (aoe2: sheep ``claimable``; Mongol ``pasture``).
- **Docs**: ``player/hunting.htm``, ``mod/modding.htm``.


1.4.7.1
--------

**Fix: unfinished buildings could train units**

- **Issue**: A construction site (``BuildingSite``) exposed the target building's train/research menu, so barracks could train before they finished.
- **Change**: Unfinished sites have empty train/research lists and cannot run production.
- **Scope**: All mods (including aoe2).
- **Code / tests**: ``world_build_rules.py`` (``is_unfinished_building``, ``effective_can_train`` / ``effective_can_research`` / ``building_can_operate``); ``test_can_train_upgrade.py``.

**Fix: completed buildings spawned below civ/age bonus HP**

- **Issue**: Completion wrote current HP from the rules class ``hp_max`` (e.g. barracks 1200), while instance ``hp_max`` already included bonuses (Byzantine Dark Age +10% → 1320). Villagers then auto-repaired the gap.
- **Change**: On complete, current HP uses instance ``hp_max`` (minus damage taken during construction). Matches AoE2: finish at full bonus HP, not repair up to it.
- **Scope**: All mods.
- **Code / tests**: ``worldcreature.py`` (``BuildingSite._complete_construction``); ``test_z5_byzantine_barracks_hp.py``.

**aoe2: Celts civilization; William Wallace campaign plays as Celts**

- Celts: UU Woad Raider; UTs Stronghold / Furor Celtica; infantry speed, lumberjack, and siege-fire bonuses.
- Wallace campaign: player ``default_faction celts``; English computers ``faction britons`` (no longer playing England as the Scots).
- Maps: ``computer_only … faction <name> …`` assigns a civilization per computer. See ``mod/mapmaking``.


1.4.7.0
--------

**Improvement: map-browse path SFX overlaps coordinate speech**

- **Issue**: When arrow-key browsing the map, terrain pass (e.g. bridge) or block cues were queued on the voice channel and finished before square coordinates / place names, so feedback felt laggy.
- **Change**: Pass/block cues play immediately on the SFX mixer; coordinates and names still use the voice queue, so both start together instead of waiting in line.
- **Scope**: Normal map browse, zoom square crossing, first-person block feedback.
- **Code**: ``clientgame/game_navigation.py`` (``_play_movement_sfx``), ``clientgamefocus.py``, ``clientgame/game_audio.py``.


**New: rules-driven kill resource reward ``kill_resource_vs`` (not gold-hardcoded)**

- **Use**: when the killer slays a matching unit type, grant a **chosen resource slot** (e.g. Chieftains gold on villager kills) — the engine does **not** hardcode “gold” or ``resource1``.
- **Syntax**: ``effect bonus kill_resource_vs <unit_type> <resource> <amount>``, e.g. ``kill_resource_vs peasant resource1 5``. Resource may be ``resourceN`` or aliases ``gold`` / ``wood`` / ``food`` / ``stone`` (normalized to ``resourceN``). Types match via ``type_name`` / ``is_a``.
- **Storage**: ``victim_type → { resourceN: display_amount }``; on kill, ``store`` that resource and fire ``resourceN_reward``.
- **aoe2**: Chieftains uses ``kill_resource_vs … resource1 5`` (villager / trade cart / trade cog / monk).
- **TTS / UI**: “resource on kill bonus vs” (no raw ``kill_gold`` key); tech detail includes target type and resource title.
- **Docs**: ``mod/modding`` (all languages).
- **Code / tests**: ``worldmarket.canonical_resource_name``, ``effect_bonus_parse``, ``attribute_effects``, ``worldcreature``; ``test_aoe2_full_unique_techs.py``, ``test_stat_tts_names.py``.


1.4.6.9
--------

**New: rules-driven garrison heal ``heal_garrisoned``**

- **Use**: TC / castle / towers heal only units inside (AoE2-style); monks keep area auras — **no** building-name hardcoding in the engine.
- **Flag**: ``heal_garrisoned 1`` → ``heal_nearby_units`` heals ``self.inside`` passengers only; default ``0`` keeps ``heal_range`` / ``heal_radius`` behavior.
- **aoe2 rates (DE)**: TC/towers ``heal_level 1`` + ``heal_cd 10`` → 0.1 HP/s; castle ``heal_level 1`` + ``heal_cd 5`` → 0.2 HP/s; Herbal Medicine ``heal_level +5`` (×6) → 0.6 / 1.2 HP/s; targets include ``keeptower``.
- **Docs**: Chinese `skills / heal / effects <../zh/mod/skills-and-effects.htm>`_; ``mod/modding``.
- **Tests**: ``test_heal_garrisoned.py``.

**New: rules-driven projectile lead and per-lane flight speed**

- **Flight**: ``rdg_projectile_speed`` / ``mdg_projectile_speed`` are **speeds** (tiles/s), not “seconds of flight”; only when the matching ``*_projectile`` flag is set. Time-to-hit = distance ÷ speed. Shared ``projectile_speed`` and legacy ``*_delay`` are deprecated (migrated on load).
- **Lead**: ``projectile_lead 0|1`` (ranged projectiles only). No hardcoded ``ballistics``.
- **Tech / UI**: ``effect bonus projectile_lead 1``; ``effect info``.
- **Docs**: `Projectile lead & flight speed <mod/projectile-lead.htm>`_; ``mod/modding``.
- **Tests**: ``test_projectile_speed.py``.

**New: rules-driven market (buy/sell, tribute, route trade)**

- **Use**: mods choose commodities, currency, tax, tribute list, and which resources/hubs trade units use — **no** engine hardcoding of wood/food/stone or gold-only payouts.
- **Parameters** (``def parameters``): ``market_currency``, ``market_commodities``, ``market_menu_labels``, batch/tax/tribute keys, ``trade_tile_scale`` / ``trade_shrink`` / ``trade_reward_cap``, etc.
- **Unit attrs**: ``is_market``, ``is_trade_unit``, ``trade_hubs``, ``trade_rewards`` (several → pick trade type in the menu); techs ``market_tax_guilds``, ``tribute_fee_permille``.
- **Orders**: ``market_buy`` / ``market_sell`` / ``tribute`` / ``trade``; payout uses **square hops** (very short routes may pay 0).
- **aoe2**: gold currency + wood/food/stone goods; carts trade between markets for gold, cogs between docks.
- **Docs**: ``mod/market-system`` (zh/en), ``mod/modding``, ``player/market-and-trade`` (zh); ``mods/aoe2/SOURCES.md``.
- **Code / tests**: ``worldmarket.py``, ``worldorders/market.py``; ``test_aoe2_market.py``, ``test_aoe2_dock_economy.py``.

**Improvement: rename bonus filter fields to ``phase_bonus_targets`` / ``effect_bonus_targets``**

- **Primary names**: pair with ``phase bonus`` / ``effect bonus``.
- **Aliases still work**: ``phase_targets``, ``tech_effect_targets``, ``effect_targets``.
- **Docs**: ``mod/modding`` (zh/en).
- **Tests**: ``test_phase_bonus_groups.py``, ``test_effect_bonus_unit_filter.py``.

**New: dual gather modes ``gather_mode trip|continuous``**

- Default ``trip``: one ``gather_qty`` pulse then drop-off (previous behaviour).
- ``continuous``: fill ``carry_capacity`` at a per-second rate, then drop-off (AoE II/IV style).
- Rules: ``gather_mode``, ``carry_capacity``, ``carry_capacity_<type>``, ``gather_rate`` — see modding docs.
- ``mods/aoe2`` enables continuous (carry 10, hunt carcass 35).

**New: faction age rewards ``on_phase`` and ``research_cost_discount`` / ``advance_cost_discount``**

- **Use**: civ-specific age rewards on ``class race`` / ``class faction`` — **no civ names in engine code**. Shared ``phase bonus`` can stay empty.
- **``on_phase``**: when that phase is in ``player.upgrades``, apply ``effect bonus``-style stats to matching units (start + after advance; ``_phase_bonus_pool``).
- **``research_cost_discount``**: replaces research-cost % for highest matching age; ``ResearchOrder`` / ``UpgradeToOrder`` only.
- **``advance_cost_discount``**: by purchased age; ``AdvanceOrder`` only.
- **Helpers**: bare ``phase bonus`` / ``phase bonus clear``; ``no_auto_upgrade 1``.
- **Code / tests**: ``worldphase.py``, orders, ``definitions.py``; ``test_faction_age_cost_discounts.py``, etc.

**Improvement: announce the resolved faction after a random civ roll**

- **Issue**: with Random, shared names like town center / villager do not reveal the civ (sighted AoE2 uses flags).
- **Change**: speak “you are” plus the civ title only when the lobby pick was Random **and** the mod has more than one faction (after the opening objective, so scrolling does not cut it off). Manual picks and single-faction mods (e.g. base ``res``) stay silent. ``Alt+C`` (``faction_status``) uses the same rule.
- **Code**: ``faction_announce.py``, ``worldplayerbase/base.py`` (``faction_was_random``), ``clientgame/game_resources.py``, ``game_interface_base.py``; ``global_bindings.txt`` (base + aoe2).
- **Tests**: ``test_faction_status_announce.py``.

**Improvement: hear enemy civilization in multi-civ mods**

- **Issue**: shared unit names (militia, etc.) do not reveal which civ an opponent is playing.
- **Change**: with more than one faction, enemy/ally unit titles include the civ; ``F11`` player roster and diplomacy candidate selection also speak the civ after the player name (e.g. “Takumi, Britons”). Unchanged for single-faction mods.
- **Code**: ``faction_announce.py``, ``clientgameentity/properties.py``, ``clientgame/game_audio.py``.
- **Tests**: ``test_faction_status_announce.py``.

**New: abstract faction templates and ``is_a`` inheritance for starting units/resources**

- **Use**: define default ``starting_resources`` / ``starting_units`` on an abstract parent (e.g. ``Civilization``); each civ ``is_a`` that parent. Child overrides win; omitted fields inherit. Maps without starting units still get race defaults so games do not end immediately.
- **``abstract 1``**: inheritance-only template — **hidden from the faction picker**; ``abstract`` is not copied to children.
- **Inheritance**: ``class race`` equals ``class faction``; ``is_a`` chains work. Explicit map ``starting_units`` / ``starting_resources`` still take priority.
- **Code**: ``definitions.py`` (skip ``abstract`` in ``apply_inheritance``; filter abstract in ``factions``).
- **Tests**: ``test_faction_starting_inheritance.py``.

**Improvement: isolate maps and campaigns when a mod is active (no ``res`` fallback)**

- **Issue**: if a mod had no own ``multi/`` maps or ``single/`` campaigns, menus still listed base ``res`` content.
- **Change**: with any mod enabled, only ``mods/<mod>/multi`` and ``mods/<mod>/single`` are listed; if the mod has none, the lists are empty — **no** fallback to ``res/multi``, ``res/single``, or downloads. Unchanged with no mod.
- **Code**: ``lib/resource.py`` (``_get_multi_maps`` / ``_add_custom_multi`` / ``_campaigns``); spectator default avoids empty-list index (``game.py``).
- **Tests**: ``test_mod_map_campaign_isolation.py``.

**Fix: race ``starting_resources`` ignored when the map omits them (start at 0)**

- **Issue**: factions set ``starting_resources`` in rules (e.g. ``100 200 200 200``), but maps without that line still started at 0.
- **Cause**: ``_parse_map`` pre-filled ``[0, 0, …]``; ``populate_map`` only falls back to race defaults when the resource list is empty — all zeros are not empty.
- **Fix**: leave an empty list ``[]`` until the map defines ``starting_resources``, then apply race/faction defaults; an explicit map line (including intentional ``0``) still wins.
- **Code**: ``world/world_map.py``.
- **Tests**: ``test_race_starting_resources.py``.

**Fix: commenting out ``LSHIFT C`` / ``LSHIFT B`` still copied speech in-game**

- **Issue**: ``global_bindings.txt`` comments out Left Shift+C/B (primary voice-library copy / append) by default, but the keys still worked in a match.
- **Cause**: ``game_input_handler`` called ``voice_libs.handle_hotkey`` before bindings, bypassing the hotkey table.
- **Fix**: in-game Shift+C/B follow **bindings only** — a leading ``;`` disables them. Menus keep the hardcoded Left/Right Shift+C/B. Right Shift+C/B (secondary library) stay enabled by default.
- **Code**: ``clientgame/game_input_handler.py``; menus via ``clientmenu.py`` / ``voice_libs.handle_hotkey``.
- **Tests**: ``test_lshift_rshift_bindings.py``.

**Improvement: StarCraft gas aligned with Brood War (worker trips + ``gather_slots``)**

- **Mechanism**: gas buildings no longer fill via ``auto_production``; workers trip-gather from the structure (default ``extraction_qty`` 8, depleted ``2``), debiting ``source_qty``.
- **``gather_slots 3``**: at most 3 workers extract at once (extras wait); more workers still produce gas via rotation, but throughput ≈ 3. **Tip: put 3 workers on each gas.**
- **Build fields**: Pylon / Assimilator ``requires_build_field 0``; Photon Cannons need psi and do not attack while unpowered.
- **Docs**: ``player/starcraft-resources`` (zh/en/es/it/pt-BR), ``mod/modding`` (Deposits & gas), ``mods/starcraft/readme.txt``.
- **Code**: ``world_extractor.py``, ``worldorders/gathering.py``, ``definitions.py``, ``worldplayercomputer.py``, ``mods/starcraft/rules.txt``.

**Improvement: AoE2 monastery conversion techs are rules-driven (no tech-name hardcoding)**

- **Issue**: Redemption / Atonement / Heresy / Faith / Theocracy checked string names like ``"redemption"`` in the engine.
- **Change**: generic attrs (``conversion_allows_*``, ``conversion_victim_dies``, ``conversion_channel_*``, ``conversion_rest_only_success``, ``conversion_tech_gated``, ``conversion_cleric``, ``conversion_immune``); engine reads attrs only.
- **aoe2**: those techs and monk / immune buildings are wired; attributes UI still uses ``effect info``.
- **Code**: ``world_conversion.py``, ``worldskill.py``, ``definitions.py``, ``mods/aoe2/rules.txt``.
- **Tests**: ``test_aoe2_monastery_techs.py``.


1.4.6.8
--------

**New: auto-cast skills on death/destruction (``trigger_timing on_death``)**

- **Use**: units or buildings can trigger extra effects when they die — e.g. an ammo depot exploding for area damage; also death summons, short ``class effect`` deploy, etc.
- **Setup**: on a ``class skill``, set ``auto_trigger 1``, ``manual_use 0``, ``trigger_timing on_death``, then attach it with ``can_use_skill`` (or legacy ``death_trigger_skills``). Example: ``effect harm_area 40 6`` (flat damage 40, radius 6); ``effect deploy`` / ``summon`` / ``buffs`` and other existing effect types also work.
- **Behavior**: fires in ``die()`` before the entity is deleted; allows HP already at 0; **skips mana and cooldown** (no wind-up); centers on self (prefer ``effect_target self`` for AoE); chain kills can fire further ``on_death`` skills. Different from attack suicide ``mdg_explode`` / ``rdg_explode`` (those only fire when the unit attacks). The same skill may be ``manual_use 1`` + ``on_death`` (e.g. ammo depot self-detonate): a successful manual cast is recorded so the ensuing self-kill does **not** explode again; enemy destruction still fires once.
- **Code**: ``worldunit/world_attributes.py``, ``worldunit/worldcreature.py``, ``worldskill.py``.
- **Docs / tests**: ``GENERIC_SKILL_SYSTEM.md``; ``test_death_skills.py``, ``test_level_skills.py``.


1.4.6.7
--------

**Fix: attacking a neutral story NPC did not make them hostile (army would not auto-attack)**

- **Issue**: e.g. Raynor campaign ch. 25 — royal guards fought back after being hit, but ``neutral`` stayed set, so offensive/chase units still treated them as passive creeps and would not auto-engage.
- **Cause**: duel start only ran ``set_ai_mode offensive`` and never cleared ``Player.neutral``; combat AI intentionally skips neutrals via ``player_is_a_hostile_enemy`` / ``can_attack``.
- **Fix**: new trigger ``(set_neutral 0|1 [player])``; neutrality is tied to guard — switching to offensive/defensive/chase (UI or ``set_ai_mode``) clears ``neutral``; being hit by a non-neutral side also clears it; ch. 25 sets ``set_neutral 0`` at duel start and ``set_neutral 1 computer1`` after declining an alliance (restore guard).
- **Code**: ``worldplayerbase/base.py``, ``triggers.py``, ``worldorders/immediate.py``, ``combat/damage_effects.py``, ``res/single/The Legend of Raynor/25.txt``.
- **Tests**: ``test_campaign_alliance_transfer_triggers.py``, ``test_neutral_no_auto_attack.py``.

**Fix: Marco’s escorts attacked Raynor during the ch. 27 duel**

- **Issue**: escorts were supposed to leave the arena, but ``_notify_guard_units`` pulled them into counterattacks; leave orders only targeted 8 of 12 escorts.
- **Fix**: new ``(set_counterattack 0|1 …)``; on duel start disable counterattack for all 12 escorts (clear ``last_attacker``), set Marco offensive, then ``imperative go`` to o1.
- **Code**: ``worldplayerbase/triggers.py``, ``res/single/The Legend of Raynor/27.txt``.
- **Tests**: ``test_campaign_alliance_transfer_triggers.py``.

**Fix: with cheat mode on, one arrow key press browsed several squares**

- **Issue**: on large maps (e.g. ch. 28) with cheatmode, Right once went a1→b1→c1→d1 instead of one step.
- **Cause**: full-map perception made ``select_square`` slow; pygame key-repeat queued multiple KEYDOWNs while the handler ran; the game loop (unlike menus) did not collapse/clear repeats.
- **Fix**: keep only the first KEYDOWN per key in a batch; ``pygame.event.clear([KEYDOWN])`` after handling.
- **Code**: ``clientgame/game_input_handler.py``.
- **Tests**: ``test_game_keydown_repeat_collapse.py``.


1.4.6.6
--------

**Fix: startup “check for updates” could miss a newer release (only Options → Check now worked)**

- **Issue**: with check-on-start enabled, a newer GitHub release sometimes produced no prompt after launch, while Options → Check for updates now found it.
- **Cause**: the HTTP request may take up to about 20 seconds, but the main thread only waited about 8 seconds; a timeout was treated as “up to date”, and a late background result was never offered.
- **Fix**: start the background check earlier (overlap media init); wait until the check actually finishes (~30s); if still unfinished, fall back to the same synchronous check as the Options menu.
- **Code**: ``auto_update.py``, ``clientversion.py``, ``clientmain.py``.
- **Tests**: ``test_auto_update.py`` (timeout / sync-fallback cases).

**Improvement: visible update prompts for sighted players**

- **Issue**: update prompts were voice-only; the game window showed no text or buttons.
- **Change**: confirmation dialogs show on-screen text plus Yes/No buttons (mouse-clickable); changelog text is shown while spoken; status banners for checking / up to date; try to raise the game window to the foreground.
- **Code**: ``pygame_ui.py`` (``show_confirm`` / ``draw_confirm``), ``clientmenu.py`` (``confirm_yes_no``), ``clientversion.py``.

**Fix: choosing “read the update notes” after an update prompt did not speak the release notes**

- **Issue**: after a newer release was found and confirmed, answering yes to the changelog prompt produced no notes (or they were cut off at once by “press Enter to continue updating”), even though the GitHub Release body was fetched correctly.
- **Cause**: ``literal_text_msg`` already returns a list and was wrapped again, so TTS could not parse it; non-blocking ``voice.item`` was immediately preempted by the continue prompt.
- **Fix**: speak the notes with blocking ``voice.menu(literal_text_msg(...))`` (finish or skip with a key), then ask to continue updating.
- **Code**: ``clientversion.py``.
- **Tests**: ``test_auto_update.py`` (``test_offer_update_speaks_changelog_body``).

**Fix: translation shift in multilingual TTS (key ``5750``)**

- **Issue**: in German / Spanish / French / Italian / Brazilian Portuguese UI strings, key ``5750`` (language) was wrongly set to “one vs many”-style text after a line shift.
- **Fix**: correct ``tts.txt`` under ``res/ui-de``, ``ui-es``, ``ui-fr``, ``ui-it``, and ``ui-pt-BR`` so ``5750`` reads as language (Sprache / idioma / langue / lingua / linguagem).

**Fix: multilingual TTS audit (missing ids and clear mistranslations)**

- **Issue**: several UI languages lagged behind English ``tts.txt`` (about 27 newer ids such as impassable ground/air, threat attributes, victory countdown, accessibility voice, system default language), and some entries were wrong or conflated (e.g. Italian footman as farmhand, stealth as invisible, rally as reorganize; Spanish/Portuguese stealth as “stolen”; German rally as “you command”; population vs food sharing one word; speech rate colliding with unit speed; long voice-library help left in English).
- **Fix**: fill missing ids for ``ui-it``, ``ui-fr``, ``ui-es``, ``ui-de``, ``ui-pt-BR``, ``ui-ru``, ``ui-pl``, ``ui-cs``, ``ui-sk``, ``ui-be``, ``ui-vi`` (Chinese was already complete); correct clear mistranslations across those packs; translate leftover English voice-library / update help strings where they were still untranslated.
- **i18n sync**: ran ``python tools/i18n/extract_pot.py`` so ``i18n/tts.pot`` and each ``i18n/tts-*.po`` match ``res/ui-*/tts.txt``; running ``build_tts.py`` afterwards will not wipe these updates.
- **Files**: ``res/ui-*/tts.txt``, ``i18n/tts.pot``, ``i18n/tts-*.po``.


1.4.6.5
--------

**Fix / new: StarCraft gas depletes (generic extractor buildings)**

- **Issue**: Assimilator / Extractor / Refinery produced unlimited vespene at ``production_qty`` (default 8) after building on a geyser — unlike StarCraft.
- **Rules**: geysers have a reserve (default ``deposit_volume 5000``; map ``geyser 1`` is a build marker that uses that default, or write ``geyser 5000``); each production cycle debits the reserve; when empty, yield drops to ``depleted_production_qty`` (default 2).
- **Generic keywords** (reusable for other mods, e.g. gold-vein extractors):
  - ``is_an_extractor 1`` — on completion, take over deposit reserve and debit on production
  - ``deposit_volume N`` — default deposit reserve
  - ``depleted_production_qty N`` — per-cycle yield after empty (``0`` = stop)
  - Still uses existing ``requires_deposit``, ``production_type`` / ``resource_type``, ``is_gather``, ``auto_production``
- **Code**: ``world_extractor.py``, ``worldcreature.py``, ``world_status_update.py``, ``worldorders/production.py``, ``definitions.py``, ``randommap.py``, ``mods/starcraft/rules.txt``.
- **Tests**: ``test_extractor_depletion.py``, ``test_build_rules.py``.
- **Docs**: player StarCraft resources guide, modding (Deposits & gas), ``mods/starcraft/readme.txt``, release notes.

**Improvement: larva/hatchery spawning is now generic ``spawns_unit`` (no hardcoded type names)**

- **Issue**: the engine keyed off ``type_name == "hatchery"`` / ``"larva"`` for auto-spawn and inject morph speed — other mods could not reuse it.
- **Approach**: buildings use ``spawns_unit \<type\>`` + ``larva_cap`` + ``larva_spawn_time``; inject-style buffs apply to the same-square host that spawns the morphing unit. StarCraft ``hatchery`` sets ``spawns_unit larva``. ``larva_cap`` alone still defaults to spawning ``larva`` (compat).
- **Code**: ``world_build_rules.py``, ``worldorders/production.py``, ``world/world_game.py``, ``worldplayerbase/base.py``, ``mods/starcraft/rules.txt``.
- **Tests**: ``test_starcraft_larva.py``, ``test_build_rules.py``.
- **Docs**: modding (Unit spawn hosts), release notes.

**Fix: Ctrl+F2 top-down view spamming ``X.place is None``**

- **Cause**: after a building site finishes, a geyser is consumed, or a unit is deleted, the entity briefly stayed in perception/memory and the map warned every frame.
- **Fix**: purge placeless models during fog sync; do not draw/warn about ``place is None`` objects on the map.
- **Code**: ``clientgame/game_navigation.py``, ``clientgamegridview.py``.
- **Tests**: ``test_purge_placeless_fow.py``.


1.4.6.4
--------

**New: Options → Check for updates now**

- If startup update checks are turned off, you can still check GitHub manually from Options; a newer release uses the same confirm flow as the startup prompt.
- Announces when you are already up to date, or if the check fails.

**Improvement / fix: Windows packaged builds use a standalone update window (with progress)**

- **Issues**: downloading inside the game UI caused “Not Responding”; an early external updater that imported full ``auto_update`` (and thus ``config`` / ``resource``) could hang on “Loading updater…”; ``tasklist | find "pid"`` in the apply script could be hijacked by Git’s GNU ``find``, spamming ``find "xxxxx"`` and stalling install.
- **Approach**: after confirm, the game exits and ``soundrts.exe --soundrts-update`` opens a standalone **SoundRTS Update** window for download/extract with a progress bar. Download/apply helpers live in stdlib-only ``update_core.py`` (no game config/resource imports). ``apply.bat`` waits via ``tasklist`` only (**no** ``find``), then ``robocopy`` overwrites the install (skipping ``user``) and relaunches. Staging remains under ``user/tmp/`` (or ``%APPDATA%\\SoundRTS\\tmp/``).
- **Code**: ``update_window.py``, ``update_core.py``, ``auto_update.py``, ``clientversion.py``, ``clientmain.py``, ``soundrts.py``, ``msgparts.py``, per-language ``tts.txt`` (``5794``–``5798``).
- **Tests**: ``test_auto_update.py``.
- **Docs**: player manuals, getting started, release notes.

**Fix: lag when browsing the Voice libraries menu with arrow keys**

- **Symptom**: Options → Voice libraries felt sluggish on up/down even when a short row was selected, as long as a long help line stayed visible.
- **Cause**: every redraw truncated long visible lines with a linear ``font.size`` loop; a ~hundreds-of-characters help line was expensive.
- **Fix**: menu text fitting now uses binary search plus a cache, so arrow navigation stays responsive.
- **Code**: ``lib/pygame_ui.py`` (``_fit_menu_text``).
- **Tests**: ``test_voice_libs_menu_arrow_profile.py``.

**Improvement: voice-library / update-check copy moved to multilingual TTS ids**

- Some strings lived only as Chinese literals in ``msgparts.py`` (e.g. “voice libraries”, primary/secondary labels, secondary toggle, help text, “check for updates when starting the game”), so they did not follow the UI language via ``tts.txt``.
- They are now numeric ids (about ``5760``–``5793``) in ``res/ui`` and each ``ui-*`` ``tts.txt`` (full zh/en; other languages translate short labels, with English fallback for long help where needed).
- **Code**: ``msgparts.py``, per-language ``tts.txt``.


1.4.6.3
--------

**New: check GitHub for updates at startup and one-click install (Windows packaged builds)**

- On launch, the game queries the GitHub Release for ``tuohai/soundrts-ultimate-version``. If the online version is newer, you are prompted: **Enter** to update, **Esc** to cancel.
- Optionally hear the Release notes before downloading.
- **Windows packaged build**: downloads and extracts under the config ``tmp`` folder (portable ``user/tmp/``, installed ``%APPDATA%\\SoundRTS\\tmp/``), then a short script overwrites the install folder and relaunches after exit. The ``user`` folder is **skipped** so local saves/settings are kept. Temp update files under ``tmp`` are removed after a successful apply.
- **Source / development runs**: opens the Release download page only (does not overwrite the project tree).
- Options menu: **Check for updates when starting the game** (on by default; Enter toggles). Stored as ``check_updates_on_start`` in ``SoundRTS.ini``.
- **Code**: ``auto_update.py``, ``clientversion.py``, ``clientmain.py``, ``config.py``.
- **Tests**: ``test_auto_update.py``.
- **Docs**: player manuals, getting started, release notes.

**Improvement: Ctrl+F2 large-map edge scroll and mouse-wheel zoom (Age of Empires-style)**

- **Issue**: on large maps (e.g. cw1), moving the mouse across squares jumped the camera with every hover—hard to play visually.
- **Edge scroll**: the view pans only when the pointer is at the **main map viewport edge** (Age of Empires-style). Hovering still selects squares / targets but **does not jump the camera**.
- **Mouse-wheel zoom**: scroll up to zoom in, down to zoom out (anchored under the cursor); zooming out until the whole map fits recenters it.
- **Jump-to-center**: minimap clicks and keyboard square jumps still center the view; edge scroll is disabled over the command HUD / minimap.
- **Code**: ``clientgamegridview.py``, ``clientgame/game_input_handler.py``, ``clientgame/game_navigation.py``.
- **Tests**: ``test_gridview_viewport.py``, ``test_zoom_mouse.py``.
- **Docs**: player manuals, release notes.


1.4.6.2
--------

**New: switch UI language from the options menu**

- Main menu → **Options** → **Language**: pick a language or **System default** without editing install-folder files.
- Preference is saved to the user ``language.txt`` (portable ``user/language.txt``, or ``%APPDATA%\\SoundRTS\\language.txt`` on Windows installs). Install ``cfg/language.txt`` remains a read-only fallback.
- The user file overrides ``cfg/language.txt``. Choosing **System default** writes an empty user file and ignores a forced language in ``cfg``.
- **Code**: ``clientmain.py``, ``lib/resource.py``, ``paths.py``.
- **Docs**: player manuals, getting started, mod i18n guides, release notes.

**Improvement: Ctrl+F2 selection stats / backpack & gear / large-map viewport**

- **Selection stats panel**: bottom-left portrait + HP/attack/defense/range/speed (Age of Empires / StarCraft-style; full Alt+V list remains TTS).
- **Backpack / equipment visuals**: with Ctrl+F2, open via buttons beside the selection panel; clickable item grid + Use/Unequip/Drop (Shift+V / Ctrl+V keyboard still work).
- **Large-map viewport**: big maps (e.g. cw1) no longer shrink-to-fit; cells stay near the size used on small maps, the rest extends off-screen, and the view follows the focused square (Age of Empires-style).
- The top-right minimap still shows the whole map and outlines the current viewport; left-click jumps square, right-click jumps and issues default order. Small maps still fit centered.
- **Code**: ``clientgame/game_hud.py``, ``clientgame/game_gear_hud.py``, ``clientgamegridview.py``, ``clientgame/game_input_handler.py``.
- **Docs**: player manuals, release notes.

**Fix: auto resume save failed when quitting large maps mid-game**

- **Symptom**: quitting a large map such as ``cw1-mm`` (100×100) logged ``auto save resume skipped: world too large (10000 squares)``, so “continue unfinished game” was unavailable.
- **Cause**: the save path pickled ``local_client.interface`` (pygame fonts, locks, etc.); any dump failure was then mislabeled as “world too large.”
- **Fix**: client ``__getstate__`` omits ``interface`` (UI rebuilt on load); only ``RecursionError`` / ``MemoryError`` are reported as “world too large.”
- **Code**: ``worldclient.py``, ``game.py``, ``clientgame/game_resources.py``.
- **Tests**: ``test_save_resume_pickle.py`` (including cw1-mm round-trip with a fake UI attached).


1.4.6.1
--------

**Fix / improvement: Ctrl+F2 map unit placement and art layers**

- **Fix**: main-map units/buildings were almost stuck at the top edge due to wrong world→screen conversion (minimap dots still showed); Y axis now matches square layout.
- **Mouse (display on only)**: click select; double-click same type; Shift+click add/remove; Shift+box append; empty click jumps square and clears; right-click default orders unchanged.
- **Command-card HUD**: 5×3 icon grid (bottom-right); production queue; optional ``res/ui/icons/<type_or_order>.png``.
- **Map sprites**: top-down map uses ``res/ui/map/<type>.png`` (separate from HUD icons); else colored shapes.
- **Optional unit animation**: ``res/ui/anims/<type>/`` spritesheets or optional Spine; fallback: anim → ``ui/map`` → shapes (``clientgame/game_unit_anim.py``).
- **Starter packs**: flat geometric PNGs in ``res/ui/icons/`` and ``res/ui/map/``; replace same filename to customize; regenerate via ``python tools/gen_hud_icons.py``.
- **F8 zoom + display**: current square fills the view with a sub-cell grid; mouse moves focus, selects units, box-selects, right-clicks orders onto a sub-cell.
- **Code**: ``clientgamegridview.py``, ``clientgame/game_visual_fx.py``, ``clientgame/game_input_handler.py``, ``clientgame/game_unit_control.py``, ``clientgame/game_hud.py``, ``clientgame/game_unit_anim.py``.
- **Docs**: player manuals, modding guides, layered-hotkeys.


1.4.6.0
--------

**New / improved: Ctrl+F2 visual quality (sighted top-down view)**

Compared with the old debug-style map (flat blocks, black walls, tiny dots), this release raises readability and information density:

- **Terrain and mood**: readable default colors when style has no ``color`` (plains/forest/water/mountains, etc.); high ground brightened with a slight warm bias (no harsh ×2 blowout); fog-of-war memory darkened but keeps hue; map centered with margins.
- **Structure cues**: grid lines; walls (no-exit edges) vs exits/passages drawn differently.
- **Units and resources**: distinct shapes for units/buildings/resources; team colors; selection highlight; HP bars; air markers.
- **Labels and info panel**: 1-based numeric coords (e.g. 2,7), place names and resource amounts when cells are large enough; left hover panel for terrain and unit/building basics (HP, attack/defense, etc.).
- **Readability extras**: soft fog fringes; pulsing selection; target cross + march lines; hurt/attack flashes and short particles; build/train progress rings; movement lerp (visual only).
- **Combat / gather FX**: ranged projectile dots, melee slash arcs; mining chips and store-into-building cargo flight.
- **Minimap**: top-right global overview (hidden in F8 zoom); left-click jumps square, right-click jumps and issues default order.
- **Objectives button**: top-left; left-click next, Shift+click previous (same as objectives hotkey); Esc dismisses caption.
- **Code**: ``clientgamegridview.py``, ``clientgame/game_visual_fx.py``, ``clientgame/game_display.py``.
- **Docs**: player manuals and layered-hotkeys.

**New: F4 accessibility voice toggle in menus**

- In **any menu** (including the in-game pause menu), press **F4**, or use “toggle accessibility voice” in the game menu, to turn all TTS off/on.
- **Off**: no speech; SFX and music still work—handy with Ctrl+F2 for sighted play.
- **Default on** (blind-friendly); saved in ``SoundRTS.ini`` (``speech_enabled``).
- **In-match F4 unchanged** (layered hotkeys: still Help & Query); this toggle is menu-only.
- **Code**: ``config.py``, ``lib/voice.py``, ``lib/voice_libs.py`` / ``lib/speech_accessibility.py``, ``clientmenu.py``, ``clientgame/game_resources.py``, ``msgparts.py``; TTS 5740–5743.
- **Docs**: ``player/voice-libraries.rst``, player manuals.

**New: pygame menu visuals and mouse (no wxPython)**

- Main / sub / pause menus draw a selectable list in the SDL window (default about 960×640).
- **Mouse**: hover highlight; click to select and announce; click again or double-click to confirm. Keyboard behavior unchanged.
- Blind play remains TTS + keyboard; on-screen text is pixel-drawn and **usually not available to screen readers / braille displays** (same class of limit as the in-match map view).
- **Code**: ``lib/pygame_ui.py``, ``clientmenu.py``, ``lib/screen.py``.

**New: on-screen cut-scenes / campaign synopsis / objectives**

- Campaign ``synopsis``, cut-scene ``sequence``, map ``intro``, opening objectives, and in-match objective browse (hotkey or top-left Objectives button) show text on screen.
- **Opening objectives**: always **scroll** (auto-continue; any key skips); re-check in-match via Objectives button / hotkey.
- **Cut-scenes / synopsis / intro**: local / training / vs computers only still **Enter** / **Esc**; online with two or more humans scrolls so one player cannot stall everyone.
- **Code**: ``lib/voice.py`` (``play_cutscene_line`` / ``play_scrolling_line`` / ``play_narrative_line``), ``clientmedia.play_sequence``, ``campaign.py``, ``game_interface_base.py``, ``game_resources.py``, ``game_display.py``.

**Improvement: Ctrl+F2 display toggle persisted**

- Saved as ``display_enabled`` under ``[general]`` in ``SoundRTS.ini``; restored on next launch.
- **Code**: ``config.py``, ``clientmedia.py``.

**Fix: letter-jump lag in long map lists**

- **Symptom**: After “start a game”, jumping to a map by first letter lagged ~0.8 s.
- **Cause**: Menu redraw ran a global campaign TTS scan per map name.
- **Fix**: Local fast labels + cache; drop redundant redraw after every key.
- **Code**: ``lib/pygame_ui.py``, ``clientmenu.py``.


1.4.5.9
--------

**Improvement: square ``space`` counted per alliance**

- **Before**: Capacity was shared by all sides; enemy siege filling a square blocked friendly melee/cavalry from entering.
- **Now**: Each alliance has its own budget up to ``square_width``; enemy occupancy does not use your budget. E.g. with ``square_width 12``, each side may field twelve ``space 1`` units. Allies share one budget.
- **Code**: ``worldroom.py`` (``used_square_space`` / ``have_enough_square_space``); train/spawn call sites pass the player.
- **Docs**: ``res/rules.txt``, ``mod/modding.rst``, player manuals, release notes.
- **Tests**: ``test_unit_square_space.py``, ``test_train_square_space.py``.

**Fix: gathered resources stored without a warehouse**

- **Symptom**: After gathering, workers could add resources to the stockpile even with no town hall / lumber mill / other storage building present.
- **Cause**: Land ``bring_back`` still called ``_store_cargo()`` when ``nearest_warehouse`` returned none. In 1.3.8.1 cargo was cleared and the order failed; a later rewrite incorrectly stored instead.
- **Fix**: Without a warehouse, do not store; keep cargo, notify ``order_impossible`` once, and stop. Delivery resumes after a warehouse is built.
- **Code**: ``worldorders/gathering.py``.
- **Tests**: ``test_gather_requires_warehouse.py``.


1.4.5.8
--------

**New: abstract square occupancy (``space``)**

- Unit property ``space`` (precision; decimals allowed) uses the **same units as map ``square_width``**. ``square_width 12`` means each square (e.g. a1) has size 12; ``space 1`` occupies 1 of that 12 (at most 12); ``space 0.5`` → at most 24. **Abstract capacity only**; it does not change physical collision size.
- Default ``space 0`` = unlimited abstract capacity (legacy). Capacity is per alliance (see 1.4.5.9); when your side is full, you cannot enter or train there. Voice: ``not_enough_space`` (TTS 5338); attribute label TTS 5733.
- Vanilla examples: peasant/footman ``space 0.25``; catapult ``space 1``.
- **Code**: ``definitions.py``, ``worldentity.py``, ``worldroom.py``, ``worldunit/world_movement.py``, ``worldorders/production.py``, ``worldplayercomputer_water.py``, ``msgparts.py``; ``res/rules.txt``, ``res/ui/style.txt``, ``res/ui*/tts.txt``.
- **Docs**: ``mod/modding.rst``, ``mod/mapmaking.rst``, player manuals (all languages).
- **Tests**: ``test_unit_square_space.py``, ``test_train_square_space.py``.

**New: building victory countdown (``victory_time``) and Wonder**

- Any finished building with ``victory_time N`` (seconds) starts a countdown. If the timer ends while that building still stands, its owner (and allied victory camp) wins. Destroying the building cancels the countdown and announces it.
- Vanilla ``wonder`` (Imperial Age): expensive late building; ``victory_time 300`` (5 minutes). Shortcut ``o``.
- Voice IDs 5720–5722 (timer started / cancelled / remaining); remaining cues at 120/60/30/10 s and 5…1.
- **Code**: ``building_victory.py``, ``worldunit/worldcreature.py``, ``world/world_core.py``, ``world/world_game.py``, ``definitions.py``, ``msgparts.py``; ``res/rules.txt``, ``res/ui/style.txt``, ``res/ui/tts.txt``, ``res/ui-zh/tts.txt``.
- **Docs**: ``mod/modding.rst`` (``victory_time``), player manuals.
- **Tests**: ``test_building_victory.py``.

**New: ``any_buildings`` requirement groups**

- ``requirements`` may use ``any_buildings <n> <group>_buildings``: the player must own any ``<n>`` distinct buildings of that group (AND with other plain names on the same line).
- Group membership: buildings whose simple ``requirements`` list ``<key>`` (after stripping the ``_buildings`` suffix). Example: ``requirements castle_age`` joins ``castle_age_buildings``.
- Vanilla: ``imperial_age`` and ``castle`` (keep→castle) both use ``any_buildings 2 castle_age_buildings``.
- Voice: style ``parameters.any`` / ``parameters.buildings_of`` (TTS 5730–5731); attributes “belongs to age” (TTS 5732) inferred from phase names in simple ``requirements``.
- **Code**: ``worldrequirements.py``, ``worldplayerbase/base.py``, ``worldphase.py``, ``worldplayercomputer.py``, ``clientgameorder.py``, ``attributes/display_interface.py``, ``attributes/basic_attributes.py``, ``definitions.py``, ``msgparts.py``; ``res/rules.txt``, ``res/ui/style.txt``, ``res/ui/tts.txt``, ``res/ui-zh/tts.txt``.
- **Docs**: ``mod/modding.rst`` (all languages).
- **Tests**: ``test_any_buildings_requirements.py``, ``test_tech_detail_attributes.py``.


1.4.5.7
--------

**Fix: units stuck attacking non-threatening buildings instead of enemy combatants**

- **Symptom**: While units smash a farm, town hall, or similar building, enemy combatants can walk up and kill them; the attackers keep hitting the building instead of switching.
- **Cause**: 1.4 skipped target re-scan while already engaged (performance). Buildings count as living enemies, so engagement stuck on farms. 1.3.8.1 only stuck on targets with ``menace > 0`` and re-chose when the current target had no threat.
- **Fix**: Restore 1.3.8.1 behavior—sticky engage and decision cache only for ``menace > 0``; zero-menace buildings may be re-scanned so combat units are preferred. Fighting threatening units still early-returns (hot path unchanged).
- **Code**: ``worldunit/world_ai_decision.py``.
- **Tests**: ``test_retarget_zero_menace.py``.

**Improvement: bindings distinguish Left/Right Shift (``LSHIFT`` / ``RSHIFT``)**

- Binding files may use ``LSHIFT`` or ``RSHIFT`` as modifiers in addition to generic ``SHIFT`` (do not mix ``SHIFT`` with ``LSHIFT``/``RSHIFT`` on the same line).
- Lookup prefers side-specific bindings, then falls back to generic ``SHIFT`` (e.g. ``SHIFT F9`` for the secondary voice library still works with either Shift).
- Enabled by default: ``RSHIFT C`` / ``RSHIFT B`` (copy/append **secondary** last utterance).
- ``LSHIFT C`` / ``LSHIFT B`` (primary) are **commented out** in ``res/ui/global_bindings.txt``; remove the leading ``;`` to enable them.
- **Tip:** Prefer a screen reader as the primary voice (it takes over primary duties) so ``F9``–``F12`` need not adjust the primary library. Hotkeys are nearly saturated—save keys when you can. See ``player/voice-libraries.rst``.
- **Code**: ``lib/bindings.py``, ``res/ui/global_bindings.txt``, ``hotkey_editor.py``.
- **Tests**: ``test_lshift_rshift_bindings.py``.

**Improvement: volume floor for distant square speech pan**

- **Symptom**: Square-linked passive speech (secondary library, etc.) attenuated too much for far squares and was hard to hear while playing.
- **Change**: Distance attenuation for spoken directional cues is capped near one-square loudness (slightly quieter allowed); there is always that floor no matter how far. Left/right and rear attenuation remain. Minimap alert SFX still use full distance falloff.
- **Code**: ``lib/sound.py`` (``distance_cap``), ``clientgame/game_resources.py``, ``clientgame/game_unit_control.py``.
- **Docs**: ``player/voice-libraries.rst``.
- **Tests**: ``test_spatial_voice_alerts.py``.

**Improvement: ``ai.txt`` ``build_time`` multiplier**

- New one-shot directive ``build_time <pct>`` (applied at game start, not in the script loop): percent of normal building-construction duration (``100`` = normal, ``50`` = twice as fast). Alongside ``train_time`` / ``research_time``.
- Vanilla examples: advanced/expert ``build_time 50``; nightmare ``build_time 40``.
- **Code**: ``definitions.py``, ``worldplayercomputer.py``, ``worldorders/base.py``, ``worldunit/worldcreature.py``; ``res/ai.txt``.
- **Docs**: ``mod/aimaking.rst``.
- **Tests**: ``test_ai_start_settings.py``, ``test_ai_train_research_hp.py``.

**Improvement: ``ai.txt`` ``gather_time`` multiplier**

- New one-shot directive ``gather_time <pct>``: percent of normal resource-gathering duration for computer workers (``100`` = normal, ``50`` = twice as fast). Applied in ``Worker.get_gather_time`` (distinct from the worker ``gather_time`` field in ``rules.txt``).
- Vanilla examples: advanced/expert ``gather_time 50``; nightmare ``gather_time 40``.
- **Code**: ``definitions.py``, ``worldplayercomputer.py``, ``worldunit/worldworker.py``; ``res/ai.txt``.
- **Docs**: ``mod/aimaking.rst``.
- **Tests**: ``test_ai_start_settings.py``, ``test_ai_train_research_hp.py``.


1.4.5.6
--------

**Fix: Alt+Z could only queue one extra train**

- **Symptom**: After confirming train peasant on a town hall, Alt+Z (``do_again now``) could add only one more to the queue; further presses did not grow the queue (they replaced the single queued follow-up).
- **Cause**: 1.4 limited “only one normal order behind an imperative head” to protect ``auto_explore``. Production orders (train/research) are also marked ``is_imperative``, so they were hit by mistake. 1.3.8.1 had no such limit and stacked trains correctly.
- **Fix**: ``never_forget_previous`` production orders may stack freely; the single follow-up slot still applies to normal orders behind true imperative heads (e.g. explore).
- **Code**: ``worldunit/world_order.py``.
- **Tests**: ``test_train_queue_repeat.py``.

**Fix: first Alt+Z (and similar) hitch ~0.6–1s**

- **Symptom**: After starting a match, the first Alt+Z to repeat train (etc.) freezes the game for about half a second to one second; later presses are usually fine. 1.3.8.1 Alt+G (same feature) did not hitch.
- **Cause**: Alt+Z / Alt+G both deliver a lone ``LALT`` key first (``history_stop_primary`` → ``game_tts.stop``). ``stop`` called ``needs_sapi32`` for the primary voice; with Nuance that still probed the 32-bit SAPI helper (cold-start PowerShell) ~1s on the UI thread.
- **Fix**: Nuance voices skip sapi32 probing; cache ``needs_sapi32`` results; ``stop`` skips the probe for Nuance.
- **Code**: ``lib/game_tts.py``.
- **Tests**: ``test_nuance_skip_sapi32_probe.py``.


1.4.5.5
--------

**Improvement: directional square alerts (stereo pan follows the view)**

- Square-linked passive lines (enemy spotted, casualties, scout info, combat-square alerts) pan left/right relative to the current view square (same math as minimap alert SFX).
- **Pan updates mid-utterance** when you change squares (e.g. hear “enemy at a1” from the left on b1, then move to a1 → voice centers before the next message).
- Nuance: PCM stereo gains plus live ``set_pan``; SAPI: render to a buffer and pan on the pygame voice channel.
- Nuance helper must be built as **Java 7** bytecode (runtime ``user/voices/nuance/jre``); see ``tools/nuance_ve/README.md``.
- **Code**: ``lib/voicechannel.py``, ``lib/message.py``, ``lib/game_tts.py``, ``lib/nuance_tts.py``, ``clientgame/game_unit_control.py``, ``clientgame/game_navigation.py``, ``tools/nuance_ve``, ``tools/sapi32``.
- **Docs**: ``player/voice-libraries.rst``.
- **Tests**: ``test_spatial_voice_alerts.py``.

**Improvement: narrower secondary voice duties (economy / production → primary)**

- Unit/building complete, research complete, age upgrade complete, resource stock changes, and “menu changed” now use the **primary** library.
- Secondary focuses on battlefield passives (enemies spotted, casualties, scout, combat alerts, …).
- **Code**: ``lib/message.py`` (``tts_channel``), ``lib/voice.py``, ``clientgameentity/events.py``, ``clientgame/game_resources.py``, ``clientgame/game_unit_control.py``.
- **Docs**: ``player/voice-libraries.rst``.
- **Tests**: ``test_primary_economy_voice.py``.

**Improvement: Left Alt / Right Alt filter primary vs secondary**

- **Left Alt** skips/stops the primary library; **Right Alt** skips/stops the secondary (no longer one shared Alt).
- **With secondary disabled**: both Left and Right Alt skip the current line (everything is on primary).
- Bindings: ``LALT: history_stop_primary``, ``RALT: history_stop_secondary``.
- **Code**: ``lib/voice.py``, ``clientgame/game_audio.py``, ``clientmenu.py``, ``res/ui/*_bindings.txt``.
- **Docs**: ``player/voice-libraries.rst``.
- **Tests**: ``test_secondary_alt_interrupt.py``.

**Improvement: configurable mixer buffer and sample rate (less in-match SFX stutter)**

- ``SoundRTS.ini`` ``[audio]`` adds ``mixer_buffer`` (default ``2048``) and ``mixer_frequency`` (default ``44100``), applied at startup via ``pygame.mixer.pre_init``.
- Larger buffer = stabler audio, slightly more latency: ``1024``≈23ms (prone to underruns), ``2048``≈46ms (default), ``4096``≈93ms (try if still stuttering). Invalid values snap to the nearest of ``512/1024/2048/4096/8192``.
- SFX channel count remains ``[general] num_channels`` (default ``16``; try ``32`` in very busy matches).
- **Restart the game** after changing these. Older ini files missing the keys get defaults on the next launch.
- **Code**: ``config.py``, ``lib/sound.py``, ``clientmedia.py``.
- **Docs**: ``mod/audio-management.rst``, ``player/getting-started.rst``.


1.4.5.4
--------

**Improvement: primary / secondary voice libraries and toggle**

- In-match: player ops use the **primary** library; passive events (casualties, discoveries, …) use the **secondary** library (can overlap; only Alt interrupts secondary).
- Options → Voice library settings: edit volume / pitch / rate / voice / device per library; enable or disable secondary.
- **F3 in menus** toggles secondary on/off (not in-match); when off, primary speaks everything.
- Install SAPI voices or ``voice.ini`` packs under ``user/voices``; a detected screen reader may take over primary duties.
- **Code**: ``lib/voice.py``, ``lib/voicechannel.py``, ``lib/game_tts.py``, ``lib/voice_libs.py``, ``lib/voice_packs.py``, ``clientmenu.py``, ``clientmain.py``, ``config.py``.
- **Docs**: ``player/voice-libraries.rst``.
- **Tests**: ``test_secondary_voice_toggle.py``, ``test_secondary_alt_interrupt.py``.

**Improvement: card reinforcements and AI ``starting_units`` consume population**

- Pre-mission card ``spawn`` / ``train_bonus`` units use normal ``population_cost`` (no longer free of population).
- ``ai.txt`` ``starting_units`` bonuses also consume population (same as map starting units); raise the cap with ``starting_population`` if needed.
- **Code**: ``card_loadout.py``, ``worldplayercomputer.py``.
- **Docs**: ``player/loadout-cards.rst``, ``mod/aimaking.rst``, ``mod/delayed-card-loadout.rst``, ``mod/achievement-system.rst``.
- **Tests**: ``test_card_loadout.py``, ``test_ai_start_settings.py``.

**Improvement: ``ai.txt`` train time, research time, and unit HP multipliers**

- New one-shot directives (applied at game start, not in the script loop):
  - ``train_time <pct>`` — percent of normal training duration (``100`` = normal, ``50`` = half time)
  - ``research_time <pct>`` — percent of normal research/advance duration (``80`` = 20% faster)
  - ``unit_hp <pct>`` — percent of normal HP for this computer's units (``120`` = +20% HP)
- Vanilla ``res/ai.txt`` examples: advanced ``train_time 50`` / ``research_time 80``; expert also ``unit_hp 120``; nightmare ``train_time 40`` / ``research_time 60`` / ``unit_hp 140``.
- **Code**: ``definitions.py``, ``worldplayercomputer.py``, ``worldorders/base.py``, ``worldorders/production.py``, ``worldunit/worldcreature.py``; ``res/ai.txt``.
- **Docs**: ``mod/aimaking.rst``.
- **Tests**: ``test_ai_start_settings.py``, ``test_ai_train_research_hp.py``.


1.4.5.3
--------

**Fix: intermediate computer soldiers stuck on auto-explore delaying attacks**

- **Symptom**: On small melee maps (e.g. ``jl1``), inviting an intermediate computer while the human idles produced highly unstable first-attack timing — sometimes ~6 minutes, sometimes 16–22 minutes. In 1.3.8.1 the aggressive computer reliably attacked around 7–9 minutes in the same setup.
- **Cause**: Since 1.4, ``take_order`` protects an imperative head order (``auto_explore`` is imperative): a plain ``go`` only queues and cannot displace explore. AI ``_send_explorer`` still recalled the old explorer with ``go``, failed, then kept assigning new explorers until nearly all soldiers were on ``auto_explore``, so ``constant_attacks`` had no idle fighters.
- **Fix**: ``_send_explorer`` issues ``stop`` before recall and clears surplus explorers so normally only one unit explores.
- **Code**: ``worldplayercomputer.py`` (``_send_explorer``).
- **Verification**: Headless multi-seed comparison vs 1.3.8.1; after the fix, jl1 intermediate first damage is about 5–7 minutes with ~1.5 minutes span (no more 10+ minute stalls).

**Fix: menu first-letter map jump skipped the first match and lagged when changing letters**

- **Symptom**: In Single player → Start a game on (map list), one press of a letter often landed on the second match (e.g. ``m`` → ``m2`` instead of ``m1``, ``p`` → ``pm2`` instead of ``pm1``); pressing another letter then paused about 0.7–1 second before jumping.
- **Cause**: Title speech with ``keep_key`` re-queued every auto-repeat ``KEYDOWN``, so one physical press was handled twice; remembering the last map inserted a duplicate at the front of the list, which won when it shared the typed letter. ``_first_letter`` called ``translate_sound_number`` → ``_global_lookup_text`` on map filenames, costing ~1 second to scan a hundred-entry list.
- **Fix**: Keep only the first ``KEYDOWN`` when interrupting speech and clear repeats after letter jumps; from a fresh selection, find the first match from the start of the list; remember via ``default_choice_index`` instead of a duplicate; take the first character of map names directly and look up numeric TTS ids in the local layer only.
- **Code**: ``clientmenu.py``, ``lib/voice.py``.
- **Tests**: ``test_menu_first_letter_jump.py``.


1.4.5.2
--------

**Improvement: multi-dimensional auto menace and optional rules overrides**

- Default ``menace`` is no longer raw damage: it scores damage, hit cover, cooldown, wind-up (``*_ready``), HP, armor, dodge, range, and speed for auto-targeting and square threat sums.
- Optional unit fields: ``menace`` / ``menace_vs`` (absolute fixed), ``menace_mult`` / ``menace_mult_vs`` (multiply the auto multi-dim base; still scales with upgrades).
- Tunable in ``def parameters``: ``menace_armor_weight``, ``menace_dodge_weight``, ``menace_range_weight``, ``menace_speed_weight``, ``menace_hp_ref``.
- **Code**: ``worldunit/world_attributes.py``, ``combat/targeting.py``, ``definitions.py``; ``res/rules.txt`` parameters; ``res/ui/rules_doc.txt``.
- **Docs**: ``mod/modding.rst``, ``mod/aimaking.rst``.
- **Tests**: ``test_rules_menace_targeting.py``, ``test_ai_counter_targeting.py``.

**Improvement: continuous cross-square chase (true pursuit)**

- **Before**: In chase mode, when an enemy left the square the AI issued automatic ``go`` orders to hop into adjacent squares and then attack again — still order-driven, and units could stay “attacking” without leaving the square.
- **Now**: ``chase`` keeps a single ``AttackAction`` on the locked enemy and paths through exits across squares; no automatic ``go`` spam.
- **Hold**: Spawn ``position_to_hold`` still blocks leaving the hold area for offensive / guard. Defensive / chase are exempt (chase clears hold when crossing squares). Normal ``go`` / ``attack`` still call ``stop()`` first and clear hold.
- **Code**: ``worldaction.py`` (``AttackAction._chase_toward``), ``worldunit/world_ai_decision.py``, ``worldunit/world_movement.py`` (``_must_hold``).
- **Docs**: ``player/unit-default-behavior.rst``.
- **Tests**: ``test_chase_continuous_pursuit.py``.

**Improvement: attributes screen shows live terrain-adjusted stats**

- Alt+V shows unit ``mdg_on_terrain`` / ``rdg_on_terrain`` / ``mdg_cd_on_terrain`` / ``rdg_cd_on_terrain`` and charge terrain modifiers.
- Current-square terrain ``mdg_vs`` / ``rdg_vs`` / etc. plus ``*_on_terrain`` feed the damage, cooldown, and speed readings on the attributes screen (terrain ``*_vs`` = decimal percent, e.g. ``.25`` = +25%%; unit ``speed_on_terrain`` remains absolute speed).
- **Code**: ``attributes/terrain_effective.py``, ``attributes/combat_attributes.py``, ``attributes/basic_attributes.py``, ``attributes/bonus_handler.py``.
- **Tests**: ``test_terrain_attributes_ui.py``, ``test_terrain_effective_attributes.py``.

**Fix: Tab no longer finds exits on never-scouted squares**

- **Symptom**: On squares never visited (static fog, no scout record), Tab cycling could still announce far-side exits / paths.
- **Cause**: Fog logic remembered opposite-side exits before the square was actually entered.
- **Fix**: If a square is in neither ``scouted_squares`` nor ``scouted_before_squares``, visibility / place summary stay blank; visited-then-left static fog still allows Tab.
- **Code**: ``clientgame/game_unit_control.py``.
- **Tests**: ``test_unknown_square_tab_blank.py``.

**Fix: ``order_impossible`` beep after Backspace-killing a hunt animal**

- **Symptom**: After a default attack killed a huntable animal, ``order_impossible`` played.
- **Cause**: ``AttackOrder`` treated a vanished target as failure.
- **Fix**: Mark the order complete when the target is gone or ``hp <= 0``.
- **Code**: ``worldorders/movement.py``.
- **Tests**: ``test_hunting.py`` (``test_attack_order_completes_when_huntable_target_gone``).

**Fix: neutral default order and hunt damage**

- Default order on **all** neutrals (wildlife / creep / NPC, including ``is_huntable``) is ``go`` — approach / claim; no AttackAction.
- Attack neutrals with imperative (Ctrl+Backspace, or ``go`` then Ctrl+Enter). Owned ``is_huntable`` still defaults to ``attack`` (slaughter); plain attack deals damage.
- Only imperative attack lets AI treat neutrals as auto-engage targets.
- **Code**: ``worldunit/world_ai_decision.py``, ``worldunit/worldcreature.py``, ``worldunit/worldworker.py``, ``worldunit/world_order.py``.
- **Docs**: ``player/hunting.rst``, ``player/unit-default-behavior.rst``.
- **Tests**: ``test_neutral_no_auto_attack.py``, ``test_neutral_go_and_hunt_attack.py``, ``test_claimable_pasture.py``, ``test_hunting.py``.

**Fix: Computer player perception update crash (missing ``_buckets``)**

- **Symptom**: Mid-game (especially with ``computer_only`` map AI, allied AI teammates, or after loading a save) could crash in the main-loop perception stage with ``AttributeError: 'Computer' object has no attribute '_buckets'``.
- **Cause**: The player spatial-grid index ``_buckets`` was initialized only in the wrapper ``Player.__init__``; save/load strips that cache field; allied-vision bulk visibility checks (``bulk_visibility_check``) call allies' ``_potential_neighbors``, which raised if a ``Computer`` did not yet hold ``_buckets``.
- **Fix**: Pre-initialize ``_buckets`` in ``BasePlayer.__init__`` with the other perception caches; ``_potential_neighbors`` falls back to an empty dict when missing; ``update_alliance`` clears the ``allied_vision`` instance cache so alliance changes do not keep stale ally lists.
- **Code**: ``worldplayerbase/base.py``, ``worldplayerbase/perception.py``, ``worldplayerbase/__init__.py``.
- **Tests**: ``test_meteors_computer_only.py``, ``test_phase3_parity.py``, ``test_neutral_passive_creep.py``.


1.4.5.1
--------

**Improvement: terrain cover, per-unit modifiers, and percent notation**

- ``rules.txt`` ``class terrain`` now supports ``cover <ground> <air>``, same as ``speed``: a map line ``terrain marsh h8`` inherits default cover; per-square map ``cover`` lines still override.
- Terrain can modify **unit types** via ``speed_vs``, ``cover_vs``, ``dodge_vs``, ``mdg_vs``, ``rdg_vs``, ``mdg_cd_vs``, ``rdg_cd_vs`` (e.g. ``speed_vs knight .25 archer .5``). You may use ``*_vs`` alone without a global ``speed``/``cover``.
- Those ``*_vs`` fields and unit ``mdg_on_terrain`` / ``rdg_on_terrain`` / ``mdg_cd_on_terrain`` / ``rdg_cd_on_terrain`` (and ``charge_*_terrain``) now use **0–1 decimal percents** (``.5`` = ±50%%, ``.1`` = ±10%%) relative to the unit's current base damage or cooldown.
- ``speed_on_terrain`` remains an **absolute speed** override (unlike percent ``speed_vs``).
- Map ``speed`` / ``cover`` still apply to **all** units on a square; per-unit differences belong in terrain or unit defs in ``rules.txt``.
- **Code**: ``worldterrain.py``, ``lib/square_terrain_rules.py``, ``world/world_map.py``, ``combat/hit_miss.py``, ``combat/damage_calculation.py``, ``combat/attack_action.py``, ``worldunit/world_movement.py``; random maps emit ``cover`` lines (``rmg_templates.terrain_cover_line``).
- **Docs**: ``mod/building-land-terrain.rst``; ``res/ui/editor_palette.txt`` comments.
- **Tests**: ``test_terrain_cover_defaults.py``, ``test_terrain_unit_vs.py``, ``test_unit_on_terrain_percent.py``; ``test_combat_terrain_modifiers.py`` updated to percent cases.

Bug fixes and voice/audio UX improvements:

**Fix: melee/ranged attack cooldown (``mdg_cd`` / ``rdg_cd``) slower than rules specify**

- **Symptom**: With 1 second cooldown in rules (e.g. peasant ``mdg_cd 1``), actual attack interval was noticeably longer than in 1.3.8.1 (~1.5 s vs ~1.2 s; the latter is only 300 ms tick quantization).
- **Cause**: (1) When ``mdg_ready`` / ``rdg_ready`` is 0, the prep branch still consumed an extra tick before striking; (2) instant hits (``mdg_delay`` / ``rdg_delay`` 0) were forced through a 100 ms minimum delay in ``_schedule_ballistic_hit``; (3) ``attack_action.aim()`` and ``damage_effects._schedule_ballistic_hit`` both set cooldown, with the second write after the delay extending ``next_attack_time`` further.
- **Fix**: Skip prep when ``ready=0`` and attack immediately; no 100 ms floor for instant hits; set cooldown only once in ``attack_action.aim()`` when the attack starts.
- **Note**: ``charge_mdg_cd`` / ``charge_rdg_cd`` use a separate path (immediate ``receive_hit``, no prep/ballistic scheduling) and were not affected by these three issues; mixed charge + normal-attack pacing improves indirectly via the normal-attack CD fix.
- **Code**: ``combat/attack_action.py``, ``combat/damage_effects.py``.
- **Tests**: ``test_attack_cooldown_timing.py``.

**Improvement: go-order rejection and voice feedback on impassable terrain**

- When a ground unit orders ``go`` / ``patrol`` to a square with ``is_ground 0``, or an air unit to ``is_air 0``, the order is rejected at queue time with "ground is impassable" or "air is impassable" (``order_impossible`` + ``ground_impassable`` / ``air_impassable``).
- Terrain with a ``passable_units`` whitelist: units not on the list are rejected on ``go`` with "\<unit type\>, cannot pass" (e.g. "footman, cannot pass", "knight, cannot pass"); whitelisted types (including via ``is_a``) still work.
- Existing checks unchanged: pure water for ground units, land for water units, unfinished bridge scaffold, etc.
- **Code**: ``worldorders/base.py`` (``_ground_air_impassable_reason``, ``_terrain_impassable_reason``); ``lib/square_terrain_rules.py`` (``terrain_name_at_square``, ``passable_units_denied_reason``); ``clientgameentity/events.py`` (unit title + "cannot pass" in ``on_order_impossible``).
- **Voice**: ``res/ui/style.txt`` ``messages`` — ``ground_impassable`` 4979, ``air_impassable`` 5700, ``passable_units_denied`` 5701; EN/ZH ``tts.txt`` entries included.
- **Docs**: ``mod/building-land-terrain.rst`` passability section.
- **Tests**: ``test_water_impassable_order.py``.

**Fix: nameless fog ghost after unit suicide**

- **Symptom**: After a unit suicides, Tab-cycling targets in the same square could still select an object with no readable name.
- **Cause**: After death ``place is None``, fog-of-war memory was not cleared in time; memory objects could have a ``title`` (fog suffix) but an empty ``short_title``, yet Tab still treated them as selectable.
- **Fix**: ``perception.py`` forgets memory when ``initial_model.place is None``; units leaving perception are not memorized when ``place is None`` or when they are the player's own dead units; ``game_unit_control.py`` ``is_visible`` requires a non-empty ``short_title``.
- **Tests**: ``test_suicide_fog_ghost.py`` (corpse fog memory and ambient audio paths preserved).

**Fix: wall HP flickering up and down while attacking**

- **Symptom**: Attacking ``wall`` and other ``is_repairable`` buildings could make HP or life-change sounds rise and fall intermittently.
- **Cause**: Walls inherit ``is_repairable=True`` from buildings, so attack / repair / capture-threshold logic could interact; fog HP sync (``_sync_memory_hp_from_live``) without carrying ``previous_hp`` across perception/memory view swaps caused false life-change feedback.
- **Fix**: ``world_order.py`` / ``worldcreature.py`` / ``worldworker.py`` — enemy repairable buildings default to ``go``, imperative default to ``attack``; repair paths guarded with ``not is_an_enemy(target)``; ``game_navigation.py`` preserves HP tracking on fog updates (``_take_hp_tracking`` / ``_apply_hp_tracking``).
- **Tests**: ``test_imperative_attack.py`` (imperative attack on walls).

**Fix: normal go order incorrectly interrupting imperative attack**

- **Symptom**: While a unit is force-attacking a target (e.g. town hall), issuing a normal ``go`` stopped the attack, yet group select (e.g. F) still announced "attacking the town hall, go to \<square\>" — behavior and voice were inconsistent.
- **Cause**: ``take_order`` with ``forget_previous=True`` called ``cancel_all_orders()``, removing the imperative attack and queuing ``go``, while ``AttackAction`` could remain on the unit.
- **Fix**: While an imperative order is active, normal commands (except ``stop``) are auto-queued (``forget_previous=False``) without replacing the imperative head; the unit finishes the forced attack before executing the follow-up. Only **one** queued command is allowed after an imperative order; a new normal command **replaces** the existing queued one (same as 1.3.8.1).
- **Code**: ``worldunit/world_order.py`` ``take_order``.
- **Tests**: ``test_imperative_attack.py`` (``test_normal_go_queues_behind_imperative_attack``, ``test_only_one_queued_order_behind_imperative_attack``, etc.).

**Improvement: unit behavior voice descriptions**

- After Tab-selecting a target, Ctrl+Backspace or go + Ctrl+Enter confirms "attack \<target\>" instead of "go" for enemy units/buildings.
- Hotkey group select (e.g. F for footmen): "You control N footmen attacking the town hall"; if moving while fighting, appends "go to c6".
- **Code**: ``clientgameentity/base.py`` ``_attack_action_title_msg``; ``properties.py`` ``orders_txt``; ``game_orders.py`` ``_say_validate_confirmation`` / ``_say_default_confirmation``; ``game_unit_control.py`` ``say_group``.
- **Tests**: ``test_attack_orders_txt.py``, ``test_imperative_attack.py``.

**Improvement: layered battle shouts**

- Three layers: ``shout_bg`` (battlefield background), ``shout_unit`` (unit voice), ``shout_event`` (first clash / charge / crit highlights); global and per-square cooldowns; ``formation_sound_queue`` staggers bursts so shouts do not stack with hit sounds in the same frame.
- **Code**: ``battle_shout_audio.py``, ``combat.py``, ``formation_sound_queue.py``.
- **Docs**: ``mod/battle-shouts.rst``.
- **Tests**: ``test_battle_shout_audio.py``.

**Improvement: P0–P2 audio engine refactor**

- **Correction**: early drafts wrongly described P0–P2 as ambient/combat/alert *priority tiers*; they are **three refactor phases** for the audio engine, separate from layered battle shouts above and from ``psounds.play(..., priority=…)`` preemption. See ``mod/audio-management.rst``.
- **P0 structure**: ``lib/music_resolver.py`` centralizes menu/game/battle/victory/defeat lookup; ``sound_cache.clear_decoded()`` on mod/map switches; instance-state fixes for ``SoundSource`` / ``SoundManager``.
- **P1 UX**: separate ``audio/sfx_volume`` from voice ``main_volume``; non-blocking voice wait (event pump); unified menu-music fallback.
- **P2 polish**: ambient LFO smoothing; ``lib/battle_music.py`` state machine; ``music_resolver`` cleanup; game SFX under ``ui/`` supports ``.ogg`` / ``.wav`` / ``.mp3`` (``.ogg`` preferred) plus hot preload (``preload_sounds`` / ``tick_preload``).
- **Hotkeys**: Home/End for game SFX; Alt+Home/Alt+End for music.
- **Tests**: ``test_music_resolver.py``, ``test_audio_settings.py``, ``test_voice_pump.py``, ``test_ambient_stereo_volume.py``, ``test_battle_music.py``, ``test_sfx_formats.py``.

1.4.5.0
--------

Configurable terrain, transport containers, ``attack_inside_chance``, and random maps:

**Configurable square terrain**

- Terrain is ``class terrain`` in ``rules.txt`` plus matching ``style.txt`` defs; no engine-wide default terrain on every cell.
- Map ``terrain <name>`` applies passability, water, speed, and high ground from rules; ``class building_land`` extends meadows and build sites.
- Map editor and sub-cell ``square/x,y`` syntax: ``mod/building-land-terrain.rst``.

**Transport containers**

- ``passenger_attack_types``: unit types that may attack outside targets while inside the container.
- ``load_bonus``: per loaded unit, add stats to the container.
- ``passenger_bonus``: stats added to the passenger while inside; removed on unload. Same syntax as ``load_bonus``; can be combined with ``load_bonus``.

**``attack_inside_chance``**

- Open-container property: outside attacks hit passengers inside at this percent (e.g. wall ``attack_inside_chance 40``).

**Random map generator**

- Built-in templates list every ``rmg_terrain 1`` terrain from rules; placement uses rules properties.
- Custom ``random_map_template`` files in ``cfg/randommap/`` or ``mods/.../randommap/``.
- Share codes: ``RMG1`` (built-in abbreviations) / ``RMG2`` (full custom names).

See ``mod/building-land-terrain.rst``, ``mod/randommap.rst``, ``mod/modding.rst`` (Transport containers); tests ``test_transport_bonus.py``, ``test_attack_inside_chance.py``, ``test_randommap.py``.

**Building bridges on water**

- Workers can lay ``wooden_bridge`` spans tile-by-tile on rivers, lakes, and oceans (``is_buildable_on_water_only`` + ``bridge_terrain bridge_deck``).
- Scaffold phase: walk-on build, no passage until complete; finished spans link to shore / other decks; neutral for all players.
- Site TTS matches other ``buildingsite`` entries; footsteps use ``bridge_deck`` / ``big_bridge`` ``ground wood``.
- Docs: ``mod/water-bridge-building.rst``; tests: ``test_bridge_terrain.py``.

**Unit combat modifiers on terrain**

- ``mdg_on_terrain`` / ``rdg_on_terrain``, ``mdg_cd_on_terrain`` / ``rdg_cd_on_terrain``, ``charge_mdg_terrain`` / ``charge_rdg_terrain``, ``charge_mdg_cd_on_terrain`` / ``charge_rdg_cd_on_terrain``: per-terrain attack, cooldown, and charge bonuses for the **attacker's current square** (same ``terrain value …`` list syntax as ``speed_on_terrain``).
- Negative damage modifiers weaken attacks; positive ``*_cd_on_terrain`` lengthens cooldown.
- Docs: ``mod/building-land-terrain.rst``; tests: ``test_combat_terrain_modifiers.py``.

**Terrain footsteps and falling sounds**

- ``move_on_<key>`` / ``falling_on_<key>`` now accept **terrain type names** (e.g. ``ocean``) and ``style.txt`` ``ground`` categories (e.g. ``water``, ``grass``); the type name is tried first.
- Fix: on terrains without ``ground`` (e.g. ``ocean``), ``falling_on_ocean`` previously never matched and only the generic ``falling`` played.
- Docs: ``mod/modding.rst`` (Combat sound system); tests: ``test_falling_terrain_sound.py``.

**Battle shouts (layered playback)**

- Three layers on combat: battlefield background, unit voice, event highlights; global/per-square cooldowns.
- ``ui/style.txt``: ``shouts`` on ``def walking_unit``; triggers when either side has ≥5 fighting units in the square.
- Code: ``battle_shout_audio.py``, ``combat.py``, ``formation_sound_queue.py``; tests: ``test_battle_shout_audio.py``.
- Docs: ``mod/battle-shouts.rst``.

1.4.4.9
--------

Fixed a bug where the minimum effective charge distance was not working.

Updated the documentation.

1.4.4.8
--------

Sub-cell terrain for map authors and the map editor:

Sub-cell terrain inside a square

- Terrain commands can target an area inside a square with ``square/x,y`` syntax, for example ``high_grounds a1/1,1 a1/1,2``.
- ``subcell_precision N`` controls the subdivision. It defaults to ``3`` and accepts values from ``2`` to ``20``.
- Supported commands: ``terrain``, ``high_grounds``, ``speed``, ``cover``, ``water``, ``ground`` and ``no_air``.
- Combat, movement, terrain speed, cover and high-ground checks can use the unit's actual sub-cell.

Zoom browsing and editor behavior

- Zoom-mode map browsing announces the current sub-cell terrain, including partial high ground.
- In the experimental map editor, Enter applies the selected terrain to the current sub-cell while zoom mode is enabled.
- Saved maps write sub-cell overrides with ``square/x,y`` syntax.

1.4.4.7
--------

Hero XP threshold formulas (``xp_threshold_growth``) and post-level-up XP reset (``level_up_reset_xp``):

``Hero XP threshold formulas (``xp_threshold_growth``)``

- Hero defs can set ``max_level`` + ``xp_threshold_growth``; ``rules.txt`` load auto-fills ``xp_thresholds`` so modders need not list dozens or hundreds of cumulative XP values by hand.
- Curve types: ``linear``, ``quadratic``, ``polynomial``, ``geometric`` (see Heroes in ``modding.rst``).
- Backward compatible with explicit ``xp_thresholds`` (explicit list wins). Child defs can ``is_a`` inherit ``xp_threshold_growth`` and override only ``max_level``.
- Implementation: ``soundrts/xp_threshold_growth.py``, ``soundrts/definitions.py``; tests: ``test_xp_threshold_growth.py``.

``Post-level-up XP reset (``level_up_reset_xp``)``

- Optional ``level_up_reset_xp 1`` on hero defs: current XP becomes 0 after each combat level-up; default ``0`` keeps cumulative XP.
- When ``1``, prefer per-level ``xp_thresholds``, not cumulative totals.
- Implementation: ``soundrts/worldunit/world_status_update.py``; tests: ``test_level_up_combat_stats.py``.

1.4.4.6
--------

Mod sound naming cleanup, unified skill system, generic skill effects, skill target filters and -tag exclusions, level-up stat scaling, level skill unlocks, campaign hero carryover, backpack item use sounds, custom ready/prep sounds, backpack/equipment hotkey toggle, hero starting level and level-0 XP display:

Attack sound key rename

- ``ui/style.txt`` attack sounds now prefer ``mdg`` / ``rdg`` keys:
  ``launch_mdg`` / ``launch_rdg``, ``mdg_hit`` / ``rdg_hit``,
  ``mdg_hit_vs`` / ``rdg_hit_vs``, ``mdg_missed`` / ``rdg_missed``,
  and ``mdg_dodge`` / ``rdg_dodge``.
- Charge sounds use ``launch_charge_mdg`` / ``launch_charge_rdg`` and
  ``charge_mdg_hit`` / ``charge_rdg_hit``.
- Bundled ``style.txt`` files have been migrated; old ``matk`` / ``ratk`` keys remain compatible as fallback.

Custom ready sounds

- Skills with ``ready \<seconds\>`` can define ``ready \<sound\>`` on the skill style; manual and automatic triggers play it when prep starts.
- Normal attack prep can play unit style ``mdg_ready`` / ``rdg_ready`` sounds.

Unified skill system

- One ``class skill`` can be both manually used and auto-triggered; no separate twin lists required.
- Skill fields: ``auto_trigger 1``, ``manual_use 1`` (default 1), ``trigger_timing``.
- ``trigger_timing``: ``on_hit`` | ``on_attack`` | ``on_attack_replace`` | ``on_damaged``.
- Learned skills live in ``can_use_skill``; the command menu shows only ``manual_use 1`` skills.
- Legacy lists still work: ``active_trigger_skills``, ``attack_trigger_skills``,
  ``attack_replace_skills``,   ``passive_trigger_skills`` remain compatible alongside the new fields.

Generic skill effects

- Fixed damage ``harm_target N`` / ``harm_area N R``; combat damage ``harm_target mdg`` / ``harm_area mdg R`` (full pipeline).
- Combos ``burst mdg N (interval X)`` or `` (delays …)``; knockback ``push``; ``buffs`` / ``debuffs``; ``deploy``; ``summon``.
- Legacy ``teleportation`` / ``recall`` / ``conversion`` / ``raise_dead`` / ``resurrection`` still work.
- Trigger rates, HP conditions, attack-start buff/debuff lists remain compatible; see ``mod/skills-and-effects.htm``.

``Target type filters and exclusions (``-tag``)``

- ``class skill`` supports ``harm_target_type`` on ``burst`` / ``harm_target`` / ``harm_area`` / ``push``; default enemies only when unset.
- Prefix ``-`` excludes a tag (e.g. ``-building``). Applies to ``harm_target_type``, ``heal_target_type``, ``mdg_targets`` / ``rdg_targets``, buff/debuff ``target_type``.
- Diplomacy exclusions: ``-enemy``, ``-allied``, ``-neutral``.
- Examples: ``harm_target_type enemy unit -building``; ``heal_target_type unit -undead``; ``mdg_targets -building``.

**Level-up stat bonuses (``*_per_level``)**

- Units can set ``\<stat\>\_per_level`` in ``rules.txt`` for most combat, life, mana, heal/harm, and regen stats; each level up adds one step.
- Examples: ``hp_max_per_level``, ``mdg_per_level``, ``charge_mdg_per_level``, ``mdg_crit_rate_per_level``, ``mana_max_per_level``, ``heal_cd_per_level``, etc.
- Campaign hero restore reapplies cumulative bonuses up to the saved level.

Hero starting level and status display

- ``level`` / ``xp`` on hero defs in ``rules.txt`` (requires ``xp_thresholds``); ``level \> 1`` applies cumulative ``*_per_level`` on spawn.
- ``level 0``: start below level 1; Tab status shows level 0 and XP toward ``xp_thresholds[0]``.
- Heroes with ``xp_thresholds`` always announce level in Tab status (including 0 and 1).

``Full heal on level up (``level_up_heal_full``)``

- Optional ``level_up_heal_full 1`` on hero defs: restore full HP and mana on each level up; default ``0`` keeps incremental HP/mana gain only.

Level skill unlocks and skill books

- Unit ``level_skills \<level\> \<skill\> …``: auto-add to ``can_use_skill`` when that level is reached (with voice notify).
- Unit ``learn_level_skills``: extra book-learning level gate (strictest with item ``learn_level``).
- Skill books: permanent learn via backpack ``use_item``; pickup does not grant when gated.
- Do not duplicate the same skill on ``level_skills`` and a book.

Campaign hero carryover

- Hero defs: ``campaign_carryover 1`` (optional ``campaign_carryover_stats``, ``campaign_carryover_inventory``, ``campaign_carryover_id``).
- On victory, level/XP and backpack saved to ``user/campaigns.ini``; next chapter restores; co-op does not persist.
- Optional ``hero_min_level 13:2 …`` in ``campaign.txt`` for per-chapter level floors.

Backpack item use sounds (style.txt)

- Same three-level lookup as pickup/drop: item ``use`` / ``on_use`` → unit ``use_\<item type\>`` → global ``item_used`` (``def thing``).
- Sounds play only after server-confirmed success; no optimistic "used" voice on Enter.
- Skill books: use sound + skill title + ``skill_learned``; other consumables: item title + "used".
- Consumables are removed from inventory on success; skill-book ``unequip`` no longer strips permanently learned skills.

Backpack / equipment hotkeys

- Shift+V cycles between backpack and equipment (classic and layered); Ctrl+V removed; layered F3 still works.

Docs: ``mod/modding.rst``, ``mod/modding.rst``, ``mod/skills-and-effects.htm``, ``mod/campaign-hero-carryover.htm``
Tests: ``test_level_skills.py``, ``test_level_up_combat_stats.py``, ``test_campaign_hero.py``, ``test_wuxia_skills.py``, ``test_worldskill_deploy.py``, ``test_target_type_exclusions.py``, ``test_hit_vs_buff_sounds.py``, ``test_damage_seq_burst.py``,
``test_changelog_138x.py``, ``test_skill_trigger_sounds.py``, ``test_inventory_backpack.py``


1.4.4.5
--------

Random map HoMM/Civ5-style gameplay, default capture order, AI amphibious ops, Ctrl+Shift+F4 scoring fix, hotkey mapping editor:

Random map: HoMM / Civ5-inspired

- victory mode menu: conquest / economic / exploration / survival (TTS 5425–5430)
- map POI: ancient ruins, capturable barracks, central creeps, optional treasure
- share codes: 11th victory field; ``res/rules.txt``: ``ancient_ruin``, ``captured_barracks``
- docs: ``player/英雄无敌与文明5玩法说明.htm``; ``randommap.rst``
- tests: ``test_randommap.py``

Default capture order (can_capture)

- ``capture_hp_threshold 100``: ``can_capture 1`` → default occupy; ``can_capture 0`` → attack/move only
- thresholds below 100 still require combat to capture threshold
- docs: ``mod/modding.rst``; players ``player/unit-default-behavior.htm`` §4
- tests: ``test_capture_default_order.py``

AI cross-water operations

- amphibious gathering, transport assaults, naval upkeep on water maps
- tests: ``test_worldplayercomputer_water.py``, ``test_ai_naval_m3.py``

Train: scale batch to remaining population

- insufficient pop headroom when batch training → train as many as fit (e.g. 5 requested, 3 pop → 3 trained); zero headroom still fails
- ``worldorders/production.py`` (``TrainOrder._max_train_count_for_population``)
- tests: ``test_train_population.py``

Fix: Ctrl+Shift+F4 view switch vs scoring

- pin scoring human; no AI/passive victory rewards after switch; baseline of defeated scoring enemies at first switch
- tests: ``test_change_player_scoring.py``

Hotkey mapping editor

- Options → Key mapping (sibling of Hotkey scheme); ``hotkey_remapping_menu.py``, ``hotkey_editor.py``, ``hotkey_catalogs.py``
- layered 8 layers + classic ~179 bindings; per-mod ``user/hotkey_overrides/{mod_key}.json``; effective next game start
- search, advanced variants, alias keys (``binding_id@default_key``), clipboard import/export
- catalog TTS 5500–5684; classic advanced variants complete; control-group label fixes
- labels: Alt+Space → first-person mode; Ctrl+F2 → display toggle
- docs: ``mod/hotkey-mapping-editor.htm``, ``player/layered-hotkeys.htm``
- tests: ``test_hotkey_editor*.py``, ``test_hotkey_catalog_tts.py``, ``test_hotkey_editor_mod_isolation.py``

1.4.4.4
--------

Delayed loadout cards, scoring & grades, per-faction achievements, meta progress, CrazyMod, UX fixes:

Delayed pre-mission cards

- ``cards.txt``: ``delay \<seconds\>``, ``delay_minutes \<n\>`` — schedule effects after in-game time (``world.schedule_after``, respects ``timer_coefficient``)
- ``tech \<upgrade_id\>`` on cards; combinable with ``spawn`` / ``resource`` under one shared delay
- voice at apply: effects after N minutes/seconds; at fire: loadout card effect triggered (TTS 5387–5393)
- vanilla: ``card_reinforcements_delayed`` (3 footman after 10 min), ``card_delayed_melee_weapon`` (``melee_weapon`` after 8 min)
- achievements: ``reinforcement_contract`` → delayed reinforcements; ``defeat_expert`` → delayed melee weapon card
- docs: ``mod/delayed-card-loadout.htm`` (players: ``player/loadout-cards.htm``)
- tests: ``test_cards.py``, ``test_card_loadout.py`` (``-k delay`` / ``-k delayed``)

Post-game score & letter grades

- docs: ``mod/score-grading-system.htm`` (players: ``player/score-and-grades.htm``)
- base seven dimensions cap at 800; AI defeat bonus is extra and excluded from the percent denominator
- defeat grade capped at D (``grade_total`` max 479)
- win + utilization < 50%: frugal efficiency dimension (TTS 5251)
- mining on maps without deposit capacity: proportional to reference gather (1000 = 100 pts); campaign no-deposit maps unchanged
- survival 0 if no units produced; building loss/demolition 5 pts per building (was 10)
- removed unused legacy score helpers from ``worldplayerbase/resources.py``
- tests: ``test_score_breakdown.py``

Achievements & rank data

- Lieutenant (``rank_lieutenant``): 200 medals, 1 loadout slot
- ``defeat_beginner`` repeat medal 8; ``perfect_survival`` requires survival ≥90 and building defense ≥90

Fixes

- worker ``can_gather all``: attribute UI no longer duplicates “all” when deposit and building lists are both ``all``
- tests: ``conftest`` restores ``res.mods`` after mod-switching tests
- loadout / random-faction UX; NPC defeat broadcast gated by ``broadcasts_defeat_and_quit``

Per-faction & meta progress

- ``achievements_per_faction 1``, ``\_meta.json``, ``scope meta``; campaign excluded

CrazyMod 9

- per-faction milestones, meta tiers, balance tweaks

Documentation (player / developer)

- Index: ``help-index.htm``, ``player/README.htm``, ``mod/README.htm``

Campaign hero carryover (rules-driven)

- ``rules.txt``: ``campaign_carryover 1`` (optional ``campaign_carryover_id``, ``campaign_carryover_stats``, ``campaign_carryover_inventory``)
- ``campaign.txt``: ``hero_min_level 13:2 …`` for chapter floor levels
- saved on victory to ``user/campaigns.ini`` (``hero_\<id\>\_xp`` / ``\_level`` / ``\_inventory``); restored next chapter; co-op does not persist
- independent of ``campaign_flag`` / ``add_inventory_item``; see ``modding.rst``, ``mapmaking.rst``, ``mod/campaign-hero-carryover.htm``
- implementation: ``soundrts/campaign_hero.py``; tests: ``test_campaign_hero.py``

Fixes & voice

- lanes maps: ``has_entered`` with 1-based coords (e.g. ``8,2``) no longer collides with 0-based grid keys; ruin triggers work
- text inputs (share code, seed, etc.): Ctrl+V paste via pygame-ce clipboard API
- HoMM/Civ5 and campaign side-quest TTS moved from 5107–5123 to 5425–5441 to avoid ID conflicts

1.4.4.3
--------

Achievements and armory (phases 2–3: medals, ranks, cards, pre-mission loadout):

- new main-menu Achievements entry: achievement list + armory (rank, honors, medal total, card charges)
- after skirmish / random-map vs computer, ``achievements.txt`` unlocks are evaluated; voice for unlocks, medals, cards, rank promotion, and extra loadout slots
- progress is saved per mod: ``user/achievements/\<mod\>.json``
- pre-mission card loadout: Single player → Start on map → Start, then pick up to N cards by rank (Lieutenant = 1 slot, Captain = 2, … in ``titles.txt``); TrainingGame only (custom or random map vs AI — not campaign or multiplayer)
- effects apply at game start: bonus resources and/or units near your start; one charge spent per card used
- card spawns do not use population; random faction spawns use faction equivalents
- fix: loadout cards were not applied because the local player was only detected after ``GameInterface`` existed; now applied after map load, before the interface opens
- armory: browsing a card speaks its effect (start bonus, spawns, required rank if locked)
- repeat completion: meeting an already-unlocked achievement again grants ``repeat_medal \<n\>`` medals only (no card, honor, or unlock voice); medals still advance rank
- mod opt-out: ``achievements_enabled 0`` in ``rules.txt`` hides the menu entry and skips loadout / post-game processing
- ``AI ``starting_units`` bonuses in ``ai.txt`` do not consume population`` (map starts still do); ``starting_population`` is unchanged
- data: ``res/achievements.txt``, ``res/cards.txt``, ``res/titles.txt``; TTS ids 5244–5367, etc.
- docs: ``achievement-system.htm`` (``achievement-system.htm``)
- tests: ``test_achievements.py``, ``test_cards.py``, ``test_titles.py``, ``test_card_loadout.py``

1.4.4.2
--------

AI counter targeting (``counter_skill`` in ``ai.txt``):

- computer units use ``mdg_vs`` / ``rdg_vs`` (and ``is_a`` inheritance) when picking targets and sending attacks
- new ``counter_skill \<0-100\>`` script command: ``0`` = ignore counters (``menace`` only), ``100`` = always pick the best counter; values in between blend both
- vanilla tiers in ``res/ai.txt``: beginner ``25``, intermediate ``50``, advanced ``75``, expert ``90``, nightmare ``100``; omitted in a mod script defaults to ``100``
- new ``starting_resources`` / ``starting_units`` in ``ai.txt``: bonus resources and units added on top of the map start for invited computers (same syntax as map commands; applied once at game start, not in the script loop)
- new ``starting_population`` in ``ai.txt`` and maps: bonus population cap (plain integer, not ×1000) added on top of houses/units; still capped by ``global_population_limit``
- vanilla bonus starts: intermediate +50/+50 resources; advanced +100/+100 and 2 footman 2 archer; expert +200/+200 and 5/4/2 army; nightmare +400/+400 and 8/6/4 army
- docs: ``doc_src/src/en/aimaking.rst``, ``doc_src/src/zh/aimaking.rst``
- tests: ``test_ai_counter_targeting.py``, ``test_ai_loader_and_menu.py``, ``test_ai_start_settings.py``

1.4.3.9
--------

Layered interface hotkeys (global base + per-mode layer):

- single ``bindings.txt`` split into ``global_bindings.txt`` and seven mode files (unit/building/command/skill/help/map/diplomacy); load order: global → current mode → ``cfg/bindings.txt`` → mod append
- F-key switching: F1 unit↔building, F2 command↔skill, F3 inventory↔equipment, F4 help & query, F12 diplomacy, ESC enter/exit map browse; mode name announced on switch
- global layer keeps resources (z/x/SHIFT z/c), movement, square jumps, command confirm, F9/F11, etc.; former F1/F4 help and direct F12 diplomacy now enter dedicated overlay modes
- unit mode: workers ``s``/``w`` (was ``d``/``e``); soldiers 1–7 on ``d/e``…``;``/``p``; building mode slots ``building1``–``building16`` (``d/f/g/h/j/k/l/;`` + ``e/r/t/y/u/i/o/p``)
- command mode 30-slot index hotkeys; map mode ``f/g/m/p`` cycles deposits/meadows/passages on current square (no square jumps); ESC to map announces square summary and silently restores last map target
- mod ``style.txt``: ``keyboard worker``, ``keyboard soldier1``–``7``, ``keyboard building1``–``16``; ``bindings.txt`` body is now a compatibility stub
- inventory/equipment/attributes sub-screens call ``restore_active_bindings`` on exit; editor bindings unchanged
- classic single-file hotkeys: `````[general] layered_hotkeys = 0``` in ``user/SoundRTS.ini`` (default ``1`` = layered); or main menu Options → Hotkey scheme — Layered hotkeys / Classic hotkeys (effective next game); classic loads ``legacy_bindings.txt``, no F-key mode layers, ESC does not enter map browse
- mods may customize each scheme: layered via ``ui/*_bindings.txt`` or append ``ui/bindings.txt``; classic via ``ui/legacy_bindings.txt`` or append ``ui/bindings.txt``
- docs: ``../player/layered-hotkeys.htm``, ``../player/layered-hotkeys.htm``
- tests: ``test_layered_bindings.py``, ``test_map_browse_target_persist.py``

Age of Empires DE-style campaigns (single-player + co-op):

- single-player: mission browser (``synopsis``, five difficulty tiers persisted, completed/locked chapters, retry); enemy HP/damage scale by tier (Standard + solo = 100%)
- co-op: story-mission multiplayer (player slots + allied AI partners, shared intro/cutscenes/objectives, no treaty); difficulty and human count scale enemies; campaign TTS auto-loaded for localized place names
- see ``../player/campaign-menu.htm`` (``../player/campaign-menu.htm``)
- tests: ``test_changelog_1429_coop_campaign_difficulty.py``, ``test_changelog_1429b_campaign_browser_difficulty.py``, ``test_changelog_1429c_coop_story_mission.py``, ``test_changelog_1429d_coop_player_slots.py``, ``test_coop_campaign_place_names.py``

1.4.3.8
--------

Build fields, progressive objectives, and Zerg creep tumors:

- ``build_field_radius`` (tile BFS) vs ``build_field_radius_m`` (meters from `` (x,y)``); meter providers paint marks when ``build_field_persists`` / ``build_field_spreads`` — fixes Hatchery-only meter creep build checks
- Trigger ``register_objective`` registers primary numbers for victory without F9/voice; victory uses ``\_required_objective_numbers`` vs ``\_completed_objective_numbers`` (no premature win when goals are revealed one-by-one)
- F9 / ``add_objective``: "Primary objective N:" when multiple goals; colon after number; single goal omits number
- StarCraft mod: Queen Spawn creep tumor / tumor Extend creep tumor; skill attrs ``summon_requires_build_field``, ``summon_requires_marked_field``
- docs: ``campaign/progressive-objectives.htm``, ``../player/starcraft-zerg-creep.htm``; ``modding.rst``, ``mapmaking.rst``
- tests: ``test_build_rules.py`` (creep tumor), ``test_campaign_alliance_transfer_triggers.py`` (register_objective), ``test_objective_announce.py``

1.4.3.7
--------

Hunting system and wildlife voice labels:

- Age of Empires–style hunting: ``is_huntable`` animals leave ``food_carcass`` deposits; workers gather them; deer/sheep flee; sheep can be herded (``can_herd`` / ``herdable``)
- Wildlife announced as "animal" (e.g. "deer , animal"), not "neutral , NPC"; square summaries use a separate animal bucket
- Wildlife-only ``computer_only`` slots do not join the ``"ai"`` alliance (not with players, hostile creep, or other herds; mixed slots unchanged)
- Ctrl+Shift+F4 to a wildlife-only player says "you are animal"; mixed NPC + wildlife players still say "you are neutral NPC"
- Random maps spawn wildlife and orchards near starts; ``hunting_techniques`` improves carcass gathering
- docs: ``../player/hunting.htm``; ``modding.rst`` hunting section
- tests: ``soundrts/tests/test_hunting.py``, ``test_hunting_herd.py``, ``test_wildlife_identification.py``, ``test_wildlife_alliance.py``

1.4.3.6
--------

Burst / sequence attacks (``damage_seq``):

- fixed burst interval: rules ``(interval …)`` is now respected (was hard-coded to 0.4 s)
- omit ``(damage …)`` to auto-split base ``mdg`` / ``rdg`` evenly (supports fractional damage)
- each shot in a burst triggers ``launch_mdg`` / ``launch_rdg``; list multiple sound IDs in ``style.txt``
- base rules: new ``repeating_crossbowman`` (upgrade from archer; Age of Empires Chu Ko Nu style)
- tests: ``soundrts/tests/test_damage_seq_burst.py``
- docs: ``../player/burst-attacks.htm``; ``modding.rst`` Combat system section

1.4.3.5
--------

Combat AI vs neutral units:

- player units in ``offensive``, ``defensive``, or ``chase`` mode do not auto-attack neutral
  units (``computer_only ... neutral``)
- defensive mode does not flee when only neutrals are present
- forced attack (``imperative`` go/attack, e.g. Ctrl+click on the unit) still works
- neutral creeps remain guard + counter-attack on their side; see ``../player/unit-default-behavior.htm``

1.4.3.4
--------

Procedural random map generator (RMG):

- Entry: main menu Start a game → Random map; or Random map in the online create-game map list
- Options: template (standard/fast/macro/lanes), size, player count, 2v2 teams, monsters, resources, terrain, water, treasure, seed, treaty
- After generation, seed and share code are announced; F5/F6 replay them from voice history (still available in the invite-AI menu)
- Import share code skips step-by-step menus; format ``RMG1:…`` — see `Random map guide <randommap.htm>`_
- Menu text inputs (share code, seed, login, etc.) support Ctrl+A/C/V/X select all, copy, paste, cut
- Code: ``soundrts/randommap.py``, ``soundrts/randommap_menu.py``; tests ``soundrts/tests/test_randommap.py``

1.4.3.3
--------

Indexed conditions (``killed_target`` / ``npc_has_item`` / ``unit_lost`` / ``building_lost`` / ``key_unit_killed``):

- Global spawn index (any square): ``(killed_target \<index\> \<type\> [enemy|ally])``, `` (npc_has_item \<index\> \<type\> \<item\>)``, `` (unit_lost \<index\> \<type\>)``, `` (building_lost \<index\> \<type\>)``, `` (key_unit_killed \<index\> \<type\>)``
- Square index: ``(killed_target \<square\> \<index\> \<type\>)``, `` (npc_has_item \<square\> \<index\> \<type\> \<item\>)``, etc.
- Same index rules as ``killed_target`` / ``npc_has_item``; only the Nth spawned unit/building at that square
- Example: ``(building_lost 1 townhall) (defeat)`` fails only if the 1st spawned town hall is destroyed (any square); `` (building_lost a1 1 townhall)`` is square-specific; `` (unit_lost 3 footman) (defeat)`` fails only if footman #3 dies
- Demo: The Legend of Raynor chapter 1; see ``campaign/unit-index.htm``
- Tests: ``soundrts/tests/test_map_select_loss_triggers.py``

1.4.3.2
--------

Unnumbered units (rules.txt, ``no_number 1``):

- Applies only to unit types with ``no_number 1``; default units (e.g. peasants) always keep serial numbers ("peasant 1 at a1")
- With ``no_number 1`` and only one living unit of that type: no serial number ("Guan Yu at a1", "knight leader at a1")
- With ``no_number 1`` and two or more of that type: serial numbers ("Guan Yu 1", "Guan Yu 2")
- Group, square, and battle summaries follow the same rule (e.g. "you control Guan Yu and 2 escort knights")
- See ``modding.rst``; campaign examples ``raynor``, ``npc_knight_leader`` in ``The Legend of Raynor/rules.txt``

1.4.3.1
--------

Inventory and equipment:

- Shift+V: backpack (all items in inventory); Ctrl+V: equipment (weapons and armor)
- mutually exclusive with Alt+V properties screen; requires exactly one friendly unit selected
- in-screen keys: arrows browse, Enter equip/use, Shift+Enter unequip, Delete/Shift+Delete drop, g reads intro
- unified item model: ``class item`` with ``equippable_as_weapon 1`` / ``equippable_as_armor 1``; stats apply on equip
- starting ``weapons`` / ``armor`` that are equippable items auto-enter inventory; silently equipped when no built-in gear of that kind and ``spawn_weapons_equipped`` / ``spawn_armor_equipped`` is 1 (default; needs ``inventory_capacity`` > 0)
- legacy ``class weapon`` / ``class armor`` remain built-in (read-only in equipment screen)
- mixed built-in + item gear: built-in equipped at spawn; with ``spawn_weapons_equipped 1``, item weapons stay in backpack and cannot be equipped; built-in switches only with built-in, item only with item, no cross-switching (same for armor)

Unit default behavior (rules.txt):

- ``ai_mode``: starting AI mode — ``offensive``, ``defensive``, ``guard``, or ``chase`` (not ``patrol``)
- ``auto_gather`` / ``auto_repair``: worker auto-gather and auto-repair at game start (default 1)
- ``auto_explore``: mobile units start with auto-explore on (default 0)
- ``can_auto_explore 1``: unit menu offers enable/disable auto-explore commands

Giving items to NPCs:

- ``give`` order: right-click a non-hostile unit, command menu, or shortcut ``g``
- target needs ``receive_items 1``; optional ``accepted_items`` whitelist and ``accept_from`` relation filter
- trigger condition ``npc_has_item``; multiplayer demo ``res/multi/give_demo.txt``; campaign ch. 14–16 (``The Legend of Raynor/14.txt``\ –``16.txt``) for ally/neutral/enemy delivery
- ``npc_has_item`` / ``killed_target`` unit index syntax (``\<square\> \<index\> \<type\>``); demo The Legend of Raynor chapter 28; see ``campaign/unit-index.htm``

Find-item victory:

- trigger condition ``has_item`` checks player inventory for a given item type (optional count)
- item must stay in inventory (``consume_on_pickup`` must not be 1)
- example: The Legend of Raynor chapter 17 (``lost_amulet``)

Carry-to-square and story hand-over:

- trigger condition ``has_brought_item``: player unit arrives at a square while carrying an item (no drop)
- trigger action ``remove_item``: remove and destroy items from player inventories; use with ``cut_scene`` for narrative delivery
- trigger action ``do``: run multiple sub-actions in order (``if`` cannot replace this)
- example: The Legend of Raynor chapter 18 (``mana_potion`` at shrine c3)

Ground items and compound conditions:

- trigger action ``remove_ground_item``: delete items on the ground at a square (e.g. remove treasure after opening)
- trigger condition ``and``: true only when every sub-condition is true
- ``find`` syntax: square before type, including inside ``not``; wrong order makes conditions almost always true
- example: The Legend of Raynor chapter 20 (drop treasure, then pick up all gold coins)

Campaign diplomacy and unit transfer triggers:

- trigger action ``alliance_request``: one player requests alliance; in campaigns the human accepts with Ctrl+F4 (no F12 target selection)
- trigger conditions ``alliance_with`` / ``alliance_request_pending``
- trigger action ``transfer_units`` (aliases ``convert_units``, ``change_owner``): change unit ownership between players
- trigger action ``allied_assist``: ally units fight on their own (guard→chase); optional unit selector for partial switch
- trigger action ``allied_control``: grant direct command over an ally's army (whole ally or selected units); unmatched units switch to chase
- trigger action ``add_inventory_item``: put items into unit inventory (cross-chapter carry, quest rewards)
- trigger actions ``set_ai_mode`` / ``set_yield_on_defeat``: runtime AI mode and yield-duel toggles
- conditions ``units_yielded`` / ``units_yielded_by``, ``has_entered``; actions ``stop_all_units`` / ``release_yielded_units``: yield counts (filter by attacker), square entry, ceasefire, restore combat
- The Legend of Raynor chapters 24–27 (northern alliance arc); see ``../player/campaign-northern-arc.htm``

``phase_targets`` exclusion syntax:

- a leading ``-`` excludes a match (e.g. ``phase_targets -building`` = all units except buildings)
- includes and excludes can be mixed (e.g. ``phase_targets soldier -footman``)

``is_a`` exclusion inheritance ``-`` prefix:

- e.g. ``is_a footman(-hp_max)`` is equivalent to ``is_a footman(apart hp_max)``
- multiple exclusions: ``is_a footman(-hp_max -mdg)``

Bugs fixed:

- fixed unit selection being lost after a ``can_upgrade_to`` upgrade or ``can_change_to`` morph: for example, an archer selected with g stays selected after upgrading to a dark archer, without reselecting


1.4.3.0
--------

Bugs fixed:

- fixed a serious campaign victory bug: when a campaign map had two or more enemy computers, completing the objectives would not end the game; the root cause was mutating the player list while iterating during victory settlement
- fixed units and objects disappearing from a square for 4–5 seconds after a unit left
- in campaigns, F12 (dynamic alliance) no longer selects any target; trigger-script computers are not real opponent players
- trigger computers promoted by ``(ai easy)`` and similar triggers are announced as "NPC" instead of the internal name ``ai_timers``; their defeat is no longer announced in campaigns
- Ctrl+Shift+F4 now announces trigger computers as "NPC"


1.4.2.9
--------

- maps downloaded from a server keep their original name
- maps with the same content as a local map are not downloaded again
- multiplayer replays are stored as ``replay1``, ``replay2``, ``replay3``, etc.


1.4.2.8
--------

- small performance boost from Cython optimizations
- neutral computers: add the ``neutral`` keyword to a ``computer_only`` line; neutral AIs do not attack unless attacked first
- ``player_start \<N\> \<square\>`` fixes the spawn square for player N (see the map making guide)


1.4.2.7
--------

- saves and replays can be renamed (any language/characters): edit files in ``user/saves`` or ``user/replays``, or press Shift+Enter on a file in the restore/replay menu
- Delete asks for confirmation; Shift+Delete deletes immediately


1.4.2.6
--------

- up to 10 save slots per mod; each mod has its own saves, memory points, and replays
- cancelling a game creates a memory point; "continue unfinished game" appears on the main menu
- replay files are also mod-specific


1.4.2.5
--------

- ``can_advance`` for phase upgrades (distinct from ``can_research``); shown in the properties interface
- default starting phase is displayed at game start when a building has ``can_advance``
- ``hide_locked_commands`` in ``def parameters`` hides commands whose requirements are not met


1.4.2.4
--------

- new ``class phase`` (age-style progression): ``phase_targets``, ``phase bonus``, ``units_auto_upgrade``
- dynamic alliance: each alliance request now has its own cooldown


1.4.2.3
--------

- dynamic alliance during a game (F12 / Shift+F12 select target; F4 request; Ctrl+F4 accept; Shift+F4 cancel/reject/leave); pre-game alliances cannot be changed in-game
- cooperative campaign bug fixes


1.4.2.2
--------

- treaty mode: peace for a chosen duration (up to 20 minutes), then war
- cooperative campaign on servers: any player completing objectives contributes to the team


1.4.2.1
--------

Bugs fixed:

- passage sounds no longer delay place-name and coordinate announcements
- units no longer gain speed bonus on every revival
- upgrade changes to cost, time_cost, and population_cost now persist after research
- heal and harm upgrades no longer apply to every unit type
- air unit altitude restored to 1.3.8.1 behavior


1.4.2.0
--------

Bugs fixed:

- revived units can receive orders again
- self-attacks no longer trigger charge damage
- discount upgrades no longer affect units without the discount tech
- ground charge splash no longer hits air units
- transports with capacity ≥ 99 no longer load themselves


1.4.1.9
--------

- ``square_name`` hierarchy up to 3 levels (province / city / district); TTS announces names when entering from another region
- further performance optimizations


1.4.1.8
--------

- map coordinates use ``x,y`` (e.g. ``1,1``) instead of letter+number; legacy notation still accepted
- ``square_name`` for naming squares; translations in ``tts.txt``
- faction starting units and resources can be defined in ``rules.txt`` (map definitions take priority)


1.4.1.7
--------

- unified skill system (``class skill``) with ``effect_target`` and ``effect_range``
- multi-stat buffs, aura buffs (``buff_radius``), expanded harm/heal/regen parameters


1.4.1.6
--------

- debuffs can be defined on weapons
- fixed save-game load failure


1.4.1.5
--------

- ``intro`` keyword in ``style.txt`` for unit descriptions
- diagonal perception restored
- fixed production UI on non-producing buildings


1.4.1.4
--------

- 1.3.5.2 triggers migrated; td1–td3 maps playable


1.4.1.3
--------

- weapons and armor system; manual weapon switch (A / Shift+A / B+X); ``auto_weapon_switch``
- item system migrated from 1.3.5.2
- walls and gates buildable again


1.4.1.2
--------

- ``can_repair`` on workers; improved water-unit pathfinding and shore mining
- more attributes in the properties interface


1.4.1.1
--------

- enhanced properties interface with interactive browsing (can_train, skills, research, can_build)
- ``can_repair_ships`` for workers and buildings; shore ship repair (distance 6) and building auto-repair (distance 8)


1.4.1
------

- first-person RPG view is 360°; improved movement precision


1.4.0.9
--------

- first-person RPG mode guide; F8 dynamic zoom 3×3 to 15×15; path-aware browsing


1.4.0.8
--------

- ``minimal_mdg`` / ``minimal_rdg`` renamed back to ``minimal_damage``
- RPG skill hotkeys (1–0) in first-person mode


1.4.0.7
--------

- critical hit rates fixed; crazy-Mod playable


1.4.0.6
--------

- spectator mode on servers; victory/defeat sounds in multiplayer fixed


1.4.0.5
--------

- ``food`` keywords replaced with ``population`` (e.g. ``population_cost``)
- richer economy: resource buildings, auto/manual cultivation and production
- ``rpg_bindings.txt`` reserved for future RPG hotkey customization


1.4.0.4
--------

- ``auto_production`` / ``manual_production``; ``is_gather`` / ``is_create``; ``class resource`` separate from ``class deposit``


1.4.0.3
--------

- faction background and battle music (``\<faction\>\_music``, ``\<faction\>\_battle_music``)


1.4.0.2
--------

- menu select/confirm/return sounds; per-menu background music and battle music


1.4.0.1
--------

- charge and counter-charge mechanics; expanded buff trigger rates
- new defeat conditions: ``unit_lost``, ``key_unit_killed``, ``key_units_killed``, ``units_lost``, ``buildings_lost``, ``has_killed``; ``killed_target`` and ``has_killed`` support ``enemy`` / ``ally``


1.4
----

- combat rework: ``mdg`` + ``mdg_vs`` (additive), crit, piercing, explode
- hero and XP system from 1.3.5.2 integrated
- ``title`` / campaign / map parameters accept quoted strings; ``tts.txt`` translation format
- unpacked advanced maps in ``multi/`` supported
- fixed sounds playing when typing matching names in input boxes


1.3.9.8
--------

- buff/debuff system from 1.3.5.2 integrated
- enemies appear immediately when entering their square


1.3.9.7
--------

- ``can_train`` with quantities; ``can_change_to``; ``can_use_tech`` / ``can_use_skill`` menu fix


1.3.9.6
--------

- percentage cost/time_cost/population_cost on upgrades; decimal resource display


1.3.9.5
--------

- object filters (M / N keys); ``cfg/language.txt`` language selection


1.3.9.3
--------

- terrain cover/dodge fixes; research applies to future units; splash hit sounds temporarily removed


1.3.9.2
--------

- upgrade effects on cost/time/population; splash hit sounds; float attributes in properties UI


1.3.9.1
--------

- splash ``\_vs`` properties; delayed ``falling`` sound; projectile height attack rule


1.3.9.0
--------

- ``extraction_time`` / ``extraction_qty`` restored; Alt+V properties interface with ``attributes_bindings.txt``


1.3.8.8
--------

- ``can_gather`` / ``gather_time`` / ``gather_qty`` on workers; ``is_rewards`` / ``rewards_resource``


1.3.8.7
--------

- kill/destroy resource rewards; refund on self-demolish


1.3.8.5
--------

- mod-specific maps via ``mods/\<mod\>/multi/``


1.3.8.4
--------

- building resource production (``is_production``, ``production_type``, etc.)


1.3.8.3
--------

- flexible ``is_a`` inheritance (selective, exclusion, multi-parent)


1.3.8.2
--------

- capture ownership; ``mdg_projectile`` / terrain cover/dodge; improved exit containers
- major combat rework: ``mdg``/``rdg``/``mdf``/``rdf`` system; damage sequences; ``class skill``; guard/chase modes; sound system refactor


1.3.8.1
--------

For multiplayer games, this version requires:

- client: 1.3.8 or later
- server: 1.2-c12 or later

Main changes from 1.3.8:

Bugs fixed:

- in a restored game, the R key would select any soldier (thanks to Marco Oros for reporting the bug)
- when building a menu takes too much time, repeated keys would accumulate
- hopefully avoid any volume glitch when a sound source is created
- custom maps will appear after official maps
- running server.py doesn't require any package


1.3.8
------

For multiplayer games, this version requires:

- client: 1.3.8 or later
- server: 1.2-c12 or later

Main changes from 1.3.7:

- added tts_digit_coefficient in cfg/parameters.toml

Bugs fixed:

- paths between ground and water will be kept if both squares are ground
- units will flee to the previous square more often
- properly handle replay files that are not timestamps (thanks to dnl-nash)
- send bug reports only if the client is an executable

Translations:

- added Belarusian translation (thanks to Uladzimir)
- updated Slovak translation (thanks to Marco Oros)


1.3.7
------

For multiplayer games, this version requires:

- client: 1.3.7 or later
- server: 1.2-c12 or later

Changes from 1.3.6:

Now units can attack from inside vehicles or buildings:

- ranged units can attack as usual
- melee units can attack only from ground and without any additional range
- melee units cannot attack from air vehicles
- in the default game: units can enter in walls, gates and towers

Fixed issues with counterattacks to a nearby square:

- units who cannot counterattack will stay silent
- defensive units won't counterattack

Other:

- restored the "attack!" notification
- bugfix: a unit would not enter a building if the order was given from another square
- fixed: restore game
- inter-square attacks might work better

Modding:

- added armor_vs
- now "damage_vs" works with "is_a" (including several levels of "inheritance" and multiple "inheritance")

Map making:

- official "multi" maps moved to res/multi
- multiplayer "folder maps" must be zipped to be played online
- removed the "maperror.txt" file (the information is already in the in-game error message).

Changes to campaign format:

- mods.txt replaced with "mods" keyword in campaign.txt
- "title" keyword in campaign.txt
- new constraint: a complex mission map must be stored as a zip file


1.3.6
------

For multiplayer games, this version requires:

- client: 1.3.6 or later
- server: 1.2-c12 or later

Changes from 1.3.5:

Unit behavior:

- bug fixed: nearby offensive units will automatically counterattack again (they will move to the attacker's square and then return to their starting positions)
- bug fixed: defensive units will flee again

Interface:

- the description of controlled units will be less confusing
- improved group following (space key): the interface will usually follow the front of the group
- bug fixed: in style.txt, noise_if_very_damaged would never play
- bug fixed: SAPI wouldn't work

Water:

- from now on, the game won't create amphibious paths (solves the following problem: if the shortest path to destination included a water square, land units would walk into water and die)
- issue fixed: a mage could recall water units to non-water squares (Now a mage will recall water units to the nearest adjacent water square.)

Multiplayer:

- starting a non-private server will auto-configure the router (works only if UPnP is activated on the router; the configuration is automatically removed by the router after 20 minutes of inactivity)
- easier configuration of the standalone server
- local server auto-discovery by UDP broadcast (The local server will appear in the "choose a server in a list" menu.)
- bug fixed: in multiplayer games, a non-admin player could set a slower speed

Translations:

- updated Brazilian Portuguese, Chinese, Czech, Italian and Slovak translations

Map making:

- when possible, issue a warning instead of a map error
- bug fixed: in some cases, a trigger selected more units than specified. For example, if there are 3 dragons and many footmen in a1, (a1 10 dragon footman) would select 3 dragons and 7 footmen.


1.3.5
------

For multiplayer games, this version requires:

- client: 1.3.5 or later
- server: 1.2-c12 or later

Changes from 1.3.4:

- bug fixed: couldn't save a game with terrain
- fixed: the hit sound wasn't emitted if it killed the target
- fixed: the game would freeze if there wasn't enough space in a square to create a unit

Internationalization:

- converted all the tts.txt files to UTF-8 with BOM signature. The encoding is still explicitly defined in the first line as UTF-8. The BOM signature might help some text editors to select UTF-8 automatically.
- will always use UTF-8 (or ASCII) for text files other than tts.txt (rules.txt, style.txt, etc)
- updated Spanish translation (thanks to Oscar Corona)


1.3.4
------

For multiplayer games, this version requires:

- client: 1.3.4 or later
- server: 1.2-c12 or later

Changes from 1.3.3:

- probably fixed speech in a few more cases (please report if you still cannot start the client)
- restored save and restore (it seems to be working, but please be careful)
- restored infinite resources and tech for "aggressive computer 2" (more interesting)

Multiplayer:

- the client will remember the previously downloaded list of servers and use it if the metaserver is temporarily down
- in "enter the IP address of the server", entering an empty IP address will select your computer (no need to type: "localhost")
- standalone server: removed pygame dependency

Interface:

- console command: "a u_recall" will add the recall upgrade to the current player
- minor bug fixed: the interface wouldn't follow a unit inside a transport (if the unit was in follow mode before being transported)

Internationalization:

- updated Italian translation (thanks to Luigi Russo)

Main campaign:

- added chapter 12, a tiny map to show how dense forests work (the rule is: "any path between two dense forests is blocked")

Tip: to quickly check for improvements in a specific chapter of a campaign you have already played:

- press the "console" key under Escape and press "v" and Enter for an instant victory
- or edit user/campaigns.ini: in [single_campaign] "chapter = 12" for example


1.3.3
------

For multiplayer games, this version requires:

- client: 1.3.3 or later (if compatible)
- server: 1.2-c12, 1.3.0, 1.3.1, 1.3.2, 1.3.3 or later (if compatible)

Changes from 1.3.2:

- bug fixed: a unit wouldn't stop after using an ability requiring to get closer (deadly fog, exorcism...) and would move to the enemy...
- bug fixed: the game would require a target for an ability centered on the caster (for example: raise dead)
- bug fixed: water couldn't be seen from low ground (for example in map jl7)

The map interface should feel more natural:

- moving in the map won't cause collisions if you control a flying unit
- moving in the map won't cause collisions if you are defining the target of a recall order (for example)
- removed collisions between water and low ground

Dense forests:

- bug fixed: dense forests would create paths when cleared (even if there wasn't any paths before)
- now forests are dense if they have at least 7 woods (instead of 3)
- multiplayer map 8: updated (7 woods) and improved (faster economy)
- editor: updated terrain palette (dense forest if at least 7 woods)

Internationalization:

- bug fixed: maps with non US-ASCII characters could not be read on platforms using GBK or UTF-8 by default (now maps are always read as UTF-8 and errors are replaced with "?")
- converted the following maps to UTF-8: bs2, can1, qc1, qc2 and qc3
- updated Polish translation (thanks to Patryk Mojsiewicz)

Tiny changes in the main campaign:

- chapter 9: with the "deadly fog" bug fixed, necromancers should be easier to manage
- slightly improved chapters 5 and 10

Tip: to quickly check for improvements in a specific chapter of a campaign you have already played:

- press the "console" key under Escape and press "v" and Enter for an instant victory
- or edit user/campaigns.ini: in [single_campaign] "chapter = 11" for example


1.3.2
------

Changes from 1.3.1:

Main changes:

- the "choose a server" menu will include any server with a compatible server version (not only the same version) so the servers won't have to be updated as often
- compatible clients with different versions will be allowed to play together
- the "nearest" servers will appear first in the "choose a server" menu (servers with the smallest delay of response)
- the time taken to check if a server is available will be mentioned (expressed in milliseconds) in the "choose a server" menu for comparison
- the unavailable servers won't appear in the "choose a server" menu

Minor changes:

- slightly decreased the verbosity of server.log
- improved the standalone server guide (still not perfect though)
- added "release notes" to the documentation

1.3.1
------

Changes from 1.3.0:

- probably fixed: the game wouldn't start on Windows 7 (ImportError: DLL load failed while importing _socket)
- fixed: sometimes the game wouldn't start until the folder "gen_py" in "appdata\local\Temp" is deleted (AttributeError: module 'win32com.gen_py...' has no attribute 'CLSIDToClassMap')
- fixed: vcruntime140.dll could be missing
- fixed: couldn't get the list of servers
- fixed: pressing A will behave like before and pressing Control+A will only select inactive orders

1.3.0
------

Changes from 1.2-c12:

Main changes:

- only walls and gates can be built on exits (or any building "buildable on exits only")
- now a tower can be built only at the center of a sub-square, and only one tower per sub-square. The location of a tower can be selected in several ways:

  - in zoom mode: selects the current sub-square (must be free)
  - in square mode: selects any free sub-square, starting with the central one
  - if any object is selected: selects the enclosing sub-square (must be free)

- now the screen reader is the default TTS

Technical changes:

- migrated to Python 3
- replaced all TTS with accessible_output2 (patched to support Linux)

Bugs fixed:

- couldn't control a resurrected unit which was in a group
- a worker who postponed building or gathering to eliminate an intruder wouldn't move back to its task and would complete it in place
- a unit could see a plateau from below
- a unit couldn't see diagonally
- couldn't select a square as a target for building a gate (a free exit will be selected)

Interface improvements:

- zoom mode: validating a build order of a wall (or a gate) without selecting a specific target will automatically select the local exit (if it isn't blocked)
- tab will select any enemy first
- pressing escape when a target is selected will select the current square
- bug fixed: now entering or exiting zoom mode will select the mini-square or square as a target (instead of keeping the selected target)
- added commas in some messages (for clarity)
- shorter enemy summary
- bug fixed: would say "building site" and not the type of building
- bug fixed: in zoom mode, a default order for a building didn't set the rallying point to the sub-square but to the square
- bug fixed: a paused game wouldn't quit
- bug fixed: pressing Space will tell the exact orders even when some units have different orders (This is very useful to check how many workers are gathering gold, wood, etc (by pressing D). This could be useful to know how many units in a group are moving and how many have arrived. Pressing Control + Shift + S will give a complete summary of the orders of soldiers and workers.)
- in building mode, tab will select meadows before exits
- the description of a patrol order will recapitulate all the waypoints
- bug fixed: pressing Tab would select blocked exits
- bug fixed: it is no longer possible to build another wall on the same exit
- zoom mode: if no building land is found while a build order has been validated on a sub-square, an error will be raised (instead of searching for a building land in the enclosing square
