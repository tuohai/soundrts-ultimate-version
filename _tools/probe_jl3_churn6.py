# -*- coding: utf-8 -*-
"""jl3: log the exact state at each gather re-issue inside _send_workers_toward_resources."""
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

stats = Counter()
_orig_send = Computer._send_workers_toward_resources


def patched_send(self, resource_indices, max_workers=None):
    if self is not TARGET:
        return _orig_send(self, resource_indices, max_workers=max_workers)
    # Snapshot worker order heads BEFORE the call.
    before = {}
    for u in getattr(self, "_workers", ()) or ():
        orders = getattr(u, "orders", None) or ()
        o = orders[0] if orders else None
        before[u.id] = (
            getattr(o, "keyword", None),
            self._target_resource_index(getattr(o, "target", None)),
            len(orders),
        )
    r = _orig_send(self, resource_indices, max_workers=max_workers)
    for u in getattr(self, "_workers", ()) or ():
        orders = getattr(u, "orders", None) or ()
        o = orders[0] if orders else None
        after = (
            getattr(o, "keyword", None),
            self._target_resource_index(getattr(o, "target", None)),
            len(orders),
        )
        if after != before.get(u.id):
            stats[
                (
                    f"req={tuple(resource_indices)}",
                    f"before={before.get(u.id)}",
                    f"after={after}",
                )
            ] += 1
    return r


Computer._send_workers_toward_resources = patched_send

while world.time < 13 * 60 * 1000:
    world.update()

for k, v in stats.most_common(20):
    print(f"{v:7d}  {k}")
