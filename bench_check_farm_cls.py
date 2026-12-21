#!/usr/bin/env python3
"""Check the loaded aoe2 farm class attributes."""
import os
import sys
import warnings

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.argv = [sys.argv[0]]
warnings.simplefilter("ignore")
os.chdir(__import__("pathlib").Path(__file__).resolve().parent)

from soundrts import config

config.debug_mode = 0
config.mods = "aoe2"
from soundrts.lib.resource import res

res.set_mods("aoe2")
res.load_rules_and_ai()
from soundrts.definitions import rules

for name in ("farm", "pasture", "barracks", "mill"):
    uc = rules.unit_class(name)
    if uc is None:
        print(name, "MISSING")
        continue
    print(
        name,
        "volume_max=",
        getattr(uc, "resource_volume_max", "NA"),
        "volume_start=",
        getattr(uc, "resource_volume_start", "NA"),
        "prod_qty=",
        getattr(uc, "production_qty", "NA"),
        "prod_cost=",
        getattr(uc, "production_cost", "NA"),
        "auto_cultivate=",
        getattr(uc, "auto_cultivate", "NA"),
        "is_gather=",
        getattr(uc, "is_gather", "NA"),
        "cost=",
        getattr(uc, "cost", "NA"),
    )
