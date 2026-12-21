# -*- coding: utf-8 -*-
"""Probe: what does the AoE2 ruleset actually say about farms vs drop-offs?"""
import sys, warnings, logging
from pathlib import Path

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import rules
    from soundrts.lib.resource import res

sys.argv = saved

config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

print("=== storage/drop-off attributes ===")
for name in ("farm", "mill", "town_center", "pasture", "lumbermill", "barracks",
             "archery_range"):
    uc = rules.unit_class(name)
    if uc is None:
        print(f"{name:18s} MISSING")
        continue
    print(f"{name:18s} stores={getattr(uc,'storable_resource_types',())!r:28s} "
          f"resource_type={getattr(uc,'resource_type',None)!r:14s} "
          f"production_type={getattr(uc,'production_type',None)!r:14s} "
          f"auto_cultivate={getattr(uc,'auto_cultivate',0)!r} "
          f"requirements={getattr(uc,'requirements',())!r}")

print()
print("=== worker can_build ===")
for wname in ("peasant", "villager", "herdsman"):
    uc = rules.unit_class(wname)
    if uc is None:
        print(f"{wname}: MISSING")
        continue
    try:
        cb = tuple(rules.class_can_build(uc) or ())
    except Exception as e:
        cb = f"ERR {e}"
    print(f"{wname}: can_build={cb}")

print()
print("=== EVERY class that mentions farm/mill/pasture ===")
for t in sorted(rules.classes.keys()):
    low = t.lower()
    if not ("farm" in low or "mill" in low or "pasture" in low):
        continue
    try:
        uc = rules.unit_class(t)
    except Exception:
        continue
    if uc is None:
        continue
    stores = tuple(getattr(uc, "storable_resource_types", ()) or ())
    prod = getattr(uc, "production_type", None)
    ac = getattr(uc, "auto_cultivate", 0)
    flag = "  <<< STORES FOOD" if "resource3" in stores else ""
    print(f"{t:26s} stores={stores!r:26s} prod_type={prod!r:14s} "
          f"auto_cult={ac!r} req={getattr(uc,'requirements',())!r}{flag}")

print()
print("=== classes with resource3 in storable_resource_types (food drop-offs) ===")
for t in sorted(rules.classes.keys()):
    try:
        uc = rules.unit_class(t)
    except Exception:
        continue
    if uc is None:
        continue
    stores = tuple(getattr(uc, "storable_resource_types", ()) or ())
    if "resource3" in stores:
        print(f"  {t:26s} stores={stores!r} auto_cult={getattr(uc,'auto_cultivate',0)!r}")
