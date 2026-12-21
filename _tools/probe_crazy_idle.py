"""crazyMod: why is _idle_fighters empty?  Evaluate each filter clause.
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
    from soundrts.worldunit import Soldier
sys.argv = saved

config.mods = "crazyMod9beta10"
res.set_mods("crazyMod9beta10")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "crazyMod9beta10" / "multi" / "z5.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 6
SEED = int(sys.argv[2]) if len(sys.argv) else 42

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

next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t < next_report:
        continue
    next_report += 30000
    notes = robot._hidden_building_notes_alive()
    print(f"=== t={t/1000:.0f}s notes={len(notes)} idleF={len(list(robot._idle_fighters))} "
          f"enemyPresence={len(list(robot._enemy_presence))}")
    for u in robot.units:
        if not isinstance(u, Soldier):
            continue
        if getattr(u, "is_a_building", False):
            continue
        reasons = []
        if getattr(u, "is_inside", False):
            reasons.append("is_inside")
        if robot._is_livestock_unit(u):
            reasons.append("livestock")
        if (getattr(u, "airground_type", None) == "air"
                and getattr(u, "transport_capacity", 0) > 0):
            reasons.append("transport")
        if u.orders:
            if len(u.orders) != 1:
                reasons.append(f"norders={len(u.orders)}")
            else:
                o = u.orders[0]
                if o.keyword != "go":
                    reasons.append(f"kw={o.keyword}")
                elif o.target in robot._enemy_presence:
                    reasons.append("target_in_enemy_presence")
        else:
            reasons.append("IDLE(ok)")
        ok = not reasons
        print(f"    {u.type_name:<20} sq={getattr(u.place,'id',None):<4} "
              f"menace={getattr(u,'menace',0):<6} idleOK={ok} {reasons}")
