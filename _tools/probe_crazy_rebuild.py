"""crazyMod: does the AI kill the REBUILT invisible hatchery?

Timeline on seed 42:
  t=630s  AI kills couveuse #1 (80000 -> dead)
  t=690s  zerg builds couveuse #2 (80000 hp)
  t=1050s detectors (capteur_mobile) dispatched, sweep_active=True

Question: does couveuse #2 ever die?

Note: the ground route to sq 2 goes through sq 7 (120 hostile units).
The air route 8->5->2 bypasses it.  ``drone`` = air + is_a_detector.
"""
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 40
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

prev_couveuse_ids = set()
deaths = []
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    ids = {u.id for u in zerg.units if u.type_name == "couveuse"}
    for gone in prev_couveuse_ids - ids:
        deaths.append((world.time, gone))
    prev_couveuse_ids = ids
    if world.time % 60000 < 60:
        c = [u for u in zerg.units if u.type_name == "couveuse"]
        dets = robot._sweep_detector_units()
        print(f"t={world.time/1000:.0f}s couveuse={[(u.id, u.hp) for u in c]} "
              f"detectors={Counter((u.type_name, getattr(u.place,'id',None)) for u in dets)} "
              f"notes={len(robot._hidden_building_notes_alive())} "
              f"strike={Counter(u.type_name for u in robot._hidden_enemy_strike_units())}")
print("\ncouveuse deaths:", [(round(t / 1000), i) for t, i in deaths])
