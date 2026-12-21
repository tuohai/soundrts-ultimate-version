# -*- coding: utf-8 -*-
"""Which civ's villager can build a ``pasture`` (an AoE4-style food drop-off)?

``pasture`` declares ``storable_resource_types resource3`` — it IS a food
warehouse.  If a non-Mongol villager could build it, the generic food
drop-off chooser could pick a pasture instead of a mill, and since ``farm``
has ``requirements mill``, the food engine would die.

The AoE4-style pasture belongs to the Mongols only.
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

from soundrts.world_build_rules import effective_can_build

print("=== effective build menu per worker type ===")
for wname in (
    "peasant", "frank_villager", "chinese_villager", "mongol_herdsman",
    "turk_villager", "persian_villager", "briton_villager",
):
    uc = rules.unit_class(wname)
    if uc is None:
        print(f"  {wname:20s} MISSING")
        continue
    try:
        menu = tuple(effective_can_build(uc) or ())
    except Exception as e:
        menu = f"ERR {e}"
    marks = []
    for n in ("mill", "pasture", "farm", "lumbermill"):
        try:
            has = n in menu
        except Exception:
            has = False
        marks.append(f"{n}={'Y' if has else 'n'}")
    print(f"  {wname:20s} {' '.join(marks)}   full={menu}")

print()
print("=== the rules.txt lines that mention pasture ===")
from pathlib import Path

txt = (Path(__file__).resolve().parents[1] / "mods" / "aoe2" / "rules.txt").read_text(
    encoding="utf-8"
)
for i, line in enumerate(txt.splitlines(), start=1):
    if "pasture" in line:
        print(f"  {i}: {line}")
