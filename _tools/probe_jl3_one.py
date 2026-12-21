# -*- coding: utf-8 -*-
"""jl3: track ONE food worker's position, mode and speed, second by second."""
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
TARGET = [c for c in comps if c.faction == "franks"][0]

tc = next(
    u for u in TARGET.units if getattr(u, "type_name", None) == "town_center"
)
print(f"TC at ({tc.place.x},{tc.place.y})")

# Wait until the AI has farms and food workers.
while world.time < 8 * 60 * 1000:
    world.update()
    farms = [u for u in TARGET.units if getattr(u, "type_name", None) == "farm"]
    if len(farms) >= 3:
        break

print(f"farms at t={world.time//60000}m:")
for f in farms:
    print(
        f"  ({f.place.x},{f.place.y}) d_tc="
        f"{((f.place.x-tc.place.x)**2+(f.place.y-tc.place.y)**2)**0.5:.0f} "
        f"internal = {((f.place.x-tc.place.x)**2+(f.place.y-tc.place.y)**2)**0.5/6000:.2f} tiles"
    )

# Pick a worker that gathers food.
worker = None
for u in getattr(TARGET, "_workers", ()) or ():
    o = getattr(u, "orders", None) or ()
    if o and o[0].keyword == "gather" and TARGET._target_resource_index(o[0].target) == 2:
        worker = u
        break
print(f"\nworker {worker.id} speed={getattr(worker,'speed',None)}")

prev = None
samples = []
t0 = world.time
while world.time < t0 + 60 * 1000:
    world.update()
    o = getattr(worker, "orders", None) or ()
    cur = None
    if o:
        cur = (
            getattr(o[0], "mode", None),
            getattr(getattr(worker, "place", None), "x", None),
            getattr(getattr(worker, "place", None), "y", None),
            (getattr(worker, "cargo", None) or (None, 0))[1],
            getattr(o[0], "target", None) is not None
            and getattr(getattr(o[0], "target", None), "place", None) is not None
            and (
                getattr(o[0].target.place, "x", 0),
                getattr(o[0].target.place, "y", 0),
            ),
        )
    if cur != prev:
        samples.append((world.time - t0, cur))
        prev = cur

print("\n=== mode/position changes over 60s ===")
for dt, cur in samples[:80]:
    mode, x, y, cargo, tgt = cur
    print(
        f"  t={dt/1000:5.1f}s mode={str(mode):11s} pos=({x},{y}) "
        f"cargo={cargo/1000 if cargo else 0:.1f} tgt={tgt}"
    )
