"""crazyMod: robot AI vs invisible Zerg hatchery — perception dump probe.

Dumps, over time, what the robot AI perceives of the Zerg player:
how many enemy buildings it sees, how many enemy units it sees, and how
many survival-providing buildings the Zerg still owns.

Usage: python _tools/probe_crazy_perception.py [minutes] [seed]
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
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
robot = next(c for c in comps if c.faction == "robotique")
zerg = next(c for c in comps if c.faction == "vermine")

print(f"{'t(s)':>7} {'zBld':>5} {'zUnit':>6} {'zSurv':>6} "
      f"{'rBld':>5} {'rUnit':>6} {'pres':>5} {'mem':>4} {'det':>4} {'sweep':>6}")
next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t < next_report:
        continue
    next_report += 60000  # every minute

    z_bld = sum(1 for u in zerg.units if getattr(u, "is_a_building", False))
    z_unit = sum(1 for u in zerg.units if not getattr(u, "is_a_building", False))
    z_surv = sum(1 for u in zerg.units if getattr(u, "provides_survival", False))
    r_bld = sum(
        1 for o in robot.perception
        if robot.is_an_enemy(o) and getattr(o, "is_a_building", False)
    )
    r_unit = sum(
        1 for o in robot.perception
        if robot.is_an_enemy(o) and not getattr(o, "is_a_building", False)
    )
    mem = sum(
        1 for o in robot.memory
        if robot.is_an_enemy(o) and getattr(o, "is_a_building", False)
    )
    det = len(robot._sweep_detector_units())
    print(
        f"{t/1000:>7.0f} {z_bld:>5} {z_unit:>6} {z_surv:>6} "
        f"{r_bld:>5} {r_unit:>6} {len(robot._enemy_presence):>5} "
        f"{mem:>4} {det:>4} {str(robot._sweeping_for_hidden_enemy()):>6}"
    )
