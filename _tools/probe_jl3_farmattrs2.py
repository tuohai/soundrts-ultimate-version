# -*- coding: utf-8 -*-
"""jl3: why do the farms hold 0 food?

Logs every farm / farm building-site: its attributes, its orders, whether it
is producing, and the resource volume fields.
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

LIMIT = int(sys.argv[1]) * 60 * 1000 if len(sys.argv) > 1 else 10 * 60 * 1000
ticks = int(LIMIT / VIRTUAL_TIME_INTERVAL)
next_log = 0
printed_full = False

for i in range(ticks):
    world.update()
    t = world.time
    if t >= next_log:
        next_log += 60 * 1000
        for c in comps:
            rows = []
            for u in c.units:
                tn = getattr(u, "type_name", "?")
                if tn not in ("farm", "mill", "orchard"):
                    continue
                orders = ",".join(
                    getattr(o, "keyword", "?") for o in (getattr(u, "orders", None) or ())
                )
                attrs = []
                for a in ("resource_qty", "qty", "qty_max", "resource_volume_max",
                          "resource_volume_start", "is_producing", "production_type",
                          "auto_cultivate", "production_qty", "production_cost"):
                    v = getattr(u, a, "<none>")
                    if a in ("resource_qty", "qty", "qty_max") and isinstance(v, int):
                        v = v // PRECISION
                    attrs.append(f"{a}={v}")
                rows.append(f"{tn}[{','.join(attrs)}] ord={orders or '-'}")
            mills = sum(1 for u in c.units if getattr(u, "type_name", "") == "mill")
            print(f"t={t/1000:5.0f}s {c.faction:9s} " + " ".join(rows))

        if not printed_full and t > 300 * 1000:
            printed_full = True
            c = comps[0]
            print("\n=== full attribute dump of one farm-ish object ===")
            for u in c.units:
                tn = getattr(u, "type_name", "?")
                if tn not in ("farm", "mill"):
                    continue
                print(f"--- {tn} class={u.__class__.__name__} id={getattr(u,'id',None)}")
                for a in sorted(dir(u)):
                    if a.startswith("_"):
                        continue
                    try:
                        v = getattr(u, a)
                    except Exception:
                        continue
                    if callable(v):
                        continue
                    print(f"     {a} = {v!r}")
                break
            print()
