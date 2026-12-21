"""jl3 multi-seed attack metric.

For each seed, runs the jl3 AoE2 map with 4 intermediate AIs and reports:
  * the time each AI clicked feudal_age,
  * the time each AI first attacked (a soldier got an attack/attack_move order),
  * the peak army size per AI.

Usage: python _tools/jl3_metric.py [minutes] [seed,seed,...]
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
    from soundrts.worldunit import Soldier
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

    ticks = int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)
    for _ in range(ticks):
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
    return comps, click, first_attack, peak


print(f"jl3 metric, {MINUTES} min, seeds {SEEDS}")
rows = []
for seed in SEEDS:
    comps, click, first_attack, peak = run(seed)
    for c in comps:
        cl = click.get(c)
        fa = first_attack.get(c)
        rows.append(
            (
                seed,
                c.faction,
                (cl / 1000 if cl is not None else None),
                (fa / 1000 if fa is not None else None),
                peak[c],
            )
        )

print()
print(f"{'seed':>6} {'faction':10} {'feudal_s':>9} {'attack_s':>9} {'peak_army':>9}")
for seed, fac, cl, fa, pk in rows:
    print(
        f"{seed:>6} {fac:10} "
        f"{('%9.0f' % cl) if cl is not None else '      ---'} "
        f"{('%9.0f' % fa) if fa is not None else '      ---'} "
        f"{pk:>9}"
    )

import statistics

fa_list = [r[3] for r in rows if r[3] is not None]
cl_list = [r[2] for r in rows if r[2] is not None]
print()
print(f"feudal clicks: n={len(cl_list)}/{len(rows)} "
      f"median={statistics.median(cl_list) if cl_list else float('nan'):.0f}s "
      f"max={max(cl_list) if cl_list else float('nan'):.0f}s")
print(f"first attacks: n={len(fa_list)}/{len(rows)} "
      f"median={statistics.median(fa_list) if fa_list else float('nan'):.0f}s "
      f"max={max(fa_list) if fa_list else float('nan'):.0f}s")
