# -*- coding: utf-8 -*-
"""Check explorer behaviour and player visibility for the besieger AI."""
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

for i in range(4000):
    world.update()

print("comp AI_type:", comp.AI_type, "brain:", comp._ai_brain)
explorers = [
    u for u in comp.units
    if u.orders and u.orders[0].keyword == "auto_explore"
]
print("explorers:", [(u.type_name, u.place.name) for u in explorers])
print("known enemies count:", len(getattr(comp, "_known_enemies", ()) or ()))
print("memory size:", len(getattr(comp, "memory", ()) or ()))
print("perception size:", len(comp.perception))
print("player units in perception:", [u.type_name for u in p.units if u in comp.perception])
print("player units in memory:", [u.type_name for u in p.units if u in getattr(comp, "memory", ())])
print("comp unit places:", sorted({u.place.name for u in comp.units}))
print("player unit places:", sorted({u.place.name for u in p.units}))
