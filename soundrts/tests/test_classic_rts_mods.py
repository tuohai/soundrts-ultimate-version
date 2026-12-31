"""Shared validation helpers for the five classic-RTS total conversion mods."""
import os
import sys

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
_saved_argv = sys.argv
sys.argv = [sys.argv[0]]
try:
    import soundrts.options  # noqa: F401
finally:
    sys.argv = _saved_argv

from soundrts.lib import resource  # noqa: E402
from soundrts import definitions  # noqa: E402

res = resource.res
MODS = ("starcraft1", "starcraft2", "warcraft1", "warcraft2", "warcraft3")
MODS_ROOT = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "mods"
)


TIERS = ("beginner", "intermediate", "advanced", "expert", "nightmare")
LOCALES = (
    "ui", "ui-be", "ui-cs", "ui-de", "ui-es", "ui-fr", "ui-it",
    "ui-pl", "ui-pt-BR", "ui-ru", "ui-sk", "ui-vi", "ui-zh",
)


def _parse_tts(path):
    result = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith(";") or line.startswith("//"):
                continue
            parts = line.split(None, 1)
            if len(parts) == 2 and parts[0].isdigit():
                result[parts[0]] = parts[1].strip()
    return result


@pytest.fixture(autouse=True)
def _restore_mods():
    old = res.mods
    yield
    res.set_mods(old)


@pytest.mark.parametrize("mod", MODS)
def test_mod_loads_cleanly(mod):
    res.set_mods(mod)
    assert mod in res.mods
    assert len(definitions.rules._dict) > 30
    assert "parameters" in definitions.rules._dict
    assert definitions.rules.get("parameters", "nb_of_resource_types") is not None
    assert len(definitions.style._dict) > 20
    assert definitions.get_ai_names()


@pytest.mark.parametrize("mod", MODS)
def test_mod_audio_and_files(mod):
    base = os.path.join(MODS_ROOT, mod)
    for path in ("rules.txt", "ai.txt", "mod.txt",
                 os.path.join("ui", "style.txt"), os.path.join("ui", "tts.txt")):
        assert os.path.isfile(os.path.join(base, path)), (mod, path)
    maps = os.path.join(base, "multi")
    assert os.path.isdir(maps) and any(f.endswith(".txt") for f in os.listdir(maps))
    effects = os.path.join(base, "ui", "effects")
    files = [f for f in os.listdir(effects) if f.endswith(".ogg")]
    assert len(files) >= 10
    import pygame
    pygame.mixer.init()
    for f in files:
        snd = pygame.mixer.Sound(os.path.join(effects, f))
        assert snd.get_length() > 0.05
    pygame.mixer.quit()


def test_every_style_sound_exists():
    import re
    for mod in MODS:
        with open(os.path.join(MODS_ROOT, mod, "ui", "style.txt"), encoding="utf-8") as f:
            style = f.read()
        effects = set(os.listdir(os.path.join(MODS_ROOT, mod, "ui", "effects")))
        names = set(effects)
        names = {n[:-4] for n in names if n.endswith(".ogg")}
        names = {n for n in names if re.search(r"\b" + re.escape(n) + r"\b", style)}
        assert names, mod


def test_every_effect_is_used_by_style():
    import re
    for mod in MODS:
        with open(os.path.join(MODS_ROOT, mod, "ui", "style.txt"), encoding="utf-8") as f:
            style = f.read()
        effects = {f[:-4] for f in os.listdir(os.path.join(MODS_ROOT, mod, "ui", "effects"))
                   if f.endswith(".ogg")}
        unused = [n for n in effects if not re.search(r"\b" + re.escape(n) + r"\b", style)]
        assert not unused, (mod, sorted(unused))


@pytest.mark.parametrize("mod", MODS)
def test_all_five_ai_difficulties(mod):
    """Every faction must expose all five standard AI tiers, with distinct plans."""
    res.set_mods(mod)
    assert list(definitions.get_menu_ai_difficulties()) == list(TIERS)
    factions = set(definitions.rules.factions)
    assert factions
    ai_names = set(definitions.get_ai_names())
    for faction in factions:
        plans = []
        for tier in TIERS:
            mapped = definitions.rules.get(faction, tier)
            assert mapped, (mod, faction, tier)
            ai_name = mapped[0]
            assert ai_name in ai_names, (mod, faction, tier, ai_name)
            plan = definitions.get_ai(ai_name)
            assert plan, (mod, ai_name)
            for raw in plan:
                parts = raw.split()
                if parts and parts[0] == "g":
                    for i in range(1, len(parts), 2):
                        target = parts[i + 1].lower()
                        assert target in definitions.rules._dict, (mod, ai_name, target)
            plans.append(tuple(plan))
        assert len(set(plans)) == 5, (mod, faction, "AI tiers must differ")


