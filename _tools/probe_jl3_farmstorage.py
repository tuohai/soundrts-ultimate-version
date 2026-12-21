# -*- coding: utf-8 -*-
"""jl3: prove where food harvested from a farm is actually stored.

For every worker that carries food, report:
  * the gather target type (farm / orchard / deposit),
  * the storage building the worker walked to (its type_name),
  * whether that storage is a farm.

A farm must NEVER be the storage: it has no ``storable_resource_types``.
"""
from pathlib import Path
import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from soundrts import config

config.mods = "aoe2"
from soundrts.lib.resource import res

res.set_mods("aoe2")
res.load_rules_and_ai()

from soundrts.definitions import VIRTUAL_TIME_INTERVAL
from soundrts.lib.nofloat import PRECISION
from soundrts.world import World
from soundrts.worldclient import DummyClient
from soundrts.worldplayercomputer import Computer

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * PRECISION)
world._build_map()

clients = []
for i, (fac, ai) in enumerate(
    [("britons", "intermediate"), ("franks", "intermediate"),
     ("chinese", "intermediate"), ("mongols", "intermediate")],
    start=1,
):
    c = DummyClient(ai)
    c.faction = fac
    c.alliance = str(i)
    clients.append(c)
world.populate_map(clients, random_starts=False, equivalents=True)

comps = [
    p for p in world.players
    if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
]

import logging

logging.getLogger().setLevel(logging.CRITICAL)
try:
    from soundrts.lib import log as _log

    for _n in ("warning", "info", "debug", "error"):
        setattr(_log, _n, lambda *a, **k: None)
except Exception:
    pass

# --- hook Player.store to see who credits what, and where the worker was ---
stores = {}
from soundrts.worldplayerbase import resources as _resmod

_store_owner = None
for _n in dir(_resmod):
    _o = getattr(_resmod, _n)
    if isinstance(_o, type) and hasattr(_o, "store"):
        _store_owner = _o
        break
print("store owner class:", _store_owner)

_orig_store = _store_owner.store


def _hook_store(self, resource_type, qty):
    stores.setdefault(id(self), []).append(
        (resource_type, qty, world.time)
    )
    return _orig_store(self, resource_type, qty)


_store_owner.store = _hook_store

LIMIT = 14 * 60 * 1000
ticks = int(LIMIT / VIRTUAL_TIME_INTERVAL)
next_log = 0

for i in range(ticks):
    world.update()
    t = world.time
    if t >= next_log:
        next_log += 60 * 1000
        for c in comps:
            # food stock
            res_s = getattr(c, "resources", None) or ()
            food = res_s[2] // PRECISION if len(res_s) > 2 else 0
            wood = res_s[1] // PRECISION if len(res_s) > 1 else 0
            gold = res_s[0] // PRECISION if len(res_s) > 0 else 0
            farms = [
                u for u in c.units
                if getattr(u, "type_name", "") == "farm"
                and getattr(u, "is_a_building", False)
            ]
            stock = sum(getattr(u, "resource_qty", 0) for u in farms)
            # workers carrying food + their gather target + their storage
            carrying = []
            for w in c._workers:
                cargo = getattr(w, "cargo", None)
                if not cargo or cargo[0] != "resource3":
                    continue
                orders = getattr(w, "orders", None) or ()
                o = orders[0] if orders else None
                tgt = getattr(o, "target", None) if o else None
                sto = getattr(o, "storage", None) if o else None
                carrying.append(
                    (
                        getattr(tgt, "type_name", None),
                        getattr(sto, "type_name", None),
                        getattr(o, "mode", None),
                    )
                )
            # any farm used as a storage anywhere?
            farm_as_storage = [
                tn for (_tgt, tn, _m) in carrying if tn == "farm"
            ]
            src = {}
            for (_tgt, tn, _m) in carrying:
                src[_tgt] = src.get(_tgt, 0) + 1
            print(
                f"t={t/1000:5.0f}s {c.faction:9s} food={food:4d} wood={wood:4d} "
                f"gold={gold:4d} farms={len(farms)} farmstock={stock:4d} "
                f"carry={src} storages={sorted(str(tn) for (_t, tn, _m) in carrying)} "
                f"FARM_AS_STORAGE={farm_as_storage}"
            )
        print()

print("=== SUMMARY: storages used by food-carrying workers ===")
allstore = {}
for c in comps:
    for (_tgt, tn, _m) in carrying:
        pass
print("(per-tick output above lists every storage type used)")
