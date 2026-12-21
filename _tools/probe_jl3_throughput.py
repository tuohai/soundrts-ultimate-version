# -*- coding: utf-8 -*-
"""jl3: where does the food throughput go?  Per-worker gather state."""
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
TARGET = comps[0]


def fmt(ms):
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


def worker_state(w):
    orders = getattr(w, "orders", None) or ()
    o = orders[0] if orders else None
    kw = getattr(o, "keyword", None)
    tgt = getattr(o, "target", None)
    tname = getattr(getattr(tgt, "type", None), "type_name", None) or getattr(
        tgt, "type_name", None
    )
    # carry / gathering progress
    carry = getattr(w, "gathered_resource", None)
    if carry is None:
        carry = getattr(w, "carry", None)
    return kw, tname, carry


last = -1
while world.time < 12 * 60 * 1000:
    world.update()
    if world.time - last < 60 * 1000:
        continue
    last = world.time
    c = TARGET
    res_list = list(getattr(c, "resources", []) or [])
    wood = res_list[1] if len(res_list) > 1 else 0
    food = res_list[2] if len(res_list) > 2 else 0
    units = [u for u in (getattr(c, "units", ()) or ()) if not getattr(u, "is_a_building", False)]
    farms = [
        u
        for u in (getattr(c, "units", ()) or ())
        if getattr(u, "is_a_building", False)
        and getattr(getattr(u, "type", None), "type_name", None) == "farm"
    ]
    cnt = Counter()
    carrysum = 0
    for w in units:
        kw, tname, carry = worker_state(w)
        cnt[(kw, tname)] += 1
        if isinstance(carry, (int, float)) and carry:
            carrysum += carry
    farm_info = [
        (
            getattr(f, "id", None),
            int(getattr(f, "resource_qty", 0) or 0),
            getattr(f, "place", None).id if getattr(f, "place", None) else None,
        )
        for f in farms
    ]
    print(f"=== t={fmt(world.time)} wood={int(wood/1000)} food={int(food/1000)} vils={len(units)}")
    print(f"    workers: {dict(cnt)}  carry={carrysum}")
    print(f"    farms: {farm_info}")
    sys.stdout.flush()