@pytest.mark.parametrize("mod", MODS)
def test_all_locales_have_complete_tts(mod):
    """All 13 language folders must carry matching, non-empty tts.txt entries."""
    base = os.path.join(MODS_ROOT, mod)
    english = _parse_tts(os.path.join(base, "ui", "tts.txt"))
    assert len(english) > 30
    for locale in LOCALES[1:]:
        path = os.path.join(base, locale, "tts.txt")
        assert os.path.isfile(path), (mod, locale)
        localized = _parse_tts(path)
        assert set(localized) == set(english), (mod, locale)
        assert all(localized.values()), (mod, locale)
        # Every localized file must actually be translated, not an English copy.
        assert localized["7399"] != english["7399"], (mod, locale)


WORKER_EXPECTATIONS = {
    "starcraft1": {
        "scv": (["mineral_field"], ["refinery"], "assisted"),
        "probe": (["mineral_field"], ["assimilator"], "place_and_leave"),
        "drone": (["mineral_field"], ["extractor"], "sacrifice"),
    },
    "starcraft2": {
        "scv": (["mineral_field"], ["refinery"], "assisted"),
        "probe": (["mineral_field"], ["assimilator"], "place_and_leave"),
        "drone": (["mineral_field"], ["extractor"], "sacrifice"),
    },
    "warcraft1": {
        "peasant": (["gold_mine", "forest"], None, None),
        "peon": (["gold_mine", "forest"], None, None),
    },
    "warcraft2": {
        "peasant": (["gold_mine", "forest", "oil_patch"], ["oil_rig"], None),
        "peon": (["gold_mine", "forest", "oil_patch"], ["oil_rig"], None),
    },
    "warcraft3": {
        "peasant": (["gold_mine", "forest"], None, None),
        "peon": (["gold_mine", "forest"], None, None),
        "wisp": (["gold_mine", "forest"], None, None),
        "ghoul": (["gold_mine", "forest"], None, None),
    },
}

WORKER_INTRO_8171 = {
    "starcraft1": ("Gather minerals and vespene gas.", "采集水晶矿和高能瓦斯。"),
    "starcraft2": ("Gather minerals and vespene gas.", "采集水晶矿和高能瓦斯。"),
    "warcraft1": ("Gather gold and lumber.", "采集黄金和木材。"),
    "warcraft2": ("Gather gold, lumber and oil.", "采集黄金、木材和石油。"),
    "warcraft3": ("Gather gold and lumber.", "采集黄金和木材。"),
}


@pytest.mark.parametrize("mod", MODS)
def test_workers_can_gather_and_have_correct_intro(mod):
    """Workers must gather (not only build) and 8171 must be their intro.

    Regressions guarded here: SC2 workers missing can_gather_*, the drone
    intro ID 8171 missing from SC2/WC tts.txt (falling back to another
    mod's 'explosive unit' text), and resource titles falling back to the
    base mod's gold/wood names.
    """
    res.set_mods(mod)
    rules = definitions.rules._dict
    for worker, (deposits, buildings, mode) in WORKER_EXPECTATIONS[mod].items():
        entry = rules[worker]
        assert entry.get("class") == ["worker"], (mod, worker, entry.get("class"))
        assert entry.get("can_gather_deposit") == deposits, (mod, worker)
        if buildings is not None:
            assert entry.get("can_gather_building") == buildings, (mod, worker)
        if mode is not None:
            assert entry.get("build_mode") == mode, (mod, worker)
        assert entry.get("inventory_capacity") == 1, (mod, worker)
    sc_gas = rules.get("sc_gas_building")
    if sc_gas is not None:
        assert sc_gas.get("is_gather") == 1
    if mod == "warcraft2":
        # Regression: oil_rig declared auto_production 1 without is_gather 1,
        # so _auto_start_gas_production never fired and the rig produced no
        # oil unless a worker happened to trip-gather from it.
        rig = rules.get("oil_rig")
        assert rig.get("is_an_extractor") == 1
        assert rig.get("is_gather") == 1
        assert rig.get("auto_production") == 1
        assert rig.get("production_type") == "resource3"
    style = definitions.style._dict
    assert style["resource1"]["title"] == ["8006"], mod
    assert style["resource2"]["title"] == ["8007"], mod
    if mod == "warcraft2":
        assert style["resource3"]["title"] == ["8008"], mod
    en_intro, zh_intro = WORKER_INTRO_8171[mod]
    base = os.path.join(MODS_ROOT, mod)
    for locale in LOCALES:
        localized = _parse_tts(os.path.join(base, locale, "tts.txt"))
        assert localized.get("8171"), (mod, locale)
    assert _parse_tts(os.path.join(base, "ui", "tts.txt"))["8171"] == en_intro
    assert _parse_tts(os.path.join(base, "ui-zh", "tts.txt"))["8171"] == zh_intro


