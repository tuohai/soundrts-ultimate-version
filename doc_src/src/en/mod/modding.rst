
Modding guide
:::::::::::::

.. contents::

mods
-----

The rules of the game and the aspect of the game can be changed by mods.

A mod is a folder potentially containing rules.txt, ai.txt, ui (and their localized versions). The structure of the tree is the same as the "res" folder structure.

The mods are stored in the "mods" folder of the main folder or the "mods" folder of the user's folder. To be activated, a mod must be referenced in the "mods =" parameter in SoundRTS.ini.
For example: mods = soundpack,mymod,my_other_mod

The rules.txt file will patch the default file. For example, a rules.txt file containing these 2 lines: "def peasant" and "decay 20" will cause any peasant to disappear after 20 seconds.

Mod localization (ui-xx)
>>>>>>>>>>>>>>>>>>>>>>>>

Mod folders mirror the ``res`` tree. Add localized folders next to ``ui/`` (``ui-zh``, ``ui-fr``, ``ui-de``, etc.). The game loads the language from the user ``language.txt`` / Options → Language (with ``cfg/language.txt`` or the system locale as fallback); missing entries fall back to ``ui/tts.txt``.

Recommended layout (``mods/mymod/``)::

    ui/style.txt          ; title 7000
    ui/tts.txt            ; 7000 Pig Farm
    ui-zh/tts.txt         ; 7000 猪圈
    ui-fr/tts.txt         ; 7000 Ferme à porcs
    mod.txt               ; optional: dependencies and menu title (below)

What you can translate (once the mod is active):

- Unit/building/faction names: ``title \<ID\>`` in ``style.txt`` + the same ID in each ``tts.txt``
- Unit intros: ``intro \<ID\>`` + ``tts.txt``
- Maps/campaigns inside the mod: map ``title``/``intro`` TTS IDs; campaign folders may use ``campaign.txt`` ``title`` (same as ``res/single`` campaigns)
- Full phrases: in ``tts.txt``, ``english phrase = translated phrase``

Mod menu display name (Options → Mods, since 1.4.2.4):

Add a ``title`` line to ``mod.txt``, same syntax as ``campaign.txt`` — TTS ID or space-separated words::

    title 7100

Define that ID in ``ui/tts.txt`` and each ``ui-xx/tts.txt`` (e.g. ``7100 Orc Faction Mod`` / ``7100 兽人模组``). Without ``title``, the folder name is spoken.

Alternatively, map folder names via phrase entries in global ``res/ui-zh/tts.txt`` or a small translation mod, e.g. ``crazyMod9beta10 = 疯狂模组``.

Notes: ``rules.txt`` / ``ai.txt`` are not localized. Localized ``ui-xx/style.txt`` inside map/campaign subfolders may not load, but ``ui-xx/tts.txt`` in those folders does. Soundpacks (mods without ``rules.txt``) also support ``mod.txt`` ``title`` and localized ``tts.txt`` in Options → Soundpacks.

Examples in this repo: ``mods/orc/``, ``mods/prismalab/ui-fr/``.

clear
>>>>>

To replace rules.txt or style.txt instead of patching it, use the "clear" command at the top of your file. This doesn't work with ai.txt,
and isn't needed anyway, because in ai.txt the def command rewrites the AI definition.

is_a
>>>>

While in style.txt "is_a" is a way to inherit all the properties of another definition,
in rules.txt, "is_a" is also used to make sure that a keep or a castle will allow what a town hall would allow.

Note: the inheritance trees in style.txt and in rules.txt don't need to match.

the rules
----------

Since SoundRTS 1.1, the rules of the game are stored in a file called rules.txt.

faction
>>>>>>>

Each faction is defined in rules.txt . For example::

	def orc_faction
	class faction

Note: the "orc_faction" name ends with "_faction" just to avoid name clashes. This "_faction" suffix is not mandatory as long as the name is unique.

In the faction picker, arrows speak only ``title``. With ``intro``, press **G** for a sentence-by-sentence submenu (since 1.4.7.2).

unit
>>>>

Note: a unit can also be a building.

count_limit
============

New in SoundRTS 1.2 alpha 10.

`count_limit <value>`

The default value is 0 (no limit).
When the limit is active, a unit type which reaches the limit cannot be trained,
built, summoned, raised, resurrected, or added by a trigger (add_unit).
Conversion is unaffected though.

mdg_projectile / rdg_projectile
=================================

New in SoundRTS 1.3.8.2. Low-ground vs high-ground restriction added in 1.3.9.1.
Replaces the deprecated ``is_ballistic``.

``mdg_projectile 0|1``

``rdg_projectile 0|1``

The default value is 0. When set to 1, the corresponding attack type is treated as a
projectile:

- On high ground, the unit gains extra range when attacking targets at lower altitude
  (+1 square per height level)
- Non-projectile units cannot attack ground targets on high ground from below,
  regardless of range

Migration: mods that used ``is_ballistic 1`` should use ``rdg_projectile 1`` (ranged) or
``mdg_projectile 1`` (melee projectiles such as catapults); each attack type is configured
separately.

Ranged projectile example::

    def archer
    rdg 3
    rdg_range 4
    rdg_projectile 1

projectile_lead
================

Unit flag (0/1, ``int_properties``, default 0): whether **ranged projectiles lead / hit moving targets**.

- ``0``: projectile aims at the fire-time point; if the target has moved away on impact → miss
- ``1``: projectiles can lead moving targets (Age of Empires II “Ballistics”-style)

**Requires flight speed**: ranged needs `rdg_projectile` + `rdg_projectile_speed` (**tiles/s**, >0). Otherwise the hit is instant and the move-miss check never matters.

These fields are **speed**, not “seconds of flight”. Example: ``7`` = seven tiles per second. Do not put a desired hit delay (e.g. 0.57) into the field.

**Do not hardcode a tech type name in the engine.** Grant the flag with a tech bonus, e.g.::

    effect info 8510
    effect bonus projectile_lead 1
    effect_bonus_targets archer_unit -hand_cannoneer galley scouttower

Units still need the tech in ``can_use_tech``. The attributes UI does not announce ``+1`` for this flag; use ``effect info <tts_id>`` for a readable blurb (see *info* below).

Distinct from ``rdg_projectile`` (projectile combat rules such as high-ground range). ``projectile_lead`` only controls miss-vs-moved-target.

projectile_speed / mdg_projectile_speed / rdg_projectile_speed
================================================================

Per-attack-type projectile **flight speed** in tiles/second (PRECISION), default 0.

- ``rdg_projectile_speed``: used only for **ranged** hits when ``rdg_projectile 1``
- ``mdg_projectile_speed``: used only for **melee-projectile** hits when ``mdg_projectile 1``
- ``projectile_speed``: deprecated shared name; migrated to the matching lane(s) on load

Do **not** put “how many seconds until impact” here — that is speed. The engine derives arrival as **distance ÷ speed** (farther takes longer). Speed 0 or non-projectile attack → instant hit.

A unit may have both ``mdg`` and ``rdg`` (even the same range): only the lane with ``*_projectile`` flies at that speed.

aoe2 DE-ish (all **speeds**): arrows/towers ``7``, mangonel ``3.5``, trebuchet ``1.6``.

Example::

    def aoe_archer
    rdg_projectile 1
    rdg_projectile_speed 7

    def mangonel
    mdg_projectile 1
    mdg_projectile_speed 3.5

See also: `Projectile lead & flight speed <projectile-lead.htm>`_.

is_teleportable
================

New in SoundRTS 1.2 alpha 9.

``is_teleportable 1``

The unit (or building) is affected by the teleportation effect or the recall effect.

stealth: invisibility, cloaking, detection and breaking stealth
================================================================

New in SoundRTS 1.5.1.8.

SoundRTS knows two ways to hide a unit and two ways to find it.

^ Hiding a unit
^^^^^^^^^^^^^^^

- ``is_invisible 1`` — the unit is invisible to the enemy. It is not drawn in the grid view and the enemy AI does not perceive it, until a detector reveals it. Default: 0.
- ``is_cloakable 1`` — the unit *may* be cloaked. At the start of every tick the engine clears the cloak flag of all ``is_cloakable`` units, so cloaking is transient: it holds only while a cloaker stays nearby.
- ``is_a_cloaker 1`` — the unit cloaks allied ``is_cloakable`` units within ``cloaking_range``.
- ``cloaking_range <n>`` — the cloaking radius, in tiles (PRECISION). Default: 6.

^ Detecting a unit
^^^^^^^^^^^^^^^^^^

- ``is_a_detector 1`` — the unit detects invisible and cloaked enemy units within ``detection_range``.
- ``detection_range <n>`` — the detection radius, in tiles (PRECISION). Default: 8.5.

A detected unit stays known to the enemy player afterwards, even if the detector dies or leaves, so a single detector reveals that spot for the rest of the game.

^ Breaking stealth by attacking
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

New in SoundRTS 1.5.1.8.

- ``reveal_stealth_on_attack 1`` — attacking while invisible or cloaked exposes the unit for ``stealth_reveal_time`` seconds. Default: 0 (the unit keeps its stealth, the legacy behaviour).
- ``stealth_reveal_time <n>`` — how long the unit stays exposed, in seconds (PRECISION). Default: 3. A value of 0 means "stays exposed forever".

While the expose window is running, the unit behaves like a regular visible unit: it is drawn in the grid view, the enemy perceives it and can attack it, and cloakers cannot re-cloak it. When the window ends, the unit returns to its natural stealth state. Attacking again during the window refreshes the timer instead of stacking it.

Example — a spy that is exposed for 3 seconds after firing::

    def spy
        is_invisible 1
        reveal_stealth_on_attack 1
        stealth_reveal_time 3

hp_regen
=========

New in SoundRTS 1.2 alpha 11

`hp_regen <hit points regeneration rate>`

For example, with "hp_regen 0.15", the unit regains 0.15 hit points per second.

mana_start
===========

New in SoundRTS 1.2 alpha 10.

``mana_start 50``

In the example, the unit will start with 50 mana instead of mana_max. The default value for mana_start is 0. If mana_start is 0 or negative, mana_max is used instead.

provides_survival
==================

New in SoundRTS 1.2 alpha 9.

``provides_survival 1``

Having at least one unit (or building) with "provides_survival" equal to 1 prevents a player from losing in a multiplayer game (not in a single player campaign). The affected trigger is "no_building_left". By default only the buildings have this property set to 1. Construction sites have this property set to 0 and it cannot be changed.

victory_time
=============

New in SoundRTS 1.4.5.8.

``victory_time <seconds>``

The default value is 0 (no victory timer). When greater than 0 on a **finished** building, a countdown starts as soon as that building exists. If the timer reaches zero while the building still stands, its owner (and allied victory camp) wins. Destroying the building cancels that countdown.

Applies to any ``class building`` type—not only the vanilla Wonder. Example (Age of Empires-style Wonder):

::

    def wonder
    class building
    cost 100 120
    time_cost 900
    hp_max 2500
    requirements imperial_age
    count_limit 1
    victory_time 300

Vanilla includes ``wonder`` with ``victory_time 300`` (5 minutes after completion). Voice messages: TTS 5720 (started), 5721 (cancelled), 5722 (remaining).

storage_bonus
==============

`storage_bonus <bonus for resource 0> <bonus for resource 1> ...`

For example, "storage_bonus 0 1" will cause a +1 bonus for wood (the second resource type).

The bonus goes to the owner of the unit.
The bonus doesn't stack: only the highest bonus will apply for each resource type.

damage_vs
==========

Note: since SoundRTS 1.4 the single ``damage`` / ``armor`` system was replaced by the
split melee/ranged system (``mdg`` / ``rdg`` / ``mdf`` / ``rdf`` ...). See `Combat system
(since 1.4)`_ below. The legacy ``damage_vs`` documentation is kept for older mods.

(damage versus specific units)

`damage_vs [<list of type names> <damage>] ...`

Defines a specific damage against some unit types.
The default value is defined in unit.damage.

Example of a type of pike man that would be more efficient against a knight
 and less efficient against a footman or a peasant:

`damage 2 ; default damage`

``damage_vs knight 7 footman peasant 1``

ability
>>>>>>>

Note: since SoundRTS 1.4, abilities are unified under ``class skill`` (see `Skills (class
skill)`_ below). The ``effect`` properties documented here still apply to skills and to
``class effect`` definitions.

effect
=======

`effect <effect type> [parameters]`

Default value: (none)

An effect is a property of an ability. When an ability is used by a unit, the effect will take place unless no effect type has been mentioned.

Additional properties can modify an effect: effect_target_ and effect_range_.

apply_bonus
^^^^^^^^^^^^

`effect apply_bonus <property name>`

Increases the property of the affected units. The value is defined in the property of the unit called "<property name>_bonus".
For example, "effect apply_bonus damage" will look for a property called "damage_bonus" in the definition of each affected unit.
This way, units benefiting from the same upgrade can have different bonus values.

bonus
^^^^^^

`effect bonus <property name> <value>`

Increases by the indicated value the property of the affected units.

Put unit filters on the next line as ``effect_bonus_targets`` (not on the same line as ``effect bonus``)::

    effect bonus mdg_range 1
    effect_bonus_targets mangonel onager
    effect bonus rdg_range 1
    effect_bonus_targets scorpion trebuchet -petard

``effect_bonus_targets`` applies to the preceding ``effect bonus`` (units still need ``can_use_tech``). A leading ``-`` excludes a match (same as ``phase_bonus_targets``), e.g. ``effect_bonus_targets soldier -building``. Alias ``effect_targets`` is accepted.

At least the following properties should work: damage, armor, range, heal_level, speed, hp_max, hp.

- ``effect bonus hp_max N`` / ``hp_max N%``: raises maximum HP only; current HP is unchanged.
- ``effect bonus hp N`` / ``hp N%``: raises current HP and ``hp_max`` by the same amount (flat: both += N; percent: both += N% of the old max). Use ``hp`` when researching should also heal living units (e.g. Bloodlines, Loom).
food_cost and food_provided probably don't work correctly.

``projectile_lead`` is a 0/1 combat flag; grant it with ``effect bonus projectile_lead 1`` (see *projectile_lead* above). The attributes UI omits the numeric ``+1`` for this flag.

info
^^^^^

``effect info <tts_id>…``

Display-only blurb in the tech/skill attributes screen (no runtime stat change). May be combined with other effects, e.g. Ballistics: ``effect info`` plus ``effect bonus projectile_lead 1``.

conversion
^^^^^^^^^^^

``effect conversion`` (no parameter)

