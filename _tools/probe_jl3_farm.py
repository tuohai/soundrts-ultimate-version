# -*- coding: utf-8 -*-
"""jl3: why does the food engine collapse?

Logs each AI's farms (resource_qty / is_producing / orders), the wood
reserve and whether a recultivate is pending.
"""
from pathlib import Path
import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from soundrts import config

config.mods = "aoe2"

from soundrts.lib.resource import res

res.set_mods("aoe2")
res.load_rules_and_ai()

from soundrts.definitions import VIRTUAL_TIME_INTERVAL
from soundrts.lib.nofloat import PRECISION
from soundrts.world import World
from soundrts.worldclient import DummyClient
from soundrts.worldplayercomputer import Computer
from soundrts.worldunit import Soldier

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * PRECISION)
world._build_map()

clients = []
for i, (fac, ai) in enumerate(
    [("britons", "intermediate"), ("franks", "intermediate"), ("mongols", "intermediate")],
    start=1,
):
    c = DummyClient(ai)
    c.faction = fac
    c.alliance = str(i)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

LIMIT = int(sys.argv[1]) * 60 * 1000 if len(sys.argv) > 1 else 20 * 60 * 1000
ticks = int(LIMIT / VIRTUAL_TIME_INTERVAL)
next_log = 0
for i in range(ticks):
    world.update()
    t = world.time
    if t >= next_log:
        next_log += 120 * 1000
        for c in comps:
            r = c.resources
            farms = []
            for u in c.units:
                if u.type_name != "farm":
                    continue
                orders = ",".join(
                    getattr(o, "keyword", "?") for o in (getattr(u, "orders", None) or ())
                )
                farms.append(
                    f"qty={getattr(u, 'resource_qty', 0)//PRECISION}"
                    f"/{getattr(u, 'qty_max', 0)//PRECISION}"
                    f" prod={int(bool(getattr(u, 'is_producing', False)))}"
                    f" ord={orders or '-'}"
                )
            cult = c._cultivate_missing_wood()
            print(
                f"t={t/1000:5.0f}s {c.faction:9s} f={r[2]//PRECISION:4d} wd={r[1]//PRECISION:4d} "
                f"cult_need={cult//PRECISION} keepL={c._keep_lumberjacks()} "
                f"food_outranks_wood={c._dark_age_food_outranks_wood()} "
                f"farms=[{' | '.join(farms)}]"
            )
        print()
