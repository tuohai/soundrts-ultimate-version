# -*- coding: utf-8 -*-
"""AoE2: every armed unit and building must have combat sound effects."""
from __future__ import annotations

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SOUND_DIRS = (
    ROOT / "res" / "ui" / "sounds",
    ROOT / "res" / "ui" / "effects",
    ROOT / "mods" / "aoe2" / "ui" / "sounds",
)


@pytest.fixture(scope="module")
def aoe2_style_and_rules():
    from soundrts.definitions import Rules, Style

    rules = Rules()
    rules.load(
        (ROOT / "res" / "rules.txt").read_text(encoding="utf-8"),
        (ROOT / "mods" / "aoe2" / "rules.txt").read_text(encoding="utf-8"),
    )
    style = Style()
    style.load(
        (ROOT / "res" / "ui" / "style.txt").read_text(encoding="utf-8"),
        (ROOT / "mods" / "aoe2" / "ui" / "style.txt").read_text(encoding="utf-8"),
    )
    return style, rules


def _has_positive_range(value):
    try:
        return float(value) > 0
    except (TypeError, ValueError):
        return False


def _sound_exists(sound_id: str) -> bool:
    return any((directory / f"{sound_id}.ogg").exists() for directory in SOUND_DIRS)


def test_every_armed_entity_has_launch_hit_and_death_sounds(aoe2_style_and_rules):
    style, rules = aoe2_style_and_rules
    missing = []
    for name, definition in rules._dict.items():
        for kind, launch_attr, hit_attr in (
            ("melee", "launch_mdg", "mdg_hit"),
            ("ranged", "launch_rdg", "rdg_hit"),
        ):
            if not _has_positive_range(definition.get(f"{kind}_range", 0)):
                continue
            for attr in (launch_attr, hit_attr, "death"):
                if not style.get(name, attr, warn_if_not_found=False):
                    missing.append((name, kind, attr))
    assert not missing, f"armed entities missing combat SFX: {missing}"


def test_no_terminal_empty_combat_sound_keys(aoe2_style_and_rules):
    style, _rules = aoe2_style_and_rules
    attrs = ("launch_mdg", "launch_rdg", "mdg_hit", "rdg_hit")
    empty = [
        (name, attr)
        for name, definition in style._dict.items()
        for attr in attrs
        if attr in definition and not definition[attr]
    ]
    assert not empty, f"terminal-empty combat sound keys: {empty}"


def test_every_combat_sound_id_resolves_to_an_audio_file(aoe2_style_and_rules):
    style, _rules = aoe2_style_and_rules
    ids = set()
    for definition in style._dict.values():
        for attr in ("launch_mdg", "launch_rdg", "mdg_hit", "rdg_hit"):
            ids.update(sound_id for sound_id in definition.get(attr, ()) if str(sound_id).isdigit())
    missing = sorted(sound_id for sound_id in ids if not _sound_exists(sound_id))
    assert not missing, f"missing audio files: {missing}"


@pytest.mark.parametrize(
    "unit,launch_attr,hit_attr",
    [
        ("castle", "launch_rdg", "rdg_hit"),
        ("aoe_castle", "launch_rdg", "rdg_hit"),
        ("donjon", "launch_rdg", "rdg_hit"),
        ("cannontower", "launch_rdg", "rdg_hit"),
        ("jaguar_warrior", "launch_mdg", "mdg_hit"),
        ("khitan_heavy_cavalry_archer", "launch_rdg", "rdg_hit"),
        ("war_elephant", "launch_mdg", "mdg_hit"),
        ("battle_elephant", "launch_mdg", "mdg_hit"),
    ],
)
def test_regression_units_have_combat_sounds(
    aoe2_style_and_rules, unit, launch_attr, hit_attr
):
    style, _rules = aoe2_style_and_rules
    assert style.get(unit, launch_attr, warn_if_not_found=False)
    assert style.get(unit, hit_attr, warn_if_not_found=False)
