"""AoE2 jl3: dump the exact gate values that decide food/wood behaviour."""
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

MAPNAME = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 20
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
WHICH = int(sys.argv[4]) if len(sys.argv) > 4 else 1
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME

world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()


class _StubInterface:
    def queue_srv_event(self, *args, **kwargs):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


human = DirectClient("idle_human", None)
human.faction = "britons"
human.alliance = "1"
human.interface = _StubInterface()
clients = [human]
for faction, alliance in [("franks", "2"), ("britons", "3"), ("franks", "4")]:
    c = DummyClient("intermediate")
    c.faction = faction
    c.alliance = alliance
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)
players = list(world.players)
comps = [
    p for p in players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
target = comps[WHICH]
print(f"watching {getattr(target, 'faction', '?')} line={target._line_nb}")

# AoE2 rules introspection
for nm in ("feudal_age", "castle_age", "dark_age"):
    pc = rules.unit_class(nm)
    if pc is None:
        continue
    print(f"phase {nm}: cost={getattr(pc, 'cost', None)} req={getattr(pc, 'requirements', None)}")
for nm in ("barracks", "archery_range", "mill", "lumbermill", "mining_camp", "blacksmith",
           "farm", "militia", "aoe_archer", "scout_cavalry", "house"):
    uc = rules.unit_class(nm)
    if uc is None:
        print(f"{nm}: MISSING")
        continue
    print(f"{nm}: cost={getattr(uc, 'cost', None)} req={getattr(uc, 'requirements', None)} "
          f"prod={getattr(uc, 'production_cost', None)} stores={getattr(uc, 'storable_resource_types', None)}")

farm_cls = rules.unit_class("farm")
last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    r = [round(x / 1000) for x in target.resources]
    farms = [u for u in target.units if getattr(u, "type_name", "") == "farm"]
    farm_info = [(getattr(u, "resource_qty", 0), getattr(u, "current_production_mode", None),
                  getattr(u, "is_producing", False)) for u in farms]
    blds = sorted(
        getattr(u, "type_name", "?")
        for u in target.units
        if getattr(u, "is_a_building", False)
    )
    dist = {}
    for w in target._workers:
        o = w.orders[0] if w.orders else None
        k = o.keyword if o else "idle"
        dist[k] = dist.get(k, 0) + 1
    print(f"t={t//1000:>4}s line={target._line_nb} res(g,w,f)={r[:3]} w={len(target._workers)}{dist} "
          f"farms={farm_info} bld={blds}")
    print(f"      age_missing={sorted(target._age_up_missing_resource_types())} "
          f"saving_food={target._saving_food_for_age()} "
          f"age_up_needs_food={target._age_up_needs_food()} "
          f"farm_engine_need={target._farm_engine_wood_need()} "
          f"food_engine_short={target._food_engine_wood_is_short()} "
          f"need_farm_engine_wood={target._need_farm_engine_wood()} "
          f"keep_lumberjacks={target._keep_lumberjacks()}")
    print(f"      reserve={target._plan_expensive_wood_reserve(ignore_age_defer=True)//1000} "
          f"unlock_w={target._next_plan_phase_building_wood_need()//1000} "
          f"farm_blocked={target._would_spend_past_plan_building(farm_cls.cost, ignore_age_defer=True)} "
          f"target_farms={target._target_resource_building_count(2)} "
          f"cultivate_need={target._cultivate_missing_wood()//1000} "
          f"lm={target.nb('lumbermill')} mc={target.nb('mining_camp')} "
          f"wood_cap={target._wood_gather_worker_cap(len(target._workers))}")
    print(f"      ratios g={target._resource_need_ratio(0):.2f} "
          f"w={target._resource_need_ratio(1):.2f} f={target._resource_need_ratio(2):.2f}")
