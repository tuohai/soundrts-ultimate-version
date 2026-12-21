"""res jl1: find the exact tick where seeds 42 and 45 diverge.

Prints the peasant's place / destination / order keyword every 500 ms from
t=20 s to t=215 s for two seeds so the first divergence is visible.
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


def snapshot(comp):
    out = []
    for u in comp.units:
        tn = getattr(u, "type_name", "?")
        d = getattr(u, "_destination", None)
        a = getattr(u, "action_target", None)
        o = getattr(u, "orders", None) or ()
        out.append(
            f"{tn}@{u.place.id}"
            f"{'/d' + d.id if d is not None else ''}"
            f"{'/a' + a.id if a is not None else ''}"
            f"{'/' + o[0].keyword if o else ''}"
        )
    return " ".join(sorted(out))


for seed in SEEDS:
    world, hp, comp = build(seed)
    print(f"=== seed {seed} ===")
    disc = None
    last = -1
    for _ in range(int((220 * 1000) / VIRTUAL_TIME_INTERVAL)):
        world.update()
        t = world.time
        if t // 500 != last:
            last = t // 500
            print(f"  t={t:>6} {snapshot(comp)}")
        if disc is None:
            for o in comp.perception:
                if getattr(o, "player", None) is hp:
                    disc = t
                    print(f"  DISCOVERED at {disc}")
                    break
        if disc is not None:
            break
