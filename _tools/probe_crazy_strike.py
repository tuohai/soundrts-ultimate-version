"""crazyMod: what does the robot AI's strike group look like, and can air
units (drone / vaisseau_laser) reach the hidden hatchery?

Facts established so far:
  * ground path 8 -> 2 is  8-9-6-7-4-3-2  (sq 7 = 120 hostile units)
  * air    path 8 -> 2 is  8-5-2          (flies over the wall)
  * ``drone``          = air + is_a_detector + is_invisible
  * ``vaisseau_laser`` = air + rdg 1.75 (a gunship) but transport_capacity 1,
                         so ``_idle_fighters`` EXCLUDES it.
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 12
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

next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if world.time < next_report:
        continue
    next_report += 60000
    idle = robot._idle_fighters
    all_combat = [
        u for u in robot.units
        if not getattr(u, "is_a_building", False)
        and (getattr(u, "mdg", 0) or getattr(u, "rdg", 0))
    ]
    air = [u for u in all_combat if getattr(u, "airground_type", None) == "air"]
    dets = robot._sweep_detector_units()
    notes = robot._hidden_building_notes_alive()
    print(f"t={world.time/1000:.0f}s "
          f"combat={Counter(u.type_name for u in all_combat)} "
          f"idle={Counter(u.type_name for u in idle)} "
          f"air={Counter(u.type_name for u in air)} "
          f"detectors={Counter(u.type_name for u in dets)} "
          f"hidden_notes={len(notes)} "
          f"sweep_active={getattr(robot,'_hidden_enemy_sweep_active',None)}")
    # who holds the hidden attack order
    holders = []
    for u in robot.units:
        o = u.orders[0] if u.orders else None
        if o is not None and getattr(o, "keyword", None) == "attack":
            tgt = getattr(o, "target", None)
            if notes and tgt is notes[0]:
                holders.append(u.type_name)
    print(f"      attack-order holders on hidden base: {Counter(holders)}")