Moves the target to the caster's army.

If the target isn't an enemy of the caster, nothing will happen.

Allowed values for the related properties:

* effect_target: ask
* effect_range: square, nearby, anywhere

TODO: add a <limit> so units in a targeted square are chosen (instead of having to target a unit)

raise_dead
^^^^^^^^^^^

`effect raise_dead <life span (in seconds)> <unit types and numbers>`

Creates the required units in the targeted square from the corpses in the square, in the order of the units list. If there are not enough corpses, the end of the list will not be created. The units will disappear after <life span> seconds, unless <life span> is set to 0.

If no corpse is in the targeted square, the order won't be executed.

Allowed values for the related properties:

* effect_target: self, ask, random
* effect_range: square, nearby, anywhere

recall
^^^^^^^

``effect recall`` (no parameter)

Similar to teleportation. Teleports the player's units from the targeted square back to the caster's square. Buildings are unaffected. Allied units are unaffected too.

If no unit is in the targeted square, the order won't be executed.

Allowed values for the related properties:

* effect_target: ask, random
* effect_range: nearby, anywhere

resurrection
^^^^^^^^^^^^^

`effect resurrection <limit>`

Resurrects the corpses of the caster's army lying in the targeted square, with a maximum of <limit> resurrected units. The oldest corpses are resurrected first. The hit points are restored to one third of their maximum.

If no corpse of a unit in the same army is in the targeted square, the order won't be executed.

Allowed values for the related properties:

* effect_target: self, ask, random
* effect_range: square, nearby, anywhere

summon
^^^^^^^

`effect summon <life span (in seconds)> <unit types and numbers>`

Creates the required units in the targeted square and adds them to the caster's army. The summoned units will disappear after <life span> seconds, unless <life span> is set to 0.

Optional skill attributes for placement checks (StarCraft creep tumor example)::

    summon_requires_build_field creep
    summon_requires_marked_field 1

``summon_requires_marked_field 1`` requires a marked build-field square (not live-only). Omit it when live field is enough (Queen spawn tumor).

deploy
^^^^^^^

``effect deploy \<life span (seconds)\> [\<count\>] \<effect type\>``

Places a ``class effect`` entity at the target square (area harm, heal zone, detector, etc.). It vanishes after the given duration. Unlike ``effect summon``, this is only for ``class effect`` definitions; the attributes UI shows harm/heal stats instead of "summon".

Examples::

    effect deploy 5 sc_nuclear_blast
    effect deploy 3 sc_psi_storm_fx

Optional count (multiple effect entities on the same square)::

    effect deploy 5 2 greek_fire

Also supports ``summon_requires_build_field`` / ``summon_requires_marked_field``.

Allowed values for the related properties:

* effect_target: self, ask, random
* effect_range: square, nearby, anywhere

harm_target (since 1.4.4.6)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Single-target damage. Two forms:

* **Fixed true damage** (bypasses armor): ``effect harm_target <value>``
* **Combat pipeline** (armor, crit, splash, etc.): ``effect harm_target mdg`` or ``effect harm_target rdg``

Non-zero combat stats on the skill override the caster. See ``skill_lipi`` / ``skill_lipi_mdg`` in ``mods/wuxia/rules.txt``.

Use ``harm_target_type`` to filter targets (enemies only by default). See `Skills guide <../../zh/mod/skills-and-effects.htm>`_.

harm_area (since 1.4.4.6)
^^^^^^^^^^^^^^^^^^^^^^^^^^

Area damage:

* **Fixed true damage**: ``effect harm_area <damage> <radius>``
* **Combat pipeline**: ``effect harm_area mdg <radius>`` or ``effect harm_area rdg <radius>``

Radius may be omitted (uses the skill's ``effect_radius``). Examples: ``skill_heng_sao``, ``skill_heng_sao_mdg`` (wuxia mod).

burst (since 1.4.4.6)
^^^^^^^^^^^^^^^^^^^^^

Skill combo hits (**not** the same as unit ``damage_seq`` burst attacks; see `burst-attacks.htm <../player/burst-attacks.htm>`_)::

    effect burst mdg <count> (interval <sec>) (window <sec>)
    effect burst rdg <count> (delays <t1> <t2> …)

Damage uses the skill or caster ``mdg`` / ``rdg``. Example: ``skill_jifengci`` (wuxia mod).

push (since 1.4.4.6)
^^^^^^^^^^^^^^^^^^^^

``effect push <distance>`` — knocks an enemy back and finds a walkable square. Example: ``skill_moli_dan`` (wuxia mod).

buffs / debuffs (via skills)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

``effect buffs <buff> …`` / ``effect debuffs <debuff> …``

Applies buffs or debuffs to the target (``debuffs`` only on enemies). There is no ``effect reflect``; use ``reflect_percent`` on the buff and apply with ``effect buffs`` (wuxia ``b_douzhuan``).

Full reference: `Skills guide <../../zh/mod/skills-and-effects.htm>`_.

teleportation
^^^^^^^^^^^^^^

``effect teleportation`` (no parameter)

Moves the player's units in the caster's square to the target square. Buildings are unaffected. Allied units are unaffected too.
   
If the destination is the same as the caster's square, nothing will be done.

Allowed values for the related properties:

* effect_target: ask, random
* effect_range: nearby, anywhere

effect_target
==============

`effect_target <selection method>`

Determines how the target will be selected.

Default value: self

Possible values:

* self: the target will be the caster (or the location of the caster if the target must be a place)
* ask: the user interface will ask for a target
* random: the game will choose a random square as a target

effect_range
=============

`effect_range <distance>`

Determines the distance between the caster and the target.

Default value: 6

Special value: inf (infinite)

If the current distance is greater than the required distance, the caster will try to move to a closer place and use the ability from there.

effect_radius
==============

`effect_radius <distance>`

Determines the radius of the area of effect. The center of the area is the target.

Default value: 6

Special value: inf (infinite)

Combat system (since 1.4)
--------------------------

Since 1.4, final damage is additive: ``final_mdg = mdg + mdg_vs`` (and the same for
``rdg``, ``mdf``, ``rdf``). When base damage is 0 and ``minimal_damage`` is 0 in
``def parameters``, the unit will not attack.

Main melee/ranged properties:

- ``mdg`` / ``rdg``: base damage
- ``mdg_vs`` / ``rdg_vs``: bonus vs specific unit types. Either form works
  (they can be mixed; **repeated lines merge**, later lines do not overwrite)::

      mdg_vs building 150 siege_unit 40
      mdg_vs building 150
      mdg_vs siege_unit 40

  Other ``*_vs`` pair attributes (e.g. ``rdg_vs``, ``mdg_hit_rate_vs``, ``menace_vs``)
  also accept multiple pairs on one line and merge across lines.
- ``mdf`` / ``rdf``: defense
- ``mdg_range`` / ``rdg_range``, ``mdg_cd`` / ``rdg_cd``, ``mdg_ready`` / ``rdg_ready``
- ``mdg_projectile`` / ``rdg_projectile``: projectile flag (high-ground range bonus, low vs high ground rules)
- ``mdg_projectile_speed`` / ``rdg_projectile_speed``: per-lane projectile flight speed (tiles/s; replaces delay / shared ``projectile_speed``)
- ``projectile_lead``: whether ranged projectiles lead moving targets (0/1; usually granted by tech ``effect bonus``)
- AoE2-style unique-tech hooks (no civ names hardcoded): ``unpack_time`` / ``pack_time`` (see *Pack / unpack siege mode* below), ``gather_byproduct`` (e.g. Paper Money gold while chopping wood), ``kill_resource_vs`` (e.g. Chieftains: killer gains a chosen resource when the victim matches a type; ``effect bonus kill_resource_vs peasant resource1 5``, matched via ``type_name`` / ``is_a``; resource is ``resourceN`` or aliases like ``gold``/``wood``), ``reveal_map`` on upgrades (Circumnavigation explores the whole map)
- ``mdg_splash`` / ``rdg_splash``, ``mdg_radius`` / ``rdg_radius``, ``mdg_splash_decay``
- ``mdg_splash_vs`` / ``rdg_splash_vs``, ``mdg_splash_decay_min_vs`` / ``rdg_splash_decay_min_vs``: per **splashed unit** (not the aimed target / shared pool); base ``mdg_splash`` is still randomly split
- ``rdg_pierce_line`` / ``mdg_pierce_line``, ``*_pierce_width``, ``*_pierce_max``: projectile line pierce (see below; AoE2 scorpion-style). Not the same as ``mdg_piercing``
- ``rdg_bounce`` / ``mdg_bounce``, ``*_bounce_range``, ``*_bounce_decay``: hop to nearby enemies after a hit (see below; StarCraft Mutalisk-style). Not splash and not line pierce
- ``mdg_targets`` / ``rdg_targets``: ``ground``, ``air``, ``unit``, ``building``, or a type name
- ``mdg_crit`` / ``rdg_crit``, ``mdg_crit_rate`` / ``rdg_crit_rate``, ``crit_vs``
- ``mdg_piercing`` / ``rdg_piercing`` (percent armor ignored; not line pierce), ``piercing_vs``
- ``mdg_explode`` / ``rdg_explode``, ``exp_dgf``, ``exp_hp_cost``, ``mdg_explode_vs``
- Trigger variables: ``on_death_add_var`` / ``on_death_set_var`` / ``on_death_*_global``; skills ``effect add_var`` / ``set_var`` / ``add_global`` / ``set_global``. Map DSL: mapmaking “Variables, branches, loops, and repeatable triggers”
- Per-**attacker terrain** modifiers (since 1.4.5.0): ``mdg_on_terrain`` / ``rdg_on_terrain``, ``mdg_cd_on_terrain`` / ``rdg_cd_on_terrain``, ``charge_mdg_terrain`` / ``charge_rdg_terrain``, ``charge_mdg_cd_on_terrain`` / ``charge_rdg_cd_on_terrain``; same syntax as ``speed_on_terrain`` — see ``building-land-terrain.rst`` *Unit combat modifiers on terrain*

Line pierce (rules-driven, AoE2 scorpion-style)
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

Not the same as ``mdg_piercing`` / ``rdg_piercing`` (percent armor ignored): this is **extra hits along the shot line**.

The projectile follows the segment from shooter to aim point and applies damage again to **enemies** near the segment (excluding the primary). Pierce still applies if the primary misses. Allies are not hit. Extra hits are ordered near-to-far from the shooter; damage is that victim's ``rdg`` / ``mdg`` (including ``*_vs``), then scaled by ``*_pierce_decay`` (scorpion extras are half).

- ``rdg_pierce_line`` / ``mdg_pierce_line``: 0/1, enable ranged / melee-projectile pierce
- ``rdg_pierce_width`` / ``mdg_pierce_width``: half-width in tiles; omitted or 0 means 0.5
- ``rdg_pierce_max`` / ``mdg_pierce_max``: extra-hit cap; 0 or omitted = unlimited
- ``rdg_pierce_decay`` / ``mdg_pierce_decay``: percent of extra-hit damage kept after armor; 0 or omitted = 100 (full). AoE2 scorpions use 50 (primary full, others half, same as a stray arrow)

Example (aoe2 scorpion)::

    rdg_projectile 1
    rdg_pierce_line 1
    rdg_pierce_width 0.5
    rdg_pierce_decay 50

Bounce (rules-driven, StarCraft Mutalisk-style)
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

Not the same as circular splash (``rdg_splash``) or line pierce (``rdg_pierce_line``): after the **primary hit**, the shot hops to another nearby enemy.

Each hop picks the nearest enemy that this chain has not already hit and that matches ``rdg_targets`` / ``mdg_targets``. Allies are not hit. No bounce if the primary misses. Damage is that victim's ``rdg`` / ``mdg`` (including ``*_vs``), then reduced per hop.

- ``rdg_bounce`` / ``mdg_bounce``: extra hops; 0 or omitted = off. Mutalisk uses 2 (three targets total)
- ``rdg_bounce_range`` / ``mdg_bounce_range``: max hop distance in tiles; omitted or 0 uses ``rdg_range`` / ``mdg_range``
- ``rdg_bounce_decay`` / ``mdg_bounce_decay``: percent of previous hop remaining (round-nearest); omitted or 0 means 33 (9→3→1)

Example (StarCraft mutalisk)::

    rdg_projectile 1
    rdg_bounce 2
    rdg_bounce_range 3
    rdg_bounce_decay 33

Pack / unpack siege mode (rules-driven)
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

AoE2 trebuchet-style packing for any unit that opts in via ``rules.txt`` (no hardcoded type names). Chinese UI labels match AoE2: **打包** (pack) / **拆包** (unpack).

======= ================ ============================================================
Field   Type             Meaning
======= ================ ============================================================
``packable`` 0/1         Enable the mode (needs a positive ``unpack_time`` / ``pack_time``)
``unpack_time`` seconds  Time to unpack (deploy to fire); stored as PRECISION ms
``pack_time`` seconds    Time to pack for travel; if omitted, uses ``unpack_time``
``spawn_packed`` 0/1     Spawn packed (default 1) or already unpacked (0)
``packed_mdf`` / ``packed_rdf``  Optional melee/pierce armor while packed
======= ================ ============================================================

Behavior:

- **Packed**: can move, cannot attack. **Unpacked**: can attack, cannot move.
- A move order auto-packs; an attack order auto-unpacks. **Stop** cancels a transition instantly.
- Progress uses the same ``completeness,0..10`` → ``proportion_*`` pipeline as training/research.
- Explicit menu orders: ``pack`` / ``unpack``.

Example (aoe2 trebuchet)::

    packable 1
    spawn_packed 1
    unpack_time 11
    pack_time 11
    packed_mdf 2
    packed_rdf 8

Auto menace / targeting priority (since 1.4.5.2)
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

Unit ``menace`` is no longer just damage. When rules do not set a fixed absolute
value, the engine builds a **multi-dimensional combat score** used for:

- Auto target choice (highest threat first; non-``timers`` computer players can
  also blend ``mdg_vs``/``rdg_vs`` via ``counter_skill`` — see ``aimaking.rst``)
- Square enemy-threat sums and related AI checks

**Dimensions** (primary weapon = higher of ``mdg`` / ``rdg``):

- Damage, hit chance (``mdg_hit_rate``/``rdg_hit_rate``, 0 means 100%%), cooldown
  (``*_cd``), wind-up (``mdg_ready``/``rdg_ready`` — not ballistic ``*_delay``)
- HP (current ``hp``, else ``hp_max``), armor (``max(mdf, rdf)``), dodge
  (``max(mdg_dodge_rate, rdg_dodge_rate)``)
- Attack range, move speed

Old hit-chance keys ``mdg_cover`` / ``rdg_cover`` are not aliases (terrain ``cover`` is unchanged).
Old dodge keys ``mdg_dodge`` / ``rdg_dodge`` are not aliases (terrain ``dodge_vs`` and style dodge sounds are unchanged).

Roughly: effective DPS (damage × hit / (cd + ready)), then survivability and
range/speed factors.

**Optional rules overrides** (unit defs):

======= ================= ============================================================
Field     Kind              Meaning
======= ================= ============================================================
``menace`` absolute         Fixed threat; does **not** track upgrades; replaces auto
``menace_mult`` weight (1)  Multiplies the auto multi-dim base (still scales with stats)
``menace_vs`` absolute vs   Fixed threat toward that observer type / ``is_a``
``menace_mult_vs`` weight vs Auto multi-dim base × weight toward that observer
======= ================= ============================================================

Lookup order (``menace_versus``): ``menace_vs`` → ``menace_mult_vs`` → global
``menace`` / ``menace_mult`` / auto score.

Example::

    def knight
    mdg 6
    menace_mult 1.5

    def archer
    rdg 5
    menace_vs knight 3
    menace_mult_vs mage 1.2

**Tunable weights** in ``def parameters`` (armor/dodge/range/speed importance and
HP normalization; damage+cd+ready+hit_rate always feed the DPS core)::

    def parameters
    menace_armor_weight 1
    menace_dodge_weight 1
    menace_range_weight 0.15
    menace_speed_weight 0.2
    menace_hp_ref 50

Prefer ``menace_mult`` / ``menace_mult_vs`` for combat units that research upgrades;
use absolute ``menace`` / ``menace_vs`` only when you want a fixed priority.

Charge and counter-charge (since 1.4.0.1)

Charge: units with charge stats can perform a high-damage charge attack when engaging an
enemy within range. After charging they enter cooldown and deal normal ``mdg`` / ``rdg`` only
until cooldown ends. To charge the same target again, pull the unit beyond
``charge_mdg_dist`` / ``charge_rdg_dist`` after cooldown expires.

Charge damage (additive, not a multiplier)::

    charge_damage = (mdg + mdg_vs) + (charge_mdg + charge_mdg_vs)

Example: ``mdg 6, charge_mdg 2`` → base ``6 + 2 = 8``, then scaled by distance within
``charge_mdg_dist`` (about 50% at point-blank, up to ~100% at max range). Ranged uses ``rdg`` /
``charge_rdg`` the same way.

Charge properties (melee / ranged pairs; swap ``mdg`` ↔ ``rdg`` for ranged):

- ``charge_mdg`` / ``charge_rdg`` — extra charge damage (added)
- ``charge_mdg_vs`` / ``charge_rdg_vs`` — bonus vs specific unit types
- ``charge_mdg_cd`` / ``charge_rdg_cd`` — cooldown (ms)
- ``charge_mdg_dist`` / ``charge_rdg_dist`` — max charge range
- ``charge_mdg_min_dist`` / ``charge_rdg_min_dist`` — min range to trigger (0 = no limit)
- ``charge_mdg_splash`` / ``charge_rdg_splash`` — splash damage
- ``charge_mdg_radius`` / ``charge_rdg_radius`` — splash radius
- ``charge_mdg_splash_decay_min`` / ``charge_rdg_splash_decay_min`` — min splash falloff (0.0–1.0)

Example (campaign knight)::

    def knight
    mdg 3
    charge_mdg 2
    charge_mdg_cd 10
    charge_mdg_dist 15
    charge_mdg_min_dist 3
    charge_mdg_splash 1
    charge_mdg_radius 1
    charge_mdg_splash_decay_min 0.5

Counter-charge: counters an incoming charge. When a counter-charge unit blocks a charging
attacker within range, the attacker's charge is interrupted (that hit resolves as a normal
attack) and the attacker takes counter-charge damage.

