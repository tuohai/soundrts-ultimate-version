# -*- coding: utf-8 -*-
"""Check world.starting_squares and AI explore targets for ch6."""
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

print("world.starting_squares:", world.starting_squares)
comp = world.players[1]
for i in range(100):
    world.update()
print("comp._places_to_explore:", getattr(comp, "_places_to_explore", None))
print("comp._already_explored:", getattr(comp, "_already_explored", None))
explorers = [u for u in comp.units if u.orders and u.orders[0].keyword == "auto_explore"]
print("explorers:", [(u.type_name, u.place.name, u.orders[0].keyword) for u in explorers])
print("best_explorers:", [(u.type_name, u.place.name) for u in comp.best_explorers()])
