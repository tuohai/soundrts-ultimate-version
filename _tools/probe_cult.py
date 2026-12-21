# -*- coding: utf-8 -*-
"""Why does _cultivate_missing_wood() return 0 for an empty farm?"""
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

last = -1
while world.time < 8 * 60 * 1000:
    world.update()
    if world.time - last >= 60 * 1000:
        last = world.time
        c = comps[0]
        res = list(getattr(c, "resources", []) or [])
        print(f"--- t={int(world.time/1000)}s wood={int(res[1]/1000)} ---")
        print(f"    cult_missing_wood() = {c._cultivate_missing_wood()}")
        for u in c.units:
            if not getattr(u, "auto_cultivate", 0):
                continue
            print(
                f"    farm unit={u.type_name} "
                f"auto_cultivate={getattr(u,'auto_cultivate',None)} "
                f"is_producing={getattr(u,'is_producing','MISSING')} "
                f"orders_len={len(getattr(u,'orders',None) or [])} "
                f"orders={[getattr(o,'keyword','?') for o in (getattr(u,'orders',None) or [])]} "
                f"resource_qty={getattr(u,'resource_qty','MISSING')} "
                f"prod_cost={getattr(u,'production_cost','MISSING')}"
            )
        sys.stdout.flush()
