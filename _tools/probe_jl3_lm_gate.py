# -*- coding: utf-8 -*-
"""jl3: the lumbermill question.

The franks AI never builds a lumbermill even though its woods are 12-24
tiles from the town center.  This probe answers *why*: it walks every gate
that could block the placement and reports the value each gate sees.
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
FR = [c for c in comps if c.faction == "franks"][0]

last = -1
while world.time < 16 * 60 * 1000:
    world.update()
    if world.time - last < 120 * 1000:
        continue
    last = world.time
    r = list(getattr(FR, "resources", []) or [])
    wood = r[1] // 1000 if len(r) > 1 else 0
    try:
        storage = FR._storage_type_for_resource(1)
        nb_lm = FR.nb(storage)
        f_lm = FR.future_nb(storage)
        has = FR._has_storage_for_resource(1)
        blocked = FR._warehouse_spend_blocked_by_wood_reserve(
            (0, 100, 0, 0), stores=("resource2",)
        )
        reserve = FR._plan_expensive_wood_reserve(ignore_age_defer=True) // 1000
        below = FR._wood_below_pending_building()
    except Exception as e:
        storage = nb_lm = f_lm = has = blocked = reserve = below = f"ERR {e}"
    print(
        f"t={world.time // 60000:2d}m wood={wood:4d} "
        f"lumbermill(nb={nb_lm},future={f_lm}) has_storage={has} "
        f"spend_blocked={blocked} reserve={reserve} wood_below={below}"
    )
    sys.stdout.flush()
