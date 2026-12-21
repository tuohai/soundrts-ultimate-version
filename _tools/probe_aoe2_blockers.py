"""AoE2 jl3: one probe that answers every remaining question.

Per AI, every 30 s: resources, plan line, workers, population headroom,
houses, farms, worker assignment by resource, and the exact blockers for
(a) training a peasant, (b) planting a farm, (c) recultivating a farm,
(d) putting a worker on wood.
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
MINUTES = int(sys.argv[2]) if len(sys.argv) > 2 else 10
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
print(f"world.population_limit={getattr(world, 'population_limit', '?')}")

PEASANT_COST = tuple(rules.unit_class("peasant").cost)
FARM_COST = (0, 60000, 0, 0)


def d(x):
    return round(x / 1000) if isinstance(x, (int, float)) else x


def job_of(u):
    orders = getattr(u, "orders", None) or ()
    if not orders:
        return "idle"
    o = orders[0]
    tgt = getattr(o, "target", None)
    kw = getattr(o, "keyword", "?")
    if kw == "gather":
        return "gather:" + str(getattr(tgt, "type_name", "?"))
    return kw


last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 60000:
        continue
    last[0] = t
    print(f"===== t={t // 1000}s =====")
    for c in comps:
        r = [d(x) for x in getattr(c, "resources", ())]
        plan = getattr(c, "_plan", None) or ()
        line = plan[c._line_nb] if c._line_nb < len(plan) else "?"
        workers = list(getattr(c, "_workers", ()) or ())
        jobs = {}
        for u in workers:
            jobs[job_of(u)] = jobs.get(job_of(u), 0) + 1
        farms = [
            (d(getattr(u, "resource_qty", 0)), getattr(u, "current_production_mode", None))
            for u in getattr(c, "units", ()) or ()
            if getattr(u, "type_name", "") == "farm"
        ]
        blds = sorted(
            getattr(u, "type_name", "?")
            for u in getattr(c, "units", ()) or ()
            if getattr(u, "is_a_building", False)
        )
        head = c._population_headroom()
        missing = c.missing_resources(PEASANT_COST)
        saving = c._saving_food_for_age()
        reserve = c._plan_expensive_wood_reserve(ignore_age_defer=True)
        would_spend_farm = c._would_spend_past_plan_building(
            FARM_COST, ignore_age_defer=True
        )
        print(f"  {getattr(c, 'faction', '?'):>9} line={c._line_nb} {line!r} res={r}")
        print(f"      workers={len(workers)} nb_peasant={c.nb('peasant')} "
              f"pop_head={head} avail={c.available_population} "
              f"used={c.used_population} houses={c.nb('house')}")
        print(f"      jobs={jobs}")
        print(f"      bld={blds} farms={farms}")
        print(f"      saving_food={saving} reserve={d(reserve)} "
              f"keep_lumber={c._keep_lumberjacks()} "
              f"wood_cap={c._wood_gather_worker_cap(len(workers))} "
              f"on_wood={c._count_gatherers_for_resource(1)}")
        print(f"      peasant_missing={list(missing)} "
              f"would_spend_past_farm={would_spend_farm} "
              f"hold_extra={c._should_hold_extra_workers(len(workers), 'peasant')} "
              f"farm_target={c._target_resource_building_count(2)}")
