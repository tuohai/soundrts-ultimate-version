"""Print the executable plan lines of an AoE2 AI."""
from __future__ import annotations

import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

name = sys.argv[1] if len(sys.argv) > 1 else "chinese_intermediate"

saved = sys.argv
sys.argv = [saved[0]]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import filter_ai_executable_plan, get_ai
    from soundrts.lib.resource import res

    sys.argv = saved

config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

plan = filter_ai_executable_plan(get_ai(name))
for i, line in enumerate(plan):
    print(f"{i:3d} {line!r}")
