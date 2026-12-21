"""Enumerate mobile detector unit types from the rules."""
from __future__ import annotations

import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.lib.resource import res
sys.argv = saved

config.mods = "crazyMod9beta10"
res.set_mods("crazyMod9beta10")
res.load_rules_and_ai()

from soundrts.definitions import rules

print("rules.classes len:", len(rules.classes))
print("sample:", list(rules.classes)[:8])

mobile_detectors = []
for name in rules.classes:
    cls = rules.unit_class(name)
    if cls is None:
        continue
    if not rules.class_rules_attr(cls, "is_a_detector", 0):
        continue
    if rules.class_rules_attr(cls, "is_a_building", False):
        continue
    speed = rules.class_rules_attr(cls, "speed", 0)
    if not speed:
        continue
    mobile_detectors.append((name, speed, rules.get_makers(name)))

print()
print(f"mobile detector unit types ({len(mobile_detectors)}):")
for n, s, m in mobile_detectors:
    print(f"  {n:26} speed={s:>6} makers={m}")
