# -*- coding: utf-8 -*-
"""审计：1.5.3.5 — SC2 幼虫变异科技门控、viper 双入口去重、SC1 小狗补血池前置。"""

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