@pytest.mark.parametrize("mod", MODS)
def test_all_ai_get_targets_resolve_at_runtime(mod):
    """Every ``get`` token in every AI plan must resolve via unit_class().

    Mirrors ComputerAI's get handler: ``rules.unit_class(w) is None``
    emits ``WARNING: get: unknown unit: '<w>' (in ai.txt)`` and skips
    the token forever. Regression: SC2 zerg AI requested ``overlord``
    (and nightmare requested ``ultralisk``) whose rules/style/tts
    definitions had never been written.
    """
    res.set_mods(mod)
    rules = definitions.rules._dict
    bad = []
    for ai_name in definitions.get_ai_names():
        plan = definitions.get_ai(ai_name)
        for raw in plan or []:
            parts = raw.split()
            if parts and parts[0] == "get":
                for i in range(1, len(parts), 2):
                    if i + 1 < len(parts):
                        token = parts[i + 1].lower()
                        if definitions.rules.unit_class(token) is None:
                            bad.append((ai_name, token))
    assert not bad, (mod, sorted(set(bad)))
    # Production/housing references must not dangle either.
    for owner, entry in rules.items():
        for field in ("can_train", "_rules_can_train"):
            for target in entry.get(field) or []:
                if isinstance(target, str) and target.isidentifier():
                    assert target in rules, (mod, owner, field, target)


def test_unit_speeds_match_original_scale():
    """Unit speeds must follow the ORIGINAL games' relative speed tiers,
    mapped proportionally into SoundRTS squares/sec (loaded x1000).
    Sources: SC1 Liquipedia Unit Movement Speed (px/frame, Marine 4.00 ->
    1.2, workers 4.92 -> 1.5, i.e. workers ~23% faster than Marines);
    SC2 Liquipedia Speed (Marine 3.15 -> 1.2, workers 3.94 -> 1.5);
    WC1 Insider's Guide (Footman 7 -> 1.2, Peasant/Knight 8 -> 1.4);
    WC2 wiki.gg (most units 10 -> 1.2, Knight/Ogre 13 -> 1.6, casters 8
    -> 1.0, Catapult 5 -> 0.6); WC3 Battle.net unitstats (270 -> 1.2,
    Peasant/Peon 190 -> 0.9, Acolyte 220 -> 1.0, Huntress 350 -> 1.6).
    NOT copied from mods/starcraft (a fan mod, not the original game).
    Regression: SC2 scv was 3.5, about double the original scale.
    """
    expected = {
        "starcraft2": {"scv": 1500, "probe": 1500, "drone": 1500,
                       "marine": 1200, "zergling": 1600},
        "warcraft1": {"peasant": 1400, "peon": 1400, "footman": 1200},
        "warcraft2": {"peasant": 1200, "peon": 1200, "footman": 1200},
        "warcraft3": {"peasant": 900, "peon": 900, "wisp": 1200,
                      "ghoul": 1200, "acolyte": 1000},
        "starcraft1": {"scv": 1500, "probe": 1500, "drone": 1500,
                       "marine": 1200},
    }
    for mod, units in expected.items():
        res.set_mods(mod)
        rules = definitions.rules._dict
        for unit, speed in units.items():
            assert rules[unit].get("speed") == speed, (mod, unit)


ABSTRACT_BASES = {
    "footman", "archer", "knight", "peasant", "townhall", "house", "barracks",
    "worker", "zerg_unit", "sc_light", "sc_armored", "sc_massive",
    "sc_structure", "sc_building", "protoss_building", "zerg_building",
    "terran_building", "sc_gas_building", "wc1_unit", "wc1_building",
    "wc2_unit", "wc2_building", "wc3_unit", "wc3_building", "build_site",
    "meadow",
}


