# -*- coding: utf-8 -*-
"""jl3: count gather-order re-issues per minute for every intermediate AI."""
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

# Count gather-order re-issues per AI by wrapping take_order on the creatures.
from soundrts.worldunit import Creature

_orig_take = Creature.take_order
gather_reissues = Counter()
food_gained = Counter()
prev_food = {}


def patched_take(self, order, *a, **k):
    try:
        pl = getattr(self, "player", None)
        if pl in comps and order and str(order[0]) == "gather":
            gather_reissues[pl.faction] += 1
    except Exception:
        pass
    return _orig_take(self, order, *a, **k)


Creature.take_order = patched_take

MINUTE = 60 * 1000
next_mark = MINUTE
while world.time < 14 * MINUTE:
    world.update()
    for c in comps:
        r = list(getattr(c, "resources", []) or [])
        f = r[2] // 1000 if len(r) > 2 else 0
        prev_food[c.faction] = f
    if world.time >= next_mark:
        m = next_mark // MINUTE
        parts = []
        for c in comps:
            parts.append(
                f"{c.faction[:4]}: food={prev_food.get(c.faction,0):4d} "
                f"reissue={gather_reissues[c.faction]:4d} "
                f"vils={len(getattr(c,'_workers',()) or ())}"
            )
        print(f"{m:2d}m | " + " | ".join(parts))
        sys.stdout.flush()
        for c in comps:
            gather_reissues[c.faction] = 0
        next_mark += MINUTE
