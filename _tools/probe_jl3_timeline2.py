# -*- coding: utf-8 -*-
"""jl3 baseline timeline: age, food/wood/gold, army, and the first attack.

Usage: python _tools/probe_jl3_timeline2.py [minutes]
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

FACS = ["britons", "franks", "chinese", "mongols"]
clients = []
for i, (fac, ai) in enumerate(
    [(f, "intermediate") for f in FACS],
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

LIMIT = int(sys.argv[1]) * 60 * 1000 if len(sys.argv) > 1 else 25 * 60 * 1000
ticks = int(LIMIT / VIRTUAL_TIME_INTERVAL)
next_log = 0

# track first attack order per player
first_attack = {}
seen_upgrades = {p: set() for p in comps}

for i in range(ticks):
    world.update()
    t = world.time
    for c in comps:
        # detect an attack order (any unit ordered to attack / move to enemy)
        for u in c.units:
            if not isinstance(u, Soldier):
                continue
            for o in getattr(u, "orders", None) or ():
                kw = getattr(o, "keyword", "")
                if kw in ("attack", "attack_move", "chase") and c not in first_attack:
                    first_attack[c] = (t / 1000, kw, u.type_name)
        for up in getattr(c, "upgrades", None) or ():
            if up not in seen_upgrades[c]:
                seen_upgrades[c].add(up)
                if up in ("feudal_age", "castle_age", "imperial_age"):
                    print(f"  t={t/1000:6.0f}s {c.faction:9s} UPGRADE {up}")
    if t >= next_log:
        next_log += 120 * 1000
        for c in comps:
            r = c.resources
            army = [u for u in c.units if isinstance(u, Soldier)]
            farms = [u for u in c.units if u.type_name == "farm"]
            farm_sum = sum(getattr(u, "resource_qty", 0) for u in farms)
            workers = len(c._workers)
            gold_workers = c._count_gatherers_for_resource(0)
            print(
                f"t={t/1000:5.0f}s {c.faction:9s} f={r[2]//PRECISION:4d} wd={r[1]//PRECISION:4d} "
                f"g={r[0]//PRECISION:4d} pop={len(c.units):2d} w={workers:2d} goldw={gold_workers} "
                f"farms={len(farms)} farmsum={farm_sum//PRECISION:4d} army={len(army):2d} "
                f"[{','.join(u.type_name for u in army) or '-'}]"
            )
        print()

print("=== first attack orders ===")
for c in comps:
    if c in first_attack:
        print(f"  {c.faction:9s} t={first_attack[c][0]:7.0f}s {first_attack[c][1]} {first_attack[c][2]}")
    else:
        print(f"  {c.faction:9s} NEVER ATTACKED")
