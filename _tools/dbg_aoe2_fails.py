# -*- coding: utf-8 -*-
"""Debug the 5 failing AoE2 tests: print the internal decisions."""
from __future__ import annotations

import logging
import os
import sys
import warnings
from pathlib import Path
from types import SimpleNamespace

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import rules
    from soundrts.lib.resource import res
    from soundrts.worldplayercomputer import Computer
sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()


def bare_ai(**kwargs):
    ai = Computer.__new__(Computer)
    ai.world = type("W", (), {"turn": 0, "time": 0})()
    ai.faction = kwargs.get("faction", "britons")
    ai.upgrades = list(kwargs.get("upgrades", ("dark_age",)))
    ai.units = list(kwargs.get("units", ()))
    ai._plan = list(kwargs.get("plan", ()))
    ai._workers = []
    ai._type_discovery_cache = None
    ai._line_nb = kwargs.get("line_nb", 0)
    return ai


def scen_recultivate():
    ai = bare_ai(plan=["get 6 peasant 2 militia 6 aoe_archer"], upgrades=["dark_age"])
    ai.nb = lambda n: 0
    ai.future_nb = lambda n: 0
    ai.resources = [0, 180000, 200000, 0]
    farm = SimpleNamespace(
        is_a_building=True,
        is_producing=False,
        orders=[],
        auto_cultivate=1,
        current_production_mode="auto",
        auto_production=0,
        type_name="farm",
        expanded_is_a=(),
        production_cost=(0, 60000, 0, 0),
        take_order=lambda *a, **k: None,
    )
    ai.units = [farm]
    print("== recultivate scenario ==")
    print(" before_first_expensive_food_age:", ai._before_first_expensive_food_age())
    print(" saving_food_for_age:", ai._saving_food_for_age())
    print(" saving_phase_name:", ai._saving_phase_name())
    print(" unmet phases (no lookahead):", ai._plan_unmet_phase_names())
    print(" unmet phases (lookahead):", ai._plan_unmet_phase_names(lookahead=True))
    print(" plan_expensive_wood_reserve:", ai._plan_expensive_wood_reserve())
    print(" plan_expensive_wood_reserve(ignore_age_defer):",
          ai._plan_expensive_wood_reserve(ignore_age_defer=True))
    print(" next_plan_phase_building_wood_need:", ai._next_plan_phase_building_wood_need())
    print(" owned_trainer_wood_need:", ai._owned_trainer_wood_need())
    print(" _age_up_needs_food:", ai._age_up_needs_food())
    print(" would_spend_past_plan_building(60):",
          ai._would_spend_past_plan_building((0, 60000), ignore_age_defer=True))
    print(" should_keep_farms_producing:", ai._should_keep_farms_producing())
    print(" _can_afford_production_cost:", ai._can_afford_production_cost(farm))
    Computer._idle_resource_buildings_produce(ai)
    print(" farm.current_production_mode ->", farm.current_production_mode)


def scen_warehouse():
    print()
    print("== warehouse spend scenario ==")
    ai = bare_ai(
        plan=["get 6 peasant 2 militia 6 aoe_archer"],
        upgrades=["dark_age", "feudal_age"],
    )
    ai.nb = lambda n: 0
    ai.future_nb = lambda n: 0
    ai.resources = [0, 110000, 0]
    print(" reserve:", ai._plan_expensive_wood_reserve(ignore_age_defer=True))
    print(" blocked(mill 100):",
          ai._warehouse_spend_blocked_by_wood_reserve((0, 100000)))
    ai.resources = [0, 175000, 0]
    print(" wood=175 blocked(mill 100):",
          ai._warehouse_spend_blocked_by_wood_reserve((0, 100000)))
    ai.resources = [0, 161000, 0]
    print(" wood=161 blocked(mill 100):",
          ai._warehouse_spend_blocked_by_wood_reserve((0, 100000)))


scen_recultivate()
scen_warehouse()
