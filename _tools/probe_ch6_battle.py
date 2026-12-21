# -*- coding: utf-8 -*-
"""Full-battle simulation of the rewritten ch6: coronation, AI attacks, victory."""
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
    from soundrts.lib import sound
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DirectClient

sys.argv = saved

sound.pause_music = lambda *a, **k: None
sound.resume_music = lambda *a, **k: None
sound.play_music = lambda *a, **k: None

config.mods = "aoe2"
res.set_mods("aoe2")

camp_rules = Path("mods/aoe2/single/Joan of Arc/rules.txt")
rules.load(res.text("rules", append=True), camp_rules.read_text(encoding="utf-8"))

logging.disable(logging.WARNING)

from collections import Counter

world = World([], 42)
world._parse_map(
    (Path("mods/aoe2/single/Joan of Arc/6.txt")).read_text(encoding="utf-8")
)
world.square_width = int(world.square_width * 1000)
world._build_map()

client = DirectClient("player1", None)
client.faction = "franks"
client.alliance = None
client.interface = type("I", (), {"queue_srv_event": lambda *a, **k: None})()
world.populate_map([client], random_starts=False)
world._update_buckets()

pl = world.players[0]
print("player units:", len(pl.units))
print("objectives:", {n: o.description for n, o in
                       sorted(getattr(pl, "objectives", {}).items())})
print("computers AI types:",
      [getattr(p, "AI_type", None) for p in world.players[1:]])
print()

# Track what happens over the battle.
print("ticking...")
for i in range(1, 3000):
    world.update()
    if i % 200 == 0:
        objs = {n: getattr(o, "completed", None)
                for n, o in sorted(getattr(pl, "objectives", {}).items())}
        comps = [len(p.units) for p in world.players[1:]]
        print("  tick %4d  time=%6dms  obj_completed=%s  computer_units=%s  "
              "player_units=%d"
              % (i, world.time, objs, comps, len(pl.units)))
    if getattr(pl, "has_victory", False):
        print("  VICTORY at tick", i, "time", world.time)
        break
    if getattr(pl, "has_defeat", False):
        print("  DEFEAT at tick", i, "time", world.time)
        break

print()
print("final objectives:")
for n, o in sorted(getattr(pl, "objectives", {}).items()):
    print("  obj %s completed=%s desc=%r" % (n, getattr(o, "completed", None),
                                             o.description))
print("has_victory:", getattr(pl, "has_victory", None))
print("has_defeat:", getattr(pl, "has_defeat", None))
print("player units left:", len(pl.units))
print("player unit types:", Counter(u.type_name for u in pl.units).most_common())
print()
print("remaining triggers:")
for t in pl.triggers:
    print("  ", t[0], "->", t[1])
