# -*- coding: utf-8 -*-
"""jl3: find WHO re-issues the gather orders (stack trace per re-issue)."""
from __future__ import annotations

import logging
import os
import sys
import traceback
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
TARGET = [c for c in comps if c.faction == "franks"][0]

from soundrts.worldunit import Creature

_orig_take = Creature.take_order
callers = Counter()
detail = Counter()
_prev = {}


def patched_take(self, order, *a, **k):
    try:
        pl = getattr(self, "player", None)
        if pl is TARGET and order and str(order[0]) == "gather":
            stack = [
                f"{f.filename.rsplit(chr(92), 1)[-1].rsplit('/', 1)[-1]}:{f.lineno}:{f.name}"
                for f in traceback.extract_stack()
                if "soundrts" in f.filename
            ][-4:]
            key = " <- ".join(reversed(stack))
            callers[key] += 1
            orders = getattr(self, "orders", None) or ()
            o = orders[0] if orders else None
            prev_kw = getattr(o, "keyword", None)
            prev_mode = getattr(o, "mode", None)
            prev_idx = None
            if prev_kw == "gather":
                prev_idx = TARGET._target_resource_index(getattr(o, "target", None))
            for u in getattr(TARGET, "units", []) or []:
                if getattr(u, "id", None) == (order[1] if len(order) > 1 else None):
                    new_idx = TARGET._target_resource_index(u)
                    break
            detail[
                f"prev={prev_kw}:{prev_mode}:{prev_idx} -> new={new_idx}"
            ] += 1
    except Exception:
        pass
    return _orig_take(self, order, *a, **k)


Creature.take_order = patched_take

while world.time < 8 * 60 * 1000:
    world.update()

print("=== TOP CALLERS ===")
for k, v in callers.most_common(12):
    print(f"{v:6d}  {k}")
print("\n=== TRANSITIONS ===")
for k, v in detail.most_common(20):
    print(f"{v:6d}  {k}")
