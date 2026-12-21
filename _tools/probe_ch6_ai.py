# -*- coding: utf-8 -*-
"""Trace exactly why the besieger AI cannot train a peasant."""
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
    from soundrts.worldplayercomputer import Computer

sys.argv = saved

sound.pause_music = lambda *a, **k: None
config.mods = "aoe2"
res.set_mods("aoe2")

camp_rules = Path("mods/aoe2/single/Joan of Arc/rules.txt")
rules.load(res.text("rules", append=True), camp_rules.read_text(encoding="utf-8"))

logging.disable(logging.WARNING)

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

for i in range(400):
    world.update()

comp = world.players[1]
print("britons besieger:")
print("  resources:", comp.resources)
print("  workers:", len(comp._workers))
print("  used_population:", comp.used_population, "/ limit", comp.world.population_limit)
print("  nb(peasant):", comp.nb("peasant"))
print("  nb(town_center):", comp.nb("town_center"))
print("  missing_resources(peasant.cost):", comp.missing_resources(rules.unit_class("peasant").cost))
print("  gather(peasant cost):", comp.gather(rules.unit_class("peasant").cost, 1))
print("  resources after:", comp.resources)

# Try issuing the train order directly.
tc = [u for u in comp.units if u.type_name == "town_center"]
print("  TC orders:", [o for u in tc for o in (u.orders or [])][:3])
print("  _workers attr:", comp._workers)
