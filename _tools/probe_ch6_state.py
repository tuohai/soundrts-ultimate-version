# -*- coding: utf-8 -*-
"""Probe the besieger AI state: does it perceive the player and attack?"""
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
print("AI_type:", comp.AI_type, "faction:", comp.faction)
print("plan:", getattr(comp, "_plan", None))
for step in (200, 1000, 3000):
    while world.time < step * 300:
        world.update()
    print(f"--- t={world.time} ---")
    print("  line_nb:", comp._line_nb, "constant_attacks:", comp.constant_attacks)
    print("  enemy_presence:", comp._enemy_presence)
    print("  units:", len(comp.units))
    print("  peasants:", comp.nb("peasant"))
    print("  soldiers:", len([u for u in comp.units if getattr(u, "menace", 0) > 0]))
    print("  perception size:", len(getattr(comp, "perception", ()) or ()))
