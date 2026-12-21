# -*- coding: utf-8 -*-
"""Probe phases, transports and plan-iteration robustness for both mods."""
import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from soundrts import config

from soundrts.lib.resource import res


def probe(mod):
    config.mods = mod
    res.set_mods(mod)
    res.load_rules_and_ai()
    from soundrts.definitions import rules

    print(f"===== {mod} =====")
    for name in rules.classnames():
        if rules.get(name, "class") == ["phase"]:
            cost = rules.get(name, "cost") or ()
            print(f"  phase {name:16s} cost={cost}")

    # transports
    transports = []
    for name in rules.classnames():
        c = rules.unit_class(name)
        if c is None:
            continue
        if getattr(c, "transport_capacity", 0):
            transports.append(
                (
                    name,
                    getattr(c, "airground_type", None),
                    rules.get(name, "class"),
                    getattr(c, "can_auto_explore", 0),
                )
            )
    print(f"  transports: {transports}")

    scouts = []
    for name in rules.classnames():
        c = rules.unit_class(name)
        if c is None:
            continue
        if getattr(c, "can_auto_explore", 0):
            scouts.append((name, rules.get(name, "class"), getattr(c, "speed", None)))
    print(f"  can_auto_explore units: {scouts}")

    # robustness of plan iteration on a bare Computer
    from soundrts.worldplayercomputer import Computer

    ai = Computer.__new__(Computer)
    ai.world = type("W", (), {"turn": 0, "time": 0})()
    ai.faction = "britons"
    ai.upgrades = list(("dark_age",))
    ai.units = []
    ai._plan = []
    ai._workers = []
    ai._type_discovery_cache = None
    ai._line_nb = 0
    try:
        print(f"  _before_first_expensive_food_age -> {ai._before_first_expensive_food_age()}")
    except Exception as e:
        print(f"  _before_first_expensive_food_age RAISED {type(e).__name__}: {e}")
    try:
        print(f"  _ruleset_has_expensive_food_age -> {ai._ruleset_has_expensive_food_age()}")
    except Exception as e:
        print(f"  _ruleset_has_expensive_food_age RAISED {type(e).__name__}: {e}")


probe("res")
probe("aoe2")
