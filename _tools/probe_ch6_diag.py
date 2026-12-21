# -*- coding: utf-8 -*-
"""Simulate the rewritten ch6 map the way the game does (campaign layer)."""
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

# Load the campaign rules layer exactly like Campaign.__init__ does.
camp_rules = Path("mods/aoe2/single/Joan of Arc/rules.txt")
with camp_rules.open(encoding="utf-8") as f:
    rules.read(f.read())
# rules.read() only updates the raw dict; rebuild the class table the
# same way rules.load() does so npc_joan / npc_dauphin become real
# classes.
rules.load(res.text("rules", append=True),
           camp_rules.read_text(encoding="utf-8"))

logging.disable(logging.WARNING)

print("npc_joan ->", rules.unit_class("npc_joan"))
print("npc_dauphin ->", rules.unit_class("npc_dauphin"))

from collections import Counter

world = World([], 42)
world._parse_map(
    (Path("mods/aoe2/single/Joan of Arc/6.txt")).read_text(encoding="utf-8")
)
world.square_width = int(world.square_width * 1000)
world._build_map()
print("grid:", len(world.grid), "cols/lines:", world.nb_columns, world.nb_lines)
print("timer_coefficient:", world.timer_coefficient)

client = DirectClient("player1", None)
client.faction = "franks"
client.alliance = None
client.interface = type("I", (), {"queue_srv_event": lambda *a, **k: None})()
world.populate_map([client], random_starts=False)
world._update_buckets()

pl = world.players[0]
print()
print("player units:", len(pl.units))
print(" ", Counter(u.type_name for u in pl.units).most_common())
for p in world.players[1:]:
    print("  %s units=%d AI=%r" % (type(p).__name__, len(p.units),
                                   getattr(p, "AI_type", None)))