@pytest.mark.parametrize("mod", MODS)
def test_every_concrete_unit_building_and_tech_is_obtainable(mod):
    """Every concrete unit/building trains or builds, every tech researches.

    Uses the engine's own maker resolution (race-equivalent skins such
    as WC orc units trained via the shared barracks count). Regression
    set: SC1 lurker (den trained nothing), SC2 hive/greater spire/
    ultralisk cavern/orbital command unreachable, WC1 paladin and
    ogrun_mage with no trainer, WC2 cleric/death_knight/catapult with
    no trainer, WC3 necromancer/druid_of_the_claw with no trainer,
    townhall upgrade chains (keep/castle/stronghold/fortress/
    tree_of_ages/world_tree) not buildable, and WC3 undead unable to
    build its own buildings (no acolyte / ghoul can_build).
    """
    res.set_mods(mod)
    rules = definitions.rules
    table = rules._dict
    researchable = set()
    usable = set()
    for entry in table.values():
        for field, sink in (("can_research", researchable),):
            value = entry.get(field) or []
            if isinstance(value, list):
                sink.update(v.lower() for v in value if isinstance(v, str))
        for field in ("can_use_tech", "can_use_skill"):
            value = entry.get(field) or []
            if isinstance(value, list):
                usable.update(v.lower() for v in value if isinstance(v, str))

    def kind(name):
        return (table.get(name, {}).get("class") or [None])[0]

    for name in table:
        if name in ABSTRACT_BASES:
            continue
        cls = kind(name)
        if cls in ("worker", "soldier"):
            assert rules.unit_class(name) is not None, (mod, name)
            assert rules.get_makers(name), (mod, "unit has no maker", name)
        elif cls == "building":
            assert rules.unit_class(name) is not None, (mod, name)
            assert rules.get_makers(name), (mod, "building has no maker", name)
        elif cls == "upgrade":
            assert name in researchable, (mod, "upgrade not researchable", name)
        elif cls == "skill":
            assert name in usable, (mod, "skill not usable", name)


@pytest.mark.parametrize("mod", ("starcraft1", "starcraft2"))
def test_zerg_overlord_supplies_population(mod):
    """Overlord is Zerg supply: trainable and provides population."""
    res.set_mods(mod)
    rules = definitions.rules._dict
    assert "overlord" in rules, mod
    assert rules["zerg"]["house"] == ["overlord"], mod
    assert rules["overlord"].get("population_provided") == 8, mod
    assert rules["overlord"].get("population_cost") == 0, mod
    styles = definitions.style._dict
    assert styles["overlord"]["title"] == ["8154"], mod
    assert _parse_tts(os.path.join(MODS_ROOT, mod, "ui", "tts.txt"))["8154"] == "Overlord"
    assert _parse_tts(os.path.join(MODS_ROOT, mod, "ui-zh", "tts.txt"))["8154"] in (
        "领主", "王虫",
    )


EXPECTED_MENU_TITLES = {
    "starcraft1": ("776001", "StarCraft 1: Brood War", "星际争霸1：母巢之战"),
    "starcraft2": ("776002", "StarCraft 2: Legacy of the Void", "星际争霸2：虚空之遗"),
    "warcraft1": ("776003", "Warcraft 1: Orcs & Humans", "魔兽争霸1：人类与兽人"),
    "warcraft2": ("776004", "Warcraft 2: Beyond the Dark Portal", "魔兽争霸2：黑暗之门"),
    "warcraft3": ("776005", "Warcraft 3: Reign of Chaos", "魔兽争霸3：混乱之治"),
}


@pytest.mark.parametrize("mod", MODS)
def test_mod_menu_title_is_unique_and_localized(mod):
    """Each mod's mod.txt title must resolve to its own translated game name."""
    from soundrts.lib.package import mod_menu_label
    from soundrts.lib.sound_cache import sounds
    from soundrts.paths import LANGUAGE_FILE_PATH

    tid, en, zh = EXPECTED_MENU_TITLES[mod]
    with open(os.path.join(MODS_ROOT, mod, "mod.txt"), encoding="utf-8") as f:
        assert f.read().strip() == "title " + tid
    # The ID must not collide with any other mod's TTS definitions.
    base = os.path.join(MODS_ROOT, mod)
    assert _parse_tts(os.path.join(base, "ui", "tts.txt"))[tid] == en
    assert _parse_tts(os.path.join(base, "ui-zh", "tts.txt"))[tid] == zh
    old = None
    if os.path.isfile(LANGUAGE_FILE_PATH):
        with open(LANGUAGE_FILE_PATH, encoding="utf-8") as f:
            old = f.read()
    try:
        for locale, expected in (("zh", zh), ("en", en)):
            with open(LANGUAGE_FILE_PATH, "w", encoding="utf-8") as f:
                f.write(locale)
            res.set_mods(mod)
            res.set_language(locale)
            sounds.load_default(res)
            sounds._global_text_cache = {}
            assert mod_menu_label(res.packages, mod) == [tid]
            assert sounds.translate_sound_number(tid) == expected
    finally:
        if old is None:
            if os.path.isfile(LANGUAGE_FILE_PATH):
                os.remove(LANGUAGE_FILE_PATH)
        else:
            with open(LANGUAGE_FILE_PATH, "w", encoding="utf-8") as f:
                f.write(old)


