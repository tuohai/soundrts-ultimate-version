# -*- coding: utf-8 -*-
"""jl3: confirm the worker-list ORDER causes the ping-pong (not the caps)."""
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

# Instrument: at each _send_workers_toward_resources call, report the worker
# list order (resource index per worker) and the caps.
events = []
_orig_send = Computer._send_workers_toward_resources


def patched_send(self, resource_indices, max_workers=None):
    if self is TARGET:
        n_w = max(1, len(getattr(self, "_workers", ()) or ()))
        order = []
        for u in getattr(self, "_workers", ()) or ():
            orders = getattr(u, "orders", None) or ()
            o = orders[0] if orders else None
            if getattr(o, "keyword", None) == "gather":
                order.append(self._target_resource_index(getattr(o, "target", None)))
            else:
                order.append(getattr(o, "keyword", None))
        events.append(
            (
                tuple(resource_indices),
                tuple(order),
                self._wood_gather_worker_cap(n_w),
                self._age_up_needs_food(),
                self._saving_food_for_age(),
            )
        )
    return _orig_send(self, resource_indices, max_workers=max_workers)


Computer._send_workers_toward_resources = patched_send

while world.time < 8 * 60 * 1000:
    world.update()

print("resource order legend: 0=gold 1=wood 2=food None=idle")
for ev in events[-16:]:
    print(f"  req={ev[0]} wood_cap={ev[2]} age_needs_food={ev[3]} saving={ev[4]}")
    print(f"      worker_order={ev[1]}")
