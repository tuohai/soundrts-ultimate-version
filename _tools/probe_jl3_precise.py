# -*- coding: utf-8 -*-
"""jl3 precise probe: farm stock (display units), gold discovery, food rate."""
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
from soundrts.worldresource import Deposit

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * PRECISION)
world._build_map()

clients = []
for i, (fac, ai) in enumerate(
    [("britons", "intermediate"), ("franks", "intermediate"), ("chinese", "intermediate"), ("mongols", "intermediate")],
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

LIMIT = int(sys.argv[1]) * 60 * 1000 if len(sys.argv) > 1 else 12 * 60 * 1000
ticks = int(LIMIT / VIRTUAL_TIME_INTERVAL)
next_log = 0
last = {}
gold_seen = {}


def known_gold(c):
    n = 0
    for o in c.perception.union(c.memory):
        if isinstance(o, Deposit) and getattr(o, "resource_type", None) == "resource1":
            n += 1
    return n


for i in range(ticks):
    world.update()
    t = world.time
    if t >= next_log:
        next_log += 60 * 1000
        for c in comps:
            farms = [u for u in c.units
                     if getattr(u, "type_name", "") == "farm" and getattr(u, "is_a_building", False)]
            fsum = sum(getattr(u, "resource_qty", 0) for u in farms)
            food = c.resources[2] // PRECISION
            prev = last.get(c)
            rate = "" if prev is None else f"{food - prev:+4d}/min"
            last[c] = food
            goldw = c._count_gatherers_for_resource(0)
            woodw = c._count_gatherers_for_resource(1)
            foodw = c._count_gatherers_for_resource(2)
            print(
                f"t={t/1000:5.0f}s {c.faction:9s} f={food:4d} {rate:>10s} wd={c.resources[1]//PRECISION:4d} "
                f"g={c.resources[0]//PRECISION:4d} | farms={len(farms)} farmstock={fsum:4d} "
                f"| goldmine_known={known_gold(c):2d} w: wood={woodw} gold={goldw} food={foodw}"
            )
        print()
