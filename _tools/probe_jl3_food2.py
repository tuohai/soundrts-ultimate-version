# -*- coding: utf-8 -*-
"""jl3: where does the franks food go between 15m and 18m?"""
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


def fmt(ms):
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


prev = {}
last = -1
while world.time < 20 * 60 * 1000:
    world.update()
    if world.time - last >= 30 * 1000:
        last = world.time
        c = comps[0]
        res_list = list(getattr(c, "resources", []) or [])
        food = res_list[2] if len(res_list) > 2 else 0
        wood = res_list[1] if len(res_list) > 1 else 0
        pfood = prev.get("food", 0)
        delta = (food - pfood) / 1000.0
        prev["food"] = food
        # pending orders on all buildings
        pending = []
        for u in c.units:
            for o in (getattr(u, "orders", None) or []):
                kw = getattr(o, "keyword", "?")
                if kw in ("research", "advance", "train", "build"):
                    pending.append(
                        f"{getattr(u,'type_name','?')}:{kw}:{getattr(o,'type',None) or getattr(o,'cls',None)}"
                    )
        print(
            f"t={fmt(world.time):8s} food={int(food/1000):4d} (d={delta:+7.1f}) wood={int(wood/1000):4d} "
            f"up={sorted(getattr(c,'upgrades',[]) or [])} pending={pending}"
        )
        sys.stdout.flush()
