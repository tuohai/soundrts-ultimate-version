# -*- coding: utf-8 -*-
"""jl3: exact churn parameters (which resource index, old vs new target)."""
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

# Patch _send_workers_toward_resources to log the indices + per-worker decisions.
stats = Counter()
_orig = Computer._send_workers_toward_resources


def patched(self, resource_indices, max_workers=None):
    if self is TARGET:
        stats[("call", tuple(resource_indices))] += 1
    return _orig(self, resource_indices, max_workers=max_workers)


Computer._send_workers_toward_resources = patched

_orig_choose = Computer._choose_gather_target_compute


def patched_choose(self, worker, origin, resource_indices=None):
    res = _orig_choose(self, worker, origin, resource_indices=resource_indices)
    if self is TARGET and resource_indices is not None:
        stats[("choose", tuple(resource_indices))] += 1
    return res


Computer._choose_gather_target_compute = patched_choose

# Track the take_order calls with more detail.
from soundrts.worldunit import Worker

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
                ni = pl._target_resource_index(pl.get_object_by_id(order[1]))
                same = getattr(ot, "id", None) == order[1]
                stats[
                    (
                        "reissue",
                        f"old_idx={oi}",
                        f"new_idx={ni}",
                        "same" if same else "diff",
                        f"mode={getattr(old, 'mode', None)}",
                    )
                ] += 1
    except Exception:
        pass
    return _orig_take(self, order, *a, **k)


Worker.take_order = patched_take

while world.time < 13 * 60 * 1000:
    world.update()

for k, v in stats.most_common(25):
    print(f"{v:7d}  {k}")
