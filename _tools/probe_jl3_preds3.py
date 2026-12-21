# -*- coding: utf-8 -*-
"""jl3: probe the predicates used for the wood/food conflict resolution."""
from __future__ import annotations

import logging
import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

logging.getLogger().setLevel(logging.CRITICAL)
for _n in ("warning", "info", "debug", "error"):
    setattr(logging, _n, lambda *a, **k: None)

saved = sys.argv
sys.argv = [sys.argv[0]]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config

    config.debug_mode = 0
    config.mods = "aoe2"
    from soundrts.lib.resource import res

    res.set_mods("aoe2")
    res.load_rules_and_ai()
    from soundrts.lib.nofloat import PRECISION
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient
    from soundrts.worldplayercomputer import Computer

sys.argv = saved

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"


class _StubInterface:
    def queue_srv_event(self, *a, **k):
        pass

    def __getattr__(self, n):
        return lambda *a, **k: None


world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * PRECISION)
world._build_map()
human = DirectClient("idle_human", None)
human.faction = "britons"
human.alliance = "1"
human.interface = _StubInterface()
clients = [human]
for i, fac in enumerate(["franks", "chinese", "mongols"]):
    c = DummyClient("intermediate")
    c.faction = fac
    c.alliance = str(i + 2)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p.client, "AI_type", None) == "intermediate"
]
TARGET = comps[0]

last = -1
while world.time < 10 * 60 * 1000:
    world.update()
    if world.time - last < 90 * 1000:
        continue
    last = world.time
    c = TARGET
    r = list(getattr(c, "resources", []) or [])
    pg, pw = c._plan_next_production_building_cost(ignore_age_defer=True)
    try:
        phases = c._plan_unmet_phase_names(lookahead=True)
    except Exception:
        phases = []
    print(
        f"t={world.time//60000}m{world.time%60000//1000:02d}s "
        f"w={r[1]//1000} f={r[2]//1000} "
        f"plan_pg={pg//1000 if pg else 0} plan_pw={pw//1000 if pw else 0} "
        f"low_thr_food={c._resource_low_threshold(2)//1000} "
        f"keep_lj={c._keep_lumberjacks()} "
        f"farm_need={c._farm_engine_wood_need()//1000} "
        f"reserve={c._plan_expensive_wood_reserve(ignore_age_defer=True)//1000} "
        f"phases={phases} "
        f"farm_target={c._target_resource_building_count(2)} "
        f"farms={sum(1 for u in (getattr(c,'units',None) or []) if getattr(u,'type_name',None)=='farm')}"
    )
    sys.stdout.flush()
