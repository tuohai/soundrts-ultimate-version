# -*- coding: utf-8 -*-
"""jl3: buildings over time + the current plan line / missing resources."""
from pathlib import Path
import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from soundrts import config

config.mods = "aoe2"

from soundrts.lib.resource import res

res.set_mods("aoe2")
res.load_rules_and_ai()

from soundrts.definitions import VIRTUAL_TIME_INTERVAL
from soundrts.lib.nofloat import PRECISION
from soundrts.world import World
from soundrts.worldclient import DummyClient
from soundrts.worldplayercomputer import Computer

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * PRECISION)
world._build_map()

clients = []
for i, (fac, ai) in enumerate(
    [("britons", "intermediate"), ("franks", "intermediate"), ("chinese", "intermediate"), ("mongols", "intermediate")],
    start=1,
):
    c = DummyClient(ai)
    c.faction = fac
    c.alliance = str(i)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p
    for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

LIMIT = int(sys.argv[1]) * 60 * 1000 if len(sys.argv) > 1 else 16 * 60 * 1000
ticks = int(LIMIT / VIRTUAL_TIME_INTERVAL)
next_log = 0

for i in range(ticks):
    world.update()
    t = world.time
    if t >= next_log:
        next_log += 120 * 1000
        for c in comps:
            blds = {}
            for u in c.units:
                tn = getattr(u, "type_name", "")
                if getattr(u, "is_a_building", False):
                    blds[tn] = blds.get(tn, 0) + 1
                elif u.__class__.__name__ == "BuildingSite":
                    t2 = getattr(getattr(u, "type", None), "__name__", "?")
                    blds["site:" + t2] = blds.get("site:" + t2, 0) + 1
            line = getattr(c, "_line_nb", None)
            try:
                names = list(c._iter_current_get_line_types())
            except Exception:
                names = []
            try:
                unmet = list(c._plan_unmet_phase_names(lookahead=True))
            except Exception:
                unmet = []
            print(
                f"t={t/1000:5.0f}s {c.faction:9s} f={c.resources[2]//PRECISION:4d} "
                f"wd={c.resources[1]//PRECISION:4d} g={c.resources[0]//PRECISION:4d} "
                f"line={line} unmet={unmet} blds={blds}"
            )
        print()