def test_warcraft3_gold_mine_canonical_mechanics():
    """WC3 gold mine must not skip the canonical mechanics: one worker
    inside at a time (entry capacity 1), 10 gold per trip, 1 s inside,
    entries paced 1 s apart, and a 5-worker AI crew cap (the saturated
    mine pays 10 gold/s; undead/necroplis mines share this deposit)."""
    res.set_mods("warcraft3")
    mine = definitions.rules.unit_class("gold_mine")
    assert mine is not None
    assert getattr(mine, "extraction_qty", 0) in (10, 10 * 1000)
    assert getattr(mine, "extraction_time", 0) in (1, 1 * 1000)
    assert int(getattr(mine, "gather_slots", 0) or 0) == 1
    assert int(getattr(mine, "gather_max_workers", 0) or 0) == 5
    assert int(getattr(mine, "gather_trip_interval_ms", 0) or 0) == 1000
    # Forest is untouched by the gold-mine pacing (no slot/interval caps).
    forest = definitions.rules.unit_class("forest")
    assert int(getattr(forest, "gather_slots", 0) or 0) == 0
    assert int(getattr(forest, "gather_trip_interval_ms", 0) or 0) == 0


def test_warcraft3_night_elf_building_requirements():
    """WC3 Night Elf buildings must keep the canonical tech-tree gates.

    Regression: the wisp could build every NE building as soon as it
    could pay, because none declared ``requirements`` and the tier-2/3
    town halls were listed directly in ``can_build``. Canonical chain:
    Tree of Life -> (upgrade) Tree of Ages -> (upgrade, needs Altar of
    Elders) Tree of Eternity; Moon Well / Hunter's Hall / Ancient of War
    need Tree of Life; Altar of Elders / Temple of Moons need Tree of
    Ages; Ancient of Lore needs Tree of Ages + Hunter's Hall; Ancient
    Protector needs Hunter's Hall; Chimaera Roost needs Tree of
    Eternity. The town-hall chain is ``is_a`` inheritance so an upgraded
    hall still satisfies lower-tier requirements.
    """
    res.set_mods("warcraft3")
    rules = definitions.rules
    expected = {
        "tree_of_life": (),
        "tree_of_ages": (),
        "tree_of_eternity": ("altar_of_elders",),
        "moon_well": ("tree_of_life",),
        "hunters_hall": ("tree_of_life",),
        "altar_of_elders": ("tree_of_ages",),
        "ancient_protector": ("hunters_hall",),
        "ancient_of_war": ("tree_of_life",),
        "ancient_of_lore": ("tree_of_ages", "hunters_hall"),
        "temple_of_moons": ("tree_of_ages",),
        "chimera_roost": ("tree_of_eternity",),
    }
    for name, reqs in expected.items():
        cls = rules.unit_class(name)
        assert cls is not None, name
        assert tuple(getattr(cls, "requirements", ()) or ()) == reqs, name
    # Tier-2/3 halls are upgrades, never direct builds.
    buildable = tuple(rules._dict["wisp"].get("_rules_can_build") or ())
    assert "tree_of_ages" not in buildable
    assert "tree_of_eternity" not in buildable
    assert "tree_of_life" in buildable
    assert rules.get_makers("tree_of_ages")
    assert rules.get_makers("tree_of_eternity")
    # ``is_a`` chain: an upgraded hall must still satisfy lower-tier gates.
    ages = rules.unit_class("tree_of_ages")
    eternity = rules.unit_class("tree_of_eternity")
    assert "tree_of_life" in (getattr(ages, "expanded_is_a", ()) or ())
    assert "tree_of_ages" in (getattr(eternity, "expanded_is_a", ()) or ())
    assert "tree_of_life" in (getattr(eternity, "expanded_is_a", ()) or ())


