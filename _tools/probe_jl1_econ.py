"""AoE2 jl1: food economy deep-dive at 12 min (farms, wood, worker split)."""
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
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

prev_food = {}
last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] >= 60000:
        last[0] = t
        for c in comps:
            food = c.resources[2]
            wood = c.resources[1]
            rate = (food - prev_food.get(c.id, food)) / 60000 * 60000
            prev_food[c.id] = food
            farms = [u for u in c.units if getattr(u, "auto_cultivate", 0)]
            workers = [u for u in c.units if not getattr(u, "is_a_building", False)]
            on_food = 0
            on_wood = 0
            other = 0
            for w in workers:
                orders = getattr(w, "orders", None) or []
                tgt = None
                for o in orders:
                    if getattr(o, "order_type", "") in ("GatherOrder",):
                        tgt = o
                        break
                nm = getattr(getattr(tgt, "target", None), "type_name", None)
                if nm == "farm":
                    on_food += 1
                elif nm in ("tree", "forest", "wood", "evergreen"):
                    on_wood += 1
                else:
                    other += 1
            print(f"t={t//1000:4d}s {c.faction:8s} food={food/1000:6.0f} wood={wood/1000:5.0f} "
                  f"rate/min={rate/1000:6.1f} farms={len(farms)} "
                  f"workers={len(workers)} foodw={on_food} woodw={on_wood} other={other} "
                  f"age={getattr(c, 'age', '?')} upgrades={list(getattr(c,'upgrades',[]) or [])}")
            for f in farms:
                print(f"      farm#{f.id} qty={getattr(f,'resource_qty',0)/1000:.0f} "
                      f"prod={getattr(f,'production_progress',0)} "
                      f"ptime={getattr(f,'production_time',0)}")
