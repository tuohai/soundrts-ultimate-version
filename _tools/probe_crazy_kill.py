"""crazyMod: trace the detection + kill of the invisible base.

Prints, every 30s:
* the hidden buildings the AI knows about (``_hidden_building_notes_alive``),
* the detector squadron,
* the robot army size and its composition (air vs ground),
* whether the neutral army at sq 1,2 is still alive.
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 25
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 7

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
neutral = [p for p in players if p is not robot and p is not zerg]

next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if world.time < next_report:
        continue
    next_report += 30000
    neutral_units = []
    for p in neutral:
        neutral_units.extend(p.units)
    robot_army = [
        u for u in robot.units if isinstance(u, Soldier) and not u.is_a_building
    ]
    air = [u for u in robot_army if getattr(u, "airground_type", "ground") == "air"]
    notes = robot._hidden_building_notes_alive()
    sus = robot._hidden_base_suspect_places()
    det = [
        u for u in robot.units
        if getattr(u, "is_a_detector", False) and not getattr(u, "is_a_building", False)
    ]
    hidden = [
        (u.type_name, u.hp) for u in zerg.units
        if u.is_a_building and u.type_name in
        ("couveuse", "termitiere", "pouponniere", "laboratoire_larvaire")
    ]
    print(f"t={world.time/1000:>6.0f}s neutral={len(neutral_units)} "
          f"army={len(robot_army)}(air {len(air)}) "
          f"notes={[(n.type_name, getattr(n.place, 'name', None), n.hp) for n in notes]} "
          f"sus={[getattr(s, 'name', None) for s in sus]} "
          f"det={[(u.type_name, getattr(u.place, 'name', None)) for u in det]} "
          f"hidden={hidden}")
