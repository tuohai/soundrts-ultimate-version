"""Survey the AoE2 intermediate AI plans: show the first military get line."""
from __future__ import annotations

import os
import re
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
    from soundrts.definitions import filter_ai_executable_plan, get_ai
    from soundrts.lib.resource import res
sys.argv = saved

config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

TEXT = (ROOT / "mods" / "aoe2" / "ai.txt").read_text(encoding="utf-8")

# Find every ``def <civ>_intermediate`` block and its first military get line.
blocks = re.findall(
    r"^def (\w+_intermediate)\n(.*?)(?=^def |\Z)", TEXT, re.M | re.S
)
print(f"found {len(blocks)} intermediate blocks")
kinds = {}
for name, body in blocks:
    lines = [ln.strip() for ln in body.splitlines()]
    gets = [ln for ln in lines if ln.startswith("get ")]
    mil = [ln for ln in gets if "militia" in ln]
    first = mil[0] if mil else None
    kinds.setdefault(first, []).append(name)
    print(f"{name:28s} {first}")

print()
print("=== distinct first military lines ===")
for k, v in sorted(kinds.items(), key=lambda kv: -len(kv[1])):
    print(f"{len(v):3d}  {k!r}")
    print(f"      e.g. {v[0]}")
