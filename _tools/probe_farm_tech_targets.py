# -*- coding: utf-8 -*-
"""Probe: who lists the farm techs in can_use_tech, and what the targets are."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

from soundrts.definitions import Rules

r = Rules()
r.load(
    (ROOT / "res" / "rules.txt").read_text(encoding="utf-8"),
    (ROOT / "mods" / "aoe2" / "rules.txt").read_text(encoding="utf-8"),
)

for name in ("farm", "peasant", "briton_villager", "frank_villager", "villager"):
    cls = r.unit_class(name)
    if cls is None:
        print(f"{name}: <missing>")
        continue
    cut = list(getattr(cls, "can_use_tech", ()) or ())
    print(f"{name}: can_use_tech = {cut}")
    print()

from soundrts.worldupgrade.effect_bonus_parse import tech_target_rows

for tech in ("horse_collar", "heavy_plow", "crop_rotation", "wheelbarrow",
             "frank_horse_collar"):
    cls = r.unit_class(tech)
    if cls is None:
        print(f"{tech}: <missing>")
        continue
    rows = list(tech_target_rows(cls))
    print(f"{tech}: targets = {[list(t) for _b, t in rows]}")
    print(f"    effect = {getattr(cls, 'effect', None)}")
    print(f"    is_a = {getattr(cls, 'is_a', None)}")
    print()
