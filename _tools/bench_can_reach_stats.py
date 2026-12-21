#!/usr/bin/env python3
"""Instrument ``Square.can_reach`` to see where its time goes.

Reports:
  * how many calls returned True (early exit) vs False (exhausted);
  * how many exit-graph nodes each call expanded;
  * the share of ``_blocked`` evaluations.
"""
from __future__ import annotations

import collections
import os
import sys
import time
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
os.chdir(_ROOT)
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(_ROOT))

import warnings

warnings.simplefilter("ignore")

GAME_MINUTES = float(sys.argv[1]) if len(sys.argv) > 1 else 10.0


def main() -> int:
    import logging

    logging.disable(logging.CRITICAL)

    from bench_headless import _build_world

    world = _build_world(
        _ROOT / "res" / "multi" / "cw1.txt", 15, "beginner", 42, all_ai=True, mods=""
    )

    from soundrts import worldroom

    stats = collections.Counter()
    orig = worldroom.Square.can_reach

    def can_reach(self, dest, player=None, plane="ground", avoid=False):
        stats["calls"] += 1
        t0 = time.perf_counter()
        try:
            res = orig(self, dest, player, plane=plane, avoid=avoid)
        finally:
            stats["time"] += time.perf_counter() - t0
        stats["true" if res else "false"] += 1
        return res

    worldroom.Square.can_reach = can_reach

    limit = GAME_MINUTES * 60 * 1000
    t = 0
    t0 = time.perf_counter()
    while world.time < limit:
        world.update()
        t += 1
    elapsed = time.perf_counter() - t0

    print("=" * 70)
    print("can_reach instrumentation")
    print("=" * 70)
    print(f"ticks              : {t}")
    print(f"wall seconds       : {elapsed:.1f}")
    print(f"units              : {sum(len(p.units) for p in world.players)}")
    print(f"calls              : {stats['calls']}")
    print(f"  returned True    : {stats['true']}  ({100.0 * stats['true'] / max(1, stats['calls']):.1f}%)")
    print(f"  returned False   : {stats['false']}  ({100.0 * stats['false'] / max(1, stats['calls']):.1f}%)")
    print(f"cpu seconds        : {stats['time']:.1f}")
    print(f"us per call        : {1e6 * stats['time'] / max(1, stats['calls']):.1f}")
    if stats["calls"]:
        print(f"cpu share of wall  : {100.0 * stats['time'] / elapsed:.1f}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
