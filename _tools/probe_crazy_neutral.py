"""crazyMod: does the robot AI clear the neutral army at sq 1,2?

The invisible hatchery is at sq ``0,0``.  The only ground route there
crosses sq ``1,2``, where a neutral army of 120 units (20 catapults,
14000 damage per shot) sits.  If the AI never destroys that army, no
ground detector can ever reach the invisible base.

Prints, every 60s, the size of the neutral army and of the robot army.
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 15
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 3

from soundrts.worldunit import Soldier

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
players = list(world.players)
robot = next(
    c for c in players
    if isinstance(c, Computer) and getattr(c, "AI_type", None) == "intermediate"
    and c.faction == "robotique"
)
zerg = next(
    c for c in players
    if isinstance(c, Computer) and getattr(c, "AI_type", None) == "intermediate"
    and c.faction == "vermine"
)
neutral = [
    p for p in players
    if p is not robot and p is not zerg
]

next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if world.time < next_report:
        continue
    next_report += 60000
    neutral_units = []
    for p in neutral:
        neutral_units.extend(p.units)
    robot_army = [
        u for u in robot.units if isinstance(u, Soldier) and not u.is_a_building
    ]
    zerg_army = [
        u for u in zerg.units if isinstance(u, Soldier) and not u.is_a_building
    ]
    det = [
        u for u in robot.units
        if getattr(u, "is_a_detector", False) and not getattr(u, "is_a_building", False)
    ]
    print(f"t={world.time/1000:>6.0f}s neutral_army={len(neutral_units)} "
          f"robot_army={len(robot_army)} zerg_army={len(zerg_army)} "
          f"det={[(u.type_name, getattr(u.place, 'name', None)) for u in det]} "
          f"robot_gold={getattr(robot, 'gold', '?')} "
          f"zerg_hidden={[(u.type_name, u.hp) for u in zerg.units if u.is_a_building and u.type_name in ('couveuse','termitiere','pouponniere','laboratoire_larvaire')]}")
