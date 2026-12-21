# -*- coding: utf-8 -*-
"""Cross-reference integrity checks for the AoE2 mod.

The AoE2 mod starts with ``clear`` in ``mods/aoe2/rules.txt``, so every unit
name it references must be (re)defined inside the mod itself. These tests
guard three classes of silent breakage that shipped before:

* ``can_build`` listing a unit that has no ``def`` (e.g. ``dock``, while the
  mod only defines ``shipyard``);
* an AI script requesting a unit that does not exist (e.g. ``coutillier``
  instead of ``coustillier``, or leftover base-game names such as
  ``stone_golem`` / ``new_flyingmachine`` in ``multi/jl9/ai.txt``);
* a Mameluke comment that claims the unit is still a placeholder.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MOD = ROOT / "mods" / "aoe2"


def _defs(rules_file: Path) -> set[str]:
    names = set()
    for line in rules_file.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("def ") and not stripped.startswith("def ;"):
            parts = stripped.split()
            if len(parts) > 1 and not parts[1].startswith(";"):
                names.add(parts[1])
    return names


def _mod_defs() -> set[str]:
    return _defs(MOD / "rules.txt")


def test_can_build_references_are_defined():
    """Every unit named in a ``can_build`` line must have a ``def``."""
    defined = _mod_defs()
    missing = []
    for n, line in enumerate(
        (MOD / "rules.txt").read_text(encoding="utf-8").splitlines(), 1
    ):
        stripped = line.strip()
        if not stripped.startswith("can_build "):
            continue
        for token in stripped.split()[1:]:
            if token not in defined:
                missing.append(f"rules.txt:{n}: can_build references undefined {token!r}")
    assert not missing, "\n".join(missing)


def test_ai_scripts_reference_defined_units():
    """Every unit requested by a ``get`` line in any AI script must exist."""
    mod_defs = _mod_defs()
    missing = []
    for ai in sorted(MOD.rglob("ai.txt")):
        local_defs = set()
        local_rules = ai.parent / "rules.txt"
        if local_rules.exists():
            local_defs = _defs(local_rules)
        for n, line in enumerate(ai.read_text(encoding="utf-8").splitlines(), 1):
            stripped = line.strip()
            if not stripped.startswith("get "):
                continue
            for token in stripped.split()[1:]:
                if token.isdigit():
                    continue
                if token not in mod_defs and token not in local_defs:
                    missing.append(
                        f"{ai.relative_to(ROOT)}:{n}: get references undefined {token!r}"
                    )
    assert not missing, "\n".join(missing)


def test_mameluke_comment_matches_reality():
    """The Saracen comment must not call the Mameluke a placeholder."""
    text = (MOD / "rules.txt").read_text(encoding="utf-8")
    assert "def mameluke" in text
    assert "def elite_mameluke" in text
    assert "not yet defined" not in text
    assert "`mameluke` placeholder" not in text
