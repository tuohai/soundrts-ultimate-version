# -*- coding: utf-8 -*-
"""jl1 诊断2：中级 AI 何时点封建，点了没有，为什么。"""
from pathlib import Path
import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from soundrts import config

config.mods = "aoe2"

from soundrts.lib.resource import res

res.set_mods("aoe2")
res.load_rules_and_ai()

from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
from soundrts.lib.nofloat import PRECISION
from soundrts.world import World
from soundrts.worldclient import DummyClient
from soundrts.worldplayercomputer import Computer

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl1.txt"

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * PRECISION)
world._build_map()

p1 = DummyClient("intermediate")
p1.faction = "britons"
p1.alliance = "1"
p2 = DummyClient("intermediate")
p2.faction = "franks"
p2.alliance = "2"
world.populate_map([p1, p2], random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

done = {c.faction: None for c in comps}
LIMIT = 20 * 60 * 1000
ticks = int(LIMIT / VIRTUAL_TIME_INTERVAL)
for i in range(ticks):
    world.update()
    t = world.time
    for c in comps:
        if done[c.faction] is not None:
            continue
        if "feudal_age" in c.upgrades:
            done[c.faction] = t
            print(f"### {c.faction} FEUDAL at {t/1000:.1f}s")
    if all(v is not None for v in done.values()):
        break

print()
for c in comps:
    phases = c._plan_unmet_phase_names(lookahead=True)
    pc = rules.unit_class(phases[0]) if phases else None
    cost = getattr(pc, "cost", None) or () if pc else ()
    print(f"--- {c.faction} ---")
    print("  upgrades:", list(c.upgrades))
    print("  res:", [r // PRECISION for r in c.resources])
    print("  unmet phases:", phases, "food cost of first:", cost[2] if len(cost) > 2 else 0)
    print("  saving_food_for_age:", c._saving_food_for_age())
    print("  saving_for_first_expensive_age:", c._saving_for_first_expensive_age())
    print("  before_first_expensive_food_age:", c._before_first_expensive_food_age())
    print("  low thr food:", c._resource_low_threshold(2) // PRECISION)
    print("  potential food:", c.potential(cost) // PRECISION if cost else "?")
    print("  missing_resources:", c.missing_resources(cost) if cost else "?")
    print("  should_click_plan_phase:", c._should_click_plan_phase())
    # which buildings can advance
    for u in c.units:
        ca = list(getattr(u, "can_advance", ()) or ())
        if ca:
            print(f"    {u.type_name} can_advance={ca} orders={len(u.orders or [])}")
    print("  farms:", sum(1 for u in c.units if u.type_name in ("farm", "pasture")))
    print("  workers on farms:", sum(
        1 for w in c._workers
        for o in (getattr(w, "orders", None) or [])
        if getattr(getattr(o, "keyword", None), "__str__", lambda: "")() == "gather"
    ))
    print("  town centers:", sum(1 for u in c.units if "town_center" in u.type_name))
