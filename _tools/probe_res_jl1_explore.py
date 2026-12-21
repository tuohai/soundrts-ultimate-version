"""res jl1: instrument do_auto_explore — what destination does the scout pick?"""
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
    from soundrts.worldunit.worldcreature import Creature
sys.argv = saved

logging.disable(logging.WARNING)
config.mods = ""
res.set_mods("")
res.load_rules_and_ai()

JL1 = ROOT / "res" / "multi" / "jl1.txt"

ORIG = Creature.do_auto_explore
CALLS = []


def patched(self):
    before = getattr(self, "_destination", None)
    ORIG(self)
    after = getattr(self, "_destination", None)
    if before is not after:
        CALLS.append(
            (
                getattr(self.player.world, "time", -1),
                getattr(self, "place", None),
                before,
                after,
                getattr(self, "action_target", None),
            )
        )


Creature.do_auto_explore = patched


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


for seed in (42, 45):
    CALLS.clear()
    world, hp, comp = build(seed)
    disc = None
    for _ in range(int((5 * 60 * 1000) / VIRTUAL_TIME_INTERVAL)):
        world.update()
        if disc is None:
            for o in comp.perception:
                if getattr(o, "player", None) is hp:
                    disc = world.time
                    break
        if disc is not None:
            break
    print(f"=== seed {seed} discovery={disc} ===")
    print(f"  destination changes: {len(CALLS)}")
    for c in CALLS[:40]:
        print(f"   t={c[0]:>6} at={c[1]} dest {c[2]} -> {c[3]} target={c[4]}")
    # how many squares are actually unknown over time?
    print(
        "  unknown_starting_squares=",
        [s.id for s in comp.unknown_starting_squares],
        " observed=",
        len(comp.strictly_observed_before_squares),
    )
