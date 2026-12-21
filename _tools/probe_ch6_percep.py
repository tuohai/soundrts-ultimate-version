# -*- coding: utf-8 -*-
"""Why doesn't the besieger AI perceive the player?"""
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
print("player alliance:", p.client.alliance, "comp alliance:", comp.client.alliance)
print("relation player->comp:", p.player_is_an_enemy(comp), " comp->player:", comp.player_is_an_enemy(p))

for i in range(200):
    world.update()

print("after 200 updates")
print("  comp AI_type:", comp.AI_type)
print("  comp perception count:", len(comp.perception))
print("  player visible to comp?", [u for u in comp.perception if u in p.units])
print("  known enemies:", list(getattr(comp, "_known_enemies", ()) or ())[:5])
print("  perception player ids:", sorted({getattr(u, "player_id", None) for u in comp.perception}))
print("  player units places:", sorted({(u.place.x, u.place.y) for u in p.units}))
print("  comp units places:", sorted({(u.place.x, u.place.y) for u in comp.units}))
print("  world grid size:", world.grid_size, "square_width:", world.square_width)
