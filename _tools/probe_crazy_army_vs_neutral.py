"""crazyMod: robot live-army vs neutral army vs gold (seed 42)

Needed to design the right "don't spend gold on towers while the army is
being wiped" gate.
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

from soundrts.worldunit import Soldier
from soundrts.worldresource import Deposit


def live_army(p):
    return [u for u in getattr(p, "units", ()) or ()
            if isinstance(u, Soldier) and not u.is_a_building]


next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if world.time < next_report:
        continue
    next_report += 120000
    ra = live_army(robot)
    za = live_army(zerg)
    others = [(getattr(p, "faction", "?"), getattr(p, "neutral", None),
                len(live_army(p)), len(getattr(p, "units", ()) or ()))
               for p in world.players if p is not robot and p is not zerg]
    deps = []
    for sq in world.grid.values():
        for o in getattr(sq, "objects", None) or ():
            if isinstance(o, Deposit):
                deps.append((getattr(sq, "name", None), o.type_name, o.qty))
    # where is the robot army?
    places = Counter(getattr(u.place, "name", None) for u in ra)
    print(f"t={world.time/1000:>5.0f}s gold={robot.resources[0]:>8} "
          f"rob_army={len(ra):>3} {dict(Counter(u.type_name for u in ra))} "
          f"at={dict(places)}")
    print(f"          zerg_army={len(za)} others={others} deps={deps}")
    print(f"          line={robot._line_nb} '{robot._plan[robot._line_nb]}'")
