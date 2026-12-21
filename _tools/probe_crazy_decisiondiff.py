"""Trace the first AI decision that differs between two same-process runs.

Instruments ``_fallback_train_army_when_plan_stalled`` and
``_ensure_missing_requirement_buildings`` and compares the decision log of
two runs of the same seed.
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
_orig_bf = Computer._ensure_missing_requirement_buildings
_orig_cand = Computer._fallback_army_train_candidates


def _cand(self):
    out = _orig_cand(self)
    CUR["log"].append((
        self.world.time,
        "cand",
        tuple((n, getattr(h, "id", 0)) for n, h in out),
    ))
    return out


def _fb(self):
    before = len(CUR["log"])
    r = _orig_fb(self)
    if len(CUR["log"]) == before:
        CUR["log"].append((self.world.time, "fb", ()))
    return r


def _bf(self):
    r = _orig_bf(self)
    if r:
        CUR["log"].append((self.world.time, "backfill", self._line_nb))
    return r


Computer._fallback_army_train_candidates = _cand
Computer._fallback_train_army_when_plan_stalled = _fb
Computer._ensure_missing_requirement_buildings = _bf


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
    print(f"{tag}: {len(log)} log entries")
    return log


a = run("run1")
b = run("run2")

n = min(len(a), len(b))
for i in range(n):
    if a[i] != b[i]:
        print(f"\nFIRST DIVERGENCE at log entry {i}")
        print(f"  A: t={a[i][0]} kind={a[i][1]} data={a[i][2]}")
        print(f"  B: t={b[i][0]} kind={b[i][1]} data={b[i][2]}")
        for j in range(max(0, i - 3), i):
            print(f"   [{j}] A t={a[j][0]} {a[j][1]} {a[j][2]}")
            print(f"   [{j}] B t={b[j][0]} {b[j][1]} {b[j][2]}")
        break
else:
    print(f"\nNo divergence in the first {n} log entries")
