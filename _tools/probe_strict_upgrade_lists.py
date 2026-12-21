# -*- coding: utf-8 -*-
"""Probe: compare the classic / target-added / strict upgrade lists."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

from soundrts.definitions import Rules

r = Rules()
r.load(
    (ROOT / "res" / "rules.txt").read_text(encoding="utf-8"),
    (ROOT / "mods" / "aoe2" / "rules.txt").read_text(encoding="utf-8"),
)

from soundrts.worldupgrade.effect_bonus_parse import (
    split_effect_bonus_args,
    tech_target_rows,
)
from soundrts.worldphase import Phase


def _rows(tech_cls):
    """All effect rows of a tech: (bonus, targets) — targets empty = unfiltered."""
    effect = getattr(tech_cls, "effect", None)
    if not effect:
        return []
    if isinstance(effect, list) and effect and isinstance(effect[0], list):
        rows = effect
    elif isinstance(effect, list) and effect and effect[0] == "bonus":
        rows = [effect]
    else:
        return []
    out = []
    for row in rows:
        if not row or row[0] != "bonus":
            continue
        bonus, targets = split_effect_bonus_args(list(row[1:]))
        out.append((bonus, targets))
    return out


def _proxy(name):
    cls = r.unit_class(name)
    return type(
        "P",
        (),
        {
            "type_name": name,
            "expanded_is_a": set(getattr(cls, "expanded_is_a", ()) or ()),
            "cls": cls,
            "can_use": tuple(getattr(cls, "can_use", ()) or ()),
            "can_use_tech": tuple(getattr(cls, "can_use_tech", ()) or ()),
            "can_use_skill": tuple(getattr(cls, "can_use_skill", ()) or ()),
        },
    )()


tech_names = []
for name in r.classnames():
    cls = r.unit_class(name)
    eff = getattr(cls, "effect", None)
    if eff:
        tech_names.append(name)

print("techs with effects:", len(tech_names))

diff_classic_vs_strict = []
for name in r.classnames():
    cls = r.unit_class(name)
    if not cls:
        continue
    classic = list(getattr(cls, "can_use", ()) or ()) + list(
        getattr(cls, "can_use_tech", ()) or ()
    ) + list(getattr(cls, "can_use_skill", ()) or ())
    if not classic:
        continue
    proxy = _proxy(name)
    for tech in classic:
        tcls = r.unit_class(tech)
        if tcls is None:
            continue
        rows = _rows(tcls)
        if not rows:
            continue  # non-bonus effect: keep classic
        filtered = [t for _b, t in rows if t]
        if not filtered:
            continue  # unfiltered rows only: classic gate decides
        applies = any(Phase._unit_matches_targets(proxy, t) for t in filtered)
        if not applies:
            diff_classic_vs_strict.append((name, tech))

print()
print("units whose classic can_use_tech names a tech whose filtered rows do NOT reach them:", len(diff_classic_vs_strict))
for pair in diff_classic_vs_strict[:60]:
    print("   ", pair)