# Canonical building prerequisites (original tech trees) that every classic
# mod must declare. Only buildings present in the mod roster are listed;
# originals without a roster counterpart (e.g. WC2 foundry, SC2 nydus) are
# intentionally omitted rather than invented.
CANONICAL_REQUIREMENTS = {
    "warcraft3": {
        "castle": ("altar_of_kings",),
        "fortress": ("altar_of_storms",),
        "black_citadel": ("altar_of_darkness",),
        "arcane_sanctum": ("keep",),
        "workshop": ("keep", "arcane_vault"),
        "gryphon_aviary": ("keep",),
        "beastiary": ("stronghold",),
        "spirit_lodge": ("stronghold",),
        "watch_tower": ("lumber_mill",),
        "tauren_totem": ("fortress", "lumber_mill"),
        "slaughterhouse": ("halls_of_the_dead",),
        "undead_plague_tower": ("halls_of_the_dead",),
    },
    "warcraft1": {
        "blacksmith": ("lumber_mill",),
        "stable": ("lumber_mill",),
        "church": ("lumber_mill",),
        "temple": ("lumber_mill",),
        "tower": ("blacksmith",),
    },
    "warcraft2": {
        "keep": ("barracks",),
        "castle": ("keep", "barracks", "lumber_mill", "blacksmith", "stable"),
        "fortress": ("great_hall", "barracks", "lumber_mill", "blacksmith", "orc_stable"),
        "stable": ("keep",),
        "orc_stable": ("great_hall",),
        "shipyard": ("lumber_mill",),
        "church": ("castle",),
        "altar_of_storms": ("fortress",),
        "temple_of_the_damned": ("fortress",),
        "dragon_roost": ("fortress",),
        "gryphon_aviary": ("castle",),
    },
    "starcraft1": {
        "factory": ("barracks",),
        "starport": ("factory",),
        "engineering_bay": ("command_center",),
        "bunker": ("barracks",),
        "missile_turret": ("engineering_bay",),
        "gateway": ("pylon",),
        "forge": ("pylon",),
        "photon_cannon": ("forge",),
        "assimilator": ("nexus",),
    },
    "starcraft2": {
        "barracks": ("supply_depot",),
        "factory": ("barracks",),
        "starport": ("factory",),
        "bunker": ("barracks",),
        "missile_turret": ("engineering_bay",),
        "engineering_bay": ("command_center",),
        "gateway": ("pylon",),
        "cybernetics_core": ("gateway",),
        "robotics_facility": ("cybernetics_core",),
        "stargate": ("cybernetics_core",),
        "forge": ("nexus",),
        "photon_cannon": ("forge",),
        "assimilator": ("nexus",),
        "spawning_pool": ("hatchery",),
        "evolution_chamber": ("hatchery",),
        "baneling_nest": ("spawning_pool",),
        "roach_warren": ("spawning_pool",),
        "hydralisk_den": ("spawning_pool",),
        "spire": ("lair",),
        "infestor_pit": ("lair",),
        "ultralisk_cavern": ("hive",),
        "spine_crawler": ("spawning_pool",),
        "spore_crawler": ("evolution_chamber",),
        "lair": ("spawning_pool",),
        "hive": ("infestor_pit",),
        "greater_spire": ("spire", "hive"),
    },
}


@pytest.mark.parametrize("mod", MODS)
def test_classic_mods_canonical_building_requirements(mod):
    """Workers must not build advanced structures the moment they can pay.

    Regression: WC3 Night Elf / Human / Orc / Undead, WC1, WC2, most of
    SC2, and parts of SC1 declared no ``requirements`` on advanced
    buildings, so any worker with enough resources could raise them
    immediately (and WC3 tier-2/3 town halls / SC2 lair+hive were even
    listed as directly buildable). Every building below declares the
    canonical original prerequisite(s).
    """
    res.set_mods(mod)
    rules = definitions.rules
    for name, reqs in CANONICAL_REQUIREMENTS[mod].items():
        cls = rules.unit_class(name)
        assert cls is not None, (mod, name)
        assert tuple(getattr(cls, "requirements", ()) or ()) == reqs, (mod, name)
        for req in reqs:
            assert rules.unit_class(req) is not None, (mod, name, req)


# SC2 larva morphs are gated by the *target* unit's ``requirements``
# (UpgradeToOrder.is_allowed checks has_all(type.requirements)), so every
# morphable combat unit must declare its canonical tech building, and no
# tech building may also list it under ``can_train`` (that gave e.g. the
# Viper two menu entries: larva morph with no gate + hive train with gate).
SC2_ZERG_LARVA_REQUIREMENTS = {
    "zergling": ("spawning_pool",),
    "baneling": ("baneling_nest",),
    "roach": ("roach_warren",),
    "ravager": ("roach_warren",),
    "hydralisk": ("hydralisk_den",),
    "lurker": ("lurker_den",),
    "infestor": ("infestor_pit",),
    "mutalisk": ("spire",),
    "corrupter": ("spire",),
    "ultralisk": ("ultralisk_cavern",),
    "queen": ("spawning_pool",),
    "swarm_host": ("infestor_pit",),
    "viper": ("hive",),
    "brood_lord": ("greater_spire",),
}

SC2_ZERG_TECH_BUILDINGS = (
    "spawning_pool",
    "roach_warren",
    "hydralisk_den",
    "lurker_den",
    "spire",
    "greater_spire",
    "infestor_pit",
    "ultralisk_cavern",
    "lair",
    "hive",
)


def test_starcraft2_zerg_larva_morph_requirements():
    """SC2 larva may only morph into units whose tech building is owned."""
    res.set_mods("starcraft2")
    rules = definitions.rules
    larva = rules.unit_class("larva")
    assert larva is not None
    for name, reqs in SC2_ZERG_LARVA_REQUIREMENTS.items():
        cls = rules.unit_class(name)
        assert cls is not None, name
        assert tuple(getattr(cls, "requirements", ()) or ()) == reqs, name
        assert name in (getattr(larva, "can_upgrade_to", ()) or ()), name
        for req in reqs:
            assert rules.unit_class(req) is not None, (name, req)


