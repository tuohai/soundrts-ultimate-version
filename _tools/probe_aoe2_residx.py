"""AoE2: what resource index does a farm report?"""
from __future__ import annotations

import logging
import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import rules
    from soundrts.lib.resource import res

    sys.argv = saved

logging.disable(logging.WARNING)
config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

farm = rules.unit_class("farm")
print("farm class resource_type:", repr(getattr(farm, "resource_type", None)))
print("farm class production_type:", repr(getattr(farm, "production_type", None)))
print("farm class resource_type attr in dir:", "resource_type" in dir(farm))
mill = rules.unit_class("mill")
print("mill class resource_type:", repr(getattr(mill, "resource_type", None)))
tc = rules.unit_class("town_center")
print("town_center resource_type:", repr(getattr(tc, "resource_type", None)))
