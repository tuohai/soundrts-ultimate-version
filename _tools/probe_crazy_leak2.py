"""Find the cross-run state leak in the crazyMod z5 batch.

Same seed gives different results depending on what ran before it in the
same process.  This probe snapshots *every* module-level mutable container
in ``soundrts`` before and after a warm-up run, and reports which ones
changed -- that is the leak.
"""
from __future__ import annotations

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
    for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
        world.update()
        inv = [u for u in zerg.units
               if u.is_a_building and u.type_name in INVISIBLE]
        if not inv:
            killed_at = world.time
            break
    return (killed_at / 1000) if killed_at else None


def deep_snapshot():
    """Snapshot module-level mutable state across all soundrts modules."""
    import importlib
    import pkgutil

    import soundrts

    snap = {}
    mods = [soundrts]
    for mi in pkgutil.walk_packages(soundrts.__path__, "soundrts."):
        try:
            mods.append(importlib.import_module(mi.name))
        except Exception:
            continue
    for mod in mods:
        for name, obj in list(vars(mod).items()):
            if name.startswith("__"):
                continue
            try:
                if isinstance(obj, (list, dict, set, bytearray)):
                    snap[f"{mod.__name__}:{name}"] = (
                        type(obj).__name__,
                        len(obj),
                        repr(list(obj)[:8]) if isinstance(obj, (list, set)) else "",
                    )
                elif isinstance(obj, type) and obj.__module__.startswith("soundrts"):
                    for attr, val in list(vars(obj).items()):
                        if attr.startswith("__"):
                            continue
                        if isinstance(val, (list, dict, set)):
                            snap[f"{mod.__name__}:{name}.{attr}"] = (
                                type(val).__name__,
                                len(val),
                                repr(list(val)[:8]) if isinstance(val, (list, set)) else "",
                            )
            except Exception:
                pass
    return snap


print("warm-up run (seed 1) ...")
before = deep_snapshot()
t1 = run_seed(1)
after = deep_snapshot()
print("   killed_s:", t1)

changed = []
for key in sorted(set(before) | set(after)):
    a = before.get(key)
    b = after.get(key)
    if a != b:
        changed.append((key, a, b))

print(f"\n=== {len(changed)} module/class-level containers changed ===")
for key, a, b in changed:
    print(f"  {key}")
    print(f"      before: {a}")
    print(f"      after : {b}")
