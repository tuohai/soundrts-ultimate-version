# -*- coding: utf-8 -*-
"""jl3: where are the TC / mill / farms / wood deposit for each AI?"""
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

for c in comps:
    print(f"=== {c.faction} ===")
    tc = None
    for u in c.units:
        tn = getattr(u, "type_name", None)
        if tn and "town_center" in tn:
            tc = u
    home = getattr(tc, "place", None)
    print(f"  TC at ({getattr(home,'x',None)},{getattr(home,'y',None)})")
    for u in c.units:
        tn = getattr(u, "type_name", None)
        if tn in ("farm", "mill"):
            p = getattr(u, "place", None)
            print(f"  {tn} at ({getattr(p,'x',None)},{getattr(p,'y',None)})")
    for o in list(getattr(c, "perception", ()) or ()):
        if isinstance(o, Deposit) and getattr(o, "resource_type", None) == "resource2":
            p = getattr(o, "place", None)
            print(f"  wood deposit at ({getattr(p,'x',None)},{getattr(p,'y',None)}) qty={getattr(o,'qty',None)}")
    for o in list(getattr(c, "perception", ()) or ()):
        if isinstance(o, Deposit) and getattr(o, "resource_type", None) == "resource3":
            p = getattr(o, "place", None)
            print(f"  food deposit at ({getattr(p,'x',None)},{getattr(p,'y',None)})")
