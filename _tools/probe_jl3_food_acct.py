# -*- coding: utf-8 -*-
"""jl3: account for every food unit that enters or leaves the Chinese stock."""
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
    from soundrts.worldplayerbase.resources import ResourcesMixin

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
CN = [c for c in comps if c.faction == "chinese"][0]

inflow = Counter()
outflow = Counter()

_orig_store = ResourcesMixin.store


def store(self, resource_type, qty):
    if self is CN and resource_type == "resource3":
        inflow["store"] += qty // 1000
    return _orig_store(self, resource_type, qty)


_orig_pay = ResourcesMixin.pay


def pay(self, cost):
    if self is CN and len(cost) > 2 and cost[2]:
        # Figure out what is being paid for.
        names = []
        for u in self.units:
            c = getattr(u, "cost", None)
            if c and len(c) > 2 and c[2] == cost[2]:
                names.append(getattr(u, "type_name", "?"))
        for p in getattr(self, "budget", []) or ():
            names.append(f"budget:{getattr(p, 'type_name', '?')}")
        outflow[tuple(sorted(set(names))[:4])] += cost[2] // 1000
    return _orig_pay(self, cost)


ResourcesMixin.store = store
ResourcesMixin.pay = pay

last = -1
while world.time < 12 * 60 * 1000:
    world.update()
    if world.time - last < 60 * 1000:
        continue
    last = world.time
    food = CN.resources[2] // 1000 if len(CN.resources) > 2 else 0
    print(
        f"t={world.time // 60000:2d}m food={food:4d} "
        f"in={dict(inflow)} out={dict(outflow)}"
    )
    sys.stdout.flush()
