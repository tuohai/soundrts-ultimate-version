# -*- coding: utf-8 -*-
"""jl3: log every take_order on AI0's workers + state at 30 s intervals."""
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
TARGET = comps[0]
WORKER_IDS = set()

LOGS = []
_orig_take = type(TARGET).__mro__  # placeholder


def _fmt(ms):
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


def fmt(ms):
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


# Patch take_order on the Worker class to log AI0 workers only.
from soundrts.worldunit.worldworker import Worker

_orig_take_order = Worker.take_order


def _patched_take_order(self, order, *a, **k):
    try:
        pid = getattr(getattr(self, "player", None), "id", None)
    except Exception:
        pid = None
    if self in WORKER_IDS:
        LOGS.append((world.time, getattr(self, "id", "?"), order))
    return _orig_take_order(self, order, *a, **k)


Worker.take_order = _patched_take_order


def flush_logs():
    if not LOGS:
        return
    print("    orders:", end="")
    for t, uid, o in LOGS[-14:]:
        print(f" [{fmt(t)} w{uid} {o}]", end="")
    print()
    LOGS.clear()


last = -1
while world.time < 13 * 60 * 1000:
    world.update()
    for u in getattr(TARGET, "_workers", ()) or ():
        WORKER_IDS.add(u)
    if world.time - last < 30 * 1000:
        continue
    last = world.time
    res_list = list(getattr(TARGET, "resources", []) or [])
    wood = res_list[1] if len(res_list) > 1 else 0
    food = res_list[2] if len(res_list) > 2 else 0
    farms = [
        u
        for u in (getattr(TARGET, "units", ()) or ())
        if getattr(u, "auto_cultivate", 0)
    ]
    sites = list(getattr(TARGET, "_building_sites", ()) or ())
    print(
        f"=== t={fmt(world.time)} wood={int(wood/1000)} food={int(food/1000)} "
        f"farms={len(farms)} qty={[getattr(f,'resource_qty',0) for f in farms]} "
        f"sites={[(getattr(s,'id','?'),getattr(getattr(s,'type',None),'type_name','?')) for s in sites]}"
    )
    for u in getattr(TARGET, "_workers", ()) or ():
        orders = getattr(u, "orders", None) or ()
        o = orders[0] if orders else None
        kw = getattr(o, "keyword", None) if o else None
        tgt = getattr(o, "target", None) if o else None
        up = getattr(u, "place", None)
        print(
            f"    w{getattr(u,'id','?')} pos=({getattr(up,'x','?')},{getattr(up,'y','?')}) "
            f"{kw}/{getattr(tgt,'type_name','-')}/{getattr(tgt,'id','-')}"
        )
    flush_logs()
    sys.stdout.flush()
