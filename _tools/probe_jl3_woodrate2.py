# -*- coding: utf-8 -*-
"""jl3: the wood income rate, measured.

For each AI: the number of lumberjacks, the distance from the town to the
nearest wood pile, and the wood actually collected per minute.  This is the
number that decides whether the 175-wood barracks is reachable at all.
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

prev_wood = {}
last = -1
while world.time < 16 * 60 * 1000:
    world.update()
    if world.time - last < 60 * 1000:
        continue
    last = world.time
    for c in comps:
        r = list(getattr(c, "resources", []) or [])
        wood = r[1] // 1000 if len(r) > 1 else 0
        prev = prev_wood.get(c.faction, wood)
        prev_wood[c.faction] = wood
        woodw = 0
        farmw = 0
        for u in getattr(c, "_workers", ()) or ():
            orders = getattr(u, "orders", None) or ()
            o = orders[0] if orders else None
            if getattr(o, "keyword", None) == "gather":
                tgt = getattr(o, "target", None)
                rt = getattr(tgt, "resource_type", None)
                if rt == "resource2":
                    woodw += 1
                elif rt == "resource3":
                    farmw += 1
        blds = sorted(
            {
                getattr(u, "type_name", "?")
                for u in getattr(c, "units", ()) or ()
                if getattr(u, "is_a_building", False)
            }
        )
        print(
            f"t={world.time // 60000:2d}m {c.faction:8s} wood={wood:4d} "
            f"d_wood={wood - prev:+4d} woodw={woodw} farmw={farmw} "
            f"vils={len(getattr(c,'_workers',()) or ())} blds={blds}"
        )
    print()
    sys.stdout.flush()
