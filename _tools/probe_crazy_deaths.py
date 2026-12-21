"""crazyMod: where does the robot's strike force die?"""
from __future__ import annotations

import os
import sys
import warnings
from collections import Counter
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
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL
    from soundrts.lib.nofloat import PRECISION as P
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer
sys.argv = saved

config.mods = "crazyMod9beta10"
res.set_mods("crazyMod9beta10")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "crazyMod9beta10" / "multi" / "z5.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 25
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 42

world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * P)
world._build_map()
clients = []
for i, fac in enumerate(["vermine", "robotique"], start=1):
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
robot = next(c for c in comps if c.faction == "robotique")
zerg = next(c for c in comps if c.faction == "vermine")

from soundrts.worldunit import Soldier

deaths = Counter()
alive_before = {}


def sq_name(place):
    return getattr(place, "name", None) or "?"


def snap():
    return {id(u): u for u in robot.units
            if isinstance(u, Soldier) and not u.is_a_building}


prev = snap()
prev_pos = {k: (u.x, u.y) for k, u in prev.items()}
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    cur = snap()
    for k, u in prev.items():
        if k not in cur:
            px, py = prev_pos.get(k, (0, 0))
            deaths[(u.type_name, f"x={px//12000},y={py//12000}")] += 1
    prev = cur
    prev_pos = {k: (u.x, u.y) for k, u in cur.items()}

print("robot combat deaths by (type, square):")
for k, v in deaths.most_common():
    print(f"  {k}: {v}")
print("total:", sum(deaths.values()))
