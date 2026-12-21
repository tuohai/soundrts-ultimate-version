"""crazyMod: who drained the goldmines? (seed 42)

At t=480s the goldmine deposits are gone.  Track who was gathering from
them and when they ran out.
"""
from __future__ import annotations

import os
import sys
import warnings
from collections import Counter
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 30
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
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
robot = next(c for c in comps if c.faction == "robotique")

from soundrts.worldresource import Deposit

# how many workers are assigned to each deposit, per player
def deposit_state():
    out = []
    for sq in world.grid.values():
        for o in getattr(sq, "objects", None) or ():
            if isinstance(o, Deposit):
                out.append((sq.id, o.type_name, o.qty))
    return out

next_report = 0
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    if world.time < next_report:
        continue
    next_report += 60000
    # count gatherers per deposit per player
    gatherers = Counter()
    for p in world.players:
        for u in getattr(p, "units", ()) or ():
            for o in getattr(u, "orders", ()) or ():
                if getattr(o, "keyword", None) != "gather":
                    continue
                tgt = getattr(o, "target", None)
                if isinstance(tgt, Deposit):
                    gatherers[(getattr(p, "faction", "?"), tgt.type_name,
                                getattr(tgt.place, "id", None))] += 1
    res = {getattr(p, "faction", "?"): p.resources for p in world.players}
    print(f"t={world.time/1000:>5.0f}s deposits={deposit_state()} "
          f"gatherers={dict(gatherers)} res={res}")

print("=== final ===")
for p in world.players:
    print(f"  faction={getattr(p,'faction',None)} res={p.resources} units={len(getattr(p,'units',()) or ())}")
