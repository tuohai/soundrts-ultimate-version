"""AoE2 jl1: per-worker activity + food source inventory (farms / orchard / sheep)."""
from __future__ import annotations

import logging
import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer

sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "aoe2" / "multi" / (sys.argv[2] if len(sys.argv) > 2 else "jl1.txt")
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 12

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()

clients = []
for faction, alliance in [("britons", "1"), ("franks", "2")]:
    c = DummyClient("intermediate")
    c.faction = faction
    c.alliance = alliance
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

last = [0]


def _worker_desc(u):
    orders = list(getattr(u, "orders", None) or ())
    if not orders:
        return "idle"
    o = orders[0]
    kw = getattr(o, "keyword", None)
    mode = getattr(o, "mode", None)
    tgt = getattr(o, "target", None)
    tn = getattr(tgt, "type_name", None) if tgt is not None else None
    qty = getattr(tgt, "qty", None) if tgt is not None else None
    if qty is not None:
        try:
            qty = int(qty) // 1000
        except Exception:
            qty = "?"
    return f"{kw}/{mode}->{tn}({qty})"


for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    print(f"=== t={t // 1000}s ===")
    for c in comps:
        food = int(c.resources[2]) // 1000
        wood = int(c.resources[1]) // 1000
        print(f"  {c.faction}: food={food} wood={wood}")
        for u in c.units:
            tn = getattr(u, "type_name", "?")
            if tn in ("farm", "orchard", "food_livestock", "food_carcass", "mill"):
                qty = getattr(u, "qty", None)
                rq = getattr(u, "resource_qty", None)
                val = rq if rq is not None else qty
                if val is not None:
                    try:
                        val = int(val) // 1000
                    except Exception:
                        val = "?"
                print(f"    {tn}#{getattr(u,'id','?')} qty={val}")
        for w in c._workers:
            print(f"    worker: {_worker_desc(w)}")
