"""crazyMod: why is the parked detector not keeping the hidden building revealed?"""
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

INVISIBLE = ("couveuse", "pouponniere", "termitiere", "laboratoire_larvaire",
             "fertiliseur_transgenetique")


def invis_buildings():
    return [u for u in zerg.units
            if u.is_a_building and u.type_name in INVISIBLE]


print(f"{'t(s)':>6} {'soldiers':>8} {'idleF':>6} {'parked':>10} "
      f"{'pDist':>6} {'bDist':>6} {'detRng':>6} {'isDet':>6} {'perc':>5} "
      f"{'notePlace':>10} {'parkPlace':>10}")

next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t < next_report:
        continue
    next_report += 30000
    notes = robot._hidden_building_notes_alive()
    parked = getattr(robot, "_hidden_building_parked", None)
    soldiers = [u for u in robot.units if getattr(u, "is_a_building", False) is False]
    pdist = bdist = None
    npp = ppp = None
    if notes:
        b = notes[0]
        bp = b.place
        npp = f"{bp.x},{bp.y}"
        if parked is not None and parked.place is not None:
            ppp = f"{parked.place.x},{parked.place.y}"
            pdist = int(((parked.place.x - bp.x) ** 2 + (parked.place.y - bp.y) ** 2) ** 0.5)
    bdist = getattr(robot, "detection_range", None)
    perc = len([x for x in invis_buildings() if x in robot.perception])
    print(f"{t/1000:>6.0f} {len(soldiers):>8} {len(robot._idle_fighters):>6} "
          f"{str(getattr(parked, 'type_name', None)):>10} "
          f"{str(pdist):>6} {str(bdist):>6} "
          f"{str(getattr(parked, 'is_a_detector', None)):>6} "
          f"{perc:>5} {str(npp):>10} {str(ppp):>10}")
