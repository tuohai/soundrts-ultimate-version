# -*- coding: utf-8 -*-
"""审计：1.5.3.5 — SC2 幼虫变异科技门控、viper 双入口去重、SC1 小狗补血池前置、魔兽1/2/3 单位门控与单一产出。"""

from __future__ import annotations

import re
from pathlib import Path

from soundrts.version import VERSION

_LANGS = ("zh", "en", "es", "it", "pt-BR")

_TOPICS = (
    "larva",
    "viper",
    "ravager",
    "zergling",
    "hatchery",
    "requirements",
    "spawning_pool",
    "baneling_nest",
    "roach_warren",
    "hydralisk_den",
    "lurker_den",
    "infestor_pit",
    "spire",
    "ultralisk_cavern",
    "greater_spire",
    "can_train",
    "can_upgrade_to",
    "knight",
    "priest",
    "raider",
    "shaman",
    "troll_berserker",
    "abomination",
    "necromancer",
    "druid_of_the_claw",
    "blacksmith",
    "lumber_mill",
    "arcane_sanctum",
    "arcane_vault",
    "beastiary",
    "spirit_lodge",
    "slaughterhouse",
    "ancient_of_lore",
    "orbital_command",
    "planetary_fortress",
    "warp_gate",
    "lair",
    "hive",
    "keep",
    "castle",
    "fortress",
    "halls_of_the_dead",
    "black_citadel",
    "mods/warcraft1/rules.txt",
    "mods/warcraft2/rules.txt",
    "mods/warcraft3/rules.txt",
    "mods/starcraft2/rules.txt",
    "mods/starcraft1/rules.txt",
    "soundrts/tests/test_classic_rts_mods.py",
    "soundrts/tests/test_changelog_1535.py",
)


def _source(*path_parts):
    return (
        Path(__file__).resolve().parents[2].joinpath(*path_parts).read_text(encoding="utf-8")
    )


def _section(lang: str, version: str, next_version: str) -> str:
    text = _source("doc_src", "src", lang, "relnotes.rst")
    start = text.index("\n%s\n" % version)
    rest = text[start:]
    next_idx = rest.find("\n%s\n" % next_version)
    return rest if next_idx == -1 else rest[:next_idx]


def test_version_is_at_least_1535():
    assert tuple(int(x) for x in VERSION.split(".")) >= (1, 5, 3, 5)


def test_all_relnotes_have_1535_before_1534_in_all_five_languages():
    for lang in _LANGS:
        src = _source("doc_src", "src", lang, "relnotes.rst")
        assert "\n1.5.3.5\n" in src, (lang, "missing 1.5.3.5 header")
        assert src.index("\n1.5.3.5\n") < src.index("\n1.5.3.4\n"), (
            lang,
            "1.5.3.5 must come before 1.5.3.4",
        )


def test_all_relnotes_mention_every_1535_topic_in_all_five_languages():
    for lang in _LANGS:
        section = _section(lang, "1.5.3.5", "1.5.3.4")
        for topic in _TOPICS:
            assert topic in section, (lang, topic)


def _block(text, name):
    m = re.search(r"^def %s\n(.*?)(?=^def |\Z)" % re.escape(name), text, re.M | re.S)
    assert m, name
    return m.group(1)


def test_sc2_larva_units_declare_requirements_and_no_duplicate_train():
    text = _source("mods", "starcraft2", "rules.txt")
    for unit, req in (
        ("zergling", "spawning_pool"),
        ("baneling", "baneling_nest"),
        ("roach", "roach_warren"),
        ("ravager", "roach_warren"),
        ("hydralisk", "hydralisk_den"),
        ("lurker", "lurker_den"),
        ("infestor", "infestor_pit"),
        ("mutalisk", "spire"),
        ("corrupter", "spire"),
        ("ultralisk", "ultralisk_cavern"),
        ("queen", "spawning_pool"),
    ):
        assert ("^requirements %s$" % req) in _block(text, unit) or \
            ("requirements %s" % req) in _block(text, unit), (unit, req)
    larva = _block(text, "larva")
    assert "can_upgrade_to" in larva and "ravager" in larva and "viper" in larva
    for building in (
        "spawning_pool", "roach_warren", "hydralisk_den", "lurker_den",
        "spire", "greater_spire", "infestor_pit", "ultralisk_cavern", "lair",
    ):
        assert "can_train" not in _block(text, building), building
    hive = _block(text, "hive")
    assert "viper" not in hive and "ultralisk" not in hive


