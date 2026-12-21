# -*- coding: utf-8 -*-
"""What are the effective gather values for a real wood deposit?"""
from pathlib import Path
import os
import sys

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

p = rules.unit_class("peasant")
for a in sorted(dir(p)):
    if a.startswith("gather_") or a.startswith("carry_"):
        print(f"  {a} = {getattr(p, a, None)!r}")

print()
print("res wood deposit class attrs:")
wd = rules.unit_class("wood")
if wd is not None:
    for a in ("resource_type", "qty_max", "resource_regen", "extraction_time"):
        print(f"  {a} = {getattr(wd, a, None)!r}")
else:
    print("  (no 'wood' class)")

from soundrts.worldunit import Worker


class FakeDeposit:
    type_name = "wood"


w = p.__new__(p)
w.player = None
w.gather_time = dict(getattr(p, "gather_time", {}) or {})
w.gather_qty = dict(getattr(p, "gather_qty", {}) or {})
d = FakeDeposit()
print()
print("wood deposit: qty=%s time=%s rate=%s cap=%s" % (
    w.get_gather_qty("resource2", d),
    w.get_gather_time("resource2", d),
    w.get_gather_rate("resource2", d),
    w.get_carry_capacity("resource2", d),
))
