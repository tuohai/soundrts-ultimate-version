#!/usr/bin/env python3
"""Check aoe2 wood deposit attributes and total map wood."""
import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.argv = [sys.argv[0]]
warnings.simplefilter("ignore")
os.chdir(Path(__file__).resolve().parent)

from soundrts import config

config.debug_mode = 0
config.mods = "aoe2"
from soundrts.lib.resource import res

res.set_mods("aoe2")
res.load_rules_and_ai()
from soundrts.definitions import rules
from soundrts.lib.nofloat import PRECISION
from soundrts.world import World

wood_cls = rules.unit_class("wood")
print("wood cls regen =", getattr(wood_cls, "resource_regen", "NA"))
print("wood cls extract_time =", getattr(wood_cls, "extraction_time", "NA"))
print("wood cls extraction_qty =", getattr(wood_cls, "extraction_qty", "NA"))

MAP = Path("mods/aoe2/multi/jl3.txt")
world = World([], 42)
world._parse_map(MAP.read_text(encoding="utf-8"))
world.square_width = int(world.square_width * PRECISION)
world._build_map()
total = 0
n = 0
for sq in world.squares:
    for o in sq.objects:
        if getattr(o, "type_name", "") == "wood":
            total += o.qty
            n += 1
print("wood deposits:", n, "total display:", total / 1000)
print("world.map_deposit_capacity:", world.map_deposit_capacity)
