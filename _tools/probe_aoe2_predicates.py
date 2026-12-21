"""Print the AI decision predicates for the jl3 dark-age situation."""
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
    from soundrts.lib.nofloat import to_int
    from soundrts.lib.resource import res
    from soundrts.worldplayercomputer import Computer
sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()


def bare(plan, upgrades=("dark_age",), faction="britons", line_nb=0):
    ai = Computer.__new__(Computer)
    ai.world = type("W", (), {"turn": 0, "time": 0})()
    ai.faction = faction
    ai.upgrades = list(upgrades)
    ai.units = []
    ai._plan = list(plan)
    ai._workers = []
    ai._type_discovery_cache = None
    ai._line_nb = line_nb
    ai.nb = lambda n: 0
    ai.future_nb = lambda n: 0
    ai.resources = [0, to_int("215"), to_int("150"), 0]
    return ai


def show(label, ai):
    print(f"--- {label}")
    print("   plan                =", ai._plan)
    print("   current types       =", ai._iter_current_get_line_types())
    print("   lookahead types     =", ai._iter_lookahead_get_line_types(extra_gets=2))
    print("   next_wave_makers    =", ai._iter_dark_age_next_wave_makers())
    print("   unmet phases        =", ai._plan_unmet_phase_names())
    print("   unmet phases (la)   =", ai._plan_unmet_phase_names(lookahead=True))
    print("   saving_food         =", ai._saving_food_for_age())
    print("   before_first_exp    =", ai._before_first_expensive_food_age())
    print("   age_up_needs_food   =", ai._age_up_needs_food())
    print("   saving_for_first    =", ai._saving_for_first_expensive_age())
    print("   pending makers      =", [getattr(m, "type_name", m) for m in ai._pending_production_makers(ignore_age_defer=True)])
    print("   next prod cost      =", ai._plan_next_production_building_cost(ignore_age_defer=True))
    print("   expensive reserve   =", ai._plan_expensive_wood_reserve(ignore_age_defer=True))
    print("   later_age_prod_wood =", ai._later_age_startable_production_wood())
    print("   trainer wood need   =", ai._owned_trainer_wood_need())
    print("   unlock wood need    =", ai._next_plan_phase_building_wood_need())
    print("   farm target count   =", ai._target_resource_building_count(2))
    print("   keep_lumberjacks    =", ai._keep_lumberjacks())
    print("   wood below pending  =", ai._wood_below_pending_building())
    print("   hold extra workers  =", ai._should_hold_extra_workers(8, "peasant"))
    print("   defer peasant       =", ai._defer_plan_get_token("peasant", saving_for_feudal=ai._saving_food_for_age()))
    print("   spend past plan(60) =", ai._would_spend_past_plan_building((0, to_int("60"), 0, 0), ignore_age_defer=True))
    print("   food low threshold  =", ai._resource_low_threshold(2))
    print("   farm engine wood    =", ai._farm_engine_wood_need())
    print("   need farm wood      =", ai._need_farm_engine_wood())


show("jl3 britons line 7 (get 8 peasant)", bare(["get 8 peasant", "get 4 militia 8 aoe_archer"]))
show("test fixture: get 6 peasant 2 militia 6 aoe_archer", bare(["get 6 peasant 2 militia 6 aoe_archer"]))
show("test fixture: get 4 militia 8 aoe_archer", bare(["get 4 militia 8 aoe_archer"]))
