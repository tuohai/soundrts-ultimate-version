"""crazyMod: can the robot AI actually train a capteur_mobile?"""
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 25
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
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
robot = next(c for c in comps if c.faction == "robotique")

cls = rules.unit_class("capteur_mobile")
print("capteur_mobile requirements:", cls.requirements)
print("robot has_all:", robot.has_all(cls.requirements))

next_report = 300000
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t < next_report:
        continue
    next_report += 300000
    types = {}
    for u in robot.units:
        types[u.type_name] = types.get(u.type_name, 0) + 1
    dets = robot._sweep_detector_units()
    print(f"t={t/1000:.0f}s det={len(dets)} types={types}")
    print(f"   has_all(modulateur_de_signal)={robot.has_all(['modulateur_de_signal'])} "
          f"has_all(calculateur)={robot.has_all(['calculateur'])} "
          f"has_all(ordinateur)={robot.has_all(['ordinateur'])}")
    host = None
    from soundrts.worldplayercomputer_sc_build import find_train_host
    host = find_train_host(robot, ["usine_robotique"], "capteur_mobile")
    print(f"   find_train_host -> {host}")
