"""crazyMod: why does the robot never train a soldier? (seed 42)

The factories are idle, can_train is full, and the requirements are met.
Yet no unit was ever trained.  Drive the training path by hand and see
where it bails out.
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

from soundrts.definitions import rules

print(f"=== t={world.time/1000:.0f}s ===")
print(f"resources: {robot.resources}")

for name in ("tireur_magnetique", "canon_magnetique", "capteur_mobile", "drone"):
    cls = rules.unit_class(name)
    makers = rules.get_makers(name)
    print(f"\n--- {name} ---")
    print(f"  class={cls} makers={makers}")
    print(f"  requirements={getattr(cls, 'requirements', None)}")
    print(f"  has_all={robot.has_all(getattr(cls, 'requirements', ()) or ())}")
    print(f"  nb={robot.nb(name)} future={robot.future_nb(name)}")
    print(f"  missing_resources={robot.missing_resources(cls.cost)}")
    print(f"  potential={robot.potential(cls.cost)}")
    print(f"  population_cost={cls.population_cost}")
    print(f"  get_requirements -> ", end="")
    try:
        print(robot._get_requirements(cls))
    except Exception as e:
        print(f"ERR {e}")

print("\n=== manual train attempt ===")
from soundrts.worldplayercomputer_sc_build import find_train_host
cls = rules.unit_class("tireur_magnetique")
host = find_train_host(robot, ("usine_robotique",), "tireur_magnetique")
print(f"  find_train_host -> {host}")
print(f"  gather -> ", end="")
try:
    print(robot.gather(cls.cost, cls.population_cost))
except Exception as e:
    print(f"ERR {e}")
print(f"  robot.nb('geek') = {robot.nb('geek')}")
print(f"  robot.nb(Worker) = {robot.nb(rules.unit_class('geek'))}")
