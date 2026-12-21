# -*- coding: utf-8 -*-
"""jl3: where does the wood go?

Tracks, per minute: wood stock, lumberjack count, farm count, idle farms,
and every wood *spend* (recultivate / build / train) so we can see what
drains the 175-wood barracks budget.
"""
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
    from soundrts.worldunit import Creature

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
FR = [c for c in comps if c.faction == "franks"][0]

# --- watch every "start_automatic_cultivate" (recultivate) order ---
recultivates = Counter()
_orig_take = Creature.take_order


def patched(self, order, *a, **k):
    pl = getattr(self, "player", None)
    if pl is FR and order:
        kw = str(order[0])
        if kw == "start_automatic_cultivate":
            recultivates[world.time // 60000] += 1
        elif kw == "build":
            recultivates[("build", world.time // 60000)] += 1
    return _orig_take(self, order, *a, **k)


Creature.take_order = patched

last = -1
while world.time < 20 * 60 * 1000:
    world.update()
    if world.time - last < 60 * 1000:
        continue
    last = world.time
    m = world.time // 60000
    r = list(getattr(FR, "resources", []) or [])
    wood = r[1] // 1000 if len(r) > 1 else 0
    food = r[2] // 1000 if len(r) > 2 else 0
    farms = [
        u
        for u in getattr(FR, "units", ()) or ()
        if getattr(u, "auto_cultivate", 0)
    ]
    idle = sum(1 for u in farms if getattr(u, "resource_qty", 0) <= 0)
    woodw = 0
    for u in getattr(FR, "_workers", ()) or ():
        orders = getattr(u, "orders", None) or ()
        o = orders[0] if orders else None
        if getattr(o, "keyword", None) == "gather":
            tgt = getattr(o, "target", None)
            if getattr(tgt, "resource_type", None) == "resource2":
                woodw += 1
    print(
        f"t={m:2d}m wood={wood:4d} food={food:4d} vils={len(getattr(FR,'_workers',()) or ())} "
        f"woodw={woodw} farms={len(farms)}(idle={idle}) recult_this_min={recultivates[m]}"
    )
    sys.stdout.flush()

print("\nrecultivate counts per minute:", dict(recultivates))
