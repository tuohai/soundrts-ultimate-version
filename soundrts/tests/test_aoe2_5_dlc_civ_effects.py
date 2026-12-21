# -*- coding: utf-8 -*-
"""Rules-driven mechanics of the five East Asian DLC civilizations.

Jurchens, Khitans, Shu, Wei and Wu used to declare several bonuses that
were silently inert (a bare ``rdg_seq_times``, a ``cost 0 0 0 0`` row, a
splash attack on a melee weapon) or approximated something else.  This
module pins the generic rule fields that replaced them and the engine
hooks that consume them.

Nothing here is civ-specific in the engine: every effect is a generic
``effect bonus`` stat (``reflect_percent``, ``flame_damage_vs`` ...) read
from the rules.
"""
from __future__ import annotations

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
RULES = ROOT / "mods" / "aoe2" / "rules.txt"


@pytest.fixture(scope="module")
def aoe2_rules():
    from soundrts.definitions import Rules

    r = Rules()
    r.load(
        (ROOT / "res" / "rules.txt").read_text(encoding="utf-8"),
        RULES.read_text(encoding="utf-8"),
    )
    return r


def _race_rows(rules, faction, key="on_phase_effects"):
    return (rules._dict.get(faction) or {}).get(key) or []


def _same(tok, want):
    """Compare a rules token with the expected value (numbers may be scaled)."""
    if str(tok) == str(want):
        return True
    try:
        a, b = float(tok), float(want)
    except (TypeError, ValueError):
        return False
    # precision properties are stored as fixed-point integers (x1000)
    return abs(a - b) < 1e-9 or abs(a - b * 1000) < 1e-9


def _has_row(rules, faction, *tokens, key="on_phase_effects"):
    """True if one on_phase row contains every token, in order."""
    for row in _race_rows(rules, faction, key):
        pos = 0
        for tok in row:
            if pos < len(tokens) and _same(tok, tokens[pos]):
                pos += 1
        if pos == len(tokens):
            return True
    return False


def _effect_rows(tech_cls):
    effect = getattr(tech_cls, "effect", None) or []
    if effect and isinstance(effect[0], list):
        return [list(row) for row in effect]
    return [list(effect)] if effect else []


def _tech_has(tech_cls, *tokens):
    for row in _effect_rows(tech_cls):
        flat = row
        if flat and flat[0] == "bonus":
            flat = flat[1:]
        pos = 0
        for tok in flat:
            if pos < len(tokens) and _same(tok, tokens[pos]):
                pos += 1
        if pos == len(tokens):
            return True
    return False


# ---------------------------------------------------------------------------
# registration
# ---------------------------------------------------------------------------


def test_the_new_stats_are_registered_rule_properties(aoe2_rules):
    from soundrts import definitions

    declared = set(definitions.Rules.int_properties) | set(
        definitions.Rules.precision_properties
    ) | set(getattr(definitions.Rules, "string_list_properties", ()))
    for stat in (
        "reflect_percent",
        "friendly_fire_damage_taken_pct",
        "hp_regen_in_combat_only",
        "melee_upgrade_multiplier",
        "repair_cost_free",
        "food_deposit_no_decay",
        "aura_hp_bonus",
        "aura_hp_radius",
        "aura_hp_target_types",
        "death_explosion_damage",
        "death_explosion_radius",
        "rdg_explosion_damage",
        "flame_damage_vs",
        "flame_damage_duration",
        "passive_production_rates",
        "on_build_reward_resource",
        "on_research_grant_unit",
    ):
        assert stat in declared, stat


# ---------------------------------------------------------------------------
# Jurchens
# ---------------------------------------------------------------------------


def test_jurchen_carcasses_do_not_decay(aoe2_rules):
    assert _has_row(aoe2_rules, "jurchens", "food_deposit_no_decay", "1")


def test_jurchen_friendly_fire_is_halved(aoe2_rules):
    assert _has_row(
        aoe2_rules, "jurchens", "friendly_fire_damage_taken_pct", "50"
    )


