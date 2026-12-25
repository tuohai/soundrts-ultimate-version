"""Tests for the generic rules-driven engine additions used by the new classic RTS mods:
upkeep tiers, out-of-combat regen delays, and hero primary attributes.
"""
import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.argv = [sys.argv[0]]

from soundrts.definitions import rules
from soundrts.lib.nofloat import PRECISION
from soundrts.world_upkeep import apply_upkeep_tick, upkeep_percent, tax_gathered_income
from soundrts.world_hero_attributes import on_spawn, on_level_up, can_pay_revival_cost


def test_upkeep_tiers_parsed_and_applied():
    rules.load("""
def parameters
nb_of_resource_types 3
upkeep_tiers 50 30 80 60
upkeep_resources resource1 resource3
""")
    assert rules.get("parameters", "upkeep_tiers") == [50, 30, 80, 60]
    assert rules.get("parameters", "upkeep_resources") == ["resource1", "resource3"]

    class P:
        faction = None
        population = 100
        used_population = 20

        def available_population(self):
            return min(self.population, 100)

    p = P()
    apply_upkeep_tick(p)
    assert upkeep_percent(p) == 0
    assert tax_gathered_income(p, 0, 1000) == 1000
    assert tax_gathered_income(p, 1, 1000) == 1000  # not taxed

    p.used_population = 55
    apply_upkeep_tick(p)
    assert upkeep_percent(p) == 30
    assert tax_gathered_income(p, 0, 1000) == 700
    assert tax_gathered_income(p, 2, 1000) == 700

    p.used_population = 85
    apply_upkeep_tick(p)
    assert upkeep_percent(p) == 60
    assert tax_gathered_income(p, 0, 1000) == 400


def test_hero_attributes_and_revival_cost():
    rules.load("""
def parameters
nb_of_resource_types 3

def test_hero
class soldier
hp_max 100
mdg 10
mana_max 50
attribute strength 20 3
attribute agility 15 2
attr_bonus strength hp_max 25 mdg 2
attr_bonus agility mana_max 10
revival_cost 100 0 50
""")
    assert rules.get("test_hero", "attribute") == [["strength", "20", "3"], ["agility", "15", "2"]]
    assert rules.get("test_hero", "attr_bonus") == [["strength", "hp_max", "25", "mdg", "2"],
                                                    ["agility", "mana_max", "10"]]
    assert rules.get("test_hero", "revival_cost") == [100 * PRECISION, 0, 50 * PRECISION]

    class H:
        level = 1
        max_level = 10
        hp = 100
        mana = 50
        xp = 0
        xp_thresholds = []
        xp_reward = 0
        xp_reward_per_xp = 0
        level_up_heal_full = 0
        level_up_reset_xp = 0

    h = H()
    h.__class__ = type("test_hero", (H,), rules._dict["test_hero"])
    on_spawn(h)
    assert h.hp_max > 100
    assert h.mdg > 10
    on_level_up(h)
    assert h.hero_attr_values["strength"] == 23
    assert h.hp_max > 100 + 75  # cumulative, not double-applied

    class P:
        resources = [100 * PRECISION, 0, 50 * PRECISION]

    assert can_pay_revival_cost(P(), h)
    P().resources[0] = 50 * PRECISION
    assert not can_pay_revival_cost(P(), h)
