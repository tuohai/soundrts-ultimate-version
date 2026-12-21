"""crazyMod: why are the 2 permanent attackers stuck at squares 6/9?

They hold the handle-bound attack order on the couveuse but never leave.
Check: is the attack order complete/impossible?  Is the unit's action_target
pointing at an exit?  Is it blocked?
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 12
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
    if not notes:
        continue
    B = notes[0]
    attackers = [u for u in robot.units
                 if u.orders and getattr(u.orders[0], "target", None) is B]
    print(f"=== t={t/1000:.0f}s attackers={len(attackers)}")
    for u in attackers[:4]:
        o = u.orders[0]
        act = getattr(u, "action", None)
        at = getattr(u, "action_target", None)
        print(f"    {u.type_name} id={u.id} sq={getattr(u.place,'id',None)} "
              f"pos=({u.x},{u.y}) hp={u.hp}")
        print(f"      order kw={o.keyword} imp={o.is_imperative} "
              f"complete={o.is_complete} impossible={o.is_impossible} "
              f"target={getattr(o,'target',None)!r}"[:120])
        print(f"      action={type(act).__name__ if act else None} "
              f"action_target={at!r} is_idle={u.is_idle}")
        print(f"      blocked_exit={getattr(u,'blocked_exit',None)!r} "
              f"position_to_hold={getattr(u,'position_to_hold',None)!r} "
              f"distance_to_goal={getattr(u,'distance_to_goal',None)}")
        ns = u.next_stage(B)
        print(f"      next_stage={ns!r} "
              f"other_side={getattr(getattr(ns,'other_side',None),'place',None) and ns.other_side.place.id}")