def test_starcraft2_zerg_units_have_single_larva_entry():
    """No SC2 tech building duplicates larva morphs via ``can_train``.

    Regression: the Viper appeared twice in the larva/unit menus — once
    morphable from any larva with no prerequisite, once trainable at the
    Hive behind ``requirements hive``. Larva morph is the sole production
    path for every morphable unit (drone training at the Hive is kept).
    """
    res.set_mods("starcraft2")
    rules = definitions.rules
    for building in SC2_ZERG_TECH_BUILDINGS:
        cls = rules.unit_class(building)
        assert cls is not None, building
        trained = rules.class_can_train(cls) or ()
        for name in SC2_ZERG_LARVA_REQUIREMENTS:
            assert name not in trained, (building, name)
    # The Viper specifically must have exactly one producer: the larva.
    assert rules.get_direct_makers("viper") == ["larva"]


def test_starcraft1_zerg_unit_requirements():
    """SC1 zerglings need a Spawning Pool; other zerg units keep their gates."""
    res.set_mods("starcraft1")
    rules = definitions.rules
    expected = {
        "zergling": ("spawning_pool",),
        "hydralisk": ("hydralisk_den",),
        "lurker": ("lurker_den",),
        "ultralisk": ("ultralisk_cavern",),
        "defiler": ("defiler_mound",),
        "mutalisk": ("spire",),
        "guardian": ("greater_spire",),
        "devourer": ("greater_spire",),
        "queen": ("lair",),
        "scourge": ("spire",),
    }
    for name, reqs in expected.items():
        cls = rules.unit_class(name)
        assert cls is not None, name
        assert tuple(getattr(cls, "requirements", ()) or ()) == reqs, name
    hatchery = rules.unit_class("hatchery")
    assert "zergling" not in (rules.class_can_train(hatchery) or ())
    pool = rules.unit_class("spawning_pool")
    assert "zergling" in (rules.class_can_train(pool) or ())


# Warcraft unit gates: the same defect class as the SC2 larva bug — advanced
# units declared no ``requirements`` (or were duplicated onto a low-tier
# producer), so they could be trained the moment resources allowed.
# Canonical gates below; buildings absent from a mod's roster (WC1 Kennel,
# WC2 Foundry/Goblin Alchemist, WC3 Temple of the Damned/Boneyard/Graveyard,
# Blacksmith) are mapped to the roster building that fills the same role in
# that mod (WC3 arcane_vault is its Blacksmith).
WARCRAFT_UNIT_REQUIREMENTS = {
    "warcraft1": {
        "archer": ("lumber_mill",),
        "spearman": ("lumber_mill",),
        "knight": ("blacksmith",),
        "raider": ("blacksmith",),
        "catapult": ("blacksmith", "lumber_mill"),
    },
    "warcraft2": {
        "archer": ("lumber_mill",),
        "spearman": ("lumber_mill",),
        "knight": ("blacksmith",),
        "raider": ("blacksmith",),
        "ogre": ("blacksmith",),
        "catapult": ("lumber_mill", "blacksmith"),
    },
    "warcraft3": {
        "knight": ("castle", "lumber_mill", "arcane_vault"),
        "priest": ("arcane_sanctum",),
        "raider": ("beastiary",),
        "shaman": ("spirit_lodge",),
        "troll_headhunter": ("lumber_mill",),
        "troll_berserker": ("lumber_mill", "stronghold"),
        "abomination": ("slaughterhouse",),
        "necromancer": ("slaughterhouse",),
        "druid_of_the_claw": ("tree_of_ages",),
    },
}


@pytest.mark.parametrize("mod", tuple(WARCRAFT_UNIT_REQUIREMENTS))
def test_warcraft_unit_requirements(mod):
    """Advanced Warcraft units must declare their canonical tech gates."""
    res.set_mods(mod)
    rules = definitions.rules
    for name, reqs in WARCRAFT_UNIT_REQUIREMENTS[mod].items():
        cls = rules.unit_class(name)
        assert cls is not None, (mod, name)
        assert tuple(getattr(cls, "requirements", ()) or ()) == reqs, (mod, name)
        for req in reqs:
            assert rules.unit_class(req) is not None, (mod, name, req)


