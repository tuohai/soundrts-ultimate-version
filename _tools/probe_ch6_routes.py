# -*- coding: utf-8 -*-
"""Probe: from WHERE do the ch6 besiegers actually attack the citadel?

Usage:
    python _tools/probe_ch6_routes.py [map_path] [ticks]

Runs the ch6 defence map headless twice:
  * once with the player garrison where the map puts it (normally e6)
  * once with the whole player garrison moved to e5 -- the "park the army
    on the bridge approach and hold the pass" tactic the user complains
    about.

For every besieger AI it reports:
  * crossings: which squares of the river row (row 4) it ever stood on
  * near:     which squares within 1 of the citadel it ever reached
  * reached:  whether it ever stood on the citadel square itself
"""
from __future__ import annotations

import logging
import os
import re
import sys
import warnings
from collections import defaultdict
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

saved = sys.argv
sys.argv = [saved[0] if saved else "probe"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts import config
    from soundrts.definitions import rules
    from soundrts.lib import sound
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DirectClient

sys.argv = saved

sound.pause_music = lambda *a, **k: None
config.mods = "aoe2"
res.set_mods("aoe2")

CAMP_RULES = Path("mods/aoe2/single/Joan of Arc/rules.txt")
rules.load(res.text("rules", append=True), CAMP_RULES.read_text(encoding="utf-8"))

logging.disable(logging.WARNING)

COLS = "abcdefghij"
RIVER_ROW = 3  # 0-based row index of the Oise (file row 4)


def nm(col, row):
    return f"{COLS[col]}{row + 1}"


def _move_player_to(text, square):
    """Rewrite the player line so the whole garrison spawns on ``square``."""
    out = []
    for line in text.splitlines():
        m = re.match(r"^player\s+(.*)$", line)
        if m:
            body = m.group(1)
            # player <gold> <wood> <food> <stone> <square> ...
            toks = body.split()
            toks[4] = square
            line = "player " + " ".join(toks)
        out.append(line)
    return "\n".join(out)


def run(map_path, player_square=None, ticks=3000):
    text = Path(map_path).read_text(encoding="utf-8")
    if player_square:
        text = _move_player_to(text, player_square)

    world = World([], 42)
    world._parse_map(text)
    world.square_width = int(world.square_width * 1000)
    world._build_map()

    client = DirectClient("player1", None)
    client.faction = "franks"
    client.alliance = None
    client.interface = type("I", (), {"queue_srv_event": lambda *a, **k: None})()
    world.populate_map([client], random_starts=False)
    world._update_buckets()

    player = world.players[0]
    comps = list(world.players[1:])
    citadel = world.grid.get("4,5")

    crossings = defaultdict(set)
    near = defaultdict(set)
    reached = defaultdict(set)

    for _ in range(ticks):
        world.update()
        for idx, c in enumerate(comps):
            for u in list(getattr(c, "units", ())):
                p = getattr(u, "place", None)
                if p is None or not hasattr(p, "col"):
                    continue
                if p.row == RIVER_ROW:
                    crossings[idx].add(nm(p.col, p.row))
                if max(abs(p.col - 4), abs(p.row - 5)) <= 1:
                    near[idx].add(nm(p.col, p.row))
                if p is citadel:
                    reached[idx].add(nm(p.col, p.row))

    print(f"=== {map_path}  player_at={player_square}  ticks={ticks} ===")
    for idx, c in enumerate(comps):
        types = sorted({getattr(u, "type_name", "?") for u in getattr(c, "units", ())})
        soldiers = sorted(
            t for t in types if t not in (
                "town_center", "house", "farm", "mill", "barracks",
                "archery_range", "stables", "blacksmith", "workshop",
                "monastery", "aoe_castle", "scouttower", "siege_tower",
            )
        )
        print(f"  comp{idx + 1}: units={len(getattr(c, 'units', ()))} soldiers={soldiers}")
        print(f"      crossings(row4) = {sorted(crossings[idx])}")
        print(f"      near citadel    = {sorted(near[idx])}")
        print(f"      stood on citadel= {sorted(reached[idx])}")

    ptypes = sorted({getattr(u, "type_name", "?") for u in getattr(player, "units", ())})
    print(f"  PLAYER units={len(getattr(player, 'units', ()))} types={ptypes}")
    print()


if __name__ == "__main__":
    map_path = (
        sys.argv[1] if len(sys.argv) > 1 else "mods/aoe2/single/Joan of Arc/6.txt"
    )
    ticks = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
    run(map_path, None, ticks)
    run(map_path, "e5", ticks)
