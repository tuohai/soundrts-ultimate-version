#!/usr/bin/env python3
"""Probe: how often is _unit_can_reach True/False, and how expensive is it?

Runs a short headless cw1 match (15 beginner AI) and instruments
``Computer._unit_can_reach`` to count True/False results and the time
spent inside the A* it triggers.
"""
from __future__ import annotations

import os
import sys
import time
from collections import Counter
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
os.chdir(_ROOT)
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

sys.path.insert(0, str(_ROOT))

import warnings

warnings.simplefilter("ignore")

from bench_headless import _build_world, _parse_args, _silence_logs

_silence_logs()

GAME_MINUTES = float(sys.argv[1]) if len(sys.argv) > 1 else 5.0


def main() -> int:
    from soundrts.worldplayercomputer import Computer

    stats = Counter()
    timings = {"total": 0.0, "calls": 0}

    orig_can_reach = Computer._unit_can_reach
    orig_compute = None

    def patched(self, unit, dest, avoid=False):
        t0 = time.perf_counter()
        try:
            res = orig_can_reach(self, unit, dest, avoid)
        finally:
            dt = time.perf_counter() - t0
            timings["total"] += dt
            timings["calls"] += 1
        stats["true" if res else "false"] += 1
        return res

    Computer._unit_can_reach = patched

    world = _build_world(
        _ROOT / "res" / "multi" / "cw1.txt",
        15,
        "beginner",
        42,
        all_ai=True,
        mods="",
    )

    limit = int(GAME_MINUTES * 60 * 1000)
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL

    t0 = time.perf_counter()
    ticks = 0
    while world.time < limit:
        world.update()
        ticks += 1
    wall = time.perf_counter() - t0

    print("=" * 70)
    print("probe: _unit_can_reach")
    print("=" * 70)
    print(f"game minutes : {GAME_MINUTES}")
    print(f"ticks        : {ticks}")
    print(f"wall seconds : {wall:.1f}")
    print(f"calls        : {timings['calls']}")
    print(f"  true       : {stats['true']}")
    print(f"  false      : {stats['false']}")
    if timings["calls"]:
        print(f"time in call : {timings['total']:.2f}s "
              f"({timings['total'] / wall * 100:.1f}% of wall)")
        print(f"avg per call : {timings['total'] / timings['calls'] * 1e6:.1f} us")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
