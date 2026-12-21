# -*- coding: utf-8 -*-
"""jl3: follow the wood workers - are they reaching the trees / delivering?"""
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


def fmt(ms):
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


def loc(u):
    p = getattr(u, "place", None)
    if p is None:
        return "?"
    return f"({p.x},{p.y})"


last = -1
while world.time < 10 * 60 * 1000:
    world.update()
    if world.time - last < 120 * 1000:
        continue
    last = world.time
    res_list = list(getattr(c, "resources", []) or [])
    wood = res_list[1] if len(res_list) > 1 else 0
    food = res_list[2] if len(res_list) > 2 else 0
    print(f"=== t={fmt(world.time)} wood={int(wood/1000)} food={int(food/1000)}")
    for u in getattr(c, "_workers", ()) or ():
        orders = getattr(u, "orders", None) or ()
        if not orders:
            continue
        o = orders[0]
        kw = getattr(o, "keyword", None)
        tgt = getattr(o, "target", None)
        if kw not in ("gather", "auto_explore", "auto_attack"):
            continue
        ttype = getattr(tgt, "type_name", None)
        tres = getattr(tgt, "resource_type", None)
        tqty = getattr(tgt, "resource_qty", None)
        cargo = getattr(u, "cargo", None)
        print(
            f"    w{getattr(u,'id','?')} at {loc(u)} order={kw} tgt={ttype}/{tres} "
            f"qty={tqty} tgtloc={loc(tgt) if tgt is not None else '-'} cargo={cargo}"
        )
    sys.stdout.flush()
