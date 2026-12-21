"""AoE2 jl3: why does the get line stay stuck on 'get 8 peasant'?

Dumps, per intermediate AI: worker count, nb(worker type), food, the
per-pair outcome of the current get line, and the effective saving phase.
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 12
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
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
print(f"map={MAPNAME} seed={SEED} minutes={MINUTES} comps={len(comps)}")

from soundrts.worldunit.worldcreature import Creature  # noqa: E402

_orders = []
_orig_take_order = Creature.take_order


def take_order(self, order, *a, **k):
    try:
        if order and str(order[0]) in ("attack", "start_automatic_cultivate",
                                        "gather", "auto_explore"):
            _orders.append(
                (world.time // 1000, getattr(self, "player", None),
                 str(order[0]), getattr(self, "type_name", "?"))
            )
    except Exception:
        pass
    return _orig_take_order(self, order, *a, **k)


Creature.take_order = take_order


def d(x):
    return round(x / 1000) if isinstance(x, (int, float)) else x


def worker_names(c):
    return sorted(
        getattr(u, "type_name", "?")
        for u in getattr(c, "units", ()) or ()
        if not getattr(u, "is_a_building", False)
    )


last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    print(f"=== t={t // 1000}s ===")
    for c in comps:
        r = [d(x) for x in getattr(c, "resources", ())]
        plan = getattr(c, "_plan", None) or ()
        line = plan[c._line_nb] if c._line_nb < len(plan) else "?"
        nworkers = len(getattr(c, "_workers", ()) or ())
        wnames = worker_names(c)
        nb_p = c.nb("peasant")
        # per-pair outcome of the current line
        cur = list(c._iter_current_get_line_types())
        saving = c._saving_food_for_age()
        defer = {
            n: c._defer_plan_get_token(n, saving_for_feudal=saving)
            for n in cur
        }
        print(f"  {getattr(c, 'faction', '?'):>9} line={c._line_nb} {line!r} "
              f"res={r} nworkers={nworkers} nb_peasant={nb_p}")
        print(f"      units={wnames[:14]}")
        print(f"      cur={cur} saving_food={saving} defer={defer} "
              f"unmet={c._plan_unmet_phase_names()} "
              f"unmet_la={c._plan_unmet_phase_names(lookahead=True)}")
        print(f"      hold_extra={c._should_hold_extra_workers(nworkers, 'peasant')} "
              f"reserve={d(c._plan_expensive_wood_reserve(ignore_age_defer=True))} "
              f"keep_lumber={c._keep_lumberjacks()} "
              f"farm_target={c._target_resource_building_count(2)}")
    if _orders:
        byp = {}
        for ts, p, kw, tn in _orders:
            key = (getattr(p, "faction", "?"), kw)
            byp.setdefault(key, []).append((ts, tn))
        for k, v in sorted(byp.items()):
            print(f"  order {k}: n={len(v)} last={v[-4:]}")
        _orders.clear()
