# -*- coding: utf-8 -*-
"""Probe: isolate what the snapshot really costs.

The last probe reported a 45 ms snapshot and 240 MB of history on
``cw1``.  That is far more than the module docstring claims for its
"hot set" design, so it needs checking before it is quoted.

Two things are measured separately here:

  A. the cost of one *simulation step* (the world advancing one frame),
     with no snapshot at all;
  B. the cost of one simulation step *with* the snapshot, which is what
     the rollback loop actually does every frame.

The difference is the price of rollback.  If B >> A, the snapshot is
the standing cost of the protocol.

The memory is measured with a recursive sizer rather than with
``tracemalloc``, because the tracer's diff also counts the garbage that
was created and freed while the snapshot was taken, which inflates the
number.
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

sys.setrecursionlimit(100000)


def deep_size(obj, seen=None):
    """The real retained size of an object graph."""
    if seen is None:
        seen = set()
    obj_id = id(obj)
    if obj_id in seen:
        return 0
    seen.add(obj_id)
    size = sys.getsizeof(obj)
    if isinstance(obj, dict):
        for k, v in obj.items():
            size += deep_size(k, seen) + deep_size(v, seen)
    elif isinstance(obj, (list, tuple, set, frozenset)):
        for item in obj:
            size += deep_size(item, seen)
    elif hasattr(obj, "__dict__"):
        size += deep_size(vars(obj), seen)
    elif hasattr(obj, "__slots__"):
        for slot in obj.__slots__:
            if hasattr(obj, slot):
                size += deep_size(getattr(obj, slot), seen)
    return size


def build(map_name):
    instance = HeadlessMatch(map_name=map_name, logins=("host", "guest"))
    instance.connect("host")
    instance.connect("guest")
    instance.setup_room()
    instance.build_worlds()
    return instance


def main():
    from soundrts.net.snapshot import capture_snapshot

    for map_name in ("jl1", "cw1"):
        instance = build(map_name)
        try:
            host = instance.clients["host"]
            world = host.world

            # -- A. the simulation step alone -------------------------
            # The world's own update, with no snapshot attached.
            t0 = time.perf_counter()
            for _ in range(20):
                world.update()
            t1 = time.perf_counter()
            step_ms = (t1 - t0) / 20 * 1000.0

            # -- B. the simulation step with the snapshot --------------
            capture_snapshot(world)  # warm up
            t2 = time.perf_counter()
            for _ in range(20):
                capture_snapshot(world)
                world.update()
            t3 = time.perf_counter()
            step_snap_ms = (t3 - t2) / 20 * 1000.0

            # -- C. the real retained size of one snapshot -------------
            snap = capture_snapshot(world)
            size = deep_size(snap)

            print("  %s: %d active objects, %d squares"
                  % (map_name, len(world.active_objects),
                     len(getattr(world, "squares", ()) or ())))
            print("     simulation step alone        : %7.2f ms" % step_ms)
            print("     simulation step + snapshot   : %7.2f ms" % step_snap_ms)
            print("     -> the snapshot costs         : %7.2f ms per frame"
                  % (step_snap_ms - step_ms))
            print("     real retained size / snapshot: %7.1f KB" % (size / 1024.0))
            print("     history_size=64  ->          : %7.1f MB"
                  % (size * 64 / 1048576.0))
            print("     history_size=256 ->          : %7.1f MB"
                  % (size * 256 / 1048576.0))
            print()
        finally:
            instance.close()


if __name__ == "__main__":
    print("=" * 74)
    print("The real price of the rollback snapshot")
    print("=" * 74)
    print()
    main()