def test_jurchen_bastions_regenerate_per_minute(aoe2_rules):
    tech = aoe2_rules.unit_class("fortified_bastions")
    assert _tech_has(tech, "hp_regen", "500", "hp_regen_cd", "60")


def test_jurchen_thunderclap_uses_ranged_explosion(aoe2_rules):
    tech = aoe2_rules.unit_class("thunderclap_bombs")
    assert _tech_has(tech, "rdg_explosion_damage", "25")
    assert not _tech_has(tech, "mdg_splash")


def test_jurchen_gunpowder_units_explode_on_death(aoe2_rules):
    assert _has_row(
        aoe2_rules, "jurchens", "death_explosion_damage", "40",
        "death_explosion_radius", "2",
    )


def test_jurchen_siege_engineers_is_available_in_castle_age(aoe2_rules):
    alias = aoe2_rules.unit_class("jurchen_siege_engineers")
    assert alias is not None
    assert "castle_age" in alias.requirements
    assert "imperial_age" not in alias.requirements
    uni = aoe2_rules.unit_class("jurchen_university")
    assert "jurchen_siege_engineers" in (getattr(uni, "_rules_can_research", None) or getattr(uni, "can_research", ()))


# ---------------------------------------------------------------------------
# Khitans
# ---------------------------------------------------------------------------


def test_khitan_farm_slot_is_a_pasture(aoe2_rules):
    assert (aoe2_rules._dict.get("khitans") or {}).get("farm") == ["pasture"]


def test_khitan_melee_upgrade_multiplier(aoe2_rules):
    assert _has_row(aoe2_rules, "khitans", "melee_upgrade_multiplier", "2")
    # no longer a flat +1 melee attack
    assert not _has_row(aoe2_rules, "khitans", "mdg", "1")


def test_khitan_train_speed_is_fifteen_percent(aoe2_rules):
    assert _has_row(aoe2_rules, "khitans", "time_cost", "-15%")


def test_khitan_lamellar_armor_reflects(aoe2_rules):
    tech = aoe2_rules.unit_class("lamellar_armor")
    assert _tech_has(tech, "reflect_percent", "25")
    assert _tech_has(tech, "mdf", "2")


def test_khitan_ordo_cavalry_regenerates_in_combat(aoe2_rules):
    tech = aoe2_rules.unit_class("ordo_cavalry")
    assert _tech_has(tech, "hp_regen", "10", "hp_regen_in_combat_only", "1")


def test_khitan_heavy_cavalry_archer_alias_is_castle_age(aoe2_rules):
    alias = aoe2_rules.unit_class("khitan_heavy_cavalry_archer")
    assert alias is not None
    assert "castle_age" in alias.requirements
    assert "imperial_age" not in alias.requirements


# ---------------------------------------------------------------------------
# Shu
# ---------------------------------------------------------------------------


def test_shu_lumberjacks_produce_food_byproduct(aoe2_rules):
    assert _has_row(
        aoe2_rules, "shu", "gather_byproduct", "wood", "resource3"
    )
    assert not _has_row(aoe2_rules, "shu", "gather_qty_resource2", "1")


def test_shu_coiled_serpent_array_is_a_proximity_aura(aoe2_rules):
    tech = aoe2_rules.unit_class("coiled_serpent_array")
    assert _tech_has(tech, "aura_hp_bonus", "30")
    assert _tech_has(tech, "aura_hp_radius", "6")
    assert not _tech_has(tech, "hp", "30")


def test_shu_bolt_magazine_enables_live_secondary_bolts(aoe2_rules):
    tech = aoe2_rules.unit_class("bolt_magazine")
    assert _tech_has(
        tech, "rdg_seq_times", "3", "rdg_seq_secondary", "1",
        "rdg_seq_secondary_live", "1",
    )


# ---------------------------------------------------------------------------
# Wei
# ---------------------------------------------------------------------------


def test_wei_economic_upgrade_grants_a_villager(aoe2_rules):
    assert _has_row(
        aoe2_rules, "wei", "on_research_grant_unit", "peasant", "1", "loom"
    )


