"""jl3: variant experiment harness.

Runs jl3 for a set of seeds and prints the aggregate metrics, so an AI change
can be evaluated in one shot.

Usage: python _tools/jl3_bench.py [minutes] [seeds]
"""
from __future__ import annotations

import os
import statistics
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
    from soundrts.worldunit import Soldier, Worker
sys.argv = saved

config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 20
SEEDS = (
    [int(s) for s in sys.argv[2].split(",")]
    if len(sys.argv) > 2
    else [42, 7, 2024]
)
FACS = ["britons", "franks", "chinese", "mongols"]


def run(seed):
    world = World([], seed)
    world._parse_map(MAP.read_text(encoding="utf-8"))
    world.square_width = int(world.square_width * P)
    world._build_map()
    clients = []
    for i, fac in enumerate(FACS, start=1):
        c = DummyClient("intermediate")
        c.faction = fac
        c.alliance = str(i)
        clients.append(c)
    world.populate_map(clients, random_starts=False, equivalents=True)
    comps = [
        p
        for p in world.players
        if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
    ]
    seen_up = {c: set() for c in comps}
    click = {}
    first_attack = {}
    peak = {c: 0 for c in comps}
    max_vils = {c: 0 for c in comps}
    for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
        world.update()
        t = world.time
        for c in comps:
            for up in getattr(c, "upgrades", None) or ():
                if up not in seen_up[c]:
                    seen_up[c].add(up)
                    if up == "feudal_age":
                        click.setdefault(c, t)
            n_army = sum(1 for u in c.units if isinstance(u, Soldier))
            if n_army > peak[c]:
                peak[c] = n_army
            n_v = sum(1 for u in c.units if isinstance(u, Worker))
            if n_v > max_vils[c]:
                max_vils[c] = n_v
            if c not in first_attack:
                for u in c.units:
                    if not isinstance(u, Soldier):
                        continue
                    for o in getattr(u, "orders", None) or ():
                        if getattr(o, "keyword", "") in (
                            "attack",
                            "attack_move",
                            "chase",
                        ):
                            first_attack[c] = t
                            break
                    if c in first_attack:
                        break
    return comps, click, first_attack, peak, max_vils


rows = []
for seed in SEEDS:
    comps, click, first_attack, peak, max_vils = run(seed)
    for c in comps:
        rows.append(
            (
                seed,
                c.faction,
                click.get(c),
                first_attack.get(c),
                peak[c],
                max_vils[c],
            )
        )

print(f"{'seed':>6} {'faction':10} {'feudal_s':>9} {'attack_s':>9} {'army':>5} {'vils':>5}")
for seed, fac, cl, fa, pk, v in rows:
    print(
        f"{seed:>6} {fac:10} "
        f"{('%9.0f' % (cl / 1000)) if cl is not None else '      ---'} "
        f"{('%9.0f' % (fa / 1000)) if fa is not None else '      ---'} "
        f"{pk:>5} {v:>5}"
    )

fa_list = [r[3] for r in rows if r[3] is not None]
cl_list = [r[2] for r in rows if r[2] is not None]
print()
print(
    f"feudal clicks: n={len(cl_list)}/{len(rows)} "
    f"median={statistics.median(cl_list) / 1000 if cl_list else float('nan'):.0f}s "
    f"max={max(cl_list) / 1000 if cl_list else float('nan'):.0f}s"
)
print(
    f"first attacks: n={len(fa_list)}/{len(rows)} "
    f"median={statistics.median(fa_list) / 1000 if fa_list else float('nan'):.0f}s "
    f"max={max(fa_list) / 1000 if fa_list else float('nan'):.0f}s"
)
print(f"peak army median={statistics.median([r[4] for r in rows]):.1f}")
print(f"max villagers median={statistics.median([r[5] for r in rows]):.1f}")
