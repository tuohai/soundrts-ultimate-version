"""crazyMod: deposits, workers and the gold starvation (seed 42)"""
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 30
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
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
robot = next(c for c in comps if c.faction == "robotique")
zerg = next(c for c in comps if c.faction == "vermine")

next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if world.time < next_report:
        continue
    next_report += 120000
    # deposits alive on the map
    deps = []
    for p in world.players:
        for u in getattr(p, "units", ()) or ():
            if getattr(u, "is_a_building", False):
                continue
            if "deposit" not in (getattr(u, "expanded_is_a", ()) or ()):
                continue
            deps.append((getattr(p, "faction", "?"), u.type_name,
                         getattr(u.place, "id", None), getattr(u, "qty", None),
                         getattr(u, "resource_type", None)))
    wcnt = Counter()
    for w in getattr(robot, "_workers", ()) or ():
        for o in getattr(w, "orders", ()) or ():
            wcnt[getattr(o, "keyword", None)] += 1
    print(f"t={world.time/1000:>5.0f}s res={robot.resources} "
          f"workers={len(getattr(robot,'_workers',()) or ())} orders={dict(wcnt)} "
          f"deposits={deps}")

print("=== final ===")
print(f"resources={robot.resources}")
print("--- robot worker details (first 5) ---")
from soundrts.worldunit import Worker
n = 0
for w in robot.units:
    if not isinstance(w, Worker):
        continue
    n += 1
    if n > 5:
        break
    print(f"  {w.type_name} place={getattr(w.place,'id',None)} "
          f"cargo={getattr(w,'cargo',None)} "
          f"orders={[(getattr(o,'keyword',None), getattr(getattr(o,'target',None),'id',None)) for o in getattr(w,'orders',()) or ()]}")
print("--- robot gathering helpers ---")
print(f"  _gathered_deposits={getattr(robot,'_gathered_deposits',None)}")
print(f"  _known_deposits={getattr(robot,'_known_deposits',None)}")