def test_sc1_zergling_needs_spawning_pool():
    text = _source("mods", "starcraft1", "rules.txt")
    assert "requirements spawning_pool" in _block(text, "zergling")
    assert "zergling" not in _block(text, "hatchery")


def test_warcraft_units_requirements_and_producers():
    wc1 = _source("mods", "warcraft1", "rules.txt")
    for unit, req in (("archer", "lumber_mill"), ("spearman", "lumber_mill"),
                      ("knight", "blacksmith"), ("raider", "blacksmith")):
        assert "requirements %s" % req in _block(wc1, unit), (unit, req)
    assert "requirements blacksmith lumber_mill" in _block(wc1, "catapult")

    wc2 = _source("mods", "warcraft2", "rules.txt")
    for unit, req in (("archer", "lumber_mill"), ("spearman", "lumber_mill"),
                      ("knight", "blacksmith"), ("raider", "blacksmith"),
                      ("ogre", "blacksmith")):
        assert "requirements %s" % req in _block(wc2, unit), (unit, req)
    assert "requirements lumber_mill blacksmith" in _block(wc2, "catapult")

    wc3 = _source("mods", "warcraft3", "rules.txt")
    for unit, req in (("knight", "castle lumber_mill arcane_vault"),
                      ("priest", "arcane_sanctum"), ("raider", "beastiary"),
                      ("shaman", "spirit_lodge"),
                      ("troll_headhunter", "lumber_mill"),
                      ("troll_berserker", "lumber_mill stronghold"),
                      ("abomination", "slaughterhouse"),
                      ("necromancer", "slaughterhouse"),
                      ("druid_of_the_claw", "tree_of_ages")):
        assert "requirements %s" % req in _block(wc3, unit), (unit, req)
    # Single canonical producers, no low-tier duplicates.
    assert "priest" in _block(wc3, "arcane_sanctum") and "priest" not in _block(wc3, "barracks")
    assert "raider" in _block(wc3, "beastiary") and "raider" not in _block(wc3, "orc_barracks")
    assert "shaman" in _block(wc3, "spirit_lodge") and "shaman" not in _block(wc3, "orc_barracks")
    assert _block(wc3, "crypt").count("can_train ghoul") == 1 and "abomination" not in _block(wc3, "crypt")
    assert "abomination" in _block(wc3, "slaughterhouse")
    assert "druid_of_the_claw" in _block(wc3, "ancient_of_lore")
    assert "druid_of_the_claw" not in _block(wc3, "hunters_hall")


def test_building_upgrades_store_cumulative_totals():
    # UpgradeToOrder charges (target total - current total); storing the bare
    # fee clamped town-hall tier upgrades to 0. Totals must be cumulative.
    checks = {
        "warcraft1": (("keep", "700 350"), ("stronghold", "800 400")),
        "warcraft2": (("keep", "700 350 0"), ("castle", "1100 550 0"), ("fortress", "800 400 0")),
        "warcraft3": (
            ("keep", "700 355"), ("castle", "1050 555"),
            ("stronghold", "715 395"), ("fortress", "1150 715"),
            ("halls_of_the_dead", "700 355"), ("black_citadel", "1050 555"),
            ("tree_of_ages", "700 355"), ("tree_of_eternity", "1050 555"),
        ),
        "starcraft2": (
            ("orbital_command", "550 0"), ("planetary_fortress", "550 150"),
            ("warp_gate", "200 0"), ("hive", "700 250"), ("greater_spire", "350 350"),
        ),
    }
    for mod, entries in checks.items():
        text = _source("mods", mod, "rules.txt")
        for name, cost in entries:
            assert ("cost %s" % cost) in _block(text, name), (mod, name, cost)
    wc2 = _source("mods", "warcraft2", "rules.txt")
    assert "requirements blacksmith" in _block(wc2, "tower")
