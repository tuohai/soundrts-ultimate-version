# -*- coding: utf-8 -*-
"""Detailed trace of the ch6 siege: when does the garrison fall?"""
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

prev = len(p.units)
for i in range(3000):
    world.update()
    if i % 100 == 0:
        n = len(p.units)
        comp_places = sorted({u.place.name for u in comp.units if getattr(u, "place", None)})
        print(
            f"t={world.time:6d} p={n:3d} c={len(comp.units):3d} "
            f"joan={len([u for u in p.units if u.type_name=='npc_joan'])} "
            f"dauphin={len([u for u in p.units if u.type_name=='npc_dauphin'])} "
            f"places={comp_places[:6]} playing={p.is_playing}"
        )
        if n == 0:
            break
