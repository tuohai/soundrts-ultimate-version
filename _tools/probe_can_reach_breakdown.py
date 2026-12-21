#!/usr/bin/env python3
"""Profile inside _unit_can_reach: where does the 20us/call go?

Splits the measured time into:
  * memo hit (dict lookup only)
  * memo miss -> can_reach (the A*)
and reports the counts.
"""
from __future__ import annotations

import os
import sys
import time
from collections import Counter
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
os.chdir(_ROOT)
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(_ROOT))

import warnings

warnings.simplefilter("ignore")

from bench_headless import _build_world, _silence_logs

_silence_logs()

GAME_MINUTES = float(sys.argv[1]) if len(sys.argv) > 1 else 12.0


def main() -> int:
    from soundrts.worldplayercomputer import Computer

    stats = Counter()
    t_memo = 0.0
    t_search = 0.0

    orig_memo_get = Computer._play_memo_get

    def memo_get(self, key, factory):
        memo = getattr(self, "_play_memo", None)
        if memo is None:
            return factory()
        if key not in memo:
            stats["miss"] += 1
            t0 = time.perf_counter()
            v = factory()
            stats["search_time"] += time.perf_counter() - t0
            memo[key] = v
            return v
        stats["hit"] += 1
        return memo[key]

    orig_can_reach = Computer._unit_can_reach

    def patched(self, unit, dest, avoid=False):
        t0 = time.perf_counter()
        try:
            return orig_can_reach(self, unit, dest, avoid)
        finally:
            stats["total_time"] += time.perf_counter() - t0

    Computer._play_memo_get = memo_get
    Computer._unit_can_reach = patched

    world = _build_world(
        _ROOT / "res" / "multi" / "cw1.txt", 15, "beginner", 42, all_ai=True, mods=""
    )
    limit = int(GAME_MINUTES * 60 * 1000)
    t0 = time.perf_counter()
    while world.time < limit:
        world.update()
    wall = time.perf_counter() - t0

    print("=" * 70)
    print("probe: inside _unit_can_reach")
    print("=" * 70)
    print(f"game minutes : {GAME_MINUTES}")
    print(f"wall seconds : {wall:.1f}")
    print(f"memo hit     : {stats['hit']}")
    print(f"memo miss    : {stats['miss']}")
    print(f"time in _unit_can_reach : {stats['total_time']:.2f}s "
          f"({stats['total_time'] / wall * 100:.1f}%)")
    print(f"time in search (misses) : {stats['search_time']:.2f}s")
    n = stats["hit"] + stats["miss"]
    if n:
        print(f"avg per call : {stats['total_time'] / n * 1e6:.1f} us")
    if stats["miss"]:
        print(f"avg per miss : {stats['search_time'] / stats['miss'] * 1e6:.1f} us")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
