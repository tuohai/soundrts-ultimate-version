"""crazyMod: can AIR units reach the hidden hatchery square directly?

The ground path from the robot base (sq 8) to the zerg base (sq 2) is
8 -> 9 -> 6 -> 7 -> 4 -> 3 -> 2, and sq 7 holds a 120-unit hostile
``computer_only`` army.  Air units fly straight over it.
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

world = World([], SEED := 42)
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

by_id = {sq.id: sq for sq in world.squares}
sq8, sq2 = by_id["8"], by_id["2"]

for plane in ("ground", "air"):
    path = sq8.shortest_path_to(sq2, robot, plane=plane, places=True)
    dist = sq8.shortest_path_distance_to(sq2, robot, plane=plane)
    print(f"plane={plane}: n_places={len(path) if path else 0} dist={dist}")
    if path:
        print("   route:", " -> ".join(str(getattr(p, "id", p)) for p in path))

# Which robot units are air and can reach?
print("\n--- robot units able to reach sq2 ---")
for u in robot.units:
    if getattr(u, "is_a_building", False):
        continue
    plane = getattr(u, "airground_type", "ground")
    ok = robot._unit_can_reach(u, sq2)
    if ok:
        print(f"   {u.type_name} plane={plane} can_reach=True")
