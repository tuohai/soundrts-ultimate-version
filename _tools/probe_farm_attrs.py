# -*- coding: utf-8 -*-
"""Inspect the farm instance's production_cost / resource_qty attributes."""
import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from soundrts import config

config.mods = "aoe2"
from soundrts.lib.resource import res

res.set_mods("aoe2")
res.load_rules_and_ai()

from soundrts.definitions import rules

fc = rules.unit_class("farm")
print("class production_cost:", getattr(fc, "production_cost", "MISSING"))
print("class cost:", getattr(fc, "cost", "MISSING"))
print("class auto_cultivate:", getattr(fc, "auto_cultivate", "MISSING"))
print("class production_qty:", getattr(fc, "production_qty", "MISSING"))
print("class resource_volume_max:", getattr(fc, "resource_volume_max", "MISSING"))
print("is 'production_cost' in int_properties:", "production_cost" in rules.int_properties)
print("is 'production_cost' in precision_properties:", "production_cost" in rules.precision_properties)
print("class is_gather:", getattr(fc, "is_gather", "MISSING"))
print("class resource_type:", getattr(fc, "resource_type", "MISSING"))
