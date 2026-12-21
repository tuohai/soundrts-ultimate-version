"""crazyMod: which ai.txt line is the robot AI stuck on? (seed 42)"""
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

INVISIBLE = ("couveuse", "pouponniere", "termitiere", "laboratoire_larvaire",
             "fertiliseur_transgenetique")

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

line_hist = Counter()
first_detect = None
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    line_hist[robot._line_nb] += 1
    inv = [u for u in zerg.units if u.is_a_building and u.type_name in INVISIBLE]
    if inv and any(h in robot.detected_units for h in inv):
        if first_detect is None:
            first_detect = t
    if first_detect is not None and not inv:
        break

print(f"=== end of run t={world.time/1000:.0f}s ===")
print(f"robot AI_type={robot.AI_type} faction={robot.faction}")
print(f"plan length={len(robot._plan)} line_nb={robot._line_nb}")
print(f"current plan line: {robot._plan[robot._line_nb] if robot._line_nb < len(robot._plan) else 'OOB'}")
print("--- most visited lines ---")
for ln, n in line_hist.most_common(12):
    txt = robot._plan[ln] if ln < len(robot._plan) else "OOB"
    print(f"  line {ln} x{n}: {txt}")
print("--- robot unit counts ---")
print(f"  {Counter(u.type_name for u in robot.units)}")
print(f"  resources={robot.resources}")
print(f"  population {robot.used_population}/{robot.available_population}")
for name in ("tireur_magnetique", "canon_magnetique", "tireur_laser", "canon_plasma",
             "drone", "vaisseau_laser", "capteur_mobile", "geek",
             "usine_robotique", "garage", "calculateur", "ordinateur",
             "modulateur_de_signal", "tour_radar"):
    try:
        print(f"  {name}: nb={robot.nb(name)} future={robot.future_nb(name)}")
    except Exception as e:
        print(f"  {name}: ERR {e}")
