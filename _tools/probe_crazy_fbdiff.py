"""Log every fallback production order, to compare two same-process runs.

Runs the same seed twice in one process and prints the fallback train
orders of each run, so we can see whether the *same* unit is trained at
the *same* tick in both runs.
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
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 25
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 42

INVISIBLE = ("couveuse", "pouponniere", "termitiere", "laboratoire_larvaire",
             "fertiliseur_transgenetique")

CUR = {"log": None}

_orig_fb = Computer._fallback_train_army_when_plan_stalled
_orig_cand = Computer._fallback_army_train_candidates


def _fb(self):
    cands = self._fallback_army_train_candidates()
    if cands:
        CUR["log"].append(
            (self.world.time, self._line_nb, tuple(c[0] for c in cands))
        )
    return _orig_fb(self)


Computer._fallback_train_army_when_plan_stalled = _fb


def run(tag):
    CUR["log"] = []
    world = World([], SEED)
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
    robot = next(
        p for p in world.players
        if getattr(p, "AI_type", None) == "intermediate"
        and p.faction == "robotique"
    )
    zerg = next(p for p in world.players if getattr(p, "faction", "") == "vermine")

    for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
        world.update()
        zerg_inv = [
            u for u in zerg.units
            if u.is_a_building and u.type_name in INVISIBLE
        ]
        if not zerg_inv:
            break
    log = CUR["log"]
    print(f"{tag}: {len(log)} fallback candidate observations")
    return log


a = run("run1")
b = run("run2")

n = min(len(a), len(b))
for i in range(n):
    if a[i] != b[i]:
        print(f"\nFIRST DIVERGENCE at observation {i}")
        print(f"  A: t={a[i][0]} line={a[i][1]} cands={a[i][2]}")
        print(f"  B: t={b[i][0]} line={b[i][1]} cands={b[i][2]}")
        for j in range(max(0, i - 4), i):
            print(f"   [{j}] A t={a[j][0]} line={a[j][1]} cands={a[j][2]}")
            print(f"   [{j}] B t={b[j][0]} line={b[j][1]} cands={b[j][2]}")
        break
else:
    print(f"\nNo divergence in the first {n} observations")
