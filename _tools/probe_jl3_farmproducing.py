"""jl3: are the built farms actually producing, or is auto-cultivate cancelled?"""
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

config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 16

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * P)
world._build_map()

clients = []
for i, fac in enumerate(["britons", "franks", "chinese", "mongols"], start=1):
    c = DummyClient("intermediate")
    c.faction = fac
    c.alliance = str(i)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]


def farm_state(c):
    prod = stopped = full = 0
    qty = 0
    for u in c.units:
        if not getattr(u, "auto_cultivate", 0):
            continue
        qty += int(getattr(u, "resource_qty", 0) or 0)
        if getattr(u, "current_production_mode", None) == "auto":
            if getattr(u, "is_producing", False):
                prod += 1
            else:
                stopped += 1
        else:
            stopped += 1
    return prod, stopped, qty


last = -1
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    minute = int(world.time / 60000)
    if minute == last:
        continue
    last = minute
    if minute % 3:
        continue
    for c in comps:
        prod, stopped, qty = farm_state(c)
        print(
            f"t={minute:3d}m {c.faction:9s} farms_producing={prod} farms_stopped={stopped} "
            f"farm_food_held={qty//P:5d} ai_food={c.resources[2]//P:4d} "
            f"wood={c.resources[1]//P:4d} "
            f"keep_farms={c._should_keep_farms_producing()} "
            f"cult_need={c._cultivate_missing_wood()//P}"
        )
