"""AoE2 jl3: trace the get-line execution for one intermediate AI.

Logs, every AI turn: plan line, each token, whether it was deferred (and by
which sub-rule), whether the maker got placed, and the resulting resources.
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
print(f"watching {getattr(target, 'faction', '?')} line={target._line_nb}")
print("PLAN:")
for i, line in enumerate(target._plan):
    print(f"  [{i}] {line}")

# ---- instrument -----------------------------------------------------------
events = []
_orig_defer = Computer._defer_plan_get_token
_orig_defer_c = Computer._defer_plan_get_token_compute
_orig_ensure = Computer._ensure_plan_production_building
_orig_get = Computer.get


def defer(self, type_name, saving_for_feudal=False):
    res = _orig_defer(self, type_name, saving_for_feudal=saving_for_feudal)
    if self is target:
        why = "?"
        if self._unmet_phase_names_for_type(type_name, include_makers=False):
            why = "unmet_phase"
        else:
            uc = rules.unit_class(type_name)
            cost = getattr(uc, "cost", None) or ()
            token_food = cost[2] if len(cost) > 2 else 0
            if saving_for_feudal and token_food > 0:
                why = f"food_save(token_food={token_food//1000})"
            elif not self._token_startable_in_current_age(type_name):
                why = "not_startable_now"
        events.append(("defer", type_name, bool(res), why))
    return res


def ensure(self, type_name):
    r = _orig_ensure(self, type_name)
    if self is target:
        events.append(("ensure_bld", type_name, bool(r), ""))
    return r


def get(self, nb, type):
    r = _orig_get(self, nb, type)
    if self is target and isinstance(type, str):
        events.append(("get", type, bool(r), ""))
    return r


Computer._defer_plan_get_token = defer
Computer._ensure_plan_production_building = ensure
Computer.get = get

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    del events[:]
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
    army = sorted(
        getattr(u, "type_name", "?")
        for u in target.units
        if not getattr(u, "is_a_building", False)
        and not getattr(u, "is_a_worker", False)
        and getattr(u, "type_name", "") != "peasant"
    )
    r = [round(x / 1000) for x in target.resources]
    print(f"t={t//1000:>4}s line={target._line_nb} res={r[:3]} bld={blds}")
    print(f"      farms={farms} army={army}")
    if events:
        print(f"      events={events}")
