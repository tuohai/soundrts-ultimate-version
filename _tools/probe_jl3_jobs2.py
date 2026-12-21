# -*- coding: utf-8 -*-
"""jl3: where do the workers actually gather, and how fast does food arrive?

Logs, every 30 s: for each AI, the number of workers per gather target
(farm / orchard / deposit / idle) and the food stock delta.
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
last_food = {}


def _kind(c, o):
    tn = getattr(o, "type_name", None)
    if tn is None:
        tn = getattr(getattr(o, "type", None), "__name__", "?")
    return tn


for i in range(ticks):
    world.update()
    t = world.time
    if t >= next_log:
        next_log += 30 * 1000
        for c in comps:
            jobs = {}
            for w in c._workers:
                orders = getattr(w, "orders", None) or ()
                if not orders:
                    jobs["idle"] = jobs.get("idle", 0) + 1
                    continue
                o = orders[0]
                kw = getattr(o, "keyword", "?")
                tgt = getattr(o, "target", None)
                if kw != "gather":
                    jobs["ord:" + kw] = jobs.get("ord:" + kw, 0) + 1
                    continue
                jobs[_kind(c, tgt)] = jobs.get(_kind(c, tgt), 0) + 1
            food = c.resources[2] // PRECISION
            prev = last_food.get(c)
            delta = "" if prev is None else f"+{food - prev:3d}"
            last_food[c] = food
            # farm stock
            farms = [u for u in c.units if getattr(u, "type_name", "") == "farm"]
            fsum = sum(getattr(u, "resource_qty", 0) for u in farms) // PRECISION
            print(
                f"t={t/1000:5.0f}s {c.faction:9s} f={food:4d}{delta:>5s} wd={c.resources[1]//PRECISION:4d} "
                f"g={c.resources[0]//PRECISION:4d} farms={len(farms)} fsum={fsum:4d} "
                f"cult={c._cultivate_missing_wood()//PRECISION} jobs={jobs}"
            )
        print()
