"""crazyMod: air-route threat vs unit menace (for the strike-group gate).

Prints the menace of every robot unit type and the enemy menace along
the air route (8 -> 5 -> 2) vs the ground route (8 -> 9 -> 6 -> 7 -> 4
-> 3 -> 2).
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

world = World([], 42)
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

print("=== unit menace ===")
for name in ("tireur_magnetique", "canon_magnetique", "tireur_laser",
             "canon_plasma", "drone", "vaisseau_laser", "capteur_mobile",
             "knight"):
    cls = rules.unit_class(name)
    if cls is None:
        print(f"  {name}: NO CLASS")
        continue
    print(f"  {name:18s} menace={getattr(cls, 'menace', None)} "
          f"hp_max={getattr(cls, 'hp_max', None)} "
          f"air={getattr(cls, 'airground_type', None)} "
          f"cost={getattr(cls, 'cost', None)}")

# Menace of a live instance (may be scaled).
for u in robot.units:
    if u.is_a_building:
        continue
    print(f"  LIVE {u.type_name}: menace={getattr(u,'menace',None)} hp={u.hp}")

# Build the map and find the square objects.
print("=== squares ===")
for p in world.squares:
    print(f"  sq '{getattr(p,'name',None)}' id={getattr(p,'id',None)}")

# Air route threat: use a fake air unit to compute the path.
from soundrts.worldunit import Soldier


class _FakeAir(Soldier):
    type_name = "vaisseau_laser"
    is_a_building = False
    speed = 1.0
    airground_type = "air"
    hp = 100
    hp_max = 100
    id = "fake_air"
    menace = 1
    mdg = 0
    rdg = 5
    is_inside = False
    presence = True
    orders = []
    player = robot
    world = world


print("=== path from robot base to enemy base ===")
target_place = None
for p in world.squares:
    if getattr(p, "name", None) == "0,0":
        target_place = p
fake = _FakeAir()
fake.place = robot.units[0].place if robot.units else None
try:
    path = robot._unit_path(fake, target_place, places=True)
    print(f"  air path: {[getattr(x,'name',None) for x in (path or [])]}")
except Exception as e:
    print(f"  air path failed: {e}")
