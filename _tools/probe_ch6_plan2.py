# -*- coding: utf-8 -*-
"""Instrument the besieger AI plan stepping."""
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
print("initial line_nb:", comp._line_nb, "AI_type:", comp.AI_type)

orig = comp._follow_plan_guarded


def patched():
    before = comp._line_nb
    orig()
    after = comp._line_nb
    if after != before:
        print(f"  step {before} -> {after}: {comp._plan[before] if before < len(comp._plan) else '?'}")


comp._follow_plan_guarded = patched

for i in range(400):
    world.update()

print("final line_nb:", comp._line_nb)
print("attack_ratio:", comp._attack_ratio)
print("enemy_presence:", comp._enemy_presence)
print("idle fighters:", len(comp._idle_fighters))
print("units:", len(comp.units))
