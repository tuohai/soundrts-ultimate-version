"""Can the robot AI actually build capteur_mobile / drone in crazyMod?"""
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

for _ in range(int(15 * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if any(u.type_name == "modulateur_de_signal" for u in robot.units):
        print(f"t={world.time/1000:.0f}s modulateur_de_signal built")
        print("  resources:", robot.resources)
        print("  units:", [u.type_name for u in robot.units])
        ok = robot.get(3, "capteur_mobile")
        print(f"  get(3, 'capteur_mobile') -> {ok}")
        print("  resources after:", robot.resources)
        print("  equivalent of capteur_mobile:", robot.equivalent("capteur_mobile"))
        break
else:
    print("modulateur_de_signal never built")
    print("units:", [u.type_name for u in robot.units])
