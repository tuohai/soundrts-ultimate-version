# -*- coding: utf-8 -*-
"""jl3: why are the 12 orchards invisible to the AI?"""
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
    from soundrts.worldresource import Deposit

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

def w_squares(w):
    return list(getattr(w, "squares", ()) or ())


orchards = []
for sq in w_squares(world):
    for o in getattr(sq, "objects", ()) or ():
        if getattr(o, "type_name", None) == "orchard":
            orchards.append(o)
print(f"=== {len(orchards)} orchards on the map ===")
for o in orchards:
    print(
        f"    ({o.place.x},{o.place.y}) qty={o.qty} "
        f"resource_type={getattr(o,'resource_type',None)} "
        f"qty_max={getattr(o,'qty_max',None)} "
        f"regen={getattr(o,'resource_regen',None)}"
    )

for c in comps:
    tc = None
    for u in getattr(c, "units", []) or []:
        if getattr(u, "type_name", None) in ("town_center", "frank_town_center"):
            tc = u
            break
    print(f"\n=== {c.faction} TC=({tc.place.x},{tc.place.y}) ===")
    for o in orchards:
        d = ((o.place.x - tc.place.x) ** 2 + (o.place.y - tc.place.y) ** 2) ** 0.5
        in_perc = o in getattr(c, "perception", set())
        in_mem = o in getattr(c, "memory", set())
        print(
            f"    ({o.place.x},{o.place.y}) dist={d/6000:.1f}tiles qty={o.qty//1000} "
            f"perc={in_perc} mem={in_mem} gather_ok={c._gather_target_ok(o)}"
        )
