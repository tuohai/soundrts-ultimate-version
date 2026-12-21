# -*- coding: utf-8 -*-
"""Probe: what does a deeper rollback window cost?

The pause threshold moves with the window, so a deeper window buys more
tolerance for a long pause.  But every frame of window costs a snapshot.

This measures the real footprint of the rollback history at several window
sizes, and compares two strategies:

  * **every-frame snapshots** (what SoundRTS does now): a snapshot per
    frame, so a window of N frames costs N snapshots;
  * **sparse snapshots** (what Mushroom Wars 2 does): a snapshot every
    ``interval`` frames, so a window of N frames costs N/interval
    snapshots -- at the price of having to re-simulate the frames between
    the snapshot and the dirty frame.

The capture *time* matters too: it is paid on the world thread, every
frame.
"""
from __future__ import annotations

import gc
import os
import sys
import time
import tracemalloc
import warnings

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

_saved = sys.argv
sys.argv = [_saved[0] if _saved else "pytest"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts.net.snapshot import capture_snapshot
sys.argv = _saved

import logging

logging.disable(logging.WARNING)

from soundrts.net.headless import HeadlessMatch

VIRTUAL_TIME_INTERVAL = 300


def build_world():
    m = HeadlessMatch(map_name="jl1", logins=("host", "guest"))
    m.connect("host")
    m.connect("guest")
    m.setup_room()
    m.build_worlds()
    return m, m.clients["host"].world


def measure(world, n_snapshots: int):
    """Capture *n_snapshots* and report the time and the retained size."""
    for _ in range(5):
        world.update()
    gc.collect()
    tracemalloc.start()
    base = tracemalloc.take_snapshot()
    snaps = []
    t0 = time.perf_counter()
    for _ in range(n_snapshots):
        snaps.append(capture_snapshot(world))
        world.update()
    t1 = time.perf_counter()
    cur, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    del snaps
    gc.collect()
    return (t1 - t0) / n_snapshots * 1000.0, (cur) / 1048576.0


def main():
    m, world = build_world()
    try:
        # One snapshot's cost and size.
        ms, mb = measure(world, 64)
        per_snapshot_mb = mb / 64.0
        print("per snapshot: %.2f ms, %.1f MB retained (64 snapshots)" % (ms, mb))
        print("=> one snapshot ~= %.0f KB" % (per_snapshot_mb * 1024))
        print()

        print("=== every-frame snapshots (what SoundRTS does now) ===")
        print("  window   game time   snapshots   memory")
        for history in (64, 128, 200, 256):
            _, mb = measure(world, history)
            print("  %5d    %6.1f s    %8d   %7.1f MB"
                  % (history, history * VIRTUAL_TIME_INTERVAL / 1000.0,
                     history, mb))
        print()

        print("=== sparse snapshots every 10 frames (Mushroom Wars 2 style) ===")
        print("  window   game time   snapshots   memory")
        for history in (64, 128, 200, 256):
            snaps = history // 10
            _, mb = measure(world, snaps)
            print("  %5d    %6.1f s    %8d   %7.1f MB"
                  % (history, history * VIRTUAL_TIME_INTERVAL / 1000.0,
                     snaps, mb))
    finally:
        m.close()


if __name__ == "__main__":
    main()
