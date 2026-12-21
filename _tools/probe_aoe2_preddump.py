"""AoE2 jl3: full predicate dump for one intermediate AI every 30 s."""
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 14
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

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
target = comps[WHICH]
print(f"watching {getattr(target, 'faction', '?')}")

# instrument get()
_calls = []
_orig_get = Computer.get


def get(self, nb, types):
    r = _orig_get(self, nb, types)
    if self is target:
        _calls.append((world.time // 1000, nb, types, r))
    return r


Computer.get = get


def d(x):
    return round(x / 1000) if isinstance(x, (int, float)) else x


last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 30000:
        continue
    last[0] = t
    r = [d(x) for x in target.resources]
    line = target._plan[target._line_nb] if target._plan else "?"
    cur_types = list(target._iter_current_get_line_types())
    la_types = list(target._iter_lookahead_get_line_types(extra_gets=2))
    print(f"t={t//1000:>5}s line={target._line_nb} {line!r} res={r}")
    print(f"      cur_types={cur_types} la_types={la_types}")
    print(f"      unmet={target._plan_unmet_phase_names()} "
          f"unmet_la={target._plan_unmet_phase_names(lookahead=True)} "
          f"saving_food={target._saving_food_for_age()} "
          f"click_phase={target._should_click_plan_phase()} "
          f"age_missing={sorted(target._age_up_missing_resource_types())}")
    print(f"      next_wave_makers={target._iter_dark_age_next_wave_makers()} "
          f"pending_makers={[getattr(m,'type_name',m) for m in target._pending_production_makers(ignore_age_defer=True)][:4]} "
          f"plan_prod_types={list(target._iter_plan_production_type_names())}")
    print(f"      reserve={d(target._plan_expensive_wood_reserve(ignore_age_defer=True))} "
          f"keep_lumberjacks={target._keep_lumberjacks()} "
          f"wood_below_pending={target._wood_below_pending_building()} "
          f"farm_target={target._target_resource_building_count(2)} "
          f"defer_militia={target._defer_plan_get_token('militia', saving_for_feudal=target._saving_food_for_age())}")
    blds = sorted(
        getattr(u, "type_name", "?")
        for u in target.units
        if getattr(u, "is_a_building", False)
    )
    farms = [
        (getattr(u, "resource_qty", 0), getattr(u, "current_production_mode", None))
        for u in target.units
        if getattr(u, "type_name", "") == "farm"
    ]
    print(f"      bld={blds} farms={farms}")
    if _calls:
        print(f"      gets: {_calls[-12:]}")
        _calls.clear()
