# -*- coding: utf-8 -*-
"""Probe: the cost side of the comparison — measured honestly.

The first version of this probe was misleading in two ways, and this
one fixes both:

* ``tracemalloc`` was running during the timing loop, which inflates
  every allocation by a large factor.  The snapshot time is measured
  *without* it; the memory is measured separately.
* the "rollback" measurement timed a ``_repair()`` that had nothing to
  repair, so it reported 0.00 ms.  Here a rollback is *forced*, by
  contradicting a prediction, and the re-simulation is timed.

What it measures, on a real map with the real snapshot code:

  A. the standing cost — a snapshot taken every frame, whether it is
     needed or not;
  B. the cost of the rare event — one rollback re-simulating frames;
  C. the memory the history holds.
"""
from __future__ import annotations

import logging
import os
import sys
import time
import warnings

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

_saved = sys.argv
sys.argv = [_saved[0] if _saved else "pytest"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts.net.headless import HeadlessMatch
sys.argv = _saved

logging.disable(logging.WARNING)


def build(map_name="cw1"):
    instance = HeadlessMatch(map_name=map_name, logins=("host", "guest"))
    instance.connect("host")
    instance.connect("guest")
    instance.setup_room()
    instance.build_worlds()
    return instance


def measure_snapshot_time(map_name="cw1", frames=40):
    """A. The standing cost: one snapshot per frame, no tracer attached."""
    instance = build(map_name)
    try:
        host = instance.clients["host"]
        from soundrts.net.snapshot import capture_snapshot

        world = host.world
        capture_snapshot(world)  # warm up

        t0 = time.perf_counter()
        for _ in range(frames):
            capture_snapshot(world)
        t1 = time.perf_counter()
        return {
            "ms": (t1 - t0) / frames * 1000.0,
            "objects": len(world.active_objects),
        }
    finally:
        instance.close()


def measure_snapshot_memory(map_name="cw1", frames=20):
    """C. The memory the history holds — measured with the tracer, but
    *outside* any timing."""
    import tracemalloc

    instance = build(map_name)
    try:
        host = instance.clients["host"]
        from soundrts.net.snapshot import capture_snapshot

        world = host.world
        capture_snapshot(world)

        tracemalloc.start()
        before = tracemalloc.take_snapshot()
        snaps = [capture_snapshot(world) for _ in range(frames)]
        after = tracemalloc.take_snapshot()
        tracemalloc.stop()

        stats = after.compare_to(before, "filename")
        total = sum(s.size_diff for s in stats if s.size_diff > 0)
        per_snapshot = total / frames
        del snaps
        return {"bytes_per_snapshot": per_snapshot}
    finally:
        instance.close()


def measure_forced_rollback(map_name="cw1"):
    """B. The cost of the rare event: a real rollback, timed.

    The rollback is forced by confirming an input that *contradicts*
    what the client applied, so the manager has to rewind and
    re-simulate.
    """
    instance = build(map_name)
    try:
        host = instance.clients["host"]
        session = host.rollback_session
        manager = session.manager

        # Simulate a few frames so that there is something to roll back.
        for _ in range(12):
            host.simulate()

        target = manager.current_frame - 6
        # Confirm a *wrong* input for that frame: the applied input was
        # the prediction (empty), so any non-empty order contradicts it.
        session.on_input(target, "guest", "order 0 0 go 1")

        t0 = time.perf_counter()
        rolled = session.repair()
        t1 = time.perf_counter()

        return {
            "rolled_back": rolled,
            "ms": (t1 - t0) * 1000.0,
            "frames_resimulated": manager.stats.frames_resimulated,
        }
    finally:
        instance.close()


def main():
    print("=" * 74)
    print("What rollback costs — measured, without the tracer attached")
    print("=" * 74)
    print()
    a = measure_snapshot_time("cw1")
    print("  A. The standing cost (cw1, %d active objects)" % a["objects"])
    print("       snapshot time        : %6.2f ms per frame" % a["ms"])
    print()
    c = measure_snapshot_memory("cw1")
    per = c["bytes_per_snapshot"]
    print("  C. The memory the history holds")
    print("       per snapshot        : %8.1f KB" % (per / 1024.0))
    print("       history_size=64     : %8.1f MB" % (per * 64 / 1048576.0))
    print("       history_size=256    : %8.1f MB" % (per * 256 / 1048576.0))
    print()
    b = measure_forced_rollback("cw1")
    print("  B. The cost of the rare event")
    print("       rollback performed   : %s" % b["rolled_back"])
    print("       time for the rollback: %6.2f ms" % b["ms"])
    print("       frames re-simulated : %d" % b["frames_resimulated"])
    print()
    print("  Compare with the ordinary frame cost, which the snapshot is")
    print("  *added to* every single frame.")


if __name__ == "__main__":
    main()
