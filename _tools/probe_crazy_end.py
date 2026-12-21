"""crazyMod: does the robot AI finish off the invisible Zerg hatchery?

Reports the surviving Zerg units and the world's victory state over time.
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 25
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

next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t < next_report:
        continue
    next_report += 120000
    z_units = [u for u in zerg.units if not u.is_a_building]
    z_blds = [u for u in zerg.units if u.is_a_building]
    print(f"t={t/1000:>5.0f}s zerg_units={len(z_units)} zerg_blds={len(z_blds)} "
          f"robot={len(robot.units)} "
          f"zerg_types={[u.type_name for u in z_units[:6]]} "
          f"bld_types={[u.type_name for u in z_blds[:6]]}")
    if not zerg.units:
        print(">>> ZERG ELIMINATED at", t / 1000, "s")
        break
else:
    print(">>> match did NOT end within", MINUTES, "min")
    print("survivors:", [(u.type_name, u.hp) for u in zerg.units])
