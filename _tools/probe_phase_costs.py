"""Print the phase food costs of every ruleset (res / aoe2)."""
from __future__ import annotations

import logging
import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import rules
    from soundrts.lib.resource import res
sys.argv = saved

logging.disable(logging.WARNING)

for mod in ("res", "aoe2"):
    config.mods = mod
    res.set_mods(mod)
    res.load_rules_and_ai()
    print(f"=== {mod} ===")
    for name in rules.classnames():
        if rules.get(name, "class") != ["phase"]:
            continue
        uc = rules.unit_class(name)
        cost = getattr(uc, "cost", None) or ()
        print(f"  phase {name:>16} cost={cost} food={cost[2] if len(cost) > 2 else 0}")
    from soundrts.definitions import get_ai
    for ai_name in ("britons_intermediate", "franks_intermediate"):
        try:
            plan = get_ai(ai_name)
        except Exception:
            continue
        print(f"  --- plan {ai_name} ---")
        for i, line in enumerate(plan[:16]):
            print(f"    {i:>3} {line!r}")
        break
