"""Introspect AoE2 unit makers and get-line semantics."""
from __future__ import annotations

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
    from soundrts.lib.resource import res
sys.argv = saved

config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

for t in (
    "militia",
    "spearman",
    "aoe_archer",
    "scout_cavalry",
    "aoe_knight",
    "barracks",
    "briton_barracks",
    "frank_barracks",
    "town_center",
    "archery_range",
    "stables",
    "peasant",
    "farm",
):
    uc = rules.unit_class(t)
    if uc is None:
        print(f"{t}: MISSING")
        continue
    cost = getattr(uc, "cost", ()) or ()
    reqs = getattr(uc, "requirements", ()) or ()
    makers = rules.get_makers(t)
    print(f"{t}:")
    print(f"    cost={cost} reqs={reqs}")
    print(f"    makers={makers}")
    print(f"    population_cost={getattr(uc, 'population_cost', None)}")
    for m in makers or ():
        mc = rules.unit_class(m)
        if mc is None:
            continue
        trainables = rules.class_can_train(mc)
        if isinstance(trainables, dict):
            trainables = trainables.keys()
        print(
            f"      maker {m}: cost={getattr(mc, 'cost', ())} "
            f"reqs={getattr(mc, 'requirements', ())} "
            f"trains_militia={'militia' in (trainables or ())}"
        )

print()
print("=== phase costs ===")
for p in ("dark_age", "feudal_age", "castle_age", "imperial_age"):
    pc = rules.unit_class(p)
    if pc is None:
        print(f"{p}: MISSING")
        continue
    print(f"{p}: cost={getattr(pc, 'cost', ())} reqs={getattr(pc, 'requirements', ())}")

print()
print("=== get-line semantics ===")
from soundrts.lib.ai_plan import parse_get_pairs

for line in (
    "get 8 peasant",
    "get 4 militia 8 aoe_archer",
    "get 6 peasant 4 aoe_archer 2 militia",
):
    print(f"{line!r} -> {parse_get_pairs(line.split()[1:])}")
