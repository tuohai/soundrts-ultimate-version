#!/usr/bin/env python3
"""Probe rules API for AoE2 makers / requirements."""
from __future__ import annotations

import os
import sys
import warnings

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config

    config.mods = "aoe2"
    from soundrts.definitions import rules
    from soundrts.lib.resource import res

    res.set_mods("aoe2")
    res.load_rules_and_ai()
sys.argv = saved

print("get_makers(militia)   =", rules.get_makers("militia"))
print("get_direct_makers(militia) =", rules.get_direct_makers("militia"))
print("get_makers(barracks)  =", rules.get_makers("barracks"))
print("get_direct_makers(barracks) =", rules.get_direct_makers("barracks"))
print("get_makers(aoe_archer)=", rules.get_makers("aoe_archer"))
print("get_makers(peasant)   =", rules.get_makers("peasant"))
print()
for n in ("militia", "aoe_archer", "barracks", "archery_range", "stables",
          "scout_cavalry", "longbowman", "aoe_knight", "battering_ram",
          "mangonel", "town_center", "mill", "farm", "house"):
    uc = rules.unit_class(n)
    if uc is None:
        print(f"{n}: MISSING")
        continue
    print(
        f"{n:16s} class={getattr(uc,'class',None)} cost={getattr(uc,'cost',None)} "
        f"req={getattr(uc,'requirements',None)} phase={rules.get(n,'class')}"
    )
print()
print("all classes with class phase:",
      [n for n in rules.classnames() if rules.get(n, "class") == ["phase"]])