def test_wei_tuntian_is_passive_soldier_production(aoe2_rules):
    tech = aoe2_rules.unit_class("tuntian")
    assert _tech_has(tech, "passive_production_rates", "2", "0.02")
    assert not _tech_has(tech, "gather_byproduct")


def test_wei_siege_costs_are_reduced(aoe2_rules):
    assert _has_row(
        aoe2_rules, "wei", "cost", "-25%", "-25%", "traction_trebuchet"
    )


# ---------------------------------------------------------------------------
# Wu
# ---------------------------------------------------------------------------


def test_wu_buildings_reward_food(aoe2_rules):
    assert _has_row(
        aoe2_rules, "wu", "on_build_reward_resource", "food", "55"
    )


def test_wu_ships_repair_for_free(aoe2_rules):
    assert _has_row(aoe2_rules, "wu", "repair_cost_free", "1", "ship")


def test_wu_red_cliff_tactics_burns(aoe2_rules):
    tech = aoe2_rules.unit_class("red_cliff_tactics")
    assert _tech_has(tech, "flame_damage_vs", "ship", "building", "10")
    effect = list(getattr(tech, "effect", ()) or ())
    assert "demolition_raft" in effect
    assert "demolition_ship" in effect
    assert "heavy_demolition_ship" in effect
    assert "demi_ship" not in effect


def test_wu_sitting_tiger_enables_live_secondary_bolts(aoe2_rules):
    tech = aoe2_rules.unit_class("sitting_tiger")
    assert _tech_has(
        tech, "rdg_seq_times", "3", "rdg_seq_secondary", "1",
        "rdg_seq_secondary_live", "1",
    )


# ---------------------------------------------------------------------------
# hero units
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "hero, host",
    [
        ("liu_bei", "shu_aoe_castle"),
        ("cao_cao", "wei_aoe_castle"),
        ("sun_jian", "wu_aoe_castle"),
    ],
)
def test_three_kingdoms_heroes_exist_and_are_trainable(aoe2_rules, hero, host):
    hero_cls = aoe2_rules.unit_class(hero)
    assert hero_cls is not None
    assert hero_cls.hp_max > 0
    host_cls = aoe2_rules.unit_class(host)
    train = getattr(host_cls, "_rules_can_train", None) or {}
    assert hero in train


# ---------------------------------------------------------------------------
# engine consumers
# ---------------------------------------------------------------------------


def test_reflection_only_applies_to_melee_attribute():
    from soundrts.combat.damage_effects import DamageEffectsMixin

    class _U(DamageEffectsMixin):
        reflect_percent = 25

    u = _U()
    u._buffs = []
    assert u._get_reflect_percent(melee=True) == 25
    assert u._get_reflect_percent(melee=False) == 0


def test_melee_upgrade_multiplier_is_read_from_the_player():
    from soundrts.worldweapon import _melee_upgrade_multiplier

    class _P(dict):
        pass

    assert _melee_upgrade_multiplier(None) == 1
    assert _melee_upgrade_multiplier(_P()) == 1
    assert _melee_upgrade_multiplier(_P(melee_upgrade_multiplier=2)) == 2
    assert _melee_upgrade_multiplier(_P(melee_upgrade_multiplier=0)) == 1


def test_research_grant_entries_keep_their_tech_filter():
    from soundrts.worldupgrade.attribute_effects import AttributeEffectsMixin

    class _P:
        world = None

    class _U:
        player = _P()

    u = _U()
    AttributeEffectsMixin._handle_special_rule_bonus(
        u, "on_research_grant_unit",
        ["on_research_grant_unit", "peasant", "1", "loom", "wheelbarrow"], 0,
    )
    assert u.player.on_research_grant_unit == [
        ("peasant", 1, ("loom", "wheelbarrow"))
    ]


def test_flame_damage_types_are_parsed():
    from soundrts.worldupgrade.attribute_effects import AttributeEffectsMixin

    class _U:
        player = None

    u = _U()
    AttributeEffectsMixin._handle_special_rule_bonus(
        u, "flame_damage_vs", ["flame_damage_vs", "ship", "building", "10"], 0
    )
    assert u.flame_damage_vs == {"ship": 10, "building": 10}
