"""AoE2 jl3: pin down why the farm is never recultivated and no barracks appears.

Prints, every 30s: the farm state, the exact reason the recultivation is
refused, the pending-maker scan (what the wood reserve is built from) and
whether the get line even asks for the barracks.
"""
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
print(f"watching {getattr(target, 'faction', '?')}")

farm_cost = rules.unit_class("farm").production_cost

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 30000:
        continue
    last[0] = t

    farms = [
        u for u in target.units if getattr(u, "type_name", "") == "farm"
    ]
    farm = farms[0] if farms else None
    res = [round(x / 1000) for x in target.resources]

    keep_farms = target._should_keep_farms_producing()
    steal = target._would_spend_past_plan_building(farm_cost, ignore_age_defer=True)
    makers = [
        getattr(mc, "type_name", None) or getattr(mc, "__name__", None)
        for mc in target._pending_production_makers(ignore_age_defer=True)
    ]
    makers_nod = [
        getattr(mc, "type_name", None) or getattr(mc, "__name__", None)
        for mc in target._pending_production_makers(ignore_age_defer=False)
    ]
    saving = target._saving_food_for_age()
    cur_line = target._plan[target._line_nb]

    if farm is not None:
        fstate = (
            f"qty={getattr(farm, 'resource_qty', 0)//1000} "
            f"mode={getattr(farm, 'current_production_mode', None)!r} "
            f"producing={getattr(farm, 'is_producing', False)} "
            f"orders={len(getattr(farm, 'orders', ()) or ())}"
        )
    else:
        fstate = "NO FARM"

    print(f"t={t//1000:>4}s line={target._line_nb} {cur_line!r} res={res[:3]}")
    print(f"      farm: {fstate}")
    print(f"      keep_farms={keep_farms} steal_wood={steal} "
          f"-> recultivate={'BLOCKED' if (not keep_farms or steal) else 'allowed'}")
    print(f"      pending_makers(ignore_age_defer=True)={makers} "
          f"(False)={makers_nod}")
    print(f"      reserve={target._plan_expensive_wood_reserve(ignore_age_defer=True)//1000} "
          f"saving_food={saving} age_up_needs_food={target._age_up_needs_food()} "
          f"has_startable={target._has_startable_plan_production_building()}")
    bl = sorted(
        getattr(u, "type_name", "?")
        for u in target.units
        if getattr(u, "is_a_building", False)
    )
    print(f"      bld={bl}")
