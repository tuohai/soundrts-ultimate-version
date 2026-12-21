"""Boot m2_3layers with TrainingGame and check spawn layers."""
from __future__ import annotations

import os
import sys
import warnings

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, ROOT)
_map_arg = sys.argv[1] if len(sys.argv) > 1 else "m2_3layers.txt"
sys.argv = [sys.argv[0]]

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame
pygame.init()
pygame.display.init()
pygame.display.set_mode((960, 640))

from soundrts.game import TrainingGame
from soundrts.mapfile import Map
from soundrts.world import World

map_path = os.path.join("res", "multi", _map_arg)

# 9 clients (1 human + 8 orc)
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    m = Map(map_path)
    clients = ["human"] + ["orc"] * 8
    factions = ["britons"] + ["teutons"] * 8
    game = TrainingGame(m, ["P%d" % i for i in range(9)], clients, factions)
    game.record_replay = False
    game.world = World(game.default_triggers, game.seed)
    game.world.load_and_build_map(m)
    game.world.populate_map(game.players, equivalents=True)

w = game.world
print(f"Map: {map_path}, nb_layers={w.nb_layers}")
print(f"Players: {len(w.players)}")
errors = 0
for i, p in enumerate(w.players):
    units = list(getattr(p, "units", ()) or ())
    places = set()
    for u in units:
        pl = getattr(u, "place", None)
        if pl is not None:
            places.add(f"{pl.name}@{pl.layer}")
    print(f"  P{i} ({type(p).__name__}): units={len(units)}, places={places}")
    for u in units:
        pl = getattr(u, "place", None)
        if pl is not None and pl.layer != 0:
            print(f"    ERROR: P{i} unit on layer {pl.layer}: {pl.name}")
            errors += 1

if errors == 0:
    print("\nALL UNITS SPAWNED ON LAYER 0 - FIX VERIFIED")
else:
    print(f"\n{errors} SPAWN ERRORS")