"""AoE2 jl3: trace what the intermediate AI does on each plan line.

For one AI it prints, every 30 s: the current plan line, the tokens, whether
each token was deferred, the result of get(), and the resource state.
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

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]
target = comps[WHICH]
print(f"watching {getattr(target, 'faction', '?')} (comps={len(comps)})")
print("plan:", target._plan)

# instrument get() on the target AI
_log = []
_orig_get = Computer.get


def get(self, nb, types):
    res = _orig_get(self, nb, types)
    if self is target:
        _log.append(("get", nb, types, res))
    return res


Computer.get = get

_orig_defer = Computer._defer_plan_get_token


def defer(self, type_name, saving_for_feudal=False):
    r = _orig_defer(self, type_name, saving_for_feudal)
    if self is target:
        _log.append(("defer", type_name, saving_for_feudal, r))
    return r


Computer._defer_plan_get_token = defer

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 30000:
        continue
    last[0] = t
    r = [round(x / 1000) for x in target.resources]
    line = target._plan[target._line_nb] if target._plan else "?"
    peasants = sum(
        1
        for u in target.units
        if getattr(u, "type_name", "") in ("peasant", "briton_villager")
    )
    blds = sorted(
        getattr(u, "type_name", "?")
        for u in target.units
        if getattr(u, "is_a_building", False)
    )
    print(
        f"t={t//1000:>4}s line={target._line_nb} {line!r} res={r[:3]} "
        f"peasants={peasants} workers={len(target._workers)} "
        f"saving_food={target._saving_food_for_age()} "
        f"phases={target._plan_unmet_phase_names()} "
        f"phases_la={target._plan_unmet_phase_names(lookahead=True)} "
        f"hold={target._should_hold_extra_workers(len(target._workers), target._primary_worker_type_name())} "
        f"bld={blds}"
    )
    if _log:
        for entry in _log:
            print("      ", entry)
        _log.clear()
