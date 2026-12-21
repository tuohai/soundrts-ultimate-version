"""crazyMod: can the robot army actually reach the hidden hatchery square?"""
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 20
SEED = int(sys.argv[2]) if len(sys.argv) else 42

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

checked = False
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if checked or t < 200000:
        continue
    checked = True
    notes = robot._hidden_building_notes_alive()
    if not notes:
        continue
    hp = notes[0].place
    print(f"hatchery square=({hp.x},{hp.y}) id={hp.id}")
    # Is the square reachable at all from the robot base?
    base = robot._home_base_places()
    print("home bases:", [(p.x, p.y) for p in base[:3]])
    for u in robot.units:
        if getattr(u, "is_a_building", False):
            continue
        if getattr(u, "speed", 0) <= 0:
            continue
        reach = robot._unit_can_reach(u, hp)
        path = robot._unit_path(u, hp, places=True)
        print(f"  {u.type_name:<20} at=({u.place.x},{u.place.y}) "
              f"ag={getattr(u,'airground_type','?')} reach={reach} "
              f"pathlen={len(path) if path else 0} "
              f"pathend={[(p.x, p.y) for p in path[-3:]] if path else None}")
