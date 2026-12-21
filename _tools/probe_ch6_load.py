# -*- coding: utf-8 -*-
"""Simulate the rewritten ch6 map: check parsing, spawns, AI, objectives."""
from __future__ import annotations

import logging
import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import rules
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DirectClient

sys.argv = saved

config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

logging.disable(logging.WARNING)

MAP = Path("mods/aoe2/single/Joan of Arc/6.txt")

world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world._build_map()
print("parsed OK")
print("  nb_columns:", world.nb_columns, "nb_lines:", world.nb_lines)
print("  timer_coefficient:", world.timer_coefficient)
print("  grid squares:", len(world.grid))
print("  title:", world.title, "intro:", world.intro)

print()
print("--- player starts ---")
for i, s in enumerate(world.players_starts):
    print("player %d sq=%s" % (i + 1, s[0]))
    print("   res=%s" % (s[0],))
    for t in (s[2] if len(s) > 2 else []):
        print("   trig:", t)

print()
print("--- computer starts ---")
for i, s in enumerate(world.computers_starts):
    print("computer %d sq=%s neutral=%s" % (i + 1, s[0], s[3] if len(s) > 3 else "?"))
    for t in (s[2] if len(s) > 2 else []):
        print("   trig:", t)

# ---- populate with a human player + timer computers ----
client = DirectClient("player1", None)
client.faction = "franks"
client.alliance = None
world.populate_map([client], random_starts=False)
world._update_buckets()

print()
print("--- players after populate ---")
for p in world.players:
    print("  %s num=%s alliance=%s AI_type=%r units=%d"
          % (type(p).__name__, p.number, getattr(p, "alliance", None),
             getattr(p, "AI_type", None), len(p.units)))

pl = world.players[0]
print()
print("player units by type:")
from collections import Counter
print(" ", Counter(u.type_name for u in pl.units).most_common())

print()
print("player objectives:")
for num, o in sorted(getattr(pl, "objectives", {}).items()):
    print("  obj %s -> %r" % (num, o.description))

print()
print("player triggers:")
for t in pl.triggers:
    print("  ", t)

# ---- run the world forward to see whether the coronation fires ----
print()
print("--- simulating ticks ---")
def cur_time():
    return world.time // 1000

for i in range(1, 400):
    world.update()
    if i % 40 == 0:
        objs = {n: (o.description, getattr(o, "completed", None)) for n, o in
                getattr(pl, "objectives", {}).items()}
        print("  tick %3d  time=%5dms  objectives=%s" % (i, world.time, objs))

print()
print("final objectives:")
for num, o in sorted(getattr(pl, "objectives", {}).items()):
    print("  obj %s completed=%s desc=%r" % (num, getattr(o, "completed", None), o.description))
