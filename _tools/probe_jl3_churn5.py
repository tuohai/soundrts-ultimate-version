# -*- coding: utf-8 -*-
"""jl3: which worker gets its gather order re-issued, and what was it doing?"""
from __future__ import annotations

import logging
import os
import sys
import warnings
from collections import Counter, defaultdict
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
    from soundrts.worldunit import Worker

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

per_worker = defaultdict(Counter)
_orig_take = Worker.take_order


def patched_take(self, order, *a, **k):
    try:
        pl = getattr(self, "player", None)
        if pl is TARGET and order and str(order[0]) == "gather":
            old = None
            for o in getattr(self, "orders", None) or ():
                if getattr(o, "keyword", None) == "gather":
                    old = o
                    break
            if old is not None:
                ot = getattr(old, "target", None)
                oi = pl._target_resource_index(ot)
                per_worker[self.id][
                    (oi, getattr(old, "mode", None), getattr(self, "place", None).x)
                ] += 1
    except Exception:
        pass
    return _orig_take(self, order, *a, **k)


Worker.take_order = patched_take

while world.time < 13 * 60 * 1000:
    world.update()

print("per-worker gather re-issues (old_idx, mode, x):")
for wid, cnt in sorted(per_worker.items(), key=lambda x: -sum(x[1].values())):
    print(f"  worker {wid}: total={sum(cnt.values())}  {dict(cnt)}")
