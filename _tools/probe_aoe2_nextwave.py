"""Debug why the dark-age next-wave makers list is empty on jl3."""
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
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

ai = Computer.__new__(Computer)
ai.world = type("W", (), {"turn": 0, "time": 0})()
ai.faction = "britons"
ai.upgrades = ["dark_age"]
ai.units = []
ai._plan = ["get 8 peasant", "get 4 militia 8 aoe_archer"]
ai._workers = []
ai._type_discovery_cache = None
ai._line_nb = 0
ai.nb = lambda n: 0
ai.future_nb = lambda n: 0
ai.resources = [0, to_int("215"), to_int("150"), 0]

print("current get line types:", list(ai._iter_current_get_line_types()))
print("lookahead(1) types     :", list(ai._iter_lookahead_get_line_types(extra_gets=1)))
print("lookahead(2) types     :", list(ai._iter_lookahead_get_line_types(extra_gets=2)))
print("before_first_exp       :", ai._before_first_expensive_food_age())
print("next_wave_makers       :", ai._iter_dark_age_next_wave_makers())
for name in ("militia", "aoe_archer"):
    print(f"--- {name}")
    print("   is_worker            =", ai._is_worker_type_name(name))
    print("   unmet phases (no mk) =", ai._unmet_phase_names_for_type(name, include_makers=False))
    print("   unmet phases (mk)    =", ai._unmet_phase_names_for_type(name, include_makers=True))
    print("   makers               =", rules.get_makers(name))
    print("   startable now        =", ai._token_startable_in_current_age(name))
    for maker in rules.get_makers(name) or ():
        mc = rules.unit_class(maker)
        print(f"     maker {maker}: reqs={getattr(mc, 'requirements', ())}")

print()
print("plan prod type names   :", ai._iter_plan_production_type_names())
print("pending makers         :", [getattr(m, "type_name", m) for m in ai._pending_production_makers(ignore_age_defer=True)])
print("startable prod bldg    :", ai._has_startable_plan_production_building())
print("first startable cost   :", ai._first_startable_unpaid_maker_cost())
