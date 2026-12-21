# -*- coding: utf-8 -*-
"""jl3: trace every worker that receives a WOOD gather order.

Prints worker pos, target deposit id/pos, cargo and whether the deposit is
reachable, every 10 s once the AI needs wood.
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
c = comps[0]

# Log every dispatch decision in detail.
_orig = Computer._dispatch_workers_to_farm_engine_wood


def _patched(self):
    if not self._need_farm_engine_wood():
        return False
    res_list = list(getattr(self, "resources", []) or [])
    wood = res_list[1] if len(res_list) > 1 else 0
    print(
        f"  [dispatch] need_wood={self._farm_engine_wood_need()/1000:.0f} wood={wood/1000:.0f} "
        f"on_wood={self._count_gatherers_for_resource(1)}"
    )
    for u in getattr(self, "_workers", ()) or ():
        orders = getattr(u, "orders", None) or ()
        kw = getattr(orders[0], "keyword", None) if orders else None
        cur = getattr(orders[0], "target", None) if orders else None
        tgt = self._choose_gather_target(u, resource_indices=[1])
        tp = getattr(tgt, "place", None)
        up = getattr(u, "place", None)
        print(
            f"    w{getattr(u,'id','?')} cur={kw}/{getattr(cur,'type_name','-')} "
            f"woodtgt={getattr(tgt,'id','-')}/{getattr(tgt,'type_name','-')} "
            f"wpos=({getattr(up,'x','?')},{getattr(up,'y','?')}) "
            f"tpos=({getattr(tp,'x','?')},{getattr(tp,'y','?')})"
        )
    return _orig(self)


Computer._dispatch_workers_to_farm_engine_wood = _patched


def fmt(ms):
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


last = -1
while world.time < 11 * 60 * 1000:
    world.update()
    if world.time - last < 10 * 1000:
        continue
    last = world.time
    res_list = list(getattr(c, "resources", []) or [])
    wood = res_list[1] if len(res_list) > 1 else 0
    food = res_list[2] if len(res_list) > 2 else 0
    onwood = c._count_gatherers_for_resource(1)
    if onwood or int(world.time / 1000) % 30 == 0:
        print(f"=== t={fmt(world.time)} wood={int(wood/1000)} food={int(food/1000)} onwood={onwood}")
        for u in getattr(c, "_workers", ()) or ():
            orders = getattr(u, "orders", None) or ()
            if not orders:
                continue
            o = orders[0]
            kw = getattr(o, "keyword", None)
            if kw != "gather":
                continue
            tgt = getattr(o, "target", None)
            if c._target_resource_index(tgt) != 1:
                continue
            up = getattr(u, "place", None)
            tp = getattr(tgt, "place", None)
            print(
                f"    w{getattr(u,'id','?')} pos=({getattr(up,'x','?')},{getattr(up,'y','?')}) "
                f"tgt={getattr(tgt,'id','-')}/{getattr(tgt,'type_name','-')} "
                f"tpos=({getattr(tp,'x','?')},{getattr(tp,'y','?')}) "
                f"cargo={getattr(u,'cargo',None)}"
            )
    sys.stdout.flush()
