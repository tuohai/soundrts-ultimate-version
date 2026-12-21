# -*- coding: utf-8 -*-
"""Add the shield layer to the StarCraft mod's Protoss units and buildings.

Protoss units in StarCraft carry a plasma-shield pool; this script inserts
``shield_max`` / ``shield_regen`` / ``shield_regen_cd`` /
``shield_regen_ready`` right after each unit's ``hp_max`` line.

Run once; it is idempotent (a unit that already declares ``shield_max`` is
left untouched).
"""
import re

PATH = "mods/starcraft/rules.txt"

#: unit name -> (shield_max, shield_regen)
SHIELDS = {
    "observer": ("shield_max 30", "shield_regen 1"),
    "colossus": ("shield_max 60", "shield_regen 2"),
    "high_templar": ("shield_max 30", "shield_regen 1"),
    "dark_templar": ("shield_max 40", "shield_regen 1"),
    "phoenix": ("shield_max 40", "shield_regen 2"),
    "carrier": ("shield_max 80", "shield_regen 3"),
    "gateway": ("shield_max 50", "shield_regen 2"),
    "forge": ("shield_max 40", "shield_regen 2"),
    "cybernetics_core": ("shield_max 60", "shield_regen 2"),
    "stargate": ("shield_max 75", "shield_regen 3"),
    "robotics_facility": ("shield_max 55", "shield_regen 2"),
    "robotics_bay": ("shield_max 55", "shield_regen 2"),
    "assimilator": ("shield_max 40", "shield_regen 2"),
    "photon_cannon": ("shield_max 30", "shield_regen 1"),
    "templar_archives": ("shield_max 60", "shield_regen 2"),
    "fleet_beacon": ("shield_max 60", "shield_regen 2"),
}


def main():
    text = open(PATH, encoding="utf-8").read()
    blocks = re.split(r"(?m)^(?=def )", text)
    out = []
    changed = []
    for block in blocks:
        match = re.match(r"def (\w+)", block)
        if not match:
            out.append(block)
            continue
        name = match.group(1)
        if name in SHIELDS and "shield_max" not in block:
            shield_max, shield_regen = SHIELDS[name]
            lines = block.split("\n")
            index = None
            for i, line in enumerate(lines):
                if re.match(r"\s*hp_max\s", line):
                    index = i
                    break
            if index is not None:
                indent = re.match(r"(\s*)", lines[index]).group(1)
                lines[index + 1:index + 1] = [
                    "%s%s" % (indent, shield_max),
                    "%s%s" % (indent, shield_regen),
                    "%sshield_regen_cd 5" % indent,
                    "%sshield_regen_ready 3" % indent,
                ]
                block = "\n".join(lines)
                changed.append(name)
        out.append(block)
    open(PATH, "w", encoding="utf-8").write("".join(out))
    print("shielded:", changed)


if __name__ == "__main__":
    main()
