"""Robot unit composition over time in crazyMod (which detectors get built?)."""
from __future__ import annotations

import collections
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
zerg = next(c for c in comps if c.faction == "vermine")

print("robot has modulateur_de_signal?",
      any(u.type_name == "modulateur_de_signal" for u in robot.units))
print("robot has extracteur_de_magnesite?",
      any(u.type_name == "extracteur_de_magnesite" for u in robot.units))
print()

next_report = 0
for _ in range(int(20 * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t < next_report:
        continue
    next_report += 180000
    c = collections.Counter(u.type_name for u in robot.units)
    dets = {k: v for k, v in c.items()
            if any(getattr(u, "is_a_detector", False)
                   for u in robot.units if u.type_name == k)}
    print(f"t={t/1000:>5.0f}s  total={len(robot.units)}  detectors={dets}")
    print(f"          types={dict(c.most_common(10))}")
    print(f"          zerg_alive={len(zerg.units)} "
          f"zerg_buildings={sum(1 for u in zerg.units if u.is_a_building)}")
