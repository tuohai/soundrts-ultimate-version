"""jl3: A/B experiment harness.

Monkeypatches Computer methods at runtime so AI changes can be evaluated
without editing the source tree.

Usage: python _tools/jl3_ab.py [minutes] [seeds]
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

# ---------------------------------------------------------------- variants


def variant_no_villager_hold(self, n_workers, worker_type):
    """Never hold villagers while banking the first expensive age."""
    if n_workers < 6:
        return False
    return False


def variant_hold_soft(self, n_workers, worker_type):
    """Hold only once the bank is genuinely close to the goal."""
    if n_workers < 6:
        return False
    if self._saving_food_for_age():
        phases = self._plan_unmet_phase_names()
        if phases:
            pc = self.rules.unit_class(phases[0]) if False else None
            from soundrts.definitions import rules as _rules

            pc = _rules.unit_class(phases[0])
            cost = getattr(pc, "cost", None) if pc is not None else None
            if cost and self.missing_resources(cost):
                need = cost[2] if len(cost) > 2 else 0
                res = getattr(self, "resources", None) or ()
                have = res[2] if len(res) > 2 else 0
                # Bank is at least half-way: stop growing.
                if need and have * 2 >= need:
                    return True
                return False
    return False


VARIANTS = {
    "baseline": None,
    "no_hold": variant_no_villager_hold,
    "hold_soft": variant_hold_soft,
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


original = Computer._should_hold_extra_workers
for name, patch in VARIANTS.items():
    if patch is None:
        Computer._should_hold_extra_workers = original
    else:
        Computer._should_hold_extra_workers = patch
    rows = []
    for seed in SEEDS:
        comps, click, first_attack, peak, max_vils = run(seed)
        for c in comps:
            rows.append(
                (seed, c.faction, click.get(c), first_attack.get(c), peak[c], max_vils[c])
            )
    fa_list = [r[3] for r in rows if r[3] is not None]
    cl_list = [r[2] for r in rows if r[2] is not None]
    print(f"--- variant: {name} ---")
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
