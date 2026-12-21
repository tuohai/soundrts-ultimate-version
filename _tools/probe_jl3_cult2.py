# -*- coding: utf-8 -*-
"""Replicate _cultivate_missing_wood's body to find the skipping condition."""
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


def fmt(ms):
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


def replicate(c):
    need = 0
    for u in getattr(c, "units", ()) or ():
        if not getattr(u, "auto_cultivate", 0):
            continue
        if getattr(u, "is_producing", False) or u.orders:
            continue
        if getattr(u, "resource_qty", 0) > 0:
            continue
        prod = getattr(u, "production_cost", None)
        if prod is None:
            prod = getattr(getattr(u, "type", None), "production_cost", None)
        prod = prod or ()
        wood = prod[1] if len(prod) > 1 else 0
        if wood > need:
            need = wood
    return need


last = -1
while world.time < 6 * 60 * 1000:
    world.update()
    if world.time - last >= 60 * 1000:
        last = world.time
        c = comps[0]
        res_list = list(getattr(c, "resources", []) or [])
        wood = res_list[1] if len(res_list) > 1 else 0
        print(f"=== t={fmt(world.time)} wood={int(wood/1000)}")
        print(f"    units count = {len(list(getattr(c, 'units', ()) or ()))}")
        for u in getattr(c, "units", ()) or ():
            ac = getattr(u, "auto_cultivate", 0)
            if not ac:
                continue
            print(
                f"    auto_cultivate unit type={getattr(u,'type_name','?')} "
                f"is_producing={getattr(u,'is_producing','<MISSING>')!r} "
                f"orders={getattr(u,'orders','<MISSING>')!r} "
                f"qty={getattr(u,'resource_qty','<MISSING>')!r} "
                f"prod={getattr(u,'production_cost','<MISSING>')!r}"
            )
        print(f"    real  = {c._cultivate_missing_wood()}")
        print(f"    clone = {replicate(c)}")
        sys.stdout.flush()
