# -*- coding: utf-8 -*-
"""Which building does the AI treat as the *food drop-off* (resource3 storage)?

The Mongols' ``pasture`` declares ``storable_resource_types resource3``
(AoE4 style: sheep are herded to the pasture).  If the generic chooser
picks ``pasture`` for *every* civ, then the non-Mongol AIs build a pasture
instead of a mill — and since ``farm`` requires ``mill``, no farm can ever
be planted.
"""
import sys
import warnings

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

from soundrts.worldplayercomputer import Computer

for index, label in ((0, "gold"), (1, "wood"), (2, "food")):
    names = Computer._storage_building_type_names(Computer.__new__(Computer), index)
    print(f"storage types for {label} (index {index}): {sorted(names)}")

ai = Computer.__new__(Computer)
ai._worker_buildable_type_names = lambda: frozenset(
    n for n in rules.classes.keys() if n in ("mill", "pasture", "shipyard",
                                             "lumbermill", "town_center",
                                             "frank_mill", "chinese_mill")
)
for index, label in ((2, "food"),):
    print(f"_storage_type_for_resource({index}) [{label}] =",
          Computer._storage_type_for_resource(ai, index))

print()
print("=== farm requirements ===")
for n in ("farm", "teuton_farm", "slav_farm"):
    uc = rules.unit_class(n)
    print(f"  {n}: requirements={getattr(uc,'requirements',())!r} "
          f"cost={getattr(uc,'cost',None)!r}")

print()
print("=== does the villager's can_build include pasture / mill / farm ? ===")
p = rules.unit_class("peasant")
try:
    from soundrts.world_build_rules import resolve_buildable_type  # noqa
except Exception:
    pass
cb = getattr(p, "can_build")
print("  can_build property:", type(cb))
for n in ("mill", "pasture", "farm", "lumbermill"):
    try:
        print(f"  {n}: in can_build =", n in (cb or ()))
    except Exception as e:
        print(f"  {n}: ERR {e}")
