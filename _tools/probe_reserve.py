# -*- coding: utf-8 -*-
"""Probe the wood-reserve breakdown for the failing dark-age-eco fixtures."""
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

sys.argv = saved

config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()
logging.disable(logging.WARNING)

sys.path.insert(0, str(ROOT / "soundrts" / "tests"))
from test_ai_aoe2_dark_age_eco import (  # noqa: E402
    _bare_ai,
    _on_castle_wave_ai,
)

ai = _on_castle_wave_ai()
ai.resources = [to_int("200"), to_int("40"), to_int("600"), 0]
print("=== _on_castle_wave_ai (expect reserve == 0) ===")
print("plan_wood_building_cost     ", ai._plan_wood_building_cost(ignore_age_defer=True))
print("later_age_startable_prod_wood", ai._later_age_startable_production_wood())
print("owned_trainer_wood_need     ", ai._owned_trainer_wood_need())
print("next_plan_phase_bldg_wood   ", ai._next_plan_phase_building_wood_need())
print("farm_recultivate_wood       ", ai._farm_recultivate_wood())
print("food_building_wood_need     ", ai._food_building_wood_need())
print("food_provider_chain_wood    ", ai._food_provider_chain_wood())
print("plan_needs_food             ", ai._plan_needs_food())
print("RESERVE                     ", ai._plan_expensive_wood_reserve(ignore_age_defer=True))
print("  expected 0")

print()
print("=== chinese watchdog (expect reserve >= 200) ===")
from test_ai_aoe2_dark_age_eco import _chinese_watchdog_after_castle_ai  # noqa: E402

try:
    ai2 = _chinese_watchdog_after_castle_ai()
except StopIteration as exc:
    print("locator StopIteration:", exc)
    ai2 = None

if ai2 is not None:
    print("later_age_startable_prod_wood", ai2._later_age_startable_production_wood())
    print("RESERVE                     ", ai2._plan_expensive_wood_reserve(ignore_age_defer=True))
    print("  expected >= 200")

print()
print("=== res fixture (expect reserve == 0) ===")
config.mods = ""
res.set_mods("")
res.load_rules_and_ai()

from test_ai_res_jl1_barracks import _bare_ai as _res_bare_ai  # noqa: E402

ai3 = _res_bare_ai(plan=["get 3 peasant 1 footman"], faction="human_faction")
ai3.nb = lambda n: 0
ai3.future_nb = lambda n: 0
ai3.resources = [to_int("6"), to_int("8"), 0]
print("units                       ", ai3.units)
print("plan_wood_building_cost     ", ai3._plan_wood_building_cost(ignore_age_defer=True))
print("farm_recultivate_wood       ", ai3._farm_recultivate_wood())
print("food_building_wood_need     ", ai3._food_building_wood_need())
print("plan_needs_food             ", ai3._plan_needs_food())
print("RESERVE                     ", ai3._plan_expensive_wood_reserve())
print("  expected 0")
