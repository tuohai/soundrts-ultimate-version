# -*- coding: utf-8 -*-
"""jl3: distances in SQUARES, not pixels.

The map is 7x7 squares (49 squares), each square ``square_width`` units
wide.  Earlier probes divided raw distances by PRECISION (1000) and called
the result "tiles" — wrong.  This probe reports real square distances for:
  * town center -> wood deposit
  * mill -> farm
  * farm -> town center (the drop-off the food worker walks to)
"""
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
SW = world.square_width
print(f"square_width = {SW} units; map = {len(world.squares)} squares")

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


def sqdist(a, b):
    """Euclidean distance in square units."""
    return ((a.x - b.x) ** 2 + (a.y - b.y) ** 2) ** 0.5 / SW


last = -1
while world.time < 8 * 60 * 1000:
    world.update()
    if world.time - last < 60 * 1000:
        continue
    last = world.time
    for c in comps:
        tc = None
        mill = None
        farms = []
        for u in getattr(c, "units", ()) or ():
            tn = getattr(u, "type_name", None) or ""
            if tn.endswith("town_center"):
                tc = u
            elif tn.endswith("mill"):
                mill = u
            elif tn == "farm":
                farms.append(u)
        if tc is None:
            continue
        # Which square does the wood deposit sit on?
        dep_sq = None
        for o in c.perception.union(c.memory):
            if getattr(o, "resource_type", None) != "resource2":
                continue
            if getattr(o, "qty", 0) <= 0:
                continue
            dep_sq = o.place
            break
        parts = []
        if dep_sq is not None:
            parts.append(f"tc->wood={sqdist(tc.place, dep_sq):.2f}sq")
        if mill is not None:
            parts.append(f"tc->mill={sqdist(tc.place, mill.place):.2f}sq")
            if farms:
                fd = min(sqdist(mill.place, f.place) for f in farms)
                parts.append(f"mill->farm(min)={fd:.2f}sq")
                td = min(sqdist(tc.place, f.place) for f in farms)
                parts.append(f"tc->farm(min)={td:.2f}sq")
        print(f"t={world.time // 60000:2d}m {c.faction:8s} " + " ".join(parts))
    print()
    sys.stdout.flush()
