"""jl3: farm engine health — cultivated vs depleted farms, wood reserve.

Usage: python _tools/probe_jl3_farmhealth.py [minutes]
"""
from __future__ import annotations

import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
    from soundrts.lib.nofloat import PRECISION as P
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer
sys.argv = saved

config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 20

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * P)
world._build_map()

clients = []
for i, fac in enumerate(["britons", "franks", "chinese", "mongols"], start=1):
    c = DummyClient("intermediate")
    c.faction = fac
    c.alliance = str(i)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]


def farm_state(c):
    cult = depl = 0
    for u in c.units:
        if getattr(u, "type_name", None) not in ("farm",):
            continue
        mode = getattr(u, "current_production_mode", None)
        if mode is None:
            cult += 1
        else:
            depl += 1
    return cult, depl


last = -1
for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
    world.update()
    minute = int(world.time / 60000)
    if minute == last:
        continue
    last = minute
    if minute % 2:
        continue
    for c in comps:
        cult, depl = farm_state(c)
        reserve = c._plan_expensive_wood_reserve(ignore_age_defer=True)
        print(
            f"t={minute:3d}m {c.faction:9s} wood={c.resources[1]//P:4d} "
            f"reserve={reserve//P if reserve else 0:4d} "
            f"farms cult={cult} depl={depl} "
            f"cult_missing_wood={c._cultivate_missing_wood()//P if c._cultivate_missing_wood() else 0} "
            f"need_farm_wood={c._need_farm_engine_wood()} "
            f"farm_engine_running={c._farm_engine_running()} "
            f"keep_lumber={c._keep_lumberjacks()} "
            f"food={c.resources[2]//P:4d}"
        )
