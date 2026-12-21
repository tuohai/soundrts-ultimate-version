"""AoE2 jl3: what does each villager actually gather, and from where?"""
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
EVERY = float(sys.argv[4]) if len(sys.argv) > 4 else 30.0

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
next_report = 0
for i in range(ticks):
    world.update()
    if world.time >= next_report:
        next_report += int(EVERY * 1000)
        for c in comps:
            rl = list(getattr(c, "resources", []) or [])
            disp = [round(x / PRECISION, 1) for x in rl]
            vil = [u for u in c.units if getattr(u, "type_name", "") in ("peasant", "frank_villager")]
            rows = []
            for w in vil:
                o = getattr(w, "order", None)
                kw = getattr(o, "keyword", None) if o is not None else None
                tgt = getattr(o, "target", None) if o is not None else None
                tname = getattr(tgt, "type_name", None) or getattr(tgt, "resource_type", None) or "?"
                rows.append(f"{kw}:{tname}")
            farms = []
            for u in c.units:
                if getattr(u, "is_a_building", False) and getattr(u, "auto_cultivate", 0):
                    farms.append((getattr(u, "type_name", "?"), getattr(u, "resource_qty", None)))
            # what does the gather chooser see?
            try:
                ratios = [c._resource_need_ratio(i) for i in range(4)]
            except Exception as e:
                ratios = str(e)
            try:
                known = [
                    (getattr(d, "type_name", None) or getattr(d, "resource_type", "?"),
                     c._target_resource_index(d))
                    for d in c._known_ok_deposits()
                ]
            except Exception as e:
                known = str(e)
            print(f"t={world.time/1000:6.0f}s {getattr(c,'faction','?'):9s} res={disp} ratios={ratios}")
            print(f"      workers={rows}")
            print(f"      farms={farms}")
            print(f"      known_deposits={known}")
    if any("feudal_age" in (getattr(c, "upgrades", None) or []) for c in comps):
        print("FEUDAL at", world.time / 1000, "s")
        break