Counter-charge damage (additive)::

    counter = attacker (mdg/rdg + mdg_vs/rdg_vs) + attacker (charge_mdg/charge_rdg + charge_mdg_vs/charge_rdg_vs)
            + self (op_charge_mdg/op_charge_rdg + op_charge_mdg_vs/op_charge_rdg_vs)

Counter-charge properties:

- ``op_charge_mdg`` / ``op_charge_rdg`` — extra counter damage (added)
- ``op_charge_mdg_vs`` / ``op_charge_rdg_vs`` — bonus vs attacker types
- ``op_charge_mdg_cd`` / ``op_charge_rdg_cd`` — cooldown
- ``op_charge_mdg_dist`` / ``op_charge_rdg_dist`` — effective range (0 = unlimited)

``Sounds (``style.txt``)`: ``charge_success``, ``charge_failed``, ``op_charge``. Also
``critical_hit``, ``piercing_triggered`` for combat feedback.

Notes: self-attacks do not trigger charge; ground charge splash does not hit air units.

Burst / sequence attacks (``damage_seq``, since 1.3.8.2, enhanced in 1.4.3.6)
-------------------------------------------------------------------------------------

One attack cycle can fire multiple hits in quick succession (Age of Empires Chu Ko Nu
style). Define base ``mdg`` / ``rdg`` first, then ``damage_seq``:

``damage_seq mdg|rdg \<times\> [(damage d1 d2 ...)] [(secondary pierce melee)] [(interval seconds)]``

- Explicit split: ``(damage 6 3 3)`` — integer segment values must sum to the base
  damage (same units as ``mdg`` / ``rdg`` in rules.txt)
- Auto split (since 1.4.3.6): omit ``(damage ...)`` to divide base damage evenly across
  ``times`` (works with fractional damage, e.g. ``rdg 7.5`` with ``times 3`` → 2.5 per shot)
- **Secondary projectiles (AoE2 Chu Ko Nu)**: ``(secondary 3 0)`` — first shot = live
  unit attack (upgrades apply) plus fixed melee; later shots = fixed pierce + melee
  (**not** upgraded by blacksmith/chemistry). Melee may be ``0`` (still damages negative
  melee armor such as rams). Sum need **not** equal base damage in this mode.
- Interval: ``(interval 0.25)`` seconds between shots; if omitted or 0 with ``times \> 1``,
  default 0.25 s
- Limit: at most 6 shots per attack
- Hit rolls: each segment rolls hit, crit, and debuff separately; secondary shots are
  100% accurate
- Cooldown: ``mdg_cd`` / ``rdg_cd`` starts after the full burst finishes
  (next volley = ``(times-1)×interval + cd``, then ``ready``)
- Sounds: each shot triggers ``launch_mdg`` / ``launch_rdg``; list multiple sound IDs
  in ``style.txt`` (e.g. ``launch_rdg 1042 1042 1042``)

Ranged burst example (built-in ``repeating_crossbowman``)::

    def repeating_crossbowman
    rdg 6
    rdg_cd 2.5
    rdg_range 4
    rdg_projectile 1
    damage_seq rdg 3 (interval 0.25)

AoE2 DE Chu Ko Nu (``mods/aoe2``; elite uses 5 arrows)::

    def chu_ko_nu
    rdg 8
    rdg_cd 2.77
    rdg_ready 0.23
    damage_seq rdg 3 (secondary 3 0) (interval 0.23)

Melee example with explicit damage split::

    def footman
    mdg 12
    mdg_cd 1.5
    mdg_range 6
    damage_seq mdg 3 (damage 6 3 3) (interval 0.2)

See also ``../player/burst-attacks.htm``.

Weapons and armor (since 1.4.1.3)
----------------------------------

Weapons (``class weapon``) and armor (``class armor``) hold combat stats. Units reference
them::

    def footman
    class soldier
    weapons sword bow     ; first weapon is default / main weapon
    auto_weapon_switch 1  ; 1 = auto-switch by range in combat
    armor light_armor

Players switch weapons with A / Shift+A or B then X. Manual switch overrides auto switch.
Stats on the unit and on equipped gear add together. Weapons support inheritance like
units.

Buffs and debuffs (since 1.3.9.8, extended in 1.4.1.7)
-------------------------------------------------------

Attach to attacks with ``buffs`` / ``debuffs``, or via skills with ``effect buffs`` /
``effect debuffs``.

``reflect_percent`` (integer percent) on a buff enables damage reflection; apply with
``effect buffs``. There is no ``effect reflect``. Example: ``b_douzhuan`` in ``mods/wuxia/rules.txt``.

Multi-stat buff example::

    def HealEnhancementBuff
    class buff
    stat heal_level heal_cd heal_radius
    v 1 1500 6
    duration 300
    temporary 1

Trigger modes:

1. Default — on hit
2. :strong:```is_active 1`` — when starting an attack (active)
3. :strong:```is_passive 1`` — when taking damage (passive), with ``trigger_condition`` (e.g.
   ``hp \< 20``) and ``passive_trigger_rate``

Trigger rates (percent; default falls back to normal attack rates):

- ``mdg_trigger_rate`` / ``rdg_trigger_rate`` — normal damage
- ``charge_mdg_trigger_rate`` / ``charge_rdg_trigger_rate`` — charge damage
- ``op_charge_mdg_trigger_rate`` / ``op_charge_rdg_trigger_rate`` — counter-charge

Skills (class skill)
---------------------

Define skills with ``class skill`` instead of ``class ability``::

    def fireball
    class skill
    mana_cost 50
    cost 10 0
    time_cost 30
    effect harm_target 60
    effect_target ask
    effect_range 12
    cooldown 10

``can_use_tech`` applies to upgrades; ``can_use_skill`` applies to skills.

Since 1.4.4.6: ``harm_target``, ``harm_area``, ``burst``, ``push``, ``effect buffs`` / ``debuffs``, etc. Demo mod: ``mods/wuxia/rules.txt``. See `Skills guide <../../zh/mod/skills-and-effects.htm>`_.

**Skill triggers (since 1.4.4.6)**

Learned skills go in ``can_use_skill``. Manual and auto can coexist (``manual_use 1`` + ``auto_trigger 1``).

+--------------------+------------------------------------------------+
| ``manual_use 1``   | Show in command menu (default 1)               |
+--------------------+------------------------------------------------+
| ``auto_trigger 1`` | Fire automatically in combat                   |
+--------------------+------------------------------------------------+
| ``trigger_timing`` | When to auto-fire (see table)                  |
+--------------------+------------------------------------------------+

+-------------------------+----------------------------------------------+---------------------------+
| ``trigger_timing``      | When                                         | Legacy list               |
+=========================+==============================================+===========================+
| ``on_hit`` (default)    | After hitting an enemy                       | ``active_trigger_skills`` |
+-------------------------+----------------------------------------------+---------------------------+
| ``on_attack``           | At attack start; normal attack continues     | ``attack_trigger_skills`` |
+-------------------------+----------------------------------------------+---------------------------+
| ``on_attack_replace``   | At attack start; replaces this attack        | ``attack_replace_skills`` |
+-------------------------+----------------------------------------------+---------------------------+
| ``on_damaged``          | When hit by an enemy (passive)               | ``passive_trigger_skills``|
+-------------------------+----------------------------------------------+---------------------------+

Rates: ``active_trigger_rate`` / ``passive_trigger_rate`` (1–100); optional ``mdg_trigger_rate`` / ``rdg_trigger_rate`` override the active rate for melee/ranged.

Conditions: ``trigger_condition hp < 30`` (``hp``/``mana`` compared as percent) or ``hp_threshold 30``. Checked only for ``on_hit`` and ``on_damaged``, not for ``on_attack`` / ``on_attack_replace``.

Auto triggers consume mana and respect cooldown; ``ready`` wind-up applies like manual casts.

Example (passive on hit taken)::

    def skill_thorns
    class skill
    auto_trigger 1
    manual_use 0
    trigger_timing on_damaged
    passive_trigger_rate 30
    effect harm_target 10
    effect_target ask

Full reference: `Skills guide <../../zh/mod/skills-and-effects.htm>`_ (section on trigger modes).

Effects (class effect, since 1.4.1.7)
--------------------------------------

Harm and heal are split into detailed parameters::

    def exorcism
    class effect
    harm_level 2
    harm_cd 7.5
    harm_radius 6
    harm_target_type undead
    debuffs b_slow

Similarly: ``heal_level``, ``heal_cd``, ``heal_radius``, ``heal_target_type``;
``heal_garrisoned 1`` heals only units in this unit's ``inside`` transport/shelter
(default ``0`` keeps area or single-target heal);
``hp_regen_cd``, ``mana_regen_ready``, etc. See the Chinese `skills / heal / effects` guide
(`../../zh/mod/skills-and-effects.htm`).

Conversion techs (rules-driven; no upgrade type-name checks)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

``effect conversion`` can gate targets, resist channel length, and mana rest from
**attributes on researched upgrades** — the engine never looks up names like
``redemption``::

    def monk
    conversion_tech_gated 1
    conversion_cleric 1

    def atonement
    class upgrade
    conversion_allows_monk 1

    def redemption
    class upgrade
    conversion_allows_siege 1
    conversion_allows_building 1

    def heresy
    class upgrade
    conversion_victim_dies 1

    def faith
    class upgrade
    conversion_channel_scale_num 5
    conversion_channel_scale_den 3
    conversion_channel_bonus_time 2

    def theocracy
    class upgrade
    conversion_rest_only_success 1

    def town_center
    conversion_immune 1

Conversion misses (interval rolls, rules-driven)
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Set ``conversion_interval`` on the skill for Definitive Edition-style rolls; omit it to keep “channel ends → always succeed”::

    def a_conversion
    class skill
    time_cost 6
    conversion_interval 1.25
    conversion_min_intervals 5
    conversion_max_intervals 9
    conversion_chance 38
    ; conversion_fail_at_max 1   ; optional: the last interval may abort

    def building
    conversion_min_intervals 15
    conversion_max_intervals 25
    conversion_chance 8

    def scout_cavalry
    conversion_min_intervals 8
    conversion_max_intervals 10
    conversion_resist 2          ; chance becomes chance / resist

    def faith
    class upgrade
    conversion_min_intervals_bonus 4
    conversion_max_intervals_bonus 4

Warm-up intervals do not roll. After that each interval rolls ``conversion_chance`` (divided by ``conversion_resist``). A miss keeps channeling; the skill style may set ``conversion_miss``. Success is guaranteed at max unless ``conversion_fail_at_max 1`` (then rest and play ``conversion_fail``).

Use ``effect info <tts_id>`` for attributes-UI blurbs. See ``world_conversion.py``.

Phase system (since 1.4.2.4)
-----------------------------

``class phase`` advances game eras without upgrading the base::

    def dark_age
    class phase
    cost 0 0
    time_cost 0

    def feudal_age
    class phase
    cost 10 15
    time_cost 130
    phase bonus mdg 1 hp_max 5 cost -2 0 time_cost -5
    units_auto_upgrade 0
    phase_bonus_targets soldier

You can also write multiple bonus/target pairs (each ``phase_bonus_targets`` applies only to the preceding ``phase bonus`` group)::

    phase bonus mdg 1 mdf 2
    phase_bonus_targets footman knight
    phase bonus rdg 2 rdf 2
    phase_bonus_targets archer

Legacy order (``phase_bonus_targets`` then ``phase bonus``) still works as one group. Consecutive ``phase bonus`` lines without a new ``phase_bonus_targets`` merge into the same group.

Optional ``phase_bonus_targets`` limits which units receive non-cost entries from the paired ``phase bonus`` (cost-type bonuses always apply at player level). Leave empty for all units. Use category names (``soldier``, ``worker``, ``building``, ``unit``, etc.), specific unit names (``footman knight``), or any name in the ``is_a`` chain; any positive match counts. A leading ``-`` excludes a match — e.g. ``phase_bonus_targets -building`` means every unit except buildings; you can mix includes and excludes, e.g. ``phase_bonus_targets soldier -footman``.


Age rewards can also live on the faction (since 1.4.6.9); the engine **never hardcodes civ names**::

    def feudal_age
    class phase
    phase bonus
    units_auto_upgrade 1

    def britons
    class race
    on_phase castle_age rdg_range 1 aoe_archer longbowman

    def chinese
    class race
    research_cost_discount feudal_age -10% castle_age -15% imperial_age -20%

    def byzantines
    class race
    advance_cost_discount imperial_age -33%

- ``on_phase``: apply bonuses when that phase is in upgrades.
- ``research_cost_discount``: research / upgrade_to only.
- ``research_cost_tech_discount`` (since 1.5.1.4): per-tech + per-slot research cost discount. Format ``research_cost_tech_discount <slot> <pct> <flat> <tech>…`` where ``slot`` is the resource index (0=food, 1=wood, 2=gold, 3=stone); ``pct`` accepts the ``-50%`` style string (``pct * 100`` parsed by ``effect_bonus_parse``); ``flat`` is currently unused (leave 0); the trailing tokens list 1 or more affected tech type-names. Stacked at the tail of ``apply_research_cost_modifiers`` and **additive** with ``research_cost_zero_slot``. May appear on any ``on_phase`` chain, an ``upgrade`` ``def``, or a race ``def <race>`` block. Works alongside the per-age ``research_cost_discount`` (the two apply independently, the final cost is ``base × (1 + age_discount_pct) × (1 + tech_discount_pct) − zero_slot_value − tech_flat``). Example — Bulgarians Mill techs -50% food: ``on_phase dark_age research_cost_tech_discount 0 -50% 0 horse_collar heavy_plow crop_rotation``.
- ``advance_cost_discount``: AdvanceOrder only.
- ``no_auto_upgrade 1``: skip age auto morph; train resolve also requires the form in ``player.upgrades``.
- ``line_upgrade 1`` (since 1.4.6.9): researchable unit-line form. Put it on a building's ``can_research``; completing research unlocks training and morphs previous-tier field units. Age ``units_auto_upgrade`` skips these forms. Training uses ``effective_can_train`` / ``resolve_trainable_unit_type`` (list the line root in ``can_train``); cost/time default to the line root (override with ``train_cost`` / ``train_time``). Optional ``effect unit_line_upgrade <type>``. No hardcoded unit names in the engine. See `Unit-line upgrades & top-tier training <unit-line-upgrade.htm>`_.

Example::

    def militia
    class soldier
    can_upgrade_to man_at_arms

    def man_at_arms
    is_a militia
    requirements feudal_age
    line_upgrade 1

    def barracks
    class building
    can_train militia
    can_research man_at_arms

On a building::

    can_advance feudal_age

Use ``can_advance`` (not ``can_research``) for phases. Press V on the building to view the
current phase.

``hide_locked_commands 1`` in ``def parameters`` hides commands whose requirements are not
yet met.

Besides plain type names (all must be owned — AND), ``requirements`` can ask for any N
buildings of a named group (since 1.4.5.8)::

    ; buildings with requirements castle_age join castle_age_buildings
    def stables
    class building
    requirements castle_age

    ; age advance and HQ upgrades can share the same group
    def imperial_age
    class phase
    requirements castle_age any_buildings 2 castle_age_buildings

    def castle
    class building
    requirements any_buildings 2 castle_age_buildings

``any_buildings <n> <group>_buildings`` strips ``_buildings`` to get the key, then
collects every building whose simple ``requirements`` list that key. Example:
``castle_age_buildings`` collects buildings with ``requirements castle_age``.
For an HQ stage, members use ``requirements keep`` and the gate uses
``any_buildings 2 keep_buildings``.

Use names like ``castle_age_buildings``, not bare phase names.
The group token does not trigger ``units_auto_upgrade``.

The attributes screen shows “belongs to age” from phase names in the building’s
simple ``requirements`` (e.g. barracks with ``requirements feudal_age`` → Feudal Age).
Buildings without a phase requirement omit this row.

Economy (since 1.4.0.x)
------------------------

``population_cost`` replaced ``food_cost``. Buildings can produce or hold resources::

    auto_production 1       ; auto produce (self-filling buffer); restarts while not full
    manual_production 1     ; player-started production
    auto_cultivate 1        ; farms; restarts only when storage is empty
    is_gather 1             ; output goes to building storage; workers haul to base
    resource_volume_max 8
    resource_volume_start 0
    production_type resource2
    production_time 18      ; seconds to fill one batch
    production_qty 8        ; amount per production cycle (into building storage)
    extraction_time 2       ; worker harvest time from building (seconds)
    extraction_qty 8        ; worker carry size per trip

Without ``is_gather``, both auto and manual production credit ``production_type`` output straight into the player's stockpile (e.g. ``gold_house``)::

    auto_production 1
    manual_production 1
    production_type resource1
    production_time 100
    production_qty 200

For pickable loot instead, use ``production_item`` (instead of ``production_type``)::

    production_item gold_pile
    production_qty 1

| Attribute | Role |
| --- | --- |
| ``production_type`` | Resource produced (with ``production_time`` and ``production_qty`` defines production capability) |
| ``production_time`` | Seconds per production cycle |
| ``production_qty`` | Output per cycle; without ``is_gather``, added to player resources; with ``is_gather``, to building ``resource_qty`` |
| ``auto_production`` | When ``1``, shows auto produce; loops after each cycle; use for self-filling buffers (e.g. gold house). StarCraft gas uses worker trips instead (see Deposits & gas); do not confuse with farm ``auto_cultivate`` |
| ``manual_production`` | When ``1``, shows manual produce; one cycle per click; independent from ``auto_production`` |
| ``auto_cultivate`` | Auto cultivation on ``is_gather`` buildings (e.g. farms); parallels ``auto_production`` |
| ``manual_cultivate`` | Manual cultivation; parallels ``manual_production``; set ``1`` explicitly when needed |
| ``production_item`` | Item type name; spawns pickable items beside the building on completion |
| ``is_gather`` | Output stays in the building until a worker with ``can_gather_building`` hauls it to a warehouse |
| ``resource_volume_max`` | Max stored in building (e.g. 8 vespene) |
| ``resource_volume_start`` | Initial stored amount when built (``0`` = empty) |
| ``extraction_time`` / ``extraction_qty`` | Worker harvest time and per-trip amount from building or deposit |

Gather modes (since 1.4.6.9)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Two gather mechanisms are available for mods:

1. **``trip`` (default):** one ``gather_qty`` pulse (plus ``extraction_*``), then drop off — StarCraft-like trips.
2. **``continuous``:** fill ``carry_capacity`` at a per-second rate, then drop off — Age of Empires II/IV style.

::

    def parameters
    gather_mode continuous

    def peasant
    class worker
    gather_mode continuous
    carry_capacity 10
    carry_capacity_food_carcass 35
    gather_rate wood 0.39
    gather_rate goldmine 0.38

| Property | Meaning |
| --- | --- |
| ``gather_mode`` | ``trip`` (default) or ``continuous``; on ``parameters`` and/or the worker |
| ``carry_capacity`` | continuous carry limit; ``0`` falls back to one ``gather_qty`` |
| ``carry_capacity_<type>`` | per-deposit/building override |
| ``gather_rate`` / ``gather_rate_<type>`` | continuous resources/sec; else ``qty/time`` |
| ``gather_from_shore`` | On a deposit, ``1`` lets ground workers gather from an **adjacent land** square (no boarding). Water workers still gather on the water square. Place the deposit on a ``water`` square. |

Use ``effect bonus carry_capacity N`` for wheelbarrow-style upgrades. Percent ``gather_time_*`` bonuses raise the effective continuous rate. Keys match deposit ``type_name`` (e.g. ``gather_time_food_livestock`` vs ``gather_time_food_carcass``), so shepherd and hunter civ bonuses can target different carcasses without hardcoding civ names. Random maps: ``rmg_deposit 0`` keeps the deposit from stealing a resource-slot keyword; ``rmg_water 1`` scatters it on interior water.


Gathering bonus keys (since 1.5.1.8)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The key of an ``effect bonus gather_time ...`` / ``effect bonus gather_qty ...`` row may be written in three ways; the engine tries them in this order:

| Form | Example | Use it for |
| --- | --- | --- |
| Deposit / building type | ``gather_time_goldmine`` | One specific deposit (the Britons' shepherd bonus uses this) |
| Resource slot number | ``gather_time_resource1`` | Every deposit that yields one exact resource slot |
| Resource name | ``gather_time_gold`` | By resource kind (``gold`` / ``wood`` / ``food`` / ``stone``) |

The most specific key wins: a deposit-scoped bonus takes precedence over a resource-wide one for that deposit. A bare ``gather_time`` behaves like ``all`` and applies to every resource. Percent values (``-13%``) shorten the gathering time, which the engine turns into a higher effective rate; plain integers are a fixed number of seconds.

A **technology** bonus and a **civilization phase** bonus (``on_phase … gather_time_…``) may use the *same* key — the mining-camp tech and the Romans' "5% faster at everything" are both written for ``resource1``. The engine keeps the two apart and applies **both**: the percentages multiply (a -13% tech plus a -50% civ bonus is -56.5% of the time), so neither one can silently erase the other.

The resource *names* are not hardcoded in the engine: a rules file declares them with ``parameters resource_names resource1 gold resource2 wood resource3 food resource4 stone``, and the engine resolves ``gather_time_gold`` through that declaration.

The attribute screen shows the **effective** gathering rate: after researching the mining camp, the "gather rate gold mine" row goes from 0.38 to 0.44 per second, exactly like the real speed in a match. The attribute screen and the live simulation share one bonus-resolution implementation (``soundrts/gather_rate.py``), so the two can no longer disagree.
Market system (since 1.4.6.9)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Buy/sell, tribute, and route trade are rules-driven — **no** hardcoded resource names or gold-only payouts. Full tables: `Market system <market-system.htm>`_.

Highlights:

- ``def parameters``: ``market_currency``, ``market_commodities``, ``market_menu_labels``, tax/tribute/trade distance keys.
- Buildings: ``is_market 1``. Trade units: ``is_trade_unit 1``, ``trade_hubs``, ``trade_rewards`` (one or more).
- Orders: ``market_buy`` / ``market_sell`` / ``tribute`` / ``trade``.
- Example wiring: ``mods/aoe2/rules.txt``; player notes (zh): `market-and-trade <../../zh/player/market-and-trade.htm>`_.

.. note::

   ``auto_production`` and ``manual_production`` are separate flags and may both be ``1`` (e.g. ``gold_house``). ``auto_production`` absent or ``0`` does not imply manual mode; set ``manual_production 1`` for the manual command. Same for ``auto_cultivate`` / ``manual_cultivate`` on farms.

.. note::

   ``is_create`` is deprecated: ground ``class resource`` piles are no longer spawned. Use ``production_type`` (direct stockpile), ``is_gather`` (building storage), or ``production_item`` (spawn items).

``class resource`` is separate from ``class deposit``. Map deposits::

    mineral_field 1500 a1
    geyser 1 e1

Gas structures must sit on the matching deposit::

    requires_deposit geyser
    is_buildable_anywhere 0

See ``sc_gas_building`` / ``assimilator`` in ``mods/starcraft/rules.txt``. Player guide:
``../player/starcraft-resources.htm``. The attributes screen (V) adds requires deposit;
StarCraft gas debits ``source_qty`` via worker ``extraction_*``, with optional ``gather_slots`` for concurrent extractors.

Respawning units (since 1.5.2.5)
-------------------------------

Write ``respawn_time <seconds>`` in a unit or building definition to make it
come back after it is destroyed — the RPG-style endless monster pack::

    def footman
        respawn_time 20

The unit reappears **on the square where it fell**, ``<seconds>`` later, as a
brand new unit: full health, no leftover buffs, and no carried-over level or
XP. ``0`` (the default) means the unit never comes back.

| Field | Default | Meaning |
| --- | --- | --- |
| ``respawn_time`` | ``0`` | Seconds until the destroyed unit respawns on the same square. ``0`` = never respawn. |

A respawning unit **keeps its side alive**: wiping out an army of them does
not make the game declare that computer defeated, because its units are about
to come back. The older hero revival (``is_revivable`` + ``revival_time``)
gets the same protection — a unit waiting to be revived also keeps its side
alive.

A map can override the rules per unit type and per slot with
``respawn <type> <seconds>`` inside a ``computer_only`` line — see
``mapmaking.rst``.
A map can also respawn a **whole faction** at once with
``respawn_group <seconds>`` (mutually exclusive with the per-type
``respawn``) — see ``mapmaking.rst``.


Heroes (since 1.4)
---------------------

Define hero units in any ``rules.txt`` (base rules, mods, campaign packs, multiplayer map packs). They work in skirmish, random maps, multiplayer, and campaigns: kill XP, ``xp_thresholds`` leveling, ``is_revivable`` revival, inventory, etc. Cross-chapter save (``campaign_carryover`` in the next section) is an extra feature for single-player campaigns only.

Multiplayer example: ``hero`` / ``hero_knight`` in ``res/multi/td2/rules.txt``.

::

    def hero
    class soldier
    global_count_limit 1
    is_revivable 1
    revival_time 10
    xp_thresholds 200 500 900
    hp_max_per_level 1000
    mdg_per_level 100
    resource_rewards 300
    xp_reward 100

``Level and XP (``level`` / ``xp`` / ``xp_thresholds`` / ``xp_threshold_growth``)``

| Field | Default | Meaning |
| --- | --- | --- |
| ``xp_thresholds`` | (empty) | Cumulative XP gates. The first value is the total XP for level 2 (or level 1 when starting at level 0); each following value is the next level. |
| ``max_level`` | (none) | Hero level cap. With ``xp_threshold_growth``, rules load generates ``max_level - 1`` thresholds automatically |
| ``xp_threshold_growth`` | (none) | Auto-generate ``xp_thresholds`` from a formula (table below). Requires ``max_level``; use either this or an explicit ``xp_thresholds`` list (explicit list wins) |
| ``level`` | ``1`` | Starting level. When ``\> 1`` with ``xp_thresholds``, cumulative ``*_per_level`` bonuses and ``level_skills`` are applied on spawn. |
| ``xp`` | ``0`` | Optional starting cumulative XP. |
| ``level_up_heal_full`` | ``0`` | ``1`` = restore full HP and mana on each level up; ``0`` = add only the ``hp_max_per_level`` / ``mana_max_per_level`` increment to current values (default). |
| ``level_up_reset_xp`` | ``0`` | ``1`` = reset current XP to 0 after each level up; ``0`` = keep cumulative XP (default). When ``1``, prefer per-level ``xp_thresholds`` (XP since last level-up), not cumulative totals. |

- Max level = ``len(xp_thresholds) + 1`` (e.g. nine thresholds → level 10 cap).
- Unit status (Tab): heroes with ``xp_thresholds`` always announce level (including 0 and 1). XP is shown as ``current / next gate`` (at level 0 the next gate is ``xp_thresholds[0]``).
- ``xp_thresholds`` (or ``xp_threshold_growth`` after expansion) alone → default level 1 at game start; ``level 0`` starts below level 1.

:strong:```xp_threshold_growth`` curve types`` (threshold index ``i`` starts at 0 for level 2, 3, …)

