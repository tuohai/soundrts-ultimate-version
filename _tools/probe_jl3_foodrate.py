"""jl3: why is the food rate ~10x lower than the gather rates imply?

For each AI, prints every worker's gather target (with the deposit's remaining
resource_qty) and the total food income per 30s bucket.

Usage: python _tools/probe_jl3_foodrate.py [minutes]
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
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 12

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


def describe(c):
    rows = []
    for u in list(getattr(c, "_workers", []) or []):
        o = (getattr(u, "orders", None) or ())
        if not o:
            rows.append("idle")
            continue
        od = o[0]
        kw = getattr(od, "keyword", "?")
        t = getattr(od, "target", None)
        if t is None:
            rows.append(f"{kw}:-")
            continue
        tn = getattr(t, "type_name", "?")
        rt = getattr(t, "resource_type", None)
        qty = getattr(t, "resource_qty", None)
        mode = getattr(od, "mode", None)
        rows.append(f"{kw}/{tn}/{rt}/qty={qty}/mode={mode}")
    return rows


last = -1
prev_food = {}
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    minute = int(world.time / 60000)
    if minute == last:
        continue
    last = minute
    for c in comps:
        f = c.resources[2] // P
        delta = f - prev_food.get(c, f)
        prev_food[c] = f
        print(f"t={minute:3d}m {c.faction:9s} food={f:4d} d/min={delta:4d} "
              f"farms={c.nb('farm')} workers={len(c._workers)}")
        for r in describe(c):
            print(f"        {r}")
