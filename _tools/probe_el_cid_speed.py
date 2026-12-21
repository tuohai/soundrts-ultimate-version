# -*- coding: utf-8 -*-
"""Why is npc_cid's speed 0?

Walks the rules class graph for npc_cid and prints where ``speed`` is
supposed to come from.
"""
from __future__ import annotations

import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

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

CAMP = Path("mods/aoe2/single/El Cid")
rules.load(
    res.text("rules", append=True),
    (CAMP / "rules.txt").read_text(encoding="utf-8"),
)

for name in ("npc_cid", "npc_cid_mounted", "knight", "aoe_knight", "militia"):
    uc = rules.unit_class(name)
    print("=== %s ===" % name)
    if uc is None:
        print("  None")
        continue
    print("  is_a          =", getattr(uc, "is_a", None))
    print("  expanded_is_a =", getattr(uc, "expanded_is_a", None))
    print("  class         =", getattr(uc, "class", None))
    print("  expanded_class=", getattr(uc, "expanded_class", None))
    print("  speed attr    =", getattr(uc, "speed", "MISSING"))
    print("  class_rules_attr(speed) =", rules.class_rules_attr(uc, "speed", "MISSING"))
    print("  class_rules_attr(hp_max) =", rules.class_rules_attr(uc, "hp_max", "MISSING"))

print()
print("=== raw dict for npc_cid ===")
d = rules.classes if hasattr(rules, "classes") else None
print("rules attrs:", [a for a in dir(rules) if "class" in a.lower()][:20])
