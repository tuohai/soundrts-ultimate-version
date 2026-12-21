# -*- coding: utf-8 -*-
"""Make the StarCraft mod's Zerg units regenerate out of combat.

Zerg units in StarCraft 1 and 2 regenerate their hit points when out of
combat.  The engine already supports that through ``hp_regen`` /
``hp_regen_cd`` / ``hp_regen_ready``; this script adds the shared
``zerg_unit`` base class to every Zerg unit definition so the mechanic
is actually used.

Run once; it is idempotent (a unit that already inherits ``zerg_unit``
is left untouched).
"""
import re

PATH = "mods/starcraft/rules.txt"

#: unit names that must not get the regen (buildings, larva, upgrades).
SKIP = {
    "larva",
    "overlord",
    "queen",
    "queen_nest",
    "hatchery",
    "spawning_pool",
    "roach_warren",
    "hydralisk_den",
    "lurker_den",
    "extractor",
    "spire",
    "ultralisk_cavern",
    "queen_nest",
    "burrowed_zergling",
    "burrowed_hydralisk",
    "burrowed_lurker",
    "burrowed_roach",
    "burrowed_drone",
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
        lines = block.split("\n")
        class_line = None
        is_unit = False
        for i, line in enumerate(lines):
            if line.strip().startswith("class "):
                class_line = i
                if line.strip() in ("class soldier", "class worker"):
                    is_unit = True
        if (
            is_unit
            and name not in SKIP
            and "zerg_unit" not in block
            and "is_a zerg_unit" not in block
        ):
            # The unit already inherits sc_light / sc_armored; add the
            # zerg_unit base next to it so the regen applies.
            inherit_line = None
            for i, line in enumerate(lines):
                if line.strip().startswith("is_a "):
                    inherit_line = i
                    break
            if inherit_line is None:
                out.append(block)
                continue
            indent = re.match(r"(\s*)", lines[inherit_line]).group(1)
            current = lines[inherit_line].strip()[len("is_a "):].split()
            merged = ["zerg_unit"] + [c for c in current if c != "zerg_unit"]
            lines[inherit_line] = "%sis_a %s" % (indent, " ".join(merged))
            block = "\n".join(lines)
            changed.append(name)
        out.append(block)
    open(PATH, "w", encoding="utf-8").write("".join(out))
    print("zerg regen units:", changed)


if __name__ == "__main__":
    main()
