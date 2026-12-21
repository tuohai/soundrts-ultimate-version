"""Same-process determinism check for the crazyMod z5 AI.

Runs the same seed twice in one process and compares a rich digest of
both runs, so we can tell whether the divergence comes from the engine or
from the new fallback/backfill mechanisms.

Usage::

    python _tools/probe_crazy_determinism.py [minutes] [seed] [base|both]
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
MODE = sys.argv[3] if len(sys.argv) > 3 else "both"

if MODE == "base":
    Computer._fallback_train_army_when_plan_stalled = lambda self: False
    Computer._ensure_missing_requirement_buildings = lambda self: False
elif MODE == "fallback":
    Computer._ensure_missing_requirement_buildings = lambda self: False
elif MODE == "backfill":
    Computer._fallback_train_army_when_plan_stalled = lambda self: False

INVISIBLE = ("couveuse", "pouponniere", "termitiere", "laboratoire_larvaire",
             "fertiliseur_transgenetique")


def run(tag):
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

    trace = []
    for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
        world.update()
        r_units = tuple(
            sorted(
                (getattr(u, "id", 0), getattr(u, "type_name", "?"),
                 len(getattr(u, "orders", None) or ()))
                for u in robot.units
            )
        )
        z_units = tuple(
            sorted(
                (getattr(u, "id", 0), getattr(u, "type_name", "?"),
                 len(getattr(u, "orders", None) or ()))
                for u in zerg.units
            )
        )
        trace.append((
            world.time,
            robot.resources[0],
            robot.resources[1],
            robot._line_nb,
            r_units,
            z_units,
        ))
        zerg_inv = [
            u for u in zerg.units
            if u.is_a_building and u.type_name in INVISIBLE
        ]
        if not zerg_inv:
            break
    print(f"{tag}: ticks={len(trace)} last_t={trace[-1][0] if trace else None}")
    return trace


a = run("run1")
b = run("run2")

n = min(len(a), len(b))
for i in range(n):
    if a[i] != b[i]:
        print(f"\nFIRST DIVERGENCE at tick {i} (t={a[i][0]}ms)")
        for label, rec in (("A", a[i]), ("B", b[i])):
            print(f"  {label}: gold={rec[1]} wood={rec[2]} line={rec[3]} "
                  f"r_units={len(rec[4])} z_units={len(rec[5])}")
        for j in range(max(0, i - 2), i):
            print(f"  prev[{j}] A: gold={a[j][1]} line={a[j][3]} "
                  f"r={len(a[j][4])} z={len(a[j][5])}")
            print(f"  prev[{j}] B: gold={b[j][1]} line={b[j][3]} "
                  f"r={len(b[j][4])} z={len(b[j][5])}")
        ra = {x[0]: x for x in a[i][4]}
        rb = {x[0]: x for x in b[i][4]}
        for uid in sorted(set(ra) | set(rb), key=str):
            if ra.get(uid) != rb.get(uid):
                print(f"    robot unit {uid}: A={ra.get(uid)} B={rb.get(uid)}")
        za = {x[0]: x for x in a[i][5]}
        zb = {x[0]: x for x in b[i][5]}
        for uid in sorted(set(za) | set(zb), key=str):
            if za.get(uid) != zb.get(uid):
                print(f"    zerg  unit {uid}: A={za.get(uid)} B={zb.get(uid)}")
        break
else:
    print(f"\nNo divergence in the first {n} ticks (DETERMINISTIC)")
