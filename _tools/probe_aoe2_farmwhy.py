"""AoE2 jl3: trace exactly why a farm build attempt fails."""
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
    from soundrts.worldplayercomputer_sc_build import choose_build_target
sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAPNAME = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 10
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
WHICH = int(sys.argv[4]) if len(sys.argv) > 4 else 1
MAP = ROOT / "mods" / "aoe2" / "multi" / MAPNAME

from soundrts.lib.nofloat import PRECISION as P

world = World([], SEED)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * P)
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
    p
    for p in players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
target = comps[WHICH]
print(f"watching {getattr(target, 'faction', '?')}")

farm_cls = rules.unit_class("farm")
print("farm cost:", farm_cls.cost, "stores:", farm_cls.storable_resource_types)
print("farm requirements:", farm_cls.requirements)

last = [0]


def report():
    t = target.world.time
    if t - last[0] < 90000:
        return
    last[0] = t
    res = [round(x / 1000) for x in target.resources]
    pg, pw = target._plan_next_production_building_cost(ignore_age_defer=True)
    print(f"t={t} res={res} farms={target.nb('farm')} future_farms={target.future_nb(['farm'])}")
    print(
        f"   plan_next_prod_cost gold={pg} wood={pw} "
        f"unlock_w={target._next_plan_phase_building_wood_need()} "
        f"reserve={target._plan_expensive_wood_reserve(ignore_age_defer=True)} "
        f"age_up_needs_food={target._age_up_needs_food()} "
        f"has_startable_prod_bld={target._has_startable_plan_production_building()} "
        f"age_click_in_progress={target._age_click_in_progress()}"
    )
    print(
        f"   would_spend_past_plan_building(farm,ignore_age_defer=True)="
        f"{target._would_spend_past_plan_building(farm_cls.cost, ignore_age_defer=True)}"
    )
    print(
        f"   missing_resources(farm.cost)={target.missing_resources(farm_cls.cost)} "
        f"should_defer_food_expansion={target._should_defer_food_building_expansion(farm_cls.cost)}"
    )
    tgt = choose_build_target(target, farm_cls, starting_place=target._builders_place())
    print(f"   choose_build_target(farm) -> {tgt}")
    print(
        f"   gatherable_building_targets: "
        f"{[getattr(u,'type_name','?') for u in target._gatherable_building_targets(target._workers[0]) if target._workers]}"
    )


ticks = int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)
for i in range(ticks):
    world.update()
    if i % 200 == 0:
        report()

print("\nFINAL")
print("farms:", target.nb("farm"), "mill:", target.nb("mill"))
print(
    "buildings:",
    sorted(
        getattr(u, "type_name", "?")
        for u in target.units
        if getattr(u, "is_a_building", False)
    ),
)
print("res:", [round(x / 1000) for x in target.resources])
print("workers:", len(target._workers))