def test_warcraft3_units_have_single_canonical_producer():
    """WC3 advanced units must not also train at their low-tier producers.

    Regression: Priest trained at Barracks, Raider/Shaman at Orc Barracks,
    Abomination/Necromancer/Banshee/Gargoyle/Frost Wyrm at Crypt, Druid of
    the Claw at Hunter's Hall and Spirit Walker twice — the WC3 analogue
    of the duplicate Viper larva/Hive entries. Each unit below has exactly
    one building producer (form-change entries excluded).
    """
    res.set_mods("warcraft3")
    rules = definitions.rules
    expected = {
        "priest": ["arcane_sanctum"],
        "raider": ["beastiary"],
        "shaman": ["spirit_lodge"],
        "abomination": ["slaughterhouse"],
        "necromancer": ["slaughterhouse"],
        "banshee": ["slaughterhouse"],
        "gargoyle": ["slaughterhouse"],
        "frost_wyrm": ["slaughterhouse"],
        "druid_of_the_claw": ["ancient_of_lore"],
        "druid_of_the_talon": ["temple_of_moons"],
        "faerie_dragon": ["chimera_roost"],
        "spirit_walker": ["spirit_lodge"],
    }
    for name, makers in expected.items():
        direct = [
            m for m in rules.get_direct_makers(name)
            if not name.startswith(m.split("_bear")[0]) or m == "slaughterhouse"
        ]
        # Form-change reverse entries (bear<->claw) are not training producers.
        direct = [m for m in direct if m != "druid_of_the_claw_bear"]
        assert sorted(direct) == makers, (name, direct)


# Building upgrade chains store CUMULATIVE totals: UpgradeToOrder charges
# (target total - current total). Storing the bare upgrade fee made the
# difference negative, so town-hall tier upgrades were free.
BUILDING_UPGRADE_FEES = {
    "warcraft1": [
        ("town_hall", "keep", (300, 150), 50),
        ("great_hall", "stronghold", (400, 200), 60),
    ],
    "warcraft2": [
        ("town_hall", "keep", (300, 150, 0), 50),
        ("keep", "castle", (400, 200, 0), 60),
        ("great_hall", "fortress", (400, 200, 0), 60),
    ],
    "warcraft3": [
        ("town_hall", "keep", (300, 150), 50),
        ("keep", "castle", (350, 200), 55),
        ("great_hall", "stronghold", (315, 190), 55),
        ("stronghold", "fortress", (435, 320), 60),
        ("necropolis", "halls_of_the_dead", (300, 150), 50),
        ("halls_of_the_dead", "black_citadel", (350, 200), 55),
        ("tree_of_life", "tree_of_ages", (300, 150), 50),
        ("tree_of_ages", "tree_of_eternity", (350, 200), 55),
    ],
    "starcraft2": [
        ("command_center", "orbital_command", (150, 0), 35),
        ("command_center", "planetary_fortress", (150, 150), 35),
        ("gateway", "warp_gate", (50, 0), 20),
        ("hatchery", "lair", (200, 100), 35),
        ("lair", "hive", (200, 150), 50),
        ("spire", "greater_spire", (150, 150), 40),
    ],
}


def _cost_diff(rules, src_name, tgt_name):
    src = rules.unit_class(src_name)
    tgt = rules.unit_class(tgt_name)
    # Engine stores cost/time_cost scaled by 1000 internally.
    sc = tuple(int(v) // 1000 for v in (getattr(src, "cost", ()) or ()))
    tc = tuple(int(v) // 1000 for v in (getattr(tgt, "cost", ()) or ()))
    n = max(len(sc), len(tc))
    sc = sc + (0,) * (n - len(sc))
    tc = tc + (0,) * (n - len(tc))
    diff = tuple(max(0, b - a) for a, b in zip(sc, tc))
    tdiff = ((getattr(tgt, "time_cost", 0) or 0) - (getattr(src, "time_cost", 0) or 0)) // 1000
    return diff, tdiff


@pytest.mark.parametrize("mod", tuple(BUILDING_UPGRADE_FEES))
def test_building_upgrade_charges_original_fee(mod):
    """Town-hall/other building upgrades must charge their original fee."""
    res.set_mods(mod)
    rules = definitions.rules
    for src_name, tgt_name, fee, fee_time in BUILDING_UPGRADE_FEES[mod]:
        assert tgt_name in (getattr(rules.unit_class(src_name), "can_upgrade_to", ()) or ()), (mod, src_name, tgt_name)
        diff, tdiff = _cost_diff(rules, src_name, tgt_name)
        assert diff == fee, (mod, src_name, tgt_name, diff)
        assert tdiff == fee_time, (mod, src_name, tgt_name, tdiff)


def test_warcraft2_guard_tower_requires_blacksmith():
    res.set_mods("warcraft2")
    cls = definitions.rules.unit_class("tower")
    assert ("blacksmith",) == tuple(getattr(cls, "requirements", ()) or ())
