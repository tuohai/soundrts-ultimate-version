# -*- coding: utf-8 -*-
"""Check pathfinding across the Oise bridge for the besieger AI."""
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

comp = world.players[1]
g = world.grid
start = g["2,1"]
goal = g["4,5"]
bridge = g["4,3"]
print("bridge square:", bridge.name, "is_water:", bridge.is_water, "type:", bridge.type_name)
print("bridge neighbors:", [n.name for n in bridge.strict_neighbors])

for sq_name in ("2,1", "2,2", "2,3", "4,2", "4,3", "4,4", "4,5", "3,3", "1,3", "0,3"):
    sq = g[sq_name]
    print(sq_name, "water:", sq.is_water, "type:", sq.type_name,
          "nb:", [n.name for n in sq.strict_neighbors])

path = start.shortest_path_to(goal, comp, plane="ground", places=True)
print("path c2->e6:", path)
