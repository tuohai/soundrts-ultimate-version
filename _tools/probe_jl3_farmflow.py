# -*- coding: utf-8 -*-
"""jl3: measure farm extraction vs food actually delivered to the town.

Hooks ``Building.extract_resource`` (farm) and ``Player.pay``/resource add to
compare what the farms produced with what the town received, plus the
farm -> drop-off distance.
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
from soundrts.worldunit.worldcreature import Building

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

stats = {}


def _hook(self, qty):
    out = Building.extract_resource(self, qty)
    if out and getattr(self, "type_name", "") in ("farm", "pasture"):
        key = id(self.player)
        s = stats.setdefault(key, {"farm": 0, "n": 0})
        s["farm"] += out
        s["n"] += 1
    return out


Building.extract_resource = _hook

LIMIT = int(sys.argv[1]) * 60 * 1000 if len(sys.argv) > 1 else 12 * 60 * 1000
ticks = int(LIMIT / VIRTUAL_TIME_INTERVAL)
next_log = 0
prev_food = {}
prev_farm = {}


def _dist(c, u):
    """path distance farm -> nearest food drop-off (mill/TC)."""
    best = None
    for v in c.units:
        if not getattr(v, "is_a_building", False):
            continue
        if "resource3" not in getattr(v, "storable_resource_types", ()):
            continue
        if v.place is None or u.place is None:
            continue
        d = u.place.shortest_path_distance_to(v.place, c, avoid=True)
        if d is not None and d != float("inf") and (best is None or d < best):
            best = d
    return best


for i in range(ticks):
    world.update()
    t = world.time
    if t >= next_log:
        next_log += 60 * 1000
        for c in comps:
            key = id(c)
            s = stats.get(key, {"farm": 0, "n": 0})
            food = c.resources[2] // PRECISION
            pf = prev_food.get(c)
            pfarm = prev_farm.get(key, 0)
            dfood = "" if pf is None else f"{food - pf:+4d}"
            dfarm = f"{(s['farm'] - pfarm)//PRECISION:+5d}"
            prev_food[c] = food
            prev_farm[key] = s["farm"]
            farms = [u for u in c.units if getattr(u, "type_name", "") == "farm"
                     and getattr(u, "is_a_building", False)]
            dists = [_dist(c, u) for u in farms]
            dists = [d for d in dists if d is not None]
            stock = sum(getattr(u, "resource_qty", 0) for u in farms)
            print(
                f"t={t/1000:5.0f}s {c.faction:9s} townfood={food:4d}{dfood:>6s} "
                f"farmextracted={dfarm:>6s} farmstock={stock:4d} farms={len(farms)} "
                f"farm->dropoff_dist={dists}"
            )
        print()
