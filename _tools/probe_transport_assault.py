#!/usr/bin/env python3
"""Probe the transport-assault path: how many targets/units per tick?"""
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

GAME_MINUTES = float(sys.argv[1]) if len(sys.argv) > 1 else 20.0


def main() -> int:
    from soundrts.worldplayercomputer import Computer

    stats = Counter()
    t_assault = 0.0

    orig_assault = Computer._try_transport_assaults
    orig_targets = Computer._enemy_land_assault_targets
    orig_cands = Computer._idle_ground_assault_units
    orig_need = Computer._ground_units_needing_transport

    def assault(self):
        t0 = time.perf_counter()
        try:
            return orig_assault(self)
        finally:
            stats["assault_time"] += time.perf_counter() - t0
            stats["assault_calls"] += 1

    def targets(self):
        r = orig_targets(self)
        stats["n_targets"] += len(r)
        stats["targets_calls"] += 1
        return r

    def cands(self):
        r = orig_cands(self)
        stats["n_cands"] += len(r)
        stats["cand_calls"] += 1
        return r

    def need(self, units, dest_place):
        r = orig_need(self, units, dest_place)
        stats["n_need"] += len(r)
        stats["need_calls"] += 1
        stats["n_units_checked"] += len(units)
        return r

    Computer._try_transport_assaults = assault
    Computer._enemy_land_assault_targets = targets
    Computer._idle_ground_assault_units = cands
    Computer._ground_units_needing_transport = need

    world = _build_world(
        _ROOT / "res" / "multi" / "cw1.txt", 15, "beginner", 42, all_ai=True, mods=""
    )
    limit = int(GAME_MINUTES * 60 * 1000)
    t0 = time.perf_counter()
    while world.time < limit:
        world.update()
    wall = time.perf_counter() - t0

    print("=" * 70)
    print("probe: transport assault path")
    print("=" * 70)
    print(f"game minutes : {GAME_MINUTES}")
    print(f"wall seconds : {wall:.1f}")
    print(f"assault calls: {stats['assault_calls']}")
    print(f"  time       : {stats['assault_time']:.2f}s "
          f"({stats['assault_time'] / wall * 100:.1f}% of wall)")
    print(f"targets      : avg {stats['n_targets'] / max(1, stats['targets_calls']):.1f} "
          f"per call (n={stats['targets_calls']})")
    print(f"candidates   : avg {stats['n_cands'] / max(1, stats['cand_calls']):.1f} "
          f"per call (n={stats['cand_calls']})")
    print(f"need() calls : {stats['need_calls']}")
    print(f"  units chk  : {stats['n_units_checked']} "
          f"(=> _unit_can_reach calls)")
    print(f"  need found : {stats['n_need']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
