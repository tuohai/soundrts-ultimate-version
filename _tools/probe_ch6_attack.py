# -*- coding: utf-8 -*-
"""Long-run probe: do the besiegers actually attack the citadel?"""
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
start_squares = {u.number: (u.place.x, u.place.y) for u in comp.units}
print("initial besieger squares:", sorted(set(start_squares.values())))

for i in range(3000):
    world.update()

print("after 3000 updates:")
print("  besieger units:", len(comp.units))
print("  types:", sorted(set(u.type_name for u in comp.units)))
print("  squares now:", sorted(set((u.place.x, u.place.y) for u in comp.units)))
print("  north of river (y>=5):", sorted(set((u.place.x, u.place.y) for u in comp.units if u.place.y >= 5)))
print("  on bridge e4:", [(u.type_name, u.place.x, u.place.y) for u in comp.units if (u.place.x, u.place.y) == (4, 3)])

p = world.players[0]
print("player units:", len(p.units))
print("  citadel squares:", sorted(set((u.place.x, u.place.y) for u in p.units)))
print("  world time:", world.time)
