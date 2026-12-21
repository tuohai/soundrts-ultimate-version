# -*- coding: utf-8 -*-
"""jl3: why is wood frozen?  Trace the wood workers' gather state."""
from __future__ import annotations

import logging
import os
import sys
import warnings
from collections import Counter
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

last_wood = None
last = -1
while world.time < 13 * 60 * 1000:
    world.update()
    if world.time - last < 60 * 1000:
        continue
    last = world.time
    c = TARGET
    r = list(getattr(c, "resources", []) or [])
    wood = r[1] // 1000 if len(r) > 1 else 0
    food = r[2] // 1000 if len(r) > 2 else 0
    delta = "" if last_wood is None else f" d_wood={wood - last_wood:+d}"
    last_wood = wood
    farms = []
    for u in getattr(c, "units", ()) or ():
        if getattr(u, "type_name", None) != "farm":
            continue
        farms.append(
            (
                getattr(u, "id", None),
                int(getattr(u, "resource_qty", 0) or 0),
                getattr(u, "current_production_mode", None),
                bool(getattr(u, "is_producing", False)),
                [getattr(o, "keyword", None) for o in (getattr(u, "orders", None) or ())],
            )
        )
    workers = []
    for w in getattr(c, "_workers", ()) or ():
        orders = getattr(w, "orders", None) or ()
        o = orders[0] if orders else None
        kw = getattr(o, "keyword", None)
        if kw != "gather":
            continue
        tgt = getattr(o, "target", None)
        tn = getattr(getattr(tgt, "type", None), "type_name", None) or getattr(
            tgt, "type_name", None
        )
        idx = c._target_resource_index(tgt)
        cargo = getattr(w, "cargo", None)
        cq = cargo[1] // 1000 if cargo else 0
        workers.append(
            (
                idx,
                tn,
                getattr(o, "mode", None),
                cq,
                int(getattr(tgt, "resource_qty", 0) or 0),
                getattr(getattr(w, "place", None), "x", "?"),
            )
        )
    print(f"=== t={world.time//60000}m{world.time%60000//1000:02d}s w={wood} f={food}{delta}")
    print(f"    farms={farms}")
    print(f"    gatherers(idx,tgt,mode,cargo,tgt_qty,x)={workers}")
    sys.stdout.flush()
