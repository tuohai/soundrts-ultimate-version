"""jl3: exact state of the food-engine buildings + the decision inputs."""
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
target = next(c for c in comps if c.faction == "britons")

last = -1
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    minute = int(world.time / 60000)
    if minute == last:
        continue
    last = minute
    if minute % 3:
        continue
    c = target
    print(f"=== t={minute}m wood={c.resources[1]//P} food={c.resources[2]//P} ===")
    for u in c.units:
        if not getattr(u, "auto_cultivate", 0):
            continue
        prod = getattr(u, "production_cost", None)
        print(
            f"  farm id={u.id} mode={getattr(u,'current_production_mode',None)!r} "
            f"is_producing={getattr(u,'is_producing',None)} "
            f"orders={[o.keyword for o in (getattr(u,'orders',None) or ())]} "
            f"qty={getattr(u,'resource_qty',None)} "
            f"prod_cost={prod} "
            f"steal_wood={c._would_spend_past_plan_building(prod or (), ignore_age_defer=True)} "
            f"keep={c._should_keep_farms_producing()}"
        )
    print(
        f"  farm_engine_wood_need={c._farm_engine_wood_need()//P} "
        f"cult_missing_wood={c._cultivate_missing_wood()//P} "
        f"food_engine_short={c._food_engine_wood_is_short()} "
        f"reserve={c._plan_expensive_wood_reserve(ignore_age_defer=True)//P} "
        f"pending_makers={c._pending_production_makers(ignore_age_defer=True)} "
        f"target_farms={c._target_resource_building_count(2)}"
    )
    # what are the food workers gathering from?
    tg = {}
    for u in getattr(c, "_workers", []) or []:
        o = (getattr(u, "orders", None) or ())
        if not o:
            k = "idle"
        else:
            t = getattr(o[0], "target", None)
            k = getattr(t, "type_name", None) or getattr(o[0], "keyword", "?")
        tg[k] = tg.get(k, 0) + 1
    print(f"  worker targets: {tg}")
