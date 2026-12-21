# -*- coding: utf-8 -*-
"""Regression tests for the 14 DLC civilizations (43-56).

The AoE2 DE roster is 56 civilizations: the base 42 plus the 14 released
through the DLC (Dynasties of India, Three Kingdoms, Last Chieftains,
Viking Sagas).  They are generated from the official DE tech trees by
``_gen14.py`` and spliced into the mod files between marker comments.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
RULES = ROOT / "mods" / "aoe2" / "rules.txt"
AI = ROOT / "mods" / "aoe2" / "ai.txt"
STYLE = ROOT / "mods" / "aoe2" / "ui" / "style.txt"

NEW_CIVS = [
    "bengalis", "dravidians", "gurjaras", "jurchens", "khitans", "shu",
    "wei", "wu", "mapuche", "muisca", "tupi", "danes", "saxons",
    "varangians",
]


@pytest.fixture(scope="module")
def aoe2_rules():
    from soundrts.definitions import Rules

    r = Rules()
    r.load(
        (ROOT / "res" / "rules.txt").read_text(encoding="utf-8"),
        RULES.read_text(encoding="utf-8"),
    )
    return r


@pytest.mark.parametrize("civ", NEW_CIVS)
def test_new_civ_is_a_selectable_faction(aoe2_rules, civ):
    assert civ in aoe2_rules.factions


def test_the_roster_is_fifty_six(aoe2_rules):
    assert len(aoe2_rules.factions) == 56


@pytest.mark.parametrize("civ", NEW_CIVS)
def test_new_civ_has_all_five_ai_tiers(aoe2_rules, civ):
    from soundrts.definitions import get_ai, load_ai

    load_ai(AI.read_text(encoding="utf-8"))
    for tier in ("beginner", "intermediate", "advanced", "expert", "nightmare"):
        assert get_ai("%s_%s" % (civ, tier)), (civ, tier)


def test_generated_blocks_carry_marker_comments():
    for path in (RULES, AI, STYLE):
        text = path.read_text(encoding="utf-8")
        assert text.count("; >>> 14 DLC civilizations") == 1, path
        assert text.count("; <<< 14 DLC civilizations") == 1, path


def test_there_are_no_duplicate_definitions_in_rules():
    names = re.findall(r"^def\s+(\S+)", RULES.read_text(encoding="utf-8"), re.M)
    assert len(names) == len(set(names))


@pytest.mark.parametrize("civ", NEW_CIVS)
def test_new_civ_tts_has_a_name_and_intro(aoe2_rules, civ):
    """Both the civ name and its intro line must exist in every locale."""
    import json

    ids = json.loads(
        (ROOT / "_gen14_tts.json").read_text(encoding="utf-8")
    )
    tts = ROOT / "mods" / "aoe2"
    for loc, table in ids.items():
        path = tts / loc / "tts.txt"
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        name_id = [i for i, v in table.items() if v == table.get(str(8730))]
        _ = name_id
        # every civ of this locale has its name line in the generated block
        head = text.split("; >>> 14 DLC civilizations", 1)[1]
        for tts_id in table:
            assert re.search(r"^%s " % tts_id, head, re.M), (loc, tts_id)


# ---------------------------------------------------------------------------
# Regressions for bonuses that were previously declared but inert
# ---------------------------------------------------------------------------


def test_muisca_age_discount_uses_advance_cost_discount(aoe2_rules):
    discount = aoe2_rules.get("muisca", "advance_cost_discount") or []
    assert "feudal_age" in discount
    assert "castle_age" in discount
    assert "imperial_age" in discount
    assert "-50%" in discount
    bonus_rows = (aoe2_rules._dict.get("muisca") or {}).get("on_phase_effects") or []
    for row in bonus_rows:
        assert not (len(row) > 1 and row[1] == "cost"), row


def test_muisca_free_techs_are_granted_on_phase(aoe2_rules):
    grants = (aoe2_rules._dict.get("muisca") or {}).get("grant_tech_on_phase") or []
    normalized = [" ".join(str(x) for x in row) for row in grants]
    assert "castle_age caravan" in normalized
    assert "imperial_age guilds" in normalized
    bonus_rows = (aoe2_rules._dict.get("muisca") or {}).get("on_phase_effects") or []
    for row in bonus_rows:
        assert "caravan" not in row
        assert "guilds" not in row


def test_saxons_repair_speed_bonus_is_registered(aoe2_rules):
    assert (aoe2_rules._dict.get("saxons") or {}).get("team_repair_speed_pct") == 25


def _on_phase_rows(rules, civ, phase):
    return [
        [str(x) for x in row]
        for row in (rules._dict.get(civ) or {}).get("on_phase_effects") or []
        if row and str(row[0]) == phase
    ]


def test_dravidians_grant_wood_at_every_age(aoe2_rules):
    rows = _on_phase_rows(aoe2_rules, "dravidians", "feudal_age")
    assert ["feudal_age", "grant_resources", "resource2", "200"] in rows
    for phase in ("castle_age", "imperial_age"):
        rows = _on_phase_rows(aoe2_rules, "dravidians", phase)
        assert [phase, "grant_resources", "resource2", "200"] in rows


def test_mapuche_reveals_enemy_castles(aoe2_rules):
    assert "aoe_castle" in (
        aoe2_rules.get("mapuche", "reveal_enemy_town_centers") or []
    )


@pytest.mark.parametrize(
    ("civ", "stat", "units"),
    [
        ("danes", "speed", ["varangian_guard", "elite_varangian_guard", "longboat", "elite_longboat"]),
        ("saxons", "hp", ["longboat", "elite_longboat", "catapult_galleon"]),
        ("varangians", "rdg_cd", ["longboat", "elite_longboat", "catapult_galleon"]),
    ],
)
def test_naval_and_movement_bonuses_are_registered(aoe2_rules, civ, stat, units):
    rows = _on_phase_rows(aoe2_rules, civ, "dark_age")
    row = next((r for r in rows if len(r) > 1 and r[1] == stat), None)
    assert row is not None, f"{civ}: missing {stat} row"
    for unit in units:
        assert unit in row, f"{civ}: {stat} missing {unit}"


def test_unique_tech_effects_are_wired_to_the_right_units(aoe2_rules):
    def effect_block(name):
        text = (ROOT / "mods" / "aoe2" / "rules.txt").read_text(encoding="utf-8")
        match = re.search(r"def " + name + r"\n([\s\S]+?)(?=\n\n|\ndef )", text)
        assert match, f"missing {name} definition"
        return match.group(1)

    wootz = effect_block("wootz_steel")
    assert "mdg_ignore_armor" in wootz
    assert "rdg_ignore_armor" in wootz
    assert "effect_bonus_targets infantry cavalry" in wootz

    northmen = effect_block("northmen_s_fury")
    assert "mdg_range 1 rdg_range 1" in northmen
    assert "mdg_vs_pct building 40 rdg_vs_pct building 40" in northmen
    assert "catapult_galleon" in northmen

    curare = effect_block("curare")
    assert "poison_damage_vs building infantry 4" in curare
    assert "aoe_castle" in curare and "keeptower" in curare

    hamask = effect_block("hamask")
    assert "hp_loss_damage_max 5" in hamask

    gothikon = effect_block("gothikon")
    assert "mdg_seq_secondary 1" in gothikon
    assert "varangian_guard elite_varangian_guard" in gothikon
    assert "jarl" not in gothikon


def test_saxons_repair_speed_applies_to_allies(monkeypatch, aoe2_rules):
    from soundrts import definitions
    from soundrts.world_civ_bonuses import team_repair_speed_pct

    monkeypatch.setattr(definitions.rules, "_dict", aoe2_rules._dict)
    monkeypatch.setattr(definitions.rules, "classes", aoe2_rules.classes)

    class Player:
        def __init__(self, faction, allies=()):
            self.faction = faction
            self.allied_victory = list(allies) or None

    saxon = Player("saxons")
    assert team_repair_speed_pct(saxon) == 25
    assert team_repair_speed_pct(Player("britons", [saxon])) == 25
    assert team_repair_speed_pct(Player("britons")) == 0


def test_saxons_repair_speed_increases_repair_work(monkeypatch):
    from types import SimpleNamespace

    from soundrts import world_civ_bonuses
    from soundrts.worldunit import worldcreature

    monkeypatch.setattr(world_civ_bonuses, "team_repair_speed_pct", lambda player: 25)
    target = SimpleNamespace(hp_delta=100, player=SimpleNamespace())
    worker = SimpleNamespace(player=target.player)
    assert worldcreature.Creature._repair_work_delta(target, worker) == 125
