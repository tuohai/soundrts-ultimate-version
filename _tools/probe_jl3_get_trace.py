# -*- coding: utf-8 -*-
"""jl3: why is the lumbermill *placement* not happening?

``get(1, "lumbermill")`` is issued (spend_blocked is False) but no lumbermill
appears.  This probe traces every ``get`` for the lumbermill and every
"build" order, and reports where the AI tried to place it.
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

# Trace the plan's get() calls and the resulting build orders.
gets = []
_orig_get = Computer.get


def patched_get(self, nb, type_name, *a, **k):
    r = _orig_get(self, nb, type_name, *a, **k)
    if self is FR:
        gets.append((world.time // 1000, type_name, r))
    return r


Computer.get = patched_get

_orig_take = Creature.take_order


def patched_take(self, order, *a, **k):
    pl = getattr(self, "player", None)
    if pl is FR and order:
        kw = str(order[0])
        if kw in ("build", "repair"):
            gets.append((world.time // 1000, f"ORDER {kw} {order[1:]}", None))
    return _orig_take(self, order, *a, **k)


Creature.take_order = patched_take

# Watch the plan line advance.
last_line = None
last = -1
while world.time < 12 * 60 * 1000:
    world.update()
    if world.time - last < 60 * 1000:
        continue
    last = world.time
    try:
        line = (FR.plan or [])[getattr(FR, "_line_nb", 0)]
    except Exception:
        line = "?"
    if line != last_line:
        print(f"t={world.time // 60000:2d}m PLAN LINE -> {line!r}")
        last_line = line
    print(f"  t={world.time // 60000:2d}m recent gets: {gets[-6:]}")
    sys.stdout.flush()
