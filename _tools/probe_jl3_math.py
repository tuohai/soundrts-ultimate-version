# -*- coding: utf-8 -*-
"""jl3: the real numbers, computed.

square_width = 12000 units = 1 grid square.  Villager speed 800 units/s.
gather_rate wood = 0.39/s, carry_capacity = 10.

  chop 10 wood  = 10 / 0.39         = 25.6 s
  walk 6 squares = 6*12000 / 800    = 90 s   (one way)

So a full cycle is ~206 s for 10 wood -> 2.9 wood/min per lumberjack.
AoE2 DE real figure is ~10 wood/min per lumberjack (3x faster) because the
lumbermill is *at* the forest.

Let the engine confirm by measuring the delivered wood rate.
"""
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
SW = world.square_width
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

print(f"square_width = {SW} units = 1 grid square")
print("Theoretical cycle for 10 wood at 6 squares away:")
print(f"  chop  = 10/0.39            = {10 / 0.39:.1f} s")
print(f"  walk  = 6*12000/800        = {6 * 12000 / 800:.0f} s (one way)")
print(f"  cycle = 2*{6 * 12000 / 800:.0f} + {10 / 0.39:.1f} = {2 * 6 * 12000 / 800 + 10 / 0.39:.0f} s")
print(f"  rate  = 10/{2 * 6 * 12000 / 800 + 10 / 0.39:.0f} = {10 / (2 * 6 * 12000 / 800 + 10 / 0.39):.2f} wood/min/lumberjack")
print()

# Measure the delivered rate for each AI over a window.
prev = {}
t0 = {}
last = -1
while world.time < 12 * 60 * 1000:
    world.update()
    if world.time - last < 60 * 1000:
        continue
    last = world.time
    for c in comps:
        w = c.resources[1] // 1000 if len(c.resources) > 1 else 0
        if c.faction not in prev:
            prev[c.faction] = w
            t0[c.faction] = world.time
            continue
        el = (world.time - t0[c.faction]) / 60000.0
        if el >= 3:
            ww = sum(
                1
                for u in getattr(c, "_workers", ()) or ()
                for o in (getattr(u, "orders", None) or ())
                if getattr(o, "keyword", None) == "gather"
                and getattr(getattr(o, "target", None), "resource_type", None)
                == "resource2"
            )
            net = (w - prev[c.faction]) / el
            print(
                f"t={world.time // 60000:2d}m {c.faction:8s} "
                f"wood={w:4d} net={net:+6.1f}/min lumberjacks={ww}"
            )
            prev[c.faction] = w
            t0[c.faction] = world.time
    print()
    sys.stdout.flush()
