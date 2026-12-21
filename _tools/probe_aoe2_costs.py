"""Print AoE2 unit/building costs and gather rates for the intermediate plan."""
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


def show(t):
    uc = rules.unit_class(t)
    if uc is None:
        print(f"{t:20s} MISSING")
        return
    cost = getattr(uc, "cost", ()) or ()
    cost = [c // 1000 for c in cost]
    reqs = getattr(uc, "requirements", ()) or ()
    gr = getattr(uc, "gather_rate", None)
    print(f"{t:20s} cost(g,w,f,s)={cost} reqs={list(reqs)} gather_rate={gr}")


print("=== units ===")
for t in (
    "militia",
    "spearman",
    "aoe_archer",
    "scout_cavalry",
    "aoe_knight",
    "longbowman",
    "throwing_axeman",
    "hussite_wagon",
    "battering_ram",
    "mangonel",
):
    show(t)

print()
print("=== buildings ===")
for t in (
    "barracks",
    "archery_range",
    "stables",
    "farm",
    "mill",
    "mining_camp",
    "house",
    "town_center",
):
    show(t)

print()
print("=== deposits ===")
for t in ("goldmine", "wood", "orchard", "stone_mine", "food_livestock"):
    uc = rules.unit_class(t)
    if uc is None:
        print(f"{t} MISSING")
        continue
    print(
        f"{t:20s} qty_max={getattr(uc, 'qty_max', None)} "
        f"gather_rate={getattr(uc, 'gather_rate', None)} "
        f"extraction_time={getattr(uc, 'extraction_time', None)}"
    )

print()
print("=== worker gather_rate ===")
for t in ("peasant", "frank_villager", "briton_villager"):
    uc = rules.unit_class(t)
    if uc is None:
        continue
    print(f"{t}: gather_rate={getattr(uc, 'gather_rate', None)}")

print()
print("=== plan (britons_intermediate) ===")
from soundrts.definitions import filter_ai_executable_plan, get_ai

for name in ("britons_intermediate", "franks_intermediate"):
    plan = filter_ai_executable_plan(get_ai(name))
    print(f"--- {name} ---")
    for i, line in enumerate(plan):
        print(f"  {i:2d} {line}")
