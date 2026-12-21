# -*- coding: utf-8 -*-
"""jl3: the food economy, measured per AI.

Feudal costs 500 food.  This probe reports, per AI:
  * food actually banked per minute
  * how many food workers there are
  * where they drop off (the mill must be next to the farms, as in AoE2)
  * how much of their time is spent walking
"""
from __future__ import annotations

import logging
import os
import sys
import warnings
from collections import Counter, defaultdict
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

prev = {}
modes = defaultdict(Counter)
last = -1
while world.time < 14 * 60 * 1000:
    world.update()
    for c in comps:
        for u in getattr(c, "_workers", ()) or ():
            orders = getattr(u, "orders", None) or ()
            o = orders[0] if orders else None
            if getattr(o, "keyword", None) != "gather":
                continue
            tgt = getattr(o, "target", None)
            rt = getattr(tgt, "resource_type", None)
            if rt not in ("resource2", "resource3"):
                continue
            modes[c.faction][(rt, getattr(o, "mode", None) or "?")] += 1
    if world.time - last < 60 * 1000:
        continue
    last = world.time
    for c in comps:
        r = list(getattr(c, "resources", []) or [])
        food = r[2] // 1000 if len(r) > 2 else 0
        wood = r[1] // 1000 if len(r) > 1 else 0
        p = prev.get(c.faction, (food, wood))
        prev[c.faction] = (food, wood)
        # mill/farm adjacency
        mills = []
        farms = []
        for u in getattr(c, "units", ()) or ():
            tn = getattr(u, "type_name", None) or ""
            if tn.endswith("mill"):
                mills.append(u)
            if tn == "farm":
                farms.append(u)
        adj = []
        for f in farms:
            for m in mills:
                d = int(
                    ((f.x - m.x) ** 2 + (f.y - m.y) ** 2) ** 0.5 / PRECISION
                )
                adj.append(d)
        fw = sum(
            1
            for u in getattr(c, "_workers", ()) or ()
            for o in (getattr(u, "orders", None) or ())
            if getattr(o, "keyword", None) == "gather"
            and getattr(getattr(o, "target", None), "resource_type", None) == "resource3"
        )
        ww = sum(
            1
            for u in getattr(c, "_workers", ()) or ()
            for o in (getattr(u, "orders", None) or ())
            if getattr(o, "keyword", None) == "gather"
            and getattr(getattr(o, "target", None), "resource_type", None) == "resource2"
        )
        print(
            f"t={world.time // 60000:2d}m {c.faction:8s} food={food:4d} "
            f"(+{food - p[0]:3d}/min) wood={wood:4d} fw={fw} ww={ww} "
            f"farms={len(farms)} mills={len(mills)} farm_to_mill={sorted(adj)[:6]}"
        )
    print()
    sys.stdout.flush()

print("=== gather-mode tick counts ===")
for fac, ctr in modes.items():
    print(f"  {fac}:")
    for k, v in ctr.most_common():
        print(f"    {k} -> {v}")
