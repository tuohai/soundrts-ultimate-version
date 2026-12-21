"""crazyMod: probe the pathfinding options for the detector sweep.

Prints, for the z5 map:
* the ground path 2,0 -> 0,0 with avoid=False and avoid=True,
* the air path    2,0 -> 0,0,
* which squares are "dangerous" and which are "very dangerous",
* the mobile detector candidate list (types, plane, makers).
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
sys.argv = saved

config.mods = "crazyMod9beta10"
res.set_mods("crazyMod9beta10")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "crazyMod9beta10" / "multi" / "z5.txt"

world = World([], 3)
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
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
robot = next(c for c in comps if c.faction == "robotique")

grid = world.grid
print("grid names:", sorted(grid.keys(), key=str))

# Run a while so the neutral army shows up.
for _ in range(int(240 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()

for name, sq in sorted(grid.items(), key=lambda kv: str(kv[0])):
    if not isinstance(name, str):
        continue
    try:
        d = robot.square_is_dangerous(sq)
        vd = robot.is_very_dangerous(sq)
    except Exception as e:
        d, vd = f"ERR {e}", "ERR"
    print(f"  sq {name}: dangerous={d} very_dangerous={vd} menace={robot.enemy_menace(sq)}")


def show(plane, avoid):
    src = grid["2,0"]
    dst = grid["0,0"]
    try:
        path = src.shortest_path_to(dst, robot, plane=plane, places=True, avoid=avoid)
    except Exception as e:
        print(f"  {plane} avoid={avoid}: ERR {e}")
        return
    print(f"  {plane} avoid={avoid}: {[getattr(p, 'name', None) for p in (path or [])]}")


print("paths 2,0 -> 0,0:")
for plane in ("ground", "air"):
    for avoid in (False, True):
        show(plane, avoid)

print("mobile detector candidates:")
for name, makers in robot._mobile_detector_candidates():
    cls = rules.unit_class(name)
    print(f"  {name}: plane={rules.class_rules_attr(cls, 'airground_type', 'ground')} "
          f"hp={rules.class_rules_attr(cls, 'hp_max', '?')} makers={makers}")