| Type | Syntax | Formula |
| --- | --- | --- |
| linear | ``linear BASE STEP`` | ``BASE + STEP × i`` |
| quadratic | ``quadratic BASE A B`` | ``BASE + A×i + B×i²`` |
| polynomial | ``polynomial c0 c1 c2 …`` | ``c0 + c1×i + c2×i² + …`` |
| geometric | ``geometric FIRST RATIO`` | ``FIRST × RATIO^i`` (``RATIO`` may be fractional, e.g. ``1.08``) |

Example (100-level hero, linear cumulative XP)::

    def long_hero
    class soldier
    max_level 100
    xp_threshold_growth linear 100 50
    hp_max_per_level 30
    mdg_per_level 2

Example (Raynor-style quadratic curve, same as ``40 90 160 250 …``)::

    def raynor_curve
    class soldier
    max_level 10
    xp_threshold_growth quadratic 40 40 10
    hp_max_per_level 30

Example (child def overrides only the level cap; inherits parent ``xp_threshold_growth``)::

    def base_hero
    class soldier
    max_level 100
    xp_threshold_growth linear 100 50

    def short_campaign_hero
    is_a base_hero
    max_level 20

Example (level 0 start, explicit threshold list)::

    def raynor
    is_a footman
    xp_thresholds 40 90 160 250 360 490 640 810 1000
    hp_max_per_level 30
    mdg_per_level 2
    level 0

