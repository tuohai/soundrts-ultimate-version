# -*- coding: utf-8 -*-
"""jl3: why is the food rate only 30/min?  Measure walk distances per worker."""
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

tc = None
for u in getattr(TARGET, "units", []) or []:
    if getattr(u, "type_name", None) == "town_center":
        tc = u
        break
print(f"TC at ({tc.place.x},{tc.place.y})")

farms = [
    u for u in getattr(TARGET, "units", []) or [] if getattr(u, "type_name", None) == "farm"
]
for f in farms:
    d = ((f.place.x - tc.place.x) ** 2 + (f.place.y - tc.place.y) ** 2) ** 0.5
    print(f"  farm ({f.place.x},{f.place.y}) dist_to_tc={d/6000:.2f} tiles qty={f.resource_qty//1000}")

speed = 1.0
for w in getattr(TARGET, "_workers", ()) or ():
    speed = getattr(w, "speed", 1.0)
    break
print(f"worker speed={speed} (tiles/s?)")

# Per-worker: mode time + which farm + walk distance
mode_time = defaultdict(Counter)
dist_by_farm = Counter()
last_t = 0
START = 6 * 60 * 1000
while world.time < 14 * 60 * 1000:
    world.update()
    t = world.time
    if t < START:
        continue
    dt = (t - last_t) / 1000.0
    last_t = t
    for w in getattr(TARGET, "_workers", ()) or ():
        orders = getattr(w, "orders", None) or ()
        o = orders[0] if orders else None
        kw = getattr(o, "keyword", None)
        if kw != "gather":
            mode_time[w.id][f"other:{kw}"] += dt
            continue
        idx = TARGET._target_resource_index(getattr(o, "target", None))
        mode = getattr(o, "mode", None)
        mode_time[w.id][f"{idx}:{mode}"] += dt
        if idx == 2:
            tgt = getattr(o, "target", None)
            if tgt is not None and getattr(tgt, "place", None) is not None:
                d = (
                    (tgt.place.x - tc.place.x) ** 2 + (tgt.place.y - tc.place.y) ** 2
                ) ** 0.5
                dist_by_farm[(tgt.place.x, tgt.place.y, round(d / 6000, 2))] += dt

print("\n=== per-worker mode seconds (6m..14m) ===")
for wid, modes in mode_time.items():
    tot = sum(modes.values())
    if tot < 60:
        continue
    parts = " ".join(f"{k}={v:.0f}" for k, v in modes.most_common())
    print(f"  w{wid}: total={tot:.0f}s {parts}")

print("\n=== time spent per farm (food) ===")
for k, v in dist_by_farm.most_common():
    print(f"  {k} : {v:.0f}s")
