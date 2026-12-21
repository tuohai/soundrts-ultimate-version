# -*- coding: utf-8 -*-
"""jl3: which farm does each worker target? Is the load spread?"""
from __future__ import annotations

import collections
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


def fmt(ms):
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


last = -1
while world.time < 20 * 60 * 1000:
    world.update()
    if world.time - last < 60 * 1000:
        continue
    last = world.time
    farms = {}
    for u in (getattr(TARGET, "units", ()) or ()):
        if getattr(u, "auto_cultivate", 0):
            farms[id(u)] = (
                getattr(u, "id", "?"),
                getattr(u, "resource_qty", 0),
                getattr(getattr(u, "place", None), "x", "?"),
                getattr(getattr(u, "place", None), "y", "?"),
            )
    assign = collections.Counter()
    for u in getattr(TARGET, "_workers", ()) or ():
        orders = getattr(u, "orders", None) or ()
        if not orders:
            continue
        o = orders[0]
        tgt = getattr(o, "target", None)
        if getattr(o, "keyword", None) == "gather" and tgt is not None:
            if TARGET._target_resource_index(tgt) == 2:
                assign[id(tgt)] += 1
    res_list = list(getattr(TARGET, "resources", []) or [])
    food = res_list[2] if len(res_list) > 2 else 0
    print(f"=== t={fmt(world.time)} food={int(food/1000)}")
    for fid, (nid, qty, x, y) in farms.items():
        print(
            f"    farm {nid}@({x},{y}) qty={qty} workers={assign.get(fid, 0)}"
        )
    sys.stdout.flush()
