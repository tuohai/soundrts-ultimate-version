"""AoE2 jl3: worker assignment, farm count/positions/qty, and wood income."""
from __future__ import annotations

import logging
import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
logging.disable(logging.CRITICAL)
sys.argv = [sys.argv[0]]

from soundrts import config
from soundrts.definitions import VIRTUAL_TIME_INTERVAL, rules
from soundrts.lib.nofloat import PRECISION
from soundrts.lib.resource import res

config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

from soundrts.world import World
from soundrts.worldclient import DummyClient
from soundrts.worldplayercomputer import Computer

MAP = sys.argv[1] if len(sys.argv) > 1 else "jl3.txt"
MINUTES = float(sys.argv[2]) if len(sys.argv) > 2 else 26
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 42
EVERY = float(sys.argv[4]) if len(sys.argv) > 4 else 2.0

root = Path(__file__).resolve().parents[1]
p = root / "mods" / "aoe2" / "multi" / MAP

world = World([], SEED)
world._parse_map(p.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * PRECISION)
world._build_map()
p1 = DummyClient("intermediate")
p1.faction = "britons"
p1.alliance = "1"
p2 = DummyClient("intermediate")
p2.faction = "franks"
p2.alliance = "2"
world.populate_map([p1, p2], random_starts=False, equivalents=True)

comps = [
    x for x in world.players if isinstance(x, Computer) and getattr(x, "AI_type", None) == "intermediate"
]

limit_ms = int(MINUTES * 60 * 1000)
ticks = int(limit_ms / VIRTUAL_TIME_INTERVAL)
step = int(EVERY * 1000)
next_report = 0
prev = {}
for i in range(ticks):
    world.update()
    if world.time >= next_report:
        next_report += step
        for c in comps:
            rl = list(getattr(c, "resources", []) or [])
            disp = [round(x / PRECISION, 1) for x in rl]
            key = id(c)
            d = {}
            if key in prev:
                dt = (world.time - prev[key][0]) / 1000.0
                if dt > 0:
                    d = {k: round((disp[i] - prev[key][1][i]) / dt, 2) for i, k in enumerate("gwfs")}
            prev[key] = (world.time, disp)
            vil = [u for u in c.units if getattr(u, "type_name", "") in ("peasant", "frank_villager")]
            farms = [u for u in c.units if getattr(u, "is_a_building", False) and getattr(u, "auto_cultivate", 0)]
            lums = [u for u in c.units if getattr(u, "is_a_building", False) and "lumber" in (getattr(u, "type_name", "") or "")]
            info = []
            for f in farms:
                q = getattr(f, "resource_qty", None)
                info.append(f"{getattr(f,'type_name','?')}@{(f.place.x, f.place.y) if getattr(f,'place',None) else None} qty={q}")
            # worker tasks
            tasks = {}
            for w in vil:
                o = getattr(w, "order", None)
                kw = getattr(o, "keyword", None) if o else None
                tasks[kw] = tasks.get(kw, 0) + 1
            print(
                f"t={world.time/1000:6.0f}s {getattr(c,'faction','?'):9s} res={disp} rate={d} "
                f"vil={len(vil)} tasks={tasks} farms={info} lums={[getattr(l,'type_name') for l in lums]}"
            )
    if any("feudal_age" in (getattr(c, "upgrades", None) or []) for c in comps):
        print("FEUDAL at", world.time / 1000, "s")
        break