Example (full heal on level up)::

    def raynor
    is_a footman
    xp_thresholds 40 90 160
    hp_max_per_level 30
    level_up_heal_full 1

Example (level 3 start with initial XP)::

    def veteran_hero
    is_a knight
    xp_thresholds 200 500 900
    hp_max_per_level 20
    level 3
    xp 500

Campaign hero carryover (rules-driven)
---------------------------------------

Add ``campaign_carryover 1`` on a hero def from the previous section. Only single-player campaigns: on victory, progress is saved to ``user/campaigns.ini`` and restored on the next chapter (defeat retry does not overwrite). Co-op does not persist heroes.

::

    def my_hero
    is_a knight
    campaign_carryover 1
    campaign_carryover_stats 1
    campaign_carryover_inventory 1
    inventory_capacity 8

| Field | Default | Meaning |
| --- | --- | --- |
| ``campaign_carryover`` | ``0`` | ``1`` = enable cross-chapter save |
| ``campaign_carryover_id`` | def name | Keys ``hero_\<id\>\_xp``, ``\_level``, ``\_inventory`` |
| ``campaign_carryover_stats`` | ``1`` | Level + XP |
| ``campaign_carryover_inventory`` | ``1`` | Backpack items |

Stats only: ``campaign_carryover_inventory 0``. Inventory only: ``campaign_carryover_stats 0``. No carryover: omit ``campaign_carryover 1``.

Optional in ``campaign.txt``: ``hero_min_level 13:2 16:3 …`` for chapter floor levels.

Separate from ``campaign_flag`` / ``add_inventory_item`` (story tokens, alliances). See ``mod/campaign-hero-carryover.htm``.

Transport containers (field rename since 1.4.4.9; legacy names still accepted)
-------------------------------------------------------------------------------

Units or buildings with ``transport_capacity`` act as transport containers. Related properties:

| Property | Effect | Example |
| --- | --- | --- |
| ``passenger_attack_types`` | Unit types that may attack outside while inside | ``passenger_attack_types archer knight`` or ``all`` |
| ``load_bonus`` | Per loaded unit → stats added to the **container** | ``load_bonus speed 0.5 mdg 2`` |
| ``passenger_bonus`` | Stats added to the **passenger** while inside (rolled back on unload) | ``passenger_bonus rdg_range 1 mdg 2`` |

Example::

    def flyingmachine
    class soldier
    transport_capacity 8
    passenger_attack_types knight archer
    load_bonus speed 0.5
    passenger_bonus rdg_range 1

    def wall
    class building
    transport_capacity 4
    passenger_attack_types archer catapult
    passenger_bonus mdg 2

- Without ``passenger_attack_types``, passengers cannot attack outside targets by default.
- ``load_bonus`` and ``passenger_bonus`` can be combined on the same container.

Square occupancy (``space``, since 1.4.5.8)
---------------------------------------------

``space`` is a precision property (decimals allowed). It is how much **abstract
capacity** a unit takes on its air/ground/water layer of a map square. Capacity
equals map ``square_width`` in the same units. It does not change physical
collision size.

| Setting | Effect |
| --- | --- |
| ``space 0`` (default) | No abstract capacity use (unlimited on that layer, legacy) |
| ``space 1`` on ``square_width 12`` | Occupies 1 of size 12 (at most 12) |
| ``space 0.5`` on ``square_width 12`` | At most 24 |
| ``space 12`` on ``square_width 12`` | Fills the whole square alone |
| ``space`` > ``square_width`` | Unit cannot enter that square |

``square_width`` is the size of each map square (e.g. a1). ``space`` uses the same
units for **abstract capacity only**.
Capacity is counted **per alliance** (each side up to ``square_width``); enemy
occupancy does not use your budget. Allies share one budget.
When your side is full, movement into it and training that would spawn there are
refused (voice ``not_enough_space``). Layers are separate: ground occupancy does
not block air units.

Example::

    def peasant
    class worker
    space 1

    def siege_engine
    class soldier
    space 4

See also map ``square_width`` in ``mod/mapmaking.rst``.

Items (since 1.4.1.3)
----------------------

::

    def magic_sword
    class item
    consume_on_pickup 0
    buffs power_buff
    resource_rewards resource1 50

``is_loot 1`` drops the item when the carrier dies.

``item_decay <seconds>`` how long the item disappears after it was dropped on the ground (``0`` = never disappears, the default). The timer only runs **while the item lies on the ground** -- picking it up stops the countdown, dropping it again restarts it. Example::

    def magic_sword
    class item
    item_decay 300

.. note::
   The AoE2 ``relic`` deliberately has **no** ``item_decay`` -- campaigns treat relics as required objectives, and if such an item expires the campaign cannot be completed. Check whether your item is used as a level objective before giving it a lifetime.

``deposit_decay <seconds>`` how long a deposit / hunt carcass disappears after it was created (``0`` = never disappears, the default). The harvestable carcass left behind by a killed animal (deer / sheep / boar) is such a deposit. Example::

    def food_carcass
    class deposit
    deposit_decay 120

.. note::
   Do not set ``deposit_decay`` on ordinary map deposits (gold mines, forests) -- they are map resources, not temporary carcasses.

``Item sounds (``style.txt``; use sounds since 1.4.4.6)``

| When | Item ``style.txt`` | Unit ``style.txt`` | Global default (``def thing``) |
| Pickup | ``on_pickup`` | ``pickup_\<item type\>`` | ``pickup`` |
| Drop | ``on_drop`` | ``drop_\<item type\>`` | ``drop`` |
| Use | ``use`` / ``on_use`` | ``use_\<item type\>`` | ``item_used`` |

On the item (``use`` and ``on_use`` are equivalent; multiple IDs are chosen at random)::

    def zhuiri_jianfa_book
    title 7754
    pickup 1506
    use 1506

On the unit::

    def raynor
    use_zhuiri_jianfa_book 1506

Global fallback::

    def thing
    item_used 1194 1195 1196

Inheritance (``is_a``) works like ``on_pickup`` / ``on_drop``: derived types override parents.

Inventory and equippable items (since 1.4.3.1)
------------------------------------------------

Units need ``inventory_capacity`` > 0 to hold items. Each item uses one slot (``transport_volume``
is defined but capacity currently counts items, not volume).

Inventory item passive income (rules-driven)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Items may set ``inventory_production_rates`` (same per-second resource list / PRECISION
scaling as building ``production_rates``). The host needs ``apply_inventory_production 1``
or ``slow_update`` will not credit anything. The engine never hardcodes relic/monastery
type names.

::

    def relic
    class item
    inventory_production_rates 0.5 0 0 0

    def monastery
    class building
    inventory_capacity 10
    receive_items 1
    accepted_items relic
    accept_from self
    accept_givers monk
    apply_inventory_production 1

When every ``inventory_victory 1`` item on the map is held by one allied camp,
``parameters`` ``inventory_victory_time`` (seconds; 0 = off) starts the same
countdown voice/victory path as building ``victory_time``. Races may set
``team_inventory_production_bonus_pct`` (Aztec relic team bonus) or
``inventory_production_bonus_pct``.

Research HP stack (rules-driven)
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Upgrades may set ``research_stack_hp 1``. A race may set
``research_stack_hp_bonus 5 monk``. Each completed flagged research applies
``effect bonus hp`` to matching units and stores the same entry in
``_phase_bonus_pool`` for future trains (Aztec monks +5 HP per monastery tech).

Built-in gear (traditional)::

    def footman
    weapons sword          ; class weapon — built-in, not in backpack
    armor footman_armor    ; class armor — built-in

Equippable items (unified model): the same type name can be ``class item``::

    def sword
    class item
    equippable_as_weapon 1
    mdg 3.5
    mdg_range 1
    transport_volume 1

    def footman_armor
    class item
    equippable_as_armor 1
    mdf 0.5

When ``weapons`` / ``armor`` on a unit point to equippable items, the engine creates item
instances at spawn and puts them in inventory. If the unit has no built-in gear of that
kind and ``spawn_weapons_equipped`` / ``spawn_armor_equipped`` is ``1`` (default), they are
silently equipped::

    def footman
    inventory_capacity 2
    weapons sword
    armor footman_armor

Gear switching rules when a unit has both built-in and item gear (e.g.
``weapons bow sword`` with ``bow`` as ``class weapon`` and ``sword`` as equippable item):

- Built-in gear is always equipped at spawn; item gear goes to the backpack.
- With ``spawn_weapons_equipped 1`` (default), item weapons stay in the backpack and cannot
  be equipped; with ``spawn_weapons_equipped 0``, the player may equip them manually.
- Built-in gear can only switch with built-in gear; item gear only with item gear;
  no cross-switching between the two kinds. Same rules apply to armor
  (``spawn_armor_equipped``).

Mixed archer example::

    def archer
    weapons bow sword
    spawn_weapons_equipped 1   ; bow equipped, sword in backpack, sword not equippable
    inventory_capacity 3

    def archer
    weapons bow sword
    spawn_weapons_equipped 0   ; bow equipped, sword in backpack, player may equip sword
    inventory_capacity 3

Consumables (``buffs`` only, no ``equippable_as_*``) are used from the backpack with Enter,
not from the equipment screen. On success, ``use`` / ``on_use`` sounds play; normal consumables
announce the item title plus "used".

Skill books (permanently learn a skill; consumed on successful use)::

    def zhuiri_jianfa_book
    class item
    skills skill_zhuiri_jianfa
    learn_level 10
    transport_volume 1

- ``learn_level`` / ``learn_level_skills``: minimum level to learn from the book (strictest of
  unit ``learn_level_skills`` and item rules).
- Unit ``level_skills``: auto-unlock on level up (separate from books; do not duplicate the same
  skill or use returns ``skill_already_known`` and keeps the book).
- With ``learn_level`` / ``learn_level_skills`` on the item, pickup does not grant the skill;
  the player must use the book from the backpack.
- Success: use sound + TTS skill title + ``skill_learned`` message; failure: ``order_impossible``
  with ``skill_level_too_low`` / ``skill_already_known`` etc.

``Treasure with ``use_square`` (rewards only when used in backpack at a named square)::

    def mystery_treasure
    class item
    use_square b2
    resource_rewards resource1 150

Server orders (also usable in trigger ``order`` actions): ``equip_weapon``, ``unequip_weapon``,
``equip_armor``, ``unequip_armor``, ``use_item``, ``drop``.

Unit default behavior (since 1.4.3.1)
--------------------------------------

Per-unit starting behavior in ``rules.txt``:

- ``ai_mode``: ``offensive``, ``defensive``, ``guard``, or ``chase``. Default: ``offensive``
  for soldiers, ``defensive`` for workers. Applies to combat units.
  ``chase`` keeps one ``AttackAction`` and follows across squares (no auto ``go``);
  ``offensive`` / ``guard`` still respect spawn ``position_to_hold`` until an order ``stop()``\ s;
  ``defensive`` / ``chase`` do not.
