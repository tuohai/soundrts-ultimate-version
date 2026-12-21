# -*- coding: utf-8 -*-
"""Parse every El Cid chapter and report what the engine makes of it.

Checks the things that are easy to get wrong in a hand-written map:
the grid size, the wrap-safe path lines, the start slots, the AI
triggers, and the objective bookkeeping.
"""
from __future__ import annotations

import logging
import os
import re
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

BASE = Path("mods/aoe2/single/El Cid")
COLS = "abcdefghijklmnopqrstuvwxyz"


def col_name(index1):
    return COLS[index1 - 1]


for chapter in sorted(BASE.glob("[0-9].txt")):
    if chapter.name == "0.txt":
        continue
    print("=" * 70)
    print("CHAPTER", chapter.name)
    world = World([], 42)
    world._parse_map(chapter.read_text(encoding="utf-8"))
    world._build_map()
    print("  nb_columns: %d  nb_lines: %d" % (world.nb_columns, world.nb_lines))
    print("  player_faction: %r" % getattr(world, "player_faction", None))
    print("  starting_squares: %s" % (world.starting_squares,))
    print("  grid squares: %d" % len(world.grid))

    # Wrap safety: a boundary entry would create a toroidal portal.
    bad = []
    for kind in ("west_east_paths", "south_north_paths"):
        for raw in chapter.read_text(encoding="utf-8").splitlines():
            line = raw.split(";", 1)[0].strip()
            if not line.startswith(kind + " "):
                continue
            for tok in line.split()[1:]:
                m = re.match(r"^([a-z]+)(\d+)$", tok)
                if not m:
                    continue
                col = 0
                for ch in m.group(1):
                    col = col * 26 + (ord(ch) - ord("a") + 1)
                row = int(m.group(2))
                if kind == "west_east_paths" and col == world.nb_columns:
                    bad.append((kind, tok))
                if kind == "south_north_paths" and row == world.nb_lines:
                    bad.append((kind, tok))
    print("  WRAP-SAFE: %s" % ("OK" if not bad else "WRAP! %s" % bad))

    client = DirectClient("player1", None)
    client.faction = getattr(world, "player_faction", None) or "spanish"
    client.alliance = None
    world.populate_map([client], random_starts=False)
    world._update_buckets()

    print("  players:")
    for p in world.players:
        print("    %-10s num=%-3s alliance=%-6s AI_type=%-12r units=%d"
              % (type(p).__name__, p.number, getattr(p, "alliance", None),
                 getattr(p, "AI_type", None), len(p.units)))
        if p.number == 1:
            print("      units:", Counter(u.type_name for u in p.units).most_common())

    print("  player triggers: %d" % len(world.players[0].triggers))
    print("  objectives: %s" % sorted(
        (n, o.description) for n, o in getattr(world.players[0], "objectives", {}).items()
    ))
    print()
