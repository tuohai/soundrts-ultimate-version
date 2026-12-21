# -*- coding: utf-8 -*-
"""Undo the over-broad ``zerg_unit`` inheritance added by mistake.

``add_sc_zerg_regen.py`` applied the Zerg regeneration base class to
*every* unit in the mod (Protoss, Terran, …).  This script removes
``zerg_unit`` from the ``is_a`` line of every unit that is not a Zerg
unit, so only the Zerg regain hit points out of combat.

Run once; it is idempotent.
"""
import re

PATH = "mods/starcraft/rules.txt"

#: The Zerg units that keep the regen.
ZERG_UNITS = {
    "drone",
    "zergling",
    "roach",
    "hydralisk",
    "lurker",
    "mutalisk",
    "ultralisk",
    "queen",
    "overlord",
    "burrowed_zergling",
    "burrowed_hydralisk",
    "burrowed_lurker",
    "burrowed_roach",
    "burrowed_drone",
    "infestor",
    "infestor_terramorph",
    "infestor_burrowed",
    "brood_lord",
    "corruptor",
    "ravager",
    "hydralisk_burrowed",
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
        if name not in ZERG_UNITS and "is_a zerg_unit" in block:
            lines = block.split("\n")
            for i, line in enumerate(lines):
                if line.strip().startswith("is_a ") and "zerg_unit" in line:
                    indent = re.match(r"(\s*)", line).group(1)
                    classes = [
                        c for c in line.strip()[len("is_a "):].split()
                        if c != "zerg_unit"
                    ]
                    if classes:
                        lines[i] = "%sis_a %s" % (indent, " ".join(classes))
                    else:
                        lines[i] = ""
                    block = "\n".join(lines)
                    changed.append(name)
                    break
        out.append(block)
    open(PATH, "w", encoding="utf-8").write("".join(out))
    print("removed zerg_unit from:", changed)


if __name__ == "__main__":
    main()
