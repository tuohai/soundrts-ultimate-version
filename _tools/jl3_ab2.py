"""jl3: A/B experiment harness (v2) — coupled villager + wood-cap changes.

The jl3 analysis shows the pacing bottleneck is a *resource-rate* problem:

* the AI needs ~980 wood by minute 12 (mill 100 + 8 farms x 60 + barracks 175
  + archery range 175 + houses 50),
* the dark-age wood cap is a hard 2 lumberjacks (~47 wood/min),
* so 2 lumberjacks need >20 minutes for that wood alone.

The same fix must therefore raise BOTH the villager count (the town must be
big enough to staff 4-6 lumberjacks) and the wood cap (which must scale with
the town).  Growing the villagers alone was measured to make things *worse*:
the extra food bill was paid without the matching wood rate.

Usage: python _tools/jl3_ab2.py [minutes] [seeds]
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

ORIG_HOLD = Computer._should_hold_extra_workers
ORIG_WOODCAP = Computer._wood_gather_worker_cap


def hold_off(self, n_workers, worker_type):
    """Never hold villagers during the dark-age save."""
    return False


def woodcap_scaled(self, n_workers):
    """Wood cap scales with the town, but keeps 2 at 8 workers."""
    n_w = max(1, int(n_workers or 0))
    if self._before_first_expensive_food_age():
        return max(2, n_w // 4)
    return ORIG_WOODCAP(self, n_workers)


VARIANTS = {
    "baseline": (None, None),
    "hold_off": (hold_off, None),
    "woodcap": (None, woodcap_scaled),
    "hold_off+woodcap": (hold_off, woodcap_scaled),
}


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


for name, (hold, wcap) in VARIANTS.items():
    Computer._should_hold_extra_workers = ORIG_HOLD if hold is None else hold
    Computer._wood_gather_worker_cap = ORIG_WOODCAP if wcap is None else wcap
    rows = []
    for seed in SEEDS:
        comps, click, first_attack, peak, max_vils = run(seed)
        for c in comps:
            rows.append(
                (seed, c.faction, click.get(c), first_attack.get(c), peak[c], max_vils[c])
            )
    fa_list = [r[3] for r in rows if r[3] is not None]
    cl_list = [r[2] for r in rows if r[2] is not None]
    print(f"--- {name} ---")
    for seed, fac, cl, fa, pk, v in rows:
        print(
            f"  {seed:>6} {fac:10} "
            f"feudal={('%7.0fs' % (cl / 1000)) if cl is not None else '     ---'} "
            f"attack={('%7.0fs' % (fa / 1000)) if fa is not None else '     ---'} "
            f"army={pk:>3} vils={v:>3}"
        )
    print(
        f"  clicks={len(cl_list)}/{len(rows)} "
        f"med={statistics.median(cl_list) / 1000 if cl_list else float('nan'):.0f}s "
        f"attacks={len(fa_list)}/{len(rows)} "
        f"med={statistics.median(fa_list) / 1000 if fa_list else float('nan'):.0f}s "
        f"army_med={statistics.median([r[4] for r in rows]):.1f} "
        f"vils_med={statistics.median([r[5] for r in rows]):.1f}"
    )
    print()
