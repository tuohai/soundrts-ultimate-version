"""jl3: post-Feudal state probe — why do the AIs not build barracks / train?

Traces, per minute, for every intermediate AI:
  resources, whether barracks/archery-range exist, gold workers,
  the pending production makers (what the plan wants built),
  the get-line trainer needs (food/wood/gold), and the plan phase names.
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
    from soundrts.worldunit import Soldier, Worker
sys.argv = saved

config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

MAP = ROOT / "mods" / "aoe2" / "multi" / "jl3.txt"
MINUTES = int(sys.argv[1]) if len(sys.argv) > 1 else 22
SEEDS = [int(s) for s in sys.argv[2].split(",")] if len(sys.argv) > 2 else [42]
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
    last_min = -1
    for _ in range(int(MINUTES * 60 * 1000 / VIRTUAL_TIME_INTERVAL)):
        world.update()
        t = world.time
        minute = t // 60000
        if minute == last_min:
            continue
        last_min = minute
        for c in comps:
            r = list(c.resources or ())
            r += [0] * (3 - len(r))
            g, w, f = r[:3]
            blds = []
            for u in c.units:
                if getattr(u, "is_a_building", False):
                    blds.append(getattr(u, "name", "?"))
            army = sum(1 for u in c.units if isinstance(u, Soldier))
            vils = sum(1 for u in c.units if isinstance(u, Worker))
            on_gold = 0
            for u in c.units:
                if isinstance(u, Worker):
                    d = getattr(u, "deposit", None)
                    if d is not None and getattr(d, "resource_index", 0) == 0:
                        on_gold += 1
            try:
                pm = [
                    getattr(m, "name", "?")
                    for m in c._pending_production_makers(ignore_age_defer=True)
                ]
            except Exception as exc:
                pm = [f"ERR {exc}"]
            try:
                ph = list(c._plan_unmet_phase_names())
                phl = list(c._plan_unmet_phase_names(lookahead=True))
            except Exception:
                ph = phl = []
            try:
                tneed = (
                    c._owned_trainer_resource_need_compute(0),
                    c._owned_trainer_resource_need_compute(1),
                    c._owned_trainer_resource_need_compute(2),
                )
            except Exception:
                tneed = (0, 0, 0)
            print(
                f"m{minute:>3} {c.faction:9} g={g:>4} w={w:>4} f={f:>4} "
                f"v={vils:>2} army={army:>3} goldw={on_gold} "
                f"train(g,w,f)={tneed} phase={ph}/{phl} pm={pm} "
                f"bld={blds}"
            )


for s in SEEDS:
    print(f"=== seed {s} ===")
    run(s)
