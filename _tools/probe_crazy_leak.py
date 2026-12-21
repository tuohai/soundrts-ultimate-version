"""Reproduce the cross-run state leak in the crazyMod z5 batch.

Running seed 3 alone is deterministic (616.8 s, peak army 24).  Running it
after other seeds in the same process gives 1617.9 s / peak 227.  So some
module- or class-level state survives between ``World`` instances.

This probe:
  1. runs seed 3 alone and records the result,
  2. runs seed 1 then seed 3 in the same process and records seed 3,
  3. snapshots module-level and class-level mutable state before/after to
     find what leaks.
"""
from __future__ import annotations

import gc
import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL
    from soundrts.lib.nofloat import PRECISION as P
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DummyClient
    from soundrts.worldplayercomputer import Computer
    sys.argv = saved

config.mods = "crazyMod9beta10"
res.set_mods("crazyMod9beta10")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "crazyMod9beta10" / "multi" / "z5.txt"
MINUTES = 30

from soundrts.worldunit import Soldier

INVISIBLE = ("couveuse", "pouponniere", "termitiere", "laboratoire_larvaire",
             "fertiliseur_transgenetique")


def run_seed(seed):
    world = World([], seed)
    world._parse_map(MAP.read_text(encoding="utf-8"))
    world.square_width = int(world.square_width * P)
    world._build_map()
    clients = []
    for i, fac in enumerate(["vermine", "robotique"], start=1):
        c = DummyClient("intermediate")
        c.faction = fac
        c.alliance = str(i)
        clients.append(c)
    world.populate_map(clients, random_starts=False, equivalents=True)
    comps = [
        p for p in world.players
        if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
    ]
    robot = next(c for c in comps if c.faction == "robotique")
    zerg = next(c for c in comps if c.faction == "vermine")
    killed_at = None
    peak = 0
    for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
        world.update()
        arm = [u for u in robot.units if isinstance(u, Soldier) and not u.is_a_building]
        peak = max(peak, len(arm))
        inv = [u for u in zerg.units
               if u.is_a_building and u.type_name in INVISIBLE]
        if not inv:
            killed_at = world.time
            break
    return {
        "killed_s": (killed_at / 1000) if killed_at else None,
        "peak": peak,
    }


def snapshot():
    """Shallow snapshot of module/class level mutable containers."""
    import soundrts.worldplayercomputer as wpc
    import soundrts.definitions as defs
    out = {}
    for mod in (wpc, defs):
        for name, obj in vars(mod).items():
            if name.startswith("__"):
                continue
            if isinstance(obj, (list, dict, set)):
                out[f"{mod.__name__}.{name}"] = (type(obj).__name__, len(obj))
            elif isinstance(obj, type):
                for attr, val in vars(obj).items():
                    if attr.startswith("__"):
                        continue
                    if isinstance(val, (list, dict, set)):
                        out[f"{mod.__name__}.{name}.{attr}"] = (
                            type(val).__name__, len(val))
    return out


print("=== seed 3 alone ===")
r1 = run_seed(3)
print("   ", r1)

snap_after_1 = snapshot()

print("=== seed 1 (warm-up) ===")
r_warm = run_seed(1)
print("   ", r_warm)

snap_after_warm = snapshot()

print("=== seed 3 again, same process ===")
r2 = run_seed(3)
print("   ", r2)

print("\nseed3 alone :", r1)
print("seed3 after :", r2)
print("SAME:", r1 == r2)

print("\n=== state that changed during the warm-up run ===")
for key in sorted(set(snap_after_1) | set(snap_after_warm)):
    a = snap_after_1.get(key)
    b = snap_after_warm.get(key)
    if a != b:
        print(f"  {key}: {a} -> {b}")