- ``auto_gather``: ``1`` or ``0``. Default ``1``. Workers only.
- ``auto_repair``: ``1`` or ``0``. Default ``1``. Workers only.
- ``auto_explore``: ``1`` or ``0``. Default ``0``. Mobile units (speed > 0).
- ``can_auto_explore``: ``1`` or ``0``. Default ``0``. Adds enable/disable auto-explore to
  the unit's command menu. Enter enables ordinary explore; Ctrl+Enter enables imperative explore.
- ``no_number`` (since 1.4.3.2): ``1`` or ``0``. Default ``0`` (always speak serial numbers,
  e.g. "peasant 1 at a1"). When ``1``: omit the number while only one living unit of that
  type exists ("Guan Yu at a1"); with two or more, use numbers ("Guan Yu 1", "Guan Yu 2").
  Group summaries follow the same rule. For unique heroes or leaders.

``ai_mode patrol`` is invalid — patrol requires a route command. Neutral computer units are
still forced to guard + counterattack regardless of ``ai_mode``.

Player units in ``offensive``, ``defensive``, or ``chase`` mode do not auto-attack neutral
units (``computer_only ... neutral``) and defensive mode does not flee from neutrals alone.
Plain ``go`` on a neutral only moves; plain ``attack`` on ``is_huntable`` deals damage.
Use an imperative attack (e.g. Ctrl+click on the unit) to make the AI treat a neutral creep/NPC as an auto-engage target.

Example::

    def knight
    class soldier
    ai_mode guard
    auto_explore 1
    can_auto_explore 1

    def peasant
    class worker
    auto_gather 1
    auto_repair 0
    ai_mode defensive

Capture / default occupy order
-------------------------------

Target — ``capture_hp_threshold`` (on capturable buildings/units):

| Value | Meaning |
| --- | --- |
| ``0`` (default) | Not capturable via HP threshold |
| ``100`` | Contact capture: convert owner on arrival, no damage; default right-click order is capture (see ``can_capture``) |
| ``30`` etc. | Capturable when HP ≤ that percentage during normal combat |

Attacker — ``can_capture`` (on soldiers/workers with attack):

| Value | Meaning |
| --- | --- |
| ``1`` (default) | Right-click enemy with ``capture_hp_threshold 100`` → default capture; AI uses contact capture |
| ``0`` | Same target → default attack/move; AI attacks normally |

Requires ``attack`` in the unit's skills; target must be a living, vulnerable enemy.

Example — only footmen capture barracks; archers attack::

    def captured_barracks
    class building
    capture_hp_threshold 100
    ...

    def footman
    class soldier
    can_capture 1
    ...

    def archer
    class soldier
    can_capture 0
    ...

Random-map POI ``captured_barracks`` and HoMM-style play: ``player/英雄无敌与文明5玩法说明.htm``.

Ship repair (since 1.4.1.1)
------------------------------------

give order — transfer an inventory item to another unit::

    give <target unit id>
    give <target unit id> <item type or id>

Target fields (all must pass):

- ``receive_items 1`` (default 0 — NPCs must opt in)
- ``accepted_items`` — optional whitelist of item types (``is_a`` inheritance supported); empty = any
- ``accept_from`` — optional list: ``self``, ``ally``, ``neutral``, ``enemy``; empty = any

Example NPC that accepts any item from anyone::

    def quest_npc
    receive_items 1
    inventory_capacity 5

Example: allied knights accept only ``knight_lance`` from allies::

    def knight
    receive_items 1
    accepted_items knight_lance
    accept_from ally

Delivery records ``received_items`` on the target for trigger checks. Items apply ``skills`` /
``buffs`` on receipt like ``pickup``. Script delivery ignores target ``inventory_capacity``.
Multiplayer demo: ``res/multi/give_demo.txt``. Campaign relation demos: ``The Legend of Raynor`` ch. 14–16
(``res/single/The Legend of Raynor/14.txt``, ``15.txt``, ``16.txt``).

Build fields, addons & lift-off (StarCraft-style, ``mods/starcraft``)
-----------------------------------------------------------------------------

The engine supports build fields, worker build modes, Terran addons, and
lift-off recombine. Reference implementation: ``mods/starcraft/rules.txt``. Player guides:

- Terran addons: ``../player/starcraft-terran.htm``
- Zerg creep & Queen tumors: ``../player/starcraft-zerg-creep.htm``

Build fields (Protoss psi / Zerg creep)
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

| Attribute | Role |
| --- | --- |
| ``provides_build_field \<name\>`` | Marks nearby squares (e.g. ``psi``, ``creep``) |
| ``requires_build_field \<name\>`` | Requires that field to place/build; ``0`` exempts the type (Nexus, Pylon, Assimilator; Photon Cannon **does** need psi) |
| ``build_field_radius \<tiles\>`` | Provider radius (main-square BFS steps; use this or ``build_field_radius_m``) |
| ``build_field_radius_m \<meters\>`` | Provider radius in meters (same scale as ``rdg_range``); Euclidean distance from provider `` (x,y)`` |
| ``build_field_persists 1`` | Marks remain after provider is destroyed (Zerg creep) |
| ``build_field_spreads 1`` | Spread marks to adjacent squares each second |
| ``build_field_spread_squares N`` | Layers per tick (default 1 when ``build_field_spreads``) |
| ``requires_build_field_on_square 1`` | Entire square must be marked (Zerg); else live field anywhere on square suffices (Protoss) |
| ``loses_power_without_field 1`` | Power down without live field: halt build/train/power (Protoss) |

:strong:```build_field_radius`` vs ``build_field_radius_m``

Use one radius property per provider; leave the other at 0 (default).

| Property | How range is measured | Typical use |
| --- | --- | --- |
| ``build_field_radius`` | BFS steps from the provider's main square (discrete tiles) | Legacy tile-based creep |
| ``build_field_radius_m`` | Euclidean distance from the provider's (x, y) in meters | Protoss psi chains (SC2-like); Zerg Hatchery / creep tumor in ``mods/starcraft`` |

One map square is about 12 m wide (``square_width 12``). Examples in the StarCraft mod:
Nexus 18 m, Pylon 12 m, Hatchery 12 m, creep tumor 4 m.

Live vs marked field

- Live field — currently provided by standing buildings/units (meter: point-in-circle; tiles: BFS from ``place``).
- Marked field — persistent square marks painted on registration and/or spread each second.

``has_build_field_on_square`` accepts live OR marked. Zerg ``requires_build_field_on_square 1`` checks marked squares only (you cannot build on live creep that has not spread/marked yet).

When ``build_field_persists 1`` or ``build_field_spreads 1`` is set, meter-radius providers also paint marks in range (needed so Hatchery-only ``build_field_radius_m`` still allows Zerg building).

Queen creep tumor (``mods/starcraft``): summon skills place ``creep_tumor`` buildings on targeted squares. Skill attributes:

| Attribute | Role |
| --- | --- |
| ``summon_requires_build_field \<name\>`` | Target square must have that field (live or marked) |
| ``summon_requires_marked_field 1`` | Target must be marked (tumor Extend; Queen Spawn omits this) |

Player guide: ``../player/starcraft-zerg-creep.htm``. Mod readme: ``mods/starcraft/readme.txt``.

Protoss (``protoss_building``)::

    requires_build_field psi
    is_buildable_anywhere 1
    self_constructs 1
    loses_power_without_field 1

Nexus: ``requires_build_field 0`` + ``provides_build_field psi``. Pylon: ``requires_build_field 0`` (may warp off-field; creates psi). Gateways etc. need psi. Photon Cannons must warp in psi and do not attack while unpowered (``loses_power_without_field``).

Zerg (``zerg_building``)::

    requires_build_field creep
    requires_build_field_on_square 1
    is_buildable_anywhere 1
    self_constructs 1

Hatchery: ``provides_build_field creep`` + ``build_field_radius_m 12`` + ``build_field_persists 1`` +
``build_field_spreads 1``. Queen Spawn creep tumor / tumor Extend — see ``../player/starcraft-zerg-creep.htm``.

UI: ``def build_field_\<name\>`` + ``title \<tts_id\>`` in ``ui/style.txt``; optional ambient ``noise``.

Deposits & gas (``requires_deposit`` / ``is_an_extractor``)
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

| Attribute | Role |
| --- | --- |
| ``requires_deposit \<type\>`` | Must build on a map deposit (e.g. ``geyser``); deposit is removed on completion |
| ``is_buildable_anywhere 0`` | With ``requires_deposit``, blocks building on building land |
| ``is_an_extractor 1`` | On completion, copy deposit reserve onto the building as ``source_qty``; worker gathers debit it |
| ``deposit_volume N`` | Default reserve on the deposit type when the map uses marker qty ``1`` |
| ``depleted_production_qty N`` | Per-trip yield after ``source_qty`` hits 0 (``0`` = stop; StarCraft gas uses ``2``) |
| ``gather_slots N`` | Max workers extracting at once; ``0`` = unlimited. StarCraft gas uses ``3`` (4th+ wait) |

Gas template ``sc_gas_building`` (SC1-style) uses ``is_an_extractor`` + worker trip gather (``auto_production 0``) + ``extraction_qty`` / ``depleted_production_qty`` + ``gather_slots 3``.
Workers need ``can_gather assimilator`` (building type), not ``geyser`` (deposit). Resource type is ``resource_type``.
Practical tip: **3** workers per gas structure is optimal; more still produces gas but does not scale much past three.

Unit spawn hosts (``spawns_unit``)
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

Any building can auto-spawn units (Zerg Hatchery → larva is just one use)::

    spawns_unit larva
    larva_cap 3
    larva_spawn_time 15

| Attribute | Role |
| --- | --- |
| ``spawns_unit \<type\>`` | Auto-spawn this unit type on the same square |
| ``larva_cap N`` | Max owned units of that type on the square |
| ``larva_spawn_time N`` | Seconds between spawns |
| ``morph_as_train 1`` | Morph uses the target unit's train cost/time (larva → Zerg units) |

By default (e.g. StarCraft hatchery): on completion the host fills up to ``larva_cap``, then tops up on the interval. With ``spawn_immediate 1`` (e.g. aoe2 pasture): spawn **one** on ready, then top up toward ``larva_cap`` on the interval. A ``time_cost`` percent buff on the spawn host (e.g. Queen inject) speeds morphs of units it spawns. ``larva_cap`` alone (no ``spawns_unit``) still defaults to spawning ``larva`` for compatibility.

Worker build modes
>>>>>>>>>>>>>>>>>>

| ``build_mode`` | Behavior |
| --- | --- |
| ``assisted`` | Worker stays until done (Terran SCV, default) |
| ``place_and_leave`` | Worker places site and leaves; ``self_constructs 1`` finishes building (Probe) |
| ``sacrifice`` | Worker is consumed (Drone) |

Also: ``self_constructs 1``, ``build_sacrifices_worker 1``, ``is_buildable_anywhere 1`` (no separate ``class building_land`` slot on Protoss/Zerg/flying Terran).

Terran addons
>>>>>>>>>>>>>

| Attribute | Role |
| --- | --- |
| ``can_have_addon \<types\>`` | Host types (Barracks / Factory / Starport) |
| ``addon_max N`` | Max attached addons (default 1) |
| ``is_addon 1`` | Addon building (Tech Lab, Reactor) |
| ``addon_host_types \<hosts\>`` | Which hosts accept this addon |
| ``addon_grants_train_\<host\> \<unit\>`` | Extra train option when attached |
| ``addon_grants_research \<tech\>`` | Extra research when attached |
| ``addon_train_multiplier N`` | Reactor double production |
| ``addon_offset_x \<value\>`` | Side slot offset east of host (default 3.5 tiles) |

Build addon on an existing host, not bare ground.

Lift-off & recombine
>>>>>>>>>>>>>>>>>>>>

| Attribute | Role |
| --- | --- |
| ``can_change_to \<flying\>`` | Ground host can lift |
| ``ground_form \<ground\>`` | Flying form lands as this type |
| ``change_time \<sec\>`` | Morph time for ``change_to`` (no resource/pop cost) |

Lift: addons detach on ground; building land is restored under the host (**same type the building consumed when built**; StarCraft maps use ``build_site``). If the unit has no saved reference, the map’s ``building_land`` or a sole ``nb_<type>_by_square`` keyword is used.

Land: consumes nearest ``class building_land`` object on the square (API names like ``find_meadow_near_xy`` are historical).

Recombine: Tab Tech Lab → Backspace go (flies to landing slot west of lab) → ``change_to`` ground.

Building land vs slot: building land = land permission; reattach needs slot alignment
(``tech_lab.x ≈ factory.x + addon_offset_x``, within ~2.5 tiles Manhattan).

Landing on own lift-off patch does not reattach. Wrong land with orphan addon → TTS ``addon_reattach_failed`` (7350).

Test maps: ``terran_addon_test``, ``terran_recombine_test``; campaign ``sc_build_tests`` ch. 3–4.

Ship repair (since 1.4.1.1)
----------------------------

``can_repair_ships 1`` on workers or buildings. Workers repair adjacent shore ships (6
squares); buildings auto-repair ships in neighboring water (8 squares).

StarCraft modding primitives (since 1.5.2.4)
----------------------------------------------

These keywords let one rules file drive both StarCraft 1 and StarCraft 2 style
mods. The engine hardcodes no unit name: everything below is data-driven.
Reference implementation: ``mods/starcraft/rules.txt``.

Shield layer (Protoss plasma shields / SC2 shields)
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

A unit may carry a separate **shield pool** in front of its hit points. Damage
is subtracted from the shield first; only what overflows reaches the HP.

| Attribute | Role |
| --- | --- |
| ``shield_max \<hp\>`` | Size of the shield pool (0 = no shield) |
| ``shield_start \<hp\>`` | Shield value the unit spawns with (defaults to ``shield_max``) |
| ``shield_regen \<hp\>`` | Shield points restored per regeneration tick |
| ``shield_regen_cd \<sec\>`` | Delay between two regeneration ticks |
| ``shield_regen_ready \<sec\>`` | Wind-up before the first regeneration tick |
| ``shield_pierce 1`` | This unit's damage ignores the defender's shield pool entirely (e.g. a psi storm) |

Taking damage resets the regeneration timer, so a unit only recovers its shield
after it has been out of combat for ``shield_regen_ready`` + ``shield_regen_cd``
seconds -- the StarCraft plasma shield behaviour.

Example (Protoss zealot with a plasma shield and a shield upgrade)::

    def zealot
    is_a sc_light
    shield_max 60
    shield_regen 2
    shield_regen_cd 2
    shield_regen_ready 5

Upgrades may add to the pool with the existing ``effect bonus`` row::

    def protoss_plasma_shields_2
    is_a upgrade
    effect bonus shield_max 10

The bonus scales the **current** shield as well, so a unit that already has a
shield is not left with a stale (smaller) pool after the research.

Warp-in / Nydus canal (instant unit summoning)
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

A building can teleport units onto a remote square -- the Protoss **warp gate**
and the Zerg **nydus canal** are the same engine primitive.

| Attribute | Role |
| --- | --- |
| ``warp_in_types \<type\> [<type>…]`` | Unit types this building may summon (space-separated) |
| ``warp_in_charge N`` | How many units may be warped in before a recharge is needed |
| ``warp_in_recharge \<sec\>`` | Seconds needed to recharge (0 = no cooldown) |
| ``warp_in_needs_field \<name\>`` | Build field the destination square must carry (``psi``, ``creep``); empty = none |
| ``warp_in_field_radius_m \<m\>`` | Radius (meters) of the field the building projects |
| ``warp_in_effect \<type\>`` | Effect class deployed at the destination (optional) |
| ``warp_in_skill \<keyword\>`` | Order keyword of the building (``warp_in`` or ``nydus_in``) |

A building that declares ``warp_in_types`` automatically gets the matching
order in its command menu (right-click the building, then pick the unit type and
the destination square). The destination must carry the required build field and
lie inside ``warp_in_field_radius_m``; each summon spends one charge and starts
the recharge timer.

Example::

    def warp_gate
    is_a protoss_building
    warp_in_types zealot dragoon stalker
    warp_in_charge 2
    warp_in_recharge 45
    warp_in_needs_field psi
    warp_in_field_radius_m 20
    warp_in_skill warp_in

    def nydus
    is_a zerg_building
    warp_in_types zergling hydralisk
    warp_in_charge 3
    warp_in_recharge 60
    warp_in_needs_field creep
    warp_in_field_radius_m 24
    warp_in_skill nydus_in

Burning structures (low-HP buildings catch fire)
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

A building whose hit points fall below a threshold catches fire and keeps
losing hit points until it explodes -- the StarCraft 1 / 2 "burning building"
behaviour.

| Attribute | Role |
| --- | --- |
| ``burn_hp_threshold_pct \<pct\>`` | The building starts burning below this percentage of its maximum HP (default 33) |
| ``burn_damage \<hp\>`` | HP lost per burn tick, on the same scale as ``hp_max`` (0 = the building never burns) |
| ``burn_interval \<sec\>`` | Seconds between two burn ticks (default 1) |

Example::

    def sc_building
    is_a building
    burn_hp_threshold_pct 33
    burn_damage 5
    burn_interval 1

Out-of-combat regeneration (Zerg natural regen)
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

The existing ``hp_regen`` / ``hp_regen_cd`` / ``hp_regen_ready`` keywords give
a unit a natural regeneration cycle: the unit regenerates ``hp_regen`` hit
points every ``hp_regen_cd`` seconds, but only after it has been out of combat
for ``hp_regen_ready`` seconds. A mod only has to put them on a base class::

    def zerg_unit
    is_a sc_light
    hp_regen 0.5
    hp_regen_cd 5
    hp_regen_ready 8

Unit collision (StarCraft "no body blocking")
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

``collision 0`` removes a unit from the collision matrix, so units pass through
each other instead of blocking one another -- the StarCraft movement model,
where soldiers do not body-block each other but buildings still block.

| Attribute | Role |
| --- | --- |
| ``collision 0`` | The unit does not block other units and is not blocked by them |
| ``collision 1`` | The unit blocks other units (default) |

Example::

    def sc_light
    is_a unit
    collision 0

Buildings keep ``collision 1``.

Building bridges on water (tile spans)
---------------------------------------

Workers can build ``is_buildable_on_water_only 1`` spans on pure water; on completion
``bridge_terrain`` (e.g. ``bridge_deck``) is applied. Scaffold sites use normal
``buildingsite`` TTS; footsteps use the finished terrain ``ground``. See
`water-bridge-building.htm <water-bridge-building.htm>`_ (`zh <../../zh/mod/water-bridge-building.htm>`_).

Herding (workers)
------------------

``can_herd 1`` lets a worker herd animals with ``herdable 1`` (for example sheep). The
default is ``0``; enable herding explicitly per worker type in ``rules.txt``.

:strong:```can_capture`` — ``1`` or ``0``. Default ``1``. On units with ``attack`` skills: when
``0``, right-click on enemies with ``capture_hp_threshold 100`` uses normal attack/move instead
of the default capture order; AI contact-capture is disabled too. See Capture / default occupy
order above.

