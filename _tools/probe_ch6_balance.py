# -*- coding: utf-8 -*-
"""Balance probe for ch6: does the defence hold, and how is it attacked?

Runs the map headless and samples every N ticks:
  * player unit count (garrison losses)
  * the citadel's HP (does the fortress survive?)
  * the besiegers' distribution over the north bank (are they massed on
    one approach or split over several?)

Prints a "front pressure" table: for each square adjacent to the citadel
region, how many enemy units were seen there over the run.

Usage:
    python _tools/probe_ch6_balance.py [map] [ticks] [sample_every]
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
CITADEL = (4, 5)  # e6


def nm(col, row):
    return f"{COLS[col]}{row + 1}"


def run(map_path, ticks=3000, sample_every=500):
    text = Path(map_path).read_text(encoding="utf-8")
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
    citadel_sq = world.grid.get("%d,%d" % CITADEL)

    pressure = Counter()
    seen_squares = Counter()
    crossed = Counter()

    print(f"=== {map_path} ticks={ticks} ===")
    print(f"{'tick':>6} {'pl_units':>9} {'citadel_hp':>11} {'enemy_n':>8}")
    for i in range(ticks):
        world.update()
        for c in comps:
            for u in list(getattr(c, "units", ())):
                p = getattr(u, "place", None)
                if p is None or not hasattr(p, "col"):
                    continue
                seen_squares[nm(p.col, p.row)] += 1
                if p.row == 3:
                    crossed[nm(p.col, p.row)] += 1
                if p.row >= 4 and max(abs(p.col - CITADEL[0]), abs(p.row - CITADEL[1])) <= 2:
                    pressure[nm(p.col, p.row)] += 1
        if (i + 1) % sample_every == 0:
            hp = None
            for o in getattr(citadel_sq, "objects", ()):
                tn = getattr(o, "type_name", "") or ""
                if "castle" in tn or tn == "town_center":
                    h = getattr(o, "hp", None)
                    if h is not None and (hp is None or h > hp):
                        hp = h
            enemy = sum(len(getattr(c, "units", ())) for c in comps)
            print(
                f"{i+1:6d} {len(getattr(player, 'units', ())):9d} "
                f"{str(hp):>11} {enemy:8d}"
            )

    print("\ncrossings used (row 4 squares):")
    for k, v in sorted(crossed.items(), key=lambda kv: -kv[1]):
        print(f"   {k}: {v}")
    print("\nnorth-bank front pressure (squares within 2 of e6):")
    for k, v in sorted(pressure.items(), key=lambda kv: -kv[1]):
        print(f"   {k}: {v}")
    print("\nmost-visited enemy squares overall:")
    for k, v in sorted(seen_squares.items(), key=lambda kv: -kv[1])[:16]:
        print(f"   {k}: {v}")
    print()


if __name__ == "__main__":
    mp = sys.argv[1] if len(sys.argv) > 1 else "mods/aoe2/single/Joan of Arc/6.txt"
    tk = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
    se = int(sys.argv[3]) if len(sys.argv) > 3 else 500
    run(mp, tk, se)
