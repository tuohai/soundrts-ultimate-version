"""res jl1: why is first discovery 204300 ms on most seeds but 212700 on one?

Logs, per seed: the discovery time, the AI's plan line index over time, and
the number of explored squares, to find what makes the slow seed slow.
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


for seed in (42, 43, 44, 45, 46):
    world, hp, comp = build(seed)
    disc = None
    seen_counts = []
    lines = []
    last = -1
    for _ in range(int((8 * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
        world.update()
        t = world.time
        minute = t // 60000
        if minute != last:
            last = minute
            seen_counts.append(
                (minute, len(comp.strictly_observed_before_squares))
            )
            lines.append((minute, getattr(comp, "_line_nb", -1)))
        if disc is None:
            for o in comp.perception:
                if getattr(o, "player", None) is hp:
                    disc = t
                    break
        if disc is not None:
            break
    print(f"seed {seed}: discovery={disc} line={getattr(comp, '_line_nb', '?')}")
    print(f"   observed per minute: {seen_counts}")
    print(f"   plan line per minute: {lines}")
