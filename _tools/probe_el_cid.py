# -*- coding: utf-8 -*-
"""Probe the El Cid campaign maps: load them, populate, simulate ticks.

Used to verify the ch1 alliance / hero-swap fixes, the ch2 relic
objectives, the ch4 optional-mosque objective and the ch5 siege timer.
"""
from __future__ import annotations

import logging
import os
import sys
import warnings
from collections import Counter
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import rules
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DirectClient

sys.argv = saved

config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()

logging.disable(logging.WARNING)

CAMP = Path("mods/aoe2/single/El Cid")
FACTION = {1: "spanish", 2: "spanish", 3: "saracens", 4: "saracens",
           5: "spanish", 6: "spanish"}


def build(chapter: int):
    # The game loads the campaign's rules.txt as an extra resource layer
    # (res._reload adds the campaign package), so rules.load() sees the
    # campaign-local npc_* definitions together with the mod's.
    rules.load(
        res.text("rules", append=True),
        (CAMP / "rules.txt").read_text(encoding="utf-8"),
    )
    world = World([], 42)
    world._parse_map((CAMP / f"{chapter}.txt").read_text(encoding="utf-8"))
    world.square_width = int(world.square_width * 1000)
    world._build_map()
    client = DirectClient("player1", None)
    client.faction = FACTION[chapter]
    client.alliance = None
    client.interface = type(
        "I", (), {"queue_srv_event": lambda *a, **k: None}
    )()
    world.populate_map([client], random_starts=False)
    world._update_buckets()
    return world


def describe(world):
    print("  players:")
    for p in world.players:
        print("    %-10s num=%-3s alliance=%-5s AI=%-12s units=%d"
              % (type(p).__name__, p.number, getattr(p, "alliance", None),
                 getattr(p, "AI_type", None), len(p.units)))
    pl = world.players[0]
    print("  player units:", Counter(u.type_name for u in pl.units).most_common())
    print("  player objectives:")
    for num, o in sorted(getattr(pl, "objectives", {}).items()):
        print("    %s -> %r completed=%s"
              % (num, o.description, getattr(o, "completed", None)))
    print("  player triggers:")
    for t in pl.triggers:
        print("    ", t)


def main():
    chapters = [int(a) for a in sys.argv[1:]] or [1, 2, 3, 4, 5, 6]
    for ch in chapters:
        print("=" * 70)
        print("CHAPTER", ch)
        print("=" * 70)
        world = build(ch)
        describe(world)
        print("  --- simulating 200 ticks ---")
        pl = world.players[0]
        for i in range(1, 200):
            world.update()
        print("  after 200 ticks: time=%dms units=%s"
              % (world.time, Counter(u.type_name for u in pl.units).most_common()))
        print("  objectives:", {n: getattr(o, "completed", None)
                                for n, o in sorted(getattr(pl, "objectives", {}).items())})
        print()


if __name__ == "__main__":
    main()
