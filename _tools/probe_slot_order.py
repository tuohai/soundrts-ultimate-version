# -*- coding: utf-8 -*-
"""Probe: which start slot does each player actually receive?

``world_map._parse_map`` appends the ``player`` line to ``players_starts``
during the line loop, and only AFTER the loop expands ``starting_squares``
into ``players_starts`` as well.  ``populate_map`` then zips
``world.players`` against ``chain(players_starts, computers_starts)``
POSITIONALLY.

So the ORDER of ``players_starts`` decides everything, and adding a
``starting_squares`` line can silently push the real player start out of
the zip window.  This probe prints the actual assignment.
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
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DirectClient

sys.argv = saved

config.mods = "aoe2"
res.set_mods("aoe2")
res.load_rules_and_ai()
logging.disable(logging.WARNING)

TARGETS = [
    ("Joan of Arc", "6.txt"),
    ("El Cid", "1.txt"),
    ("El Cid", "5.txt"),
    ("El Cid", "6.txt"),
]


def slot_units(start):
    """Human-readable list of the (square, type) entries of a start slot."""
    out = []
    for item in start[1]:
        if isinstance(item, (list, tuple)) and len(item) >= 3:
            out.append((item[0], getattr(item[1], "type_name", item[1]), item[2]))
    return out[:4]


for campaign, name in TARGETS:
    path = Path("mods/aoe2/single") / campaign / name
    world = World([], 42)
    world._parse_map(path.read_text(encoding="utf-8"))
    world._build_map()
    print("=" * 74)
    print(campaign, name)
    print("  grid key sample:", list(world.grid)[:3])
    for i, s in enumerate(world.players_starts):
        print("  players_starts[%d]: %s" % (i, slot_units(s)))
    for i, s in enumerate(world.computers_starts):
        print("  computers_starts[%d]: %s" % (i, slot_units(s)))

    client = DirectClient("player1", None)
    client.faction = getattr(world, "player_faction", None) or "spanish"
    client.alliance = None
    world.populate_map([client], random_starts=False)
    world._update_buckets()
    print("  -> players:")
    for p in world.players:
        print(
            "     %-9s num=%-4s units=%s start=%s"
            % (
                type(p).__name__,
                getattr(p, "number", None),
                Counter(u.type_name for u in p.units).most_common(4),
                getattr(p, "_map_start_square", None),
            )
        )
    print()
