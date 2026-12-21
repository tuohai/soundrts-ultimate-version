# -*- coding: utf-8 -*-
"""jl3: dump the farm's real attributes (is it empty? is auto_cultivate blocked?)."""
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

LIMIT = int(sys.argv[1]) * 60 * 1000 if len(sys.argv) > 1 else 14 * 60 * 1000
ticks = int(LIMIT / VIRTUAL_TIME_INTERVAL)
next_log = 0
for i in range(ticks):
    world.update()
    t = world.time
    if t >= next_log:
        next_log += 240 * 1000
        for c in comps:
            if c.faction != "britons":
                continue
            for u in c.units:
                if u.type_name not in ("farm", "mill"):
                    continue
                attrs = {}
                for a in (
                    "resource_qty",
                    "qty",
                    "qty_max",
                    "resource_volume",
                    "resource_volume_max",
                    "resource_volume_start",
                    "production_qty",
                    "production_cost",
                    "auto_cultivate",
                    "is_producing",
                    "production_started",
                    "current_production_mode",
                ):
                    v = getattr(u, a, "<none>")
                    if a in ("resource_volume_max", "resource_volume_start", "production_qty"):
                        # Not PRECISION-scaled (raw rule values).
                        pass
                    elif isinstance(v, (list, tuple)):
                        v = tuple(
                            (x // PRECISION if isinstance(x, int) else x) for x in v
                        )
                    elif isinstance(v, int):
                        v = v // PRECISION
                    attrs[a] = v
                orders = ",".join(
                    getattr(o, "keyword", "?") for o in (getattr(u, "orders", None) or ())
                )
                print(
                    f"t={t/1000:5.0f}s {u.type_name:5s} wd={c.resources[1]//PRECISION:4d} "
                    f"ord={orders or '-'} {attrs}"
                )
        print()
