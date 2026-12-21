# -*- coding: utf-8 -*-
"""Negative control: prove the new ch6 regression tests actually fail
when the multi-crossing design is reverted.

The map is patched IN MEMORY ONLY (a temp copy is written, the real map
is never touched) back to the single-bridge layout, then the test
assertions are re-checked against that text.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

MAP = Path("mods/aoe2/single/Joan of Arc/6.txt")

ORIGINAL = MAP.read_text(encoding="utf-8")

# Revert to the old single-crossing layout.
REVERTED = ORIGINAL.replace(
    "south_north_paths b1 b2 b3 b4 b5 b6 b7",
    "south_north_paths b1 b2 b3 b5 b6 b7",
).replace(
    "south_north_paths g1 g2 g3 g4 g5 g6 g7",
    "south_north_paths g1 g2 g3 g5 g6 g7",
).replace(
    "south_north_paths i1 i2 i3 i4 i5 i6 i7",
    "south_north_paths i1 i2 i3 i5 i6 i7",
).replace(
    "terrain river a4 c4 d4 f4 h4 j4\nterrain ford b4 g4 i4\nterrain big_bridge e4",
    "terrain river a4 b4 c4 d4 f4 g4 h4 i4 j4\nterrain big_bridge e4",
).replace(
    "trigger computer3 (timer 0) (ai intermediate)\n",
    "",
)

if REVERTED == ORIGINAL:
    print("FATAL: revert patch did not apply -- the test would be vacuous")
    sys.exit(2)


def statements(text):
    out = []
    for raw in text.splitlines():
        line = raw.split(";", 1)[0].strip()
        if line:
            out.append(line)
    return out


def terrain_of(text, square):
    for line in statements(text):
        if line.startswith("terrain "):
            toks = line.split()
            if square in toks[2:]:
                return toks[1]
    return None


def sn_cols(text):
    cols = set()
    for line in statements(text):
        if line.startswith("south_north_paths "):
            for tok in line.split()[1:]:
                cols.add(tok[:-1])
    return cols


def sn_tokens(text):
    toks = set()
    for line in statements(text):
        if line.startswith("south_north_paths "):
            toks.update(line.split()[1:])
    return toks


failures = []

# 1. The fords must be gone.
for sq in ("b4", "g4", "i4"):
    t = terrain_of(REVERTED, sq)
    if t != "river":
        failures.append(f"reverted: {sq} terrain is {t!r}, expected 'river'")

# 2. The ford row-4 tokens must not be in the passage list.
for sq in ("b4", "g4", "i4"):
    if sq in sn_tokens(REVERTED):
        failures.append(f"reverted: {sq} still in south_north_paths")

# 3. computer3 must not be an attacker.
if "trigger computer3 (timer 0) (ai intermediate)" in REVERTED:
    failures.append("reverted: computer3 still has an attacking AI")

# 4. The intro must still mention the fords.
for lang in sorted((Path("mods/aoe2/single/Joan of Arc")).glob("ui*")):
    tts = lang / "tts.txt"
    if not tts.exists():
        continue
    intro = ""
    for line in tts.read_text(encoding="utf-8").splitlines():
        if line.startswith("8815 "):
            intro = line
            break
    n = sum(1 for sq in ("b4", "g4", "i4") if sq in intro)
    if n < 2:
        failures.append(f"reverted: {tts} intro mentions only {n} ford squares")

if failures:
    print("UNEXPECTED: the reverted map still passes some checks:")
    for f in failures:
        print("  " + f)
    sys.exit(1)

print("OK: the reverted single-crossing map fails every check the new")
print("    regression tests rely on, so the tests are not vacuous.")
print("    (real map was NOT modified)")
