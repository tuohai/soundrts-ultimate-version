# -*- coding: utf-8 -*-
"""jl3: measure the ACTUAL movement speed of a villager (internal units/s)."""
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
    from soundrts.worldunit import Creature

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
print(f"square_width = {world.square_width} (PRECISION={PRECISION})")
print(f"1 tile = ? internal units")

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

# Instrument the move: measure actual_speed and the per-tick delta.
samples = []
_orig_move = Creature.move_to


def patched_move(self, place, x, y, o=None):
    r = _orig_move(self, place, x, y, o)
    samples.append(
        (
            world.time,
            getattr(self, "actual_speed", None),
            getattr(self, "_actual_speed", None),
            self.x,
            self.y,
            getattr(self, "place", None) is not None,
        )
    )
    return r


Creature.move_to = patched_move

while world.time < 4 * 60 * 1000:
    world.update()

print(f"\nmove_to calls: {len(samples)}")
for s in samples[:25]:
    t, asp, _asp, x, y, _ = s
    print(f"  t={t:8d} actual_speed={asp} x={x} y={y}")

# Measure the real displacement rate of one worker over 10 s.
w = None
for u in getattr(TARGET, "_workers", ()) or ():
    w = u
    break
print(f"\nworker speed attr = {getattr(w, 'speed', None)}")

t0 = world.time
p0 = (w.x, w.y)
while world.time < t0 + 10000:
    world.update()
p1 = (w.x, w.y)
dist = ((p1[0] - p0[0]) ** 2 + (p1[1] - p0[1]) ** 2) ** 0.5
print(
    f"displacement over 10s = {dist:.0f} internal units "
    f"=> {dist / 10:.0f} units/s"
)
print(f"worker place x/y = {w.place.x},{w.place.y}  entity x/y = {w.x},{w.y}")
