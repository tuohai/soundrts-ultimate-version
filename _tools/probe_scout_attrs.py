# -*- coding: utf-8 -*-
"""Probe scout-line identification attributes for AoE2 units."""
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

names = [
    "scout_cavalry",
    "light_cavalry",
    "hussar",
    "eagle_scout",
    "militia",
    "man_at_arms",
    "aoe_archer",
    "aoe_knight",
    "peasant",
    "frank_villager",
    "mangudai",
    "camel_rider",
]
for n in names:
    c = rules.unit_class(n)
    if c is None:
        print(f"{n}: MISSING")
        continue
    exp = getattr(c, "expanded_is_a", ())
    print(
        f"{n:18s} speed={getattr(c, 'speed', None)} hp={getattr(c, 'hp_max', None)} "
        f"can_auto_explore={getattr(c, 'can_auto_explore', 0)} "
        f"is_a={getattr(c, 'is_a', None)} "
        f"expanded={[e for e in exp if not e.endswith('_building')][:8]}"
    )
