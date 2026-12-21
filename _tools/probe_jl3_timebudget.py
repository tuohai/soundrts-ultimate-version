# -*- coding: utf-8 -*-
"""jl3: tally worker gather modes every second (where does the time go?)."""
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

tally = Counter()
order_resets = Counter()
last_time = 0
phase = "warmup"

_orig_take = None


def fmt(ms):
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


while world.time < 13 * 60 * 1000:
    world.update()
    t = world.time
    if t < 4 * 60 * 1000:
        continue
    dt = (t - last_time) / 1000.0
    last_time = t
    for w in getattr(TARGET, "_workers", ()) or ():
        orders = getattr(w, "orders", None) or ()
        o = orders[0] if orders else None
        kw = getattr(o, "keyword", None)
        if kw != "gather":
            tally[("other", kw)] += dt
            continue
        tgt = getattr(o, "target", None)
        idx = TARGET._target_resource_index(tgt)
        mode = getattr(o, "mode", None)
        accum = float(getattr(o, "_cont_accum", 0.0) or 0.0)
        tally[("gather", idx, mode)] += dt
        if idx == 2:
            tally[("food_accum", round(accum))] += dt

r = list(getattr(TARGET, "resources", []) or [])
print(f"final food={r[2] // 1000} wood={r[1] // 1000}")
print("worker-seconds by state (4m..13m):")
for k, v in sorted(tally.items(), key=lambda x: -x[1]):
    print(f"    {k}: {v:.0f}s")
