"""any_buildings <n> <group>_buildings requirement syntax."""
from __future__ import annotations

import types

from soundrts.definitions import _get_base_classes, rules
from soundrts.worldrequirements import (
    ANY_BUILDINGS,
    buildings_of_group,
    has_phase_as_simple_requirement,
    parse_requirement_clauses,
    requirements_satisfied,
    resolve_building_group,
    simple_requirement_names,
)


_MINI_RULES = """
def parameters
nb_of_resource_types 2

def feudal_age
class phase

def castle_age
class phase
requirements feudal_age

def imperial_age
class phase
requirements castle_age any_buildings 2 castle_age_buildings

def farm
class building
requirements feudal_age

def barracks
class building
requirements feudal_age

def blacksmith
class building
requirements feudal_age

def stables
class building
requirements castle_age

def frank_stables
class building
is_a stables
requirements castle_age

def workshop
class building
requirements castle_age

def temple
class building
requirements castle_age

def keep
class building
requirements barracks

def castle
class building
requirements any_buildings 2 castle_age_buildings
is_a keep

def knight
class soldier
requirements stables

def catapult
class soldier
requirements castle_age
"""


def _load():
    rules.load(_MINI_RULES, base_classes=_get_base_classes())


def _player(owned=(), upgrades=()):
    owned = set(owned)
    upgrades = set(upgrades)

    def has(name):
        if name in upgrades:
            return True
        return name in owned

    return types.SimpleNamespace(has=has, upgrades=list(upgrades), units=[])


def test_resolve_building_group_strips_suffix():
    assert resolve_building_group("castle_age_buildings") == "castle_age"
    assert resolve_building_group("keep_buildings") == "keep"
    assert resolve_building_group("castle_age") == "castle_age"


def test_parse_any_buildings_mixed_with_simple():
    clauses = parse_requirement_clauses(
        ["castle_age", "any_buildings", "2", "castle_age_buildings"]
    )
    assert clauses == [
        ("has", "castle_age"),
        (ANY_BUILDINGS, 2, "castle_age_buildings"),
    ]


def test_simple_requirement_names_exclude_any_buildings_args():
    tokens = ["castle_age", "any_buildings", "2", "castle_age_buildings"]
    assert simple_requirement_names(tokens) == ["castle_age"]
    assert has_phase_as_simple_requirement(tokens, "castle_age")
    assert not has_phase_as_simple_requirement(
        ["any_buildings", "2", "castle_age_buildings"], "castle_age"
    )


def test_group_membership_from_simple_requirements_only():
    _load()
    assert buildings_of_group("castle_age_buildings") == [
        "stables",
        "temple",
        "workshop",
    ]
    assert "catapult" not in buildings_of_group("castle_age_buildings")
    assert "farm" not in buildings_of_group("castle_age_buildings")
    # civ shell of a group member is excluded (parent already counts via has/is_a)
    assert "frank_stables" not in buildings_of_group("castle_age_buildings")
    # without requirements keep, keep_buildings is empty
    assert buildings_of_group("keep_buildings") == []


def test_civ_shell_counts_as_one_group_building():
    """Owning frank_stables must not satisfy any_buildings 2 by itself."""
    from soundrts.worldrequirements import count_owned_buildings_of_group

    _load()

    def has(name):
        # mimics Player.has: exact type or expanded_is_a parent
        if name == "frank_stables":
            return True
        if name == "stables":
            return True  # via is_a
        return False

    player = types.SimpleNamespace(has=has, upgrades=["castle_age"], units=[])
    assert count_owned_buildings_of_group(player, "castle_age_buildings") == 1
    imperial = rules.unit_class("imperial_age")
    assert requirements_satisfied(player, imperial.requirements) is False


def test_missing_any_buildings_announces_remaining_count():
    """With 1 of 2 owned, announce remaining 1 (not the original 2)."""
    from soundrts.worldrequirements import (
        ANY_BUILDINGS,
        format_clause_titles,
        missing_requirement_clauses,
    )

    _load()
    imperial = rules.unit_class("imperial_age")
    player = _player(owned=["stables"], upgrades=["castle_age"])
    missing = missing_requirement_clauses(player, imperial.requirements)
    assert missing == [(ANY_BUILDINGS, 1, "castle_age_buildings")]
    title = format_clause_titles(missing[0])
    # nb2msg(n) encodes as 1_000_000 + n
    assert 1000001 in title
    assert 1000002 not in title

    player0 = _player(owned=[], upgrades=["castle_age"])
    missing0 = missing_requirement_clauses(player0, imperial.requirements)
    assert missing0 == [(ANY_BUILDINGS, 2, "castle_age_buildings")]
    assert 1000002 in format_clause_titles(missing0[0])


def test_imperial_age_needs_phase_and_any_two_castle_buildings():
    _load()
    imperial = rules.unit_class("imperial_age")
    assert requirements_satisfied(
        _player(owned=["stables"], upgrades=["castle_age"]),
        imperial.requirements,
    ) is False
    assert requirements_satisfied(
        _player(owned=["stables", "temple"], upgrades=["castle_age"]),
        imperial.requirements,
    ) is True


def test_castle_upgrade_uses_castle_age_buildings_group():
    _load()
    castle = rules.unit_class("castle")
    assert requirements_satisfied(
        _player(owned=["barracks", "farm"]), castle.requirements
    ) is False
    assert requirements_satisfied(
        _player(owned=["stables", "workshop"]), castle.requirements
    ) is True


def test_vanilla_imperial_and_castle_groups():
    """Base res follows 1.3.8.1: no phase ages, townhall chain gates tiers."""
    from soundrts.lib.resource import res

    res.load_rules_and_ai()
    assert rules.unit_class("imperial_age") is None
    assert rules.unit_class("castle_age") is None
    assert rules.unit_class("feudal_age") is None
    assert list(rules.unit_class("castle").requirements) == [
        "barracks",
        "lumbermill",
        "blacksmith",
        "stables",
    ]
    assert list(rules.class_rules_attr(rules.unit_class("townhall"), "can_upgrade_to", ())) == [
        "keep"
    ]
    names = set(buildings_of_group("keep_buildings"))
    assert {"stables", "workshop", "temple"}.issubset(names)
    assert "barracks" not in names
    assert "barracks" in set(buildings_of_group("townhall_buildings"))
