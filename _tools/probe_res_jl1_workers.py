"""res jl1 beginner: dump worker order modes / cargo / chosen targets."""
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
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer

    sys.argv = saved

logging.disable(logging.WARNING)
config.mods = ""
res.set_mods("")
res.load_rules_and_ai()

MAP = ROOT / "res" / "multi" / "jl1.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 4

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()

faction = rules.factions[0] if rules.factions else "human_faction"
human = DummyClient("timers")
human.faction = faction
human.alliance = "1"
cpu = DummyClient("beginner")
cpu.faction = faction
cpu.alliance = "2"
world.populate_map([human, cpu], random_starts=False)

comp = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "beginner"
][0]

last = [0]
for _ in range(int((MINUTES * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
    world.update()
    t = world.time
    if t - last[0] < 30000:
        continue
    last[0] = t
    workers = list(getattr(comp, "_workers", ()) or ())
    print(
        f"== t={t//1000}s res={[round(x/1000) for x in comp.resources[:3]]} "
        f"workers={len(workers)} line={getattr(comp,'_line_nb',None)} "
        f"upgrades={list(getattr(comp,'upgrades',[]) or [])}"
    )
    for w in workers:
        orders = getattr(w, "orders", None) or ()
        o = orders[0] if orders else None
        go = getattr(w, "current_order", None)
        cargo = getattr(w, "cargo", None)
        print(
            f"    w{id(w)} orders={[ (getattr(x,'keyword',None), getattr(getattr(x,'target',None),'type_name',None), getattr(x,'mode',None)) for x in orders ]}"
            f" cargo={cargo}"
        )
    # what targets are reachable?
    for idx in (0, 1, 2):
        t_ = comp._choose_gather_target(workers[0] if workers else None, resource_indices=[idx]) if workers else None
        print(f"      choose_gather_target(res{idx}) -> {getattr(t_,'type_name',None)}")
    print(
        f"      keep_lumberjacks={comp._keep_lumberjacks()} "
        f"wood_cap={comp._wood_gather_worker_cap(len(workers))} "
        f"before_first_exp_food={comp._before_first_expensive_food_age()} "
        f"reserve={comp._plan_expensive_wood_reserve(ignore_age_defer=True)} "
        f"plan_wood_bldg={comp._plan_wood_building_cost(ignore_age_defer=True)} "
        f"age_missing={comp._age_up_missing_resource_types()}"
    )
