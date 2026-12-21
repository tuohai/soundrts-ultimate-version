# -*- coding: utf-8 -*-
"""Experiment: give ch6's computer3 outpost (a1) a real attacking AI.

The a1 outpost sits right next to the new b4 ford but is a passive
forward position.  Making it an attacker should add a THIRD front
(west) to the siege.

This writes a variant map to a temp file and probes it, so the real map
is not touched.
"""
from __future__ import annotations

import os
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import probe_ch6_balance as probe  # noqa: E402

SRC = Path("mods/aoe2/single/Joan of Arc/6.txt")

VARIANTS = {
    "baseline": SRC.read_text(encoding="utf-8"),
}

# Variant A: computer3 gets a real economy + intermediate AI.
v = VARIANTS["baseline"]
v = v.replace(
    "computer_only 150 150 200 100 non_neutral faction britons a1 town_center "
    "1 house scouttower 3 militia 2 aoe_archer 1 peasant 5 dark_age feudal_age",
    "computer_only 400 400 600 200 non_neutral faction britons a1 town_center "
    "2 house farm barracks archery_range stables 4 militia 4 aoe_archer 2 "
    "aoe_knight 1 peasant 10 dark_age feudal_age castle_age",
)
v = v.replace(
    "trigger computer2 (timer 0) (ai intermediate)",
    "trigger computer2 (timer 0) (ai intermediate)\n"
    "trigger computer3 (timer 0) (ai intermediate)",
)
VARIANTS["c3_attacks"] = v

tmpdir = Path(tempfile.mkdtemp(prefix="ch6exp_"))
for name, text in VARIANTS.items():
    p = tmpdir / f"{name}.txt"
    p.write_text(text, encoding="utf-8")
    print(f"\n######## VARIANT {name} ########")
    probe.run(str(p), ticks=int(sys.argv[1]) if len(sys.argv) > 1 else 3000, sample_every=500)
