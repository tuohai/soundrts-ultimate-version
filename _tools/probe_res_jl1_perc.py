"""res jl1: what object triggers the perception at ~204 s, and where is the
peasant at that moment?

Prints the peasant's square every 2 s from t=60 s and, at the discovery
tick, the object that entered the AI's perception.
"""
from __future__ import annotations

import logging
import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient
sys.argv = saved

logging.disable(logging.WARNING)
config.mods = ""
res.set_mods("")
res.load_rules_and_ai()

JL1 = ROOT / "res" / "multi" / "jl1.txt"
SEEDS = [int(s) for s in sys.argv[1].split(",")] if len(sys.argv) > 1 else [42, 45]


def build(seed):
    from soundrts.definitions import rules
    from soundrts.lib.nofloat import PRECISION as P

    faction = rules.factions[0] if rules.factions else "human_faction"
    world = World([], seed)
    world._parse_map(JL1.read_text(encoding="utf-8"))
    world.square_width = int(world.square_width * P)
    world._build_map()

    class _Stub:
        def queue_srv_event(self, *a, **k):
            pass

        def __getattr__(self, n):
            return lambda *a, **k: None

    human = DirectClient("idle_human", None)
    human.faction = faction
    human.alliance = "1"
    human.interface = _Stub()
    cpu = DummyClient("intermediate")
    cpu.faction = faction
    cpu.alliance = "2"
    world.populate_map([human, cpu], random_starts=False)
    players = list(world.players)
    return world, players[0], players[1]


for seed in SEEDS:
    world, hp, comp = build(seed)
    print(f"=== seed {seed} ===")
    prev_perc = set(comp.perception)
    last = -1
    for _ in range(int((220 * 1000) / VIRTUAL_TIME_INTERVAL)):
        world.update()
        t = world.time
        perc = set(comp.perception)
        new = perc - prev_perc
        prev_perc = perc
        hpnew = [o for o in new if getattr(o, "player", None) is hp]
        if hpnew:
            for o in hpnew:
                print(
                    f"  t={t:>6} NEW HUMAN OBJ {getattr(o, 'type_name', '?')}"
                    f"@{getattr(o, 'place', None) and o.place.id}"
                )
            for u in comp.units:
                print(
                    f"        ai {getattr(u, 'type_name', '?')}@{u.place.id}"
                    f" sr={getattr(u, 'sight_range', None)}"
                )
            break
        if t // 5000 != last:
            last = t // 5000
            ps = [
                f"{getattr(u, 'type_name', '?')}@{u.place.id}"
                for u in comp.units
                if getattr(u, "type_name", "") == "peasant"
            ]
            print(f"  t={t:>6} peasant={ps} obs={sorted(s.id for s in comp.strictly_observed_before_squares)}")