Hunting system (Age of Empires style)

See ``../player/hunting.htm``. Summary:

- Default order on **all** neutrals (including ``is_huntable`` wildlife) is ``go`` (approach / claim); attack requires imperative (Ctrl+Backspace, or ``go`` then Ctrl+Enter). Owned ``is_huntable`` still defaults to ``attack`` (slaughter).
- Imperative / explicit ``attack`` on ``is_huntable`` deals damage; kills spawn a ``food_deposit`` carcass (e.g. ``food_carcass``, or aoe2 ``food_livestock`` for herdables) and complete the attack order without a false ``order_impossible`` beep.
- Animal attrs: ``is_huntable``, ``flee_on_hit``, ``agro_on_sight``, ``pursue_attacker``, ``herdable``, ``claimable``, ``claim_range``, ``food_deposit``, ``food_deposit_qty``, ``no_number``.
- Map spawn: ``computer_only 0 0 neutral \<square\> \<count\> deer``; random maps add wildlife near starts.
- Voice: units with ``is_huntable`` / ``herdable`` are announced as "deer , animal", not "neutral , NPC". Ctrl+Shift+F4 to a wildlife-only player says "you are animal". Story NPCs (``quest_npc``, etc.) still say "neutral , NPC".
- Diplomacy: a ``computer_only`` slot with only wildlife (``deer`` / ``sheep`` / custom ``tiger``, etc.) does not join the ``"ai"`` alliance and does not ally with players, hostile creep, or other wildlife herds; mixed slots are unchanged. See ``../player/hunting.htm`` §3.1.
- Tech ``hunting_techniques``: faster orchard/carcass gathering.
- Separate shepherd / hunter speed: distinct ``food_deposit`` types + ``gather_time_<deposit>`` (aoe2: Britons ``food_livestock``, Mongols ``food_carcass``). Rules-driven — no civ hardcoding.
- ``pursue_attacker 1``: after a counterattack, keep chasing across squares (AoE2-style boar lure to the town center). Deer/sheep use ``flee_on_hit`` instead.
- ``agro_on_sight``: default ``1``. ``0`` keeps ``guard`` from stand-ground fire even with ``formations 1``; only ``last_attacker`` is fought, and allies do not share aggro (AoE2 DE boar). Predators set ``1`` or omit it.
- ``pursue_leash_range N``: drop aggro when farther than N mm from the chase target (``0`` = unlimited). Boars use ``48000`` (~4 squares); then they forget and walk home.
- ``claimable 1``: while the owner is neutral, any non-neutral unit in range claims the animal (AoE2 sheep). Independent of ``can_herd`` / ``herdable`` follow.
- Pasture / breeder buildings: ``spawns_unit``, ``larva_spawn_time``, ``larva_cap``, optional ``spawn_player_cap`` / ``spawn_immediate`` (aoe2 Mongol ``pasture``: no mill, requires town center, stores food).

Example animal::

    def deer
    class soldier
    is_huntable 1
    agro_on_sight 0
    flee_on_hit 1
    food_deposit food_carcass
    food_deposit_qty 35
    no_number 1
    ai_mode guard

Inheritance (since 1.3.8.3)
-----------------------------

::

    is_a footman                    ; all attributes
    is_a footman(hp_max mdg)        ; selective
    is_a footman(apart hp_max)      ; exclusion inheritance (apart form)
    is_a footman(-hp_max)           ; exclusion inheritance (- prefix, same as apart)
    is_a footman(-hp_max -mdg)      ; exclude multiple attributes
    is_a footman(mdg) knight(hp_max) ; multiple parents

style
------

The style is defined in "ui/style.txt" and in the localized version of "style.txt".

Activity and store sounds (since 1.4.8.1 / 1.4.8.2)
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

Gather / build / repair loops go on the **worker**: ``noise_when_exploiting_*``, ``noise_when_building``, optional ``noise_when_repairing``. Stereo uses the deposit or building. A construction site with workers no longer stacks its own hammer loop.

Store dump one-shots: ``store_resource1``, ``store_resource2``, … (aligned with ``resource1`` gold/wood/food/stone). Do **not** use ``store_resource_0``. The key may be on the villager / fishing ship **or** the warehouse; if both are set, the worker wins. Playback is always at the warehouse.

::

    def peasant
    store_resource1 1041
    store_resource2 1042
    store_resource3 1043
    store_resource4 1044

Ctrl+F2 map view: icons and unit animation (since 1.4.6.1)
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

With the display on (Ctrl+F2), mods may ship optional art and animation. **TTS / blind play are unchanged**; missing assets fall back automatically.

**Draw priority on the map** (first match wins)::

    1. ui/anims/<type_name>/     ; animation pack (spritesheet, or optional Spine)
    2. ui/map/<type_name>.png    ; static map sprite (separate from command card)
    3. geometric shapes          ; circle / square schematic

Attack beams, mining chips, and similar FX overlay on top regardless of animation.

**Command-card icons** ``ui/icons/``
  Filename = ``rules.txt`` type name or order keyword, e.g. ``peasant.png``, ``townhall.png``, ``train.png``.
  Used by the command card and production queue **only**; **not** drawn on the top-down map.
  The command card may generate letter icons if a PNG is missing.

**Map sprites** ``ui/map/``
  Filename = ``rules.txt`` type name, e.g. ``peasant.png``, ``goldmine.png``.
  Used by the Ctrl+F2 top-down map **only**; missing files fall back to geometric shapes (never generated letters).
  ``python tools/gen_hud_icons.py`` writes both icons and map starter packs; replace same filenames for custom art.
  Later resource layers (active mods) overlay same-named PNGs from the base pack.

**Architecture sets** (since 1.4.8.3)
  When several factions share the same ``rules.txt`` type names (aoe2 militia is always ``militia``), do not ship one unique unit PNG per civ. DE uses regional architecture sets.
  In ``ui/architecture.txt``, ``def <set_name>`` plus ``factions civ1 civ2 …`` groups civs. Lookup tries ``ui/map/<set>/<type>.png`` then ``ui/map/<type>.png`` (same for command-card ``ui/icons``).
  Neutral deposits and wildlife stay at the top level, not in set subfolders.
  ``rim`` and other RGB values feed ``python tools/gen_aoe2_hud_icons.py`` only; custom PNGs do not need that script.
  StarCraft-style mods already use distinct type names per race (``marine`` / ``zergling`` / ``zealot``); one PNG per type is enough — no architecture subfolders.

**Animation packs** ``ui/anims/<type_name>/``
  Full format: ``res/ui/anims/README.txt``. Same layout in a mod, e.g. ``mods/mymod/ui/anims/peasant/``.

  Spritesheet (recommended; no extra dependencies) ``meta.json`` example::

      {
        "backend": "spritesheet",
        "sheet": "sheet.png",
        "frame_w": 32,
        "frame_h": 32,
        "fps": 8,
        "animations": {
          "idle":   {"row": 0, "frames": 4},
          "walk":   {"row": 1, "frames": 6},
          "attack": {"row": 2, "frames": 4},
          "gather": {"row": 3, "frames": 4}
        }
      }

  You may also list frame filenames under ``animations``, or use folders such as ``idle/0.png``.
  The engine switches among ``idle`` / ``walk`` / ``attack`` / ``gather`` / ``build`` from current orders.

  Optional Spine skeletal::

      {
        "backend": "spine",
        "spine": {
          "skeleton": "skeleton.json",
          "atlas": "skeleton.atlas"
        }
      }

  Needs a Spine runtime usable with pygame (e.g. ``spine_pygame`` / ``spine``).
  **If missing or load fails, silently falls back**: spritesheet in the same folder → ``ui/map`` → shapes.
  SoundRTS does **not** require Spine to run.

Code: ``soundrts/clientgame/game_unit_anim.py``, ``game_hud.py`` (``get_map_sprite``), ``clientgamegridview.py``.

shortcut
>>>>>>>>

Simple orders, building orders, training orders, orders using an ability can be given with a shortcut, if a shortcut is defined.

To define a shortcut, define a "shortcut" property followed by the corresponding letter. The letter must be in lowercase.

If the order is a simple order, the shortcut must be defined by the order (ex: patrol).
If the order is a complex order (train, build, use an ability), the shortcut must be defined by the second part of the order.
For example, define an "m" shortcut for the meteor ability so the mage will have the "m" shortcut to cast meteors.

intro (since 1.4.1.5)
>>>>>>>>>>>>>>>>>>>>>

Add a unit description below ``title``::

    def footman
    title 87
    intro 1001

The text must exist in ``tts.txt``. Factions may also set ``intro``: press **G** in the faction picker for a sentence-by-sentence submenu (since 1.4.7.2). Long blurbs can use **indented continuation lines** in ``tts.txt``::

    8520 Unique unit Longbowman.
      Unique techs Yeomen and Warwolf.
      Shepherds work faster.

Continuations join the same TTS id; the G menu speaks one line at a time. Without newlines, text is still split on sentence punctuation.

Combat sound system (since 1.3.8.2; 1.4.4.6 renamed matk/ratk to mdg/rdg)
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

Replaces the old attack sounds::

    launch_mdg / launch_rdg
    mdg_hit / rdg_hit / mdg_hit_vs / rdg_hit_vs
    mdg_missed / rdg_missed
    mdg_dodge / rdg_dodge
    launch_charge_mdg / launch_charge_rdg
    charge_mdg_hit / charge_rdg_hit
    casting
    disappear
    weapon_switched
    death / falling / falling_delay / falling_on_<terrain>
    move / move_on_<terrain>

**Battle shouts (layered playback since 1.4.5.0; see :doc:`battle-shouts`)**

- ``shouts`` — combat shout pool; define on ``def walking_unit`` so infantry and archers inherit

**Terrain footsteps and falling sounds (since 1.3.9.1; terrain type names since 1.4.5.0)**

In ``def unit`` (or a specific unit) in ``style.txt``:

- ``move`` — default footstep sounds
- ``move_on_<key>`` — footsteps that depend on terrain
- ``falling`` — generic body-fall sound after death
- ``falling_delay <seconds>`` — wait after ``death`` before ``falling``; omit or ``0`` for immediate play
- ``falling_on_<key>`` — terrain-specific fall sound

