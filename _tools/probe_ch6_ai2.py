# -*- coding: utf-8 -*-
"""Check the AI type actually applied and what enemy_presence contains."""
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
config.mods = "aoe2"
res.set_mods("aoe2")

camp_rules = Path("mods/aoe2/single/Joan of Arc/rules.txt")
rules.load(res.text("rules", append=True), camp_rules.read_text(encoding="utf-8"))

logging.disable(logging.WARNING)

world = World([], 42)
world._parse_map(Path("mods/aoe2/single/Joan of Arc/6.txt").read_text(encoding="utf-8"))
world.square_width = int(world.square_width * 1000)
world._build_map()

client = DirectClient("player1", None)
client.faction = "franks"
client.alliance = None
client.interface = type("I", (), {"queue_srv_event": lambda *a, **k: None})()
world.populate_map([client], random_starts=False)
world._update_buckets()

p = world.players[0]
comp = world.players[1]

for i in range(300):
    world.update()

print("comp AI_type:", comp.AI_type)
print("comp _ai_brain:", getattr(comp, "_ai_brain", None))
print("enemy_presence:", comp._enemy_presence)
print("perception types:", {type(u).__name__ for u in comp.perception})
print("perception sample:", list(comp.perception)[:5])
print("player units:", [(u.type_name, u.place.x, u.place.y) for u in p.units][:8])
print("comp units:", [(u.type_name, u.place.x, u.place.y) for u in comp.units][:8])
print("world.grid:", getattr(world, "grid", None) is not None)
print("square_width:", world.square_width)
