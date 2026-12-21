# -*- coding: utf-8 -*-
"""Can a NON-Mongol AI build a ``pasture``, and does a pasture satisfy the
``farm`` requirement ``mill``?

Both would be bugs in the same area the user flagged:
  * if a pasture can be the food drop-off, the AI never needs a mill, and
    ``farm`` (requirements mill) can never be planted -> the food engine dies;
  * if a pasture satisfies ``requirements mill``, the same thing happens.

The AoE4-style pasture is a *Mongol* building; the Mongols get their food
from sheep, not from farms, so it must not leak into the other civs.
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

print("=== pasture definition ===")
p = rules.unit_class("pasture")
print("  pasture.expanded_is_a =", sorted(getattr(p, "expanded_is_a", ()) or ()))
print("  pasture.is_a          =", getattr(p, "is_a", None))
print("  pasture.requirements  =", getattr(p, "requirements", ()))
print("  pasture.spawns_unit   =", getattr(p, "spawns_unit", None))

print()
print("=== mill definition ===")
m = rules.unit_class("mill")
print("  mill.expanded_is_a =", sorted(getattr(m, "expanded_is_a", ()) or ()))
print("  mill.is_a          =", getattr(m, "is_a", None))

print()
print("=== does pasture satisfy the farm's 'requirements mill'? ===")
print("  'mill' in pasture.expanded_is_a      =",
      "mill" in (getattr(p, "expanded_is_a", ()) or ()))
print("  'mill' in pasture.expanded_is_a via class =",
      "mill" in (getattr(rules.unit_class("pasture"), "expanded_is_a", ()) or ()))

print()
print("=== which civs can build pasture / mill / farm? ===")
# The rules expose the villager build menu per civ through the race block.
for civ in ("britons", "franks", "chinese", "mongols", "turks", "persians"):
    r = rules.classes.get(civ)
    if r is None:
        print(f"  {civ}: MISSING")
        continue
    keys = [k for k in r if "can_build" in k or "unit" in k.lower()]
    print(f"  {civ}: keys={sorted(keys)[:12]}")

print()
print("=== the effective build menu of each civ's villager ===")
for civ in ("britons", "franks", "chinese", "mongols"):
    try:
        from soundrts.world_build_rules import resolve_buildable_type  # noqa
    except Exception:
        pass
    for wname in ("peasant", "frank_villager", "chinese_villager",
                  "mongol_herdsman"):
        uc = rules.unit_class(wname)
        if uc is None:
            continue
        try:
            cb = uc.can_build
        except Exception as e:
            cb = f"ERR {e}"
        try:
            menu = tuple(cb or ())
        except Exception:
            menu = f"{cb}"
        print(f"  {wname:18s} can_build={menu}")
