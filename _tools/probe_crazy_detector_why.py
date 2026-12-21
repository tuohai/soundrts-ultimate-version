"""Why does _sweep_detector_units() return nothing in crazyMod?"""
from __future__ import annotations

import os
import sys
import traceback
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

for step in range(int(15 * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()

    raw = [u for u in robot.units if getattr(u, "is_a_detector", False)]
    if raw:
        print(f"t={world.time/1000:.0f}s  robot.units={len(robot.units)}")
        print(f"  len(robot._detector_units)      = "
              f"{len(getattr(robot, '_detector_units', []) or [])}")
        print(f"  len(robot._sweep_detector_units)= "
              f"{len(robot._sweep_detector_units())}")
        print("  raw detectors:")
        for u in raw:
            print(f"    type={u.type_name!r} speed={getattr(u,'speed',None)!r} "
                  f"ag={getattr(u,'airground_type',None)!r} "
                  f"inside={getattr(u,'is_inside',None)!r} "
                  f"hp={getattr(u,'hp',None)!r} place={getattr(u,'place',None)!r}")
        print("  re-running _update_effect_users_and_workers:")
        try:
            robot._update_effect_users_and_workers()
            print(f"    ok, len(_detector_units)={len(robot._detector_units)}")
        except Exception:
            traceback.print_exc()
        break
else:
    print("no detector found in 15 min")
