# -*- coding: utf-8 -*-
"""Print the wood-reserve breakdown for the failing test fixtures.

Run in both the HEAD worktree and the working tree to see which term
changed.
"""
from __future__ import annotations

import logging
import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import rules
    from soundrts.lib.nofloat import to_int
    from soundrts.lib.resource import res
    from soundrts.worldplayercomputer import Computer
sys.argv = saved

logging.disable(logging.WARNING)


def bare_ai(**kwargs):
    ai = Computer.__new__(Computer)
    ai.world = type("W", (), {"turn": 0, "time": 0})()
    ai.faction = kwargs.get("faction", None)
    ai.upgrades = list(kwargs.get("upgrades", ()))
    ai.units = list(kwargs.get("units", ()))
    ai._plan = list(kwargs.get("plan", ()))
    ai._workers = []
    ai._type_discovery_cache = None
    ai._line_nb = kwargs.get("line_nb", 0)
    return ai


def show(tag, ai):
    def g(name, fn):
        try:
            return fn()
        except Exception as e:
            return f"ERR({type(e).__name__}: {e})"

    print(f"--- {tag} ---")
    print("  plan_wood_building_cost      =", g("", lambda: ai._plan_wood_building_cost(ignore_age_defer=True)))
    print("  later_age_startable_prod_wood =", g("", lambda: ai._later_age_startable_production_wood()))
    print("  owned_trainer_wood_need       =", g("", lambda: ai._owned_trainer_wood_need()))
    print("  next_plan_phase_building_wood =", g("", lambda: ai._next_plan_phase_building_wood_need()))
    print("  farm_recultivate_wood         =", g("", lambda: ai._farm_recultivate_wood()))
    print("  food_building_wood_need       =", g("", lambda: ai._food_building_wood_need()))
    print("  food_provider_chain_wood      =", g("", lambda: ai._food_provider_chain_wood()))
    print("  plan_expensive_wood_reserve   =", g("", lambda: ai._plan_expensive_wood_reserve(ignore_age_defer=True)))
    print("  plan_production_type_names    =", g("", lambda: ai._iter_plan_production_type_names()))
    print("  startable_later_get_line      =", g("", lambda: list(ai._iter_startable_later_get_line_types())))


# --- res fixture (test_res_feudal_does_not_block_footman_get) ---
config.mods = ""
res.set_mods("")
res.load_rules_and_ai()
ai = bare_ai(plan=["get 3 peasant 1 footman"], faction="human_faction")
ai.nb = lambda n: 0
ai.future_nb = lambda n: 0
ai.resources = [to_int("6"), to_int("8"), 0]
show("res: get 3 peasant 1 footman", ai)

# --- aoe2 castle fixture (test_recultivate_not_blocked_by_unbuilt_workshop) ---
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()
from types import SimpleNamespace

ai = bare_ai(plan=["get 12 peasant 8 aoe_knight"], upgrades=["dark_age", "feudal_age"])
_own = {"archery_range", "stables", "blacksmith", "barracks"}
ai.nb = lambda n: 1 if n in _own else 0
ai.future_nb = lambda n: 1 if n in _own else 0
sq = SimpleNamespace(x=0, y=0)
ai.units = [
    SimpleNamespace(type_name="archery_range", expanded_is_a=("archery_range", "building"), place=sq),
    SimpleNamespace(type_name="stables", expanded_is_a=("stables", "building"), place=sq),
]
ai._workers = [object()] * 10
ai.resources = [to_int("200"), to_int("40"), to_int("600"), 0]
show("aoe2: castle wave get 12 peasant 8 aoe_knight", ai)
