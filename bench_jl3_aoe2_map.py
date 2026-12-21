#!/usr/bin/env python3
"""aoe2 / jl3：地图资源分布 —— 每个出生格及其相邻格的树木/果园/金矿。"""

from __future__ import annotations

import os
import sys
import warnings
from pathlib import Path

_HERE = Path(__file__).resolve().parent
MAP = _HERE / "mods" / "aoe2" / "multi" / "jl3.txt"


def main():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    os.chdir(_HERE)
    saved = sys.argv[:]
    sys.argv = [sys.argv[0]]
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            from soundrts.lib.nofloat import PRECISION
            from soundrts.world import World

            world = World([], 42)
            world._parse_map(MAP.read_text(encoding="utf-8"))
            world.square_width = int(world.square_width * PRECISION)
            world._build_map()
            print("starting_squares:", list(world.starting_squares))
            for sq in world.squares:
                name = getattr(sq, "name", "?")
                deps = []
                for d in getattr(sq, "objects", ()) or ():
                    tn = getattr(d, "type_name", "?")
                    if tn in ("wood", "goldmine", "orchard", "stone_mine", "farm"):
                        deps.append((tn, getattr(d, "qty", 0) / 1000.0))
                if deps:
                    print(f"  {name}: {deps}")
            print()
            print("=== 每个出生格 1 格半径内的树木 ===")
            for sq in world.squares:
                if sq.id not in world.starting_squares:
                    continue
                print(f"start {getattr(sq,'name','?')} ({sq.x},{sq.y})")
                for n in getattr(sq, "neighbors", ()) or ():
                    trees = [
                        (getattr(d, "type_name", "?"), getattr(d, "qty", 0) / 1000.0)
                        for d in getattr(n, "objects", ()) or ()
                        if getattr(d, "type_name", "") in ("wood", "orchard", "goldmine")
                    ]
                    print(f"    neighbor {getattr(n,'name','?')}: {trees}")
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
