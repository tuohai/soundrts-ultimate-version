"""crazyMod: why are the robot's workers stuck? (seed 42)

The robot has 7 ``usine_robotique`` with future==nb (never finished) and
zero combat units.  Inspect the workers' orders, the building sites, and
whether the factories could ever train.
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

for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()

print(f"=== t={world.time/1000:.0f}s ===")
print(f"units: {Counter(u.type_name for u in robot.units)}")
print(f"resources: {robot.resources}")
print(f"population {robot.used_population}/{robot.available_population}")

print("--- building sites ---")
for s in getattr(robot, "_building_sites", ()) or ():
    print(f"  {s.type_name} hp={s.hp}/{getattr(s,'hp_max','?')} "
          f"place={getattr(s.place,'id',None)} "
          f"orders={[getattr(o,'keyword',None) for o in getattr(s,'orders',()) or ()]}")

print("--- workers ---")
from soundrts.worldunit import Worker
for w in robot.units:
    if not isinstance(w, Worker):
        continue
    orders = getattr(w, "orders", ()) or ()
    print(f"  {w.type_name} place={getattr(w.place,'id',None)} "
          f"orders={[(getattr(o,'keyword',None), getattr(getattr(o,'type',None),'__name__',None)) for o in orders]}")

from soundrts.world_build_rules import effective_can_train
print("--- factories (can they train?) ---")
from soundrts.worldplayercomputer_sc_build import effective_can_train
for u in robot.units:
    if u.type_name != "usine_robotique":
        continue
    from soundrts.world_build_rules import building_can_operate
    print(f"  usine_robotique place={getattr(u.place,'id',None)} "
          f"hp={u.hp} orders={[getattr(o,'keyword',None) for o in getattr(u,'orders',()) or ()]} "
          f"operate={building_can_operate(u)} "
          f"can_train={effective_can_train(u)}")

print("--- requirements satisfied? ---")
from soundrts.worldrequirements import requirements_satisfied
for name in ("tireur_magnetique", "canon_magnetique", "capteur_mobile", "drone",
             "vaisseau_laser", "usine_robotique", "extracteur_de_magnesite"):
    cls = res.unit_class(name) if hasattr(res, "unit_class") else None
    try:
        from soundrts import rules
        cls = rules.unit_class(name)
    except Exception:
        pass
    if cls is None:
        print(f"  {name}: NO CLASS")
        continue
    reqs = tuple(getattr(cls, "requirements", ()) or ())
    print(f"  {name}: reqs={reqs} "
          f"satisfied={requirements_satisfied(robot, reqs)} "
          f"has_all={robot.has_all(reqs)} "
          f"cost={getattr(cls,'cost',None)} "
          f"pop={getattr(cls,'population_cost',None)}")
