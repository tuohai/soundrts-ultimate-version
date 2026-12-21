# -*- coding: utf-8 -*-
"""jl3: are workers STUCK?  Track per-worker position progress per gather mode."""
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

# Per (worker, mode): seconds and distance moved.
stats = defaultdict(Counter)
dist = defaultdict(Counter)
prev_pos = {}

while world.time < 12 * 60 * 1000:
    world.update()
    for w in getattr(TARGET, "_workers", ()) or ():
        orders = getattr(w, "orders", None) or ()
        o = orders[0] if orders else None
        kw = getattr(o, "keyword", None)
        mode = getattr(o, "mode", None) if kw == "gather" else (kw or "idle")
        p = getattr(w, "place", None)
        x = getattr(p, "x", None)
        y = getattr(p, "y", None)
        key = (w.id, mode)
        prev = prev_pos.get(w.id)
        if prev is not None and prev[0] == mode:
            dx = (x - prev[1]) if x is not None and prev[1] is not None else 0
            dy = (y - prev[2]) if y is not None and prev[2] is not None else 0
            dist[key][int((dx * dx + dy * dy) ** 0.5) // 500] += 1
        prev_pos[w.id] = (mode, x, y)

# Now: for each worker, count how many samples had ZERO movement in that mode.
print("=== per worker: mode samples (300ms each) and stuck ratio ===")
for w in getattr(TARGET, "_workers", ()) or ():
    rows = []
    for (wid, mode), c in dist.items():
        if wid != w.id:
            continue
        total = sum(c.values())
        stuck = c.get(0, 0)
        rows.append((total, mode, stuck))
    rows.sort(reverse=True)
    parts = " ".join(f"{m}:{tot}(stuck {s})" for tot, m, s in rows[:6])
    print(f"  w{w.id}: {parts}")