``<key>`` resolution (same for ``move_on_`` and ``falling_on_``):

1. **Terrain type name** — the ``rules.txt`` / ``style.txt`` def on the unit's square (e.g. ``ocean``, ``plain``, ``mountain``). With sub-cell terrain, the type at the unit's coordinates is used.
2. **``ground`` category** — the ``ground`` value on that terrain's ``style.txt`` def (e.g. ``creek`` with ``ground water`` matches ``move_on_water`` / ``falling_on_water``).

The terrain type name is tried before ``ground``. ``falling_on_ocean`` works on ``ocean`` even when that def has no ``ground`` line; on ``creek``, ``falling_on_creek`` wins over ``falling_on_water`` when both exist.

Example::

    def unit
    move 1052 1053
    move_on_ocean 1088 1348
    move_on_water 1088 1348
    move_on_grass 1053 1054
    falling 80051
    falling_delay 1
    falling_on_ocean fallwater
    falling_on_water splash

Only **ground** units use square terrain for ``move_on_``; otherwise ``move`` is used. Nearby immobile objects (buildings, trees, etc.) can also supply ``move_on_<object type>`` or ``move_on_<ground>`` when closer.

Burst units fire ``launch_mdg`` / ``launch_rdg`` once per shot in a ``damage_seq``
burst. You can list several sound IDs on the same line so each shot picks from them.

``mdg_hit_vs`` / ``rdg_hit_vs`` can play different hit sounds by target type. The target
match set includes the unit type, inherited unit types, and the buff/debuff types currently
active on the target. Example::

    def swordsman
    mdg_hit_vs b_absolute_defense iron_clang

When ``swordsman`` hits a target that currently has ``b_absolute_defense``, ``iron_clang``
is played.

Since 1.4.4.6, docs and bundled resources use the ``mdg`` / ``rdg`` names. Old
``matk`` / ``ratk`` keys remain available as a compatibility fallback for existing mods.

Skills, buffs, and debuffs can also define trigger sounds::

    def skill_counter
    alert counter_alert
    ready counter_ready
    triggered counter_proc

    def b_absolute_defense
    triggered shield_on
    noise loop shield_hum

Manually used skills play ``alert``. If a skill rule has ``ready \<seconds\>``, the skill
style can define ``ready \<sound\>``; manual and automatic triggers play it when prep starts.
Skills triggered by ``active_trigger_skills``,
``passive_trigger_skills``, ``attack_trigger_skills``, or ``attack_replace_skills`` prefer
``triggered`` and fall back to ``alert`` when ``triggered`` is not configured. Buffs and
debuffs applied through trigger fields play their own ``triggered`` sound when configured.
Persistent buff/debuff status sounds must be written explicitly as ``noise loop \<sound\>`` or
``noise repeat \<interval\> \<sound...\>``; ``noise \<sound\>`` keeps its existing parsing behavior
and is not treated as a loop automatically.

Formations (since 1.5.0.2)
>>>>>>>>>>>>>>>>>>>>>>>>>>

Off by default. A mod that sets ``formations 1`` under ``def parameters`` lays selected military units into intra-square slots from ``class formation`` (AoE2 DE: line, box, staggered, flank).

::

    formations 1
    default_formation formation_line
    formation_keep_pace 1
    formation_units infantry cavalry archer_unit siege_unit monk
    formation_ranks melee ranged siege
    formation_rank_melee infantry cavalry
    formation_rank_ranged archer_unit
    formation_rank_siege siege_unit monk
    formation_front_rank melee
    formation_default_rank melee
    formation_range_rank ranged

    def formation_line
    class formation
    shape line
    spacing 1.5
    rank_gap 1.8
    ranks melee ranged siege
    keep_pace 1

    def formation_circle
    class formation
    shape circle
    spacing 1.5
    mdg 20%
    speed -30%

Rank names are fully rule-driven: ``formation_ranks`` lists them (rename or add ranks); each name has an ``is_a`` table ``formation_rank_<name>``. If ``formation_ranks`` is omitted, names are inferred from existing ``formation_rank_*`` keys. ``formation_default_rank`` is used when nothing matches; ``formation_range_rank`` applies when ``rdg_range`` is greater than ``mdg_range``; combat front is the first rank of the current formation's ``ranks`` (or ``formation_front_rank``). Custom ranks use a style ``title``; ``melee`` / ``ranged`` / ``siege`` still have built-in TTS.

``shape``: cartesian ``line`` / ``box`` / ``staggered`` / ``flank``, or polar ``ring`` / ``arc`` (aliases ``circle`` / ``round`` → ring, ``wedge`` / ``cone`` → arc). An unknown ``shape`` with ``radius`` / ``arc_span`` / ``rings`` still uses polar packing — no engine patch. ``radius`` is meters (0 = from ``spacing`` and count). ``arc_span`` is degrees (0 means 360 for ring, 180 for arc). ``arc_start`` defaults to auto. ``rings`` / ``ring_gap`` are concentric; ``ring_rank out`` puts the first listed rank on the outside. Distances are meters (PRECISION mm internally). ``flank_gap`` is for flank only. ``max_front`` is the per-rank cap (0 = square width). Units may set ``use_formation 1`` or ``formation_rank melee``; otherwise the ``is_a`` lists above apply. The command menu lists ``set_formation <type>`` for each ``class formation`` (picking the current type reforms in place on each square; selecting the whole army does not pull distant squares together). ``cycle_formation`` stays out of the spoken menu; default hotkey ``CTRL SHIFT f``, changeable in the hotkey editor. Style: ``def set_formation`` plus each formation ``title``; ``parameters.formation_change`` is the change SFX. Group ``go`` to a square keeps ranks; ``go`` / ``attack`` on a unit breaks slots and piles in. Idle ``offensive`` auto-engage still holds formation. A formed enemy on the path intercepts (``formation_blocker``). With formations on, ``guard`` is stand ground: shoot in range, never walk (except ``agro_on_sight 0``, matching AoE2 DE boars). ``chase`` still closes in. Optional ``mdg`` / ``rdg`` / ``mdf`` / ``rdf`` and ``mdg_vs`` / ``rdg_vs`` / ``mdf_vs`` / ``rdf_vs`` on ``class formation`` add while ranks are held (lost on ``break_formation_hold`` / focus fire). ``speed`` (may be negative, e.g. ``speed -1.5`` or ``speed -30%``) is added after the ``keep_pace`` cap. Absolute values or percents of that unit's own stat (``mdg 20%``). Defaults are 0; the AoE2 four types stay layout-only. While ranks are held, ``mdg_vs`` / ``rdg_vs`` / ``mdf_vs`` / ``rdf_vs`` also match the other unit's current ``class formation`` name (e.g. ``formation_wedge``) and shape (``cone`` / ``wedge`` / ``arc``, …), stacked with unit-type vs; if several shape keys match, only the most specific applies. Write identifiers, not translated titles. No bonus if the other unit has broken ranks, is chasing, or has not reached its slot yet (`formation_ranks_formed`). `keep_pace` still applies while walking.

Menu and game music (since 1.4.0.2)
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

In ``def parameters``::

    menu_music <id>
    campaign_music <id>
    game_creation_music <id>
    server_lobby_music <id>
    game_music <id>
    battle_music <id>
    victory_sound <id>
    defeat_sound <id>
    main_menu_select_sound <id>
    main_menu_confirm_sound <id>

Faction music (since 1.4.0.3)::

    china_music china
    china_battle_music china_battle

Map overrides: ``map_music``, ``map_battle_music``, ``map_victory_sound``, ``map_defeat_sound``.
Music files: ``ui/music/\<id\>.mp3`` or ``mods/\<mod\>/ui/music/\<id\>.mp3``.


Classic RTS mods: new mechanics reference (Warcraft I/II/III, StarCraft I/II)
>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>

The bundled total-conversion mods (``warcraft1``, ``warcraft2``, ``warcraft3``,
``starcraft`` + ``starcraft1`` / ``starcraft2``) reuse the vanilla engine and
add the knobs below. Nothing is hardcoded to a faction or a game name: every
behaviour is declared in ``rules.txt``. Map deposit quantities are written in
player-visible resource units (``gold_mine 750`` = 750 gold), so keep map
totals proportional to the mod's per-trip ``extraction_qty`` — the vanilla
75-scale maps assume 1 unit per trip.

Heroes (used by warcraft3; see also ``attribute``, ``xp_thresholds``,
``revival_time`` and ``is_revivable`` above)::

    def paladin
    attribute strength 22 2.5
    attr_bonus strength hp_max 25 mdg 1
    revival_cost 100 0

``attr_bonus <attribute> <stat> <amount> [<stat> <amount> ...]`` grants, per
point of that hero attribute above its base, ``amount`` of each stat
(recomputed idempotently on every level-up). ``revival_cost`` lists one amount
per resource slot (``resource1`` first); it is paid from the player's stockpile
when a revivable hero resurrects, and the corpse waits while the player cannot
pay. A ``0`` slot is free.

Melee procs and damage riders (on the attacking unit unless noted)::

    bash_chance_percent 20
    bash_damage_bonus 80
    bash_stun_ms 1000
    bash_stun_buff wc3_bash_stun
    cleave_percent 35
    cleave_radius 2
    lifesteal_percent 30

``bash_chance_percent`` (0-100) rolls on each melee hit; on a proc the victim
takes ``bash_damage_bonus`` extra damage and gains the ``bash_stun_buff``
buff class (its own duration governs the stun; ``bash_stun_ms`` only mirrors
the duration for display). ``cleave_percent`` deals that percent of the melee
damage additionally to nearby enemies within ``cleave_radius`` tiles.
``lifesteal_percent`` returns that percent of melee damage dealt as HP to the
attacker; it may also be declared on a buff (lifesteal aura).

Buff percentages (on ``class buff``; negative values are allowed where a
reduction is wanted)::

    miss_chance_percent 35
    spell_vuln_percent 35
    damage_taken_percent 20
    attack_slow_percent 40
    speed_slow_percent 40

``miss_chance_percent`` on the target lowers the attacker's hit chance.
``spell_vuln_percent`` scales direct spell damage taken by the victim.
``damage_taken_percent`` scales all damage taken (positive = more vulnerable,
e.g. corruption / lock-on markers). ``attack_slow_percent`` stretches attack
cooldowns (+100 = interval x2; negative = haste). ``speed_slow_percent`` is a
signed percent speed modifier summed over active buffs — copy the sign
convention of the bundled mod you are extending.

Status flags (on ``class buff``)::

    rooted 1
    stop_actions 1
    invulnerable 1
    block_ranged 1
    block_regen 1

``rooted``: cannot move, may still attack. ``stop_actions``: movement, orders
and attacks are frozen while the buff lasts (the buff itself still expires).
``invulnerable``: immune to all damage. ``block_ranged``: immune to ranged
damage only. ``block_regen``: suppresses shield/mana regeneration.

Auras (on a unit or building)::

    aura_radius 6
    aura_buffs wc3_devotion_buff wc3_regen_buff
    aura_enemy 0
    aura_include_self 1
    aura_target_types ground_unit

``aura_radius`` is in tiles (0 = no aura). ``aura_buffs`` lists the buff
classes refreshed on every unit inside the radius (``aura_buff`` is the
single-buff alias). ``aura_enemy 1`` targets enemies instead of allies;
``aura_include_self 1`` also affects the provider; ``aura_target_types``
restricts the aura to the listed type names (empty = all units).

True sight and undead::

    true_sight 1
    is_undead 1

``true_sight`` reveals stealthed/cloaked enemies like a detector.
``is_undead`` marks the unit so undead-targeting effects (heals that harm the
undead, holy damage, ...) apply to it; declare it explicitly, never by
inheritance accident.

Population upkeep tax (in ``def parameters``, or per ``class faction``)::

    upkeep_tiers 50 30 80 60
    upkeep_resources resource1

``upkeep_tiers`` is repeated ``<population_percent> <tax_percent>`` pairs: at
or above a threshold the matching tax applies (the highest matching pair
wins). ``upkeep_resources`` lists the taxed resource slots (default
``resource1``). Only gathered income is taxed; starting resources, tributes
and trigger grants are untouched.

Merging two units (StarCraft archon-style)::

    can_merge_into archon
    merge_time 2

Two friendly living units that both list the target merge after ``merge_time``
seconds; the result's HP and shields are the sum of both (capped).

Transport containers::

    transport_passenger_types ground
    attack_inside_chance 25

``transport_passenger_types`` restricts who may board (``-name`` excludes a
type; empty = unrestricted). ``attack_inside_chance`` (0-100, clamped) is the
percent chance that an external hit striking the container instead hits a
passenger inside.

Gather pacing on a deposit::

    gather_max_workers 5
    gather_trip_interval_ms 1000

``gather_max_workers`` caps how many workers the AI assigns to the point
(manual dispatch may still exceed it so workers can queue).
``gather_trip_interval_ms`` is the minimum milliseconds between two workers
entering the same point (the warcraft3 gold mine uses 1000 so one mine never
exceeds one trip per second). Per-deposit gather times use the dynamic
pattern on the worker, e.g. ``gather_time_forest 3`` (same family as
``gather_qty_<type>`` / ``gather_rate_<type>``).

Out-of-combat regeneration delay::

    hp_regen_out_of_combat_delay 6

Seconds after the last combat before ``hp_regen`` resumes (0 = immediately,
the legacy behaviour).

Building add-ons (StarCraft-style)::

    def techlab
    addon_grants_train_barracks marauder
    addon_grants_train_factory tank thor
    addon_grants_train_starport medivac battlecruiser

An addon (a building docked onto its host) may grant extra ``can_train``
types either generically with ``addon_grants_train`` or per host kind with
``addon_grants_train_barracks`` / ``addon_grants_train_factory`` /
``addon_grants_train_starport``.

Default building land (in ``def parameters``)::

    default_building_land build_site

Fallback land type for squares whose map entry spawns no building land; see
``building-land-terrain.rst`` for the full land-type system.

Skill/effect and buff radii, expiry explosions, costly healing::

    debuff_radius 3
    buff_radius 4
    explode_harm 55
    explode_radius 3
    heal_mana_cost 2

``buff_radius`` / ``debuff_radius`` (tiles) spread a skill's or effect's
buffs/debuffs around the target. On a buff, ``explode_harm`` is the damage
dealt when the buff expires in an explosion of ``explode_radius`` tiles.
``heal_mana_cost`` is the mana spent per healing pulse (same scale as
``mana_max``); with no mana for a pulse the heal simply does not happen.

