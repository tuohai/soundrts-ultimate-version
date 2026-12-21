"""crazyMod: trace the unit that carries the handle-bound attack order on the
invisible hatchery: its position, action, and whether it ever arrives.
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
    # find attackers
    attackers = []
    for u in robot.units:
        o = u.orders[0] if u.orders else None
        if o is not None and getattr(o, "target", None) is B:
            attackers.append(u)
    bp = B.place
    print(f"=== t={t/1000:.0f}s hatch={B.type_name} hp={B.hp} at({bp.x},{bp.y}) "
          f"sq={bp.id} attackers={len(attackers)}")
    for u in attackers[:4]:
        act = getattr(u, "action", None)
        print(f"    {u.type_name} id={u.id} at({u.x},{u.y}) sq={getattr(u.place,'id',None)} "
              f"act={type(act).__name__ if act else None} "
              f"actTarget={getattr(act,'target',None)!r}"[:200])
        print(f"        moving_to={getattr(u,'moving_to',None)} "
              f"action_target={getattr(u,'action_target',None)} "
              f"can_attack={u.can_attack(B)} "
              f"near_aim={u._near_enough_to_aim(B)} "
              f"rdg_range={getattr(u,'rdg_range',0)} "
              f"dist={((u.x-bp.x)**2+(u.y-bp.y)**2)**0.5:.0f}")
