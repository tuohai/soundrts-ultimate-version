"""AoE2 jl3: detailed economy probe (worker task distribution, farm targets)."""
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
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient
    from soundrts.worldplayercomputer import Computer

    sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 12

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()


class _StubInterface:
    def queue_srv_event(self, *a, **k):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


human = DirectClient("idle_human", None)
human.faction = "britons"
human.alliance = "1"
human.interface = _StubInterface()
clients = [human]
for faction, alliance in [("franks", "2")]:
    c = DummyClient("intermediate")
    c.faction = faction
    c.alliance = alliance
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comp = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
][0]

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    res_ = [round(x / 1000) for x in getattr(comp, "resources", ()) or ()][:3]
    workers = list(getattr(comp, "_workers", ()) or ())
    tasks = {}
    for w in workers:
        orders = getattr(w, "orders", None) or ()
        o = orders[0] if orders else None
        kw = getattr(o, "keyword", None) if o else "idle"
        tgt = getattr(o, "target", None) if o else None
        key = (kw, getattr(tgt, "type_name", None) or getattr(tgt, "resource_type", None))
        tasks[key] = tasks.get(key, 0) + 1
    farms = [
        u for u in getattr(comp, "units", ()) or () if getattr(u, "type_name", "") == "farm"
    ]
    print(f"t={t//1000:5d}s res={res_} workers={len(workers)} tasks={tasks}")
    print(
        f"        farms={len(farms)} target_farms={comp._target_resource_building_count(2)} "
        f"wood_cap={comp._wood_gather_worker_cap(len(workers))} "
        f"defer_food_expansion={comp._should_defer_food_building_expansion((0,60000,0,0))} "
        f"cultivate_missing={comp._cultivate_missing_wood()} "
        f"pending_bldg_wood={comp._next_plan_phase_building_wood_need()}"
    )
    try:
        farm_cost = rules.unit_class("farm").cost
    except Exception:
        farm_cost = None
    print(
        f"        would_spend_past_plan(farm)="
        f"{comp._would_spend_past_plan_building(farm_cost, ignore_age_defer=True)} "
        f"plan_next_building_cost={comp._plan_next_production_building_cost(ignore_age_defer=True)} "
        f"farm_cost={farm_cost}"
    )
