"""crazyMod: what units does the robotique AI actually have, and which of
them are eligible as attack-group members (_idle_fighters)?

The hidden-building attack path goes through ``_eventually_attack`` ->
``_idle_fighters``.  If that list is empty the AI does nothing at all.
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 8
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
    next_report += 60000
    idle = set(id(u) for u in robot._idle_fighters)
    by_type = {}
    for u in robot.units:
        if getattr(u, "is_a_building", False):
            continue
        by_type.setdefault(u.type_name, []).append(u)
    print(f"=== t={t/1000:.0f}s idle={len(idle)} notes={len(robot._hidden_building_notes_alive())}")
    for tn, us in sorted(by_type.items()):
        u = us[0]
        o = u.orders[0] if u.orders else None
        print(f"    {tn:<24} n={len(us):<3} soldier={isinstance(u, Soldier)} "
              f"mdg={getattr(u,'mdg',0):<6} rdg={getattr(u,'rdg',0):<6} "
              f"speed={getattr(u,'speed',0):<5} menace={getattr(u,'menace',0):<6} "
              f"ag={getattr(u,'airground_type',None):<7} "
              f"ord={getattr(o,'keyword',None)}")
