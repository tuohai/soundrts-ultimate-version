# -*- coding: utf-8 -*-
"""jl3: where does the franks food come from, and how many farms exist?"""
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


def fmt(ms):
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


def tgt_name(t):
    if t is None:
        return "None"
    return f"{getattr(t, 'type_name', '?')}/{getattr(t, 'resource_type', '-')}"


last = -1
while world.time < 18 * 60 * 1000:
    world.update()
    if world.time - last >= 120 * 1000:
        last = world.time
        c = comps[0]
        res_list = list(getattr(c, "resources", []) or [])
        food = res_list[2] if len(res_list) > 2 else 0
        wood = res_list[1] if len(res_list) > 1 else 0
        targets = Counter()
        for u in getattr(c, "_workers", ()) or ():
            o = getattr(u, "orders", None) or ()
            if o and getattr(o[0], "keyword", None) == "gather":
                targets[tgt_name(getattr(o[0], "target", None))] += 1
            elif o:
                targets["<" + getattr(o[0], "keyword", "?") + ">"] += 1
            else:
                targets["<idle>"] += 1
        farms = [u for u in c.units if getattr(u, "type_name", "") == "farm"]
        farmstate = [
            (
                int(getattr(u, "resource_qty", 0) / 1000),
                getattr(u, "is_producing", None),
                getattr(u, "current_production_mode", None),
                len(getattr(u, "orders", None) or []),
            )
            for u in farms
        ]
        print(
            f"t={fmt(world.time):8s} food={int(food/1000):4d} wood={int(wood/1000):4d} "
            f"farms={len(farms)} target_farms={c._target_resource_building_count(2)} "
            f"farmstate={farmstate}"
        )
        print(f"        worker targets: {dict(targets)}")
        sys.stdout.flush()
