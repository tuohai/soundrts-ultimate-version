"""jl3: where does the food go?

Tracks the food balance of one AI: income vs expenditure, and how many
villagers were trained (a villager costs 50 food in AoE2).

Usage: python _tools/probe_jl3_foodbalance.py [minutes] [faction]
"""
from __future__ import annotations

import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
    from soundrts.lib.nofloat import PRECISION as P
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer
    from soundrts.worldunit import Worker
sys.argv = saved

config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 16
WATCH = sys.argv[2] if len(sys.argv) > 2 else "britons"

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * P)
world._build_map()

clients = []
for i, fac in enumerate(["britons", "franks", "chinese", "mongols"], start=1):
    c = DummyClient("intermediate")
    c.faction = fac
    c.alliance = str(i)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
target = next(c for c in comps if c.faction == WATCH)

prev_villagers = 0
last = -1
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    minute = int(world.time / 60000)
    if minute == last:
        continue
    last = minute
    vils = sum(1 for u in target.units if isinstance(u, Worker))
    new_vils = vils - prev_villagers
    prev_villagers = vils
    spent = new_vils * 50
    print(
        f"t={minute:3d}m {target.faction:9s} food={target.resources[2]//P:4d} "
        f"vils={vils:2d} (+{new_vils}) vilspend={spent:3d} "
        f"workers={len(target._workers):2d} "
        f"farms={target.nb('farm')} "
        f"holding={target._should_hold_extra_workers(vils, 'peasant')} "
        f"saving={target._saving_food_for_age()} "
        f"plan_line={target._plan[target._line_nb]!r}"
    )
