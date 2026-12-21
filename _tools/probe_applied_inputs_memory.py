# -*- coding: utf-8 -*-
"""Probe: how much memory does the applied-input vector cost?

The fix for the false ``unrecoverable_desync`` remembers the input vector
that was applied on every frame, for longer than the snapshot history.

The snapshot history is expensive (about 242 KB per frame, 15.2 MB for the
64 frames of the default window).  The input vector is *not* — it is a
handful of short strings per frame.  This probe measures the real number,
so that the claim is not taken on faith.
"""
from __future__ import annotations

import os
import sys
import tracemalloc
import warnings

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

_saved = sys.argv
sys.argv = [_saved[0] if _saved else "pytest"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts.net.rollback import RollbackManager
sys.argv = _saved


class _World:
    def __init__(self):
        self.time = 0


def make_manager(history_size=64):
    world = _World()

    def step():
        world.time += 300

    def apply_inputs(inputs):
        pass

    manager = RollbackManager(
        local_player="p1",
        players=("p1", "p2"),
        world=world,
        step=step,
        apply_inputs=apply_inputs,
        capture=lambda: {"time": world.time},
        restore=lambda snap: world.__dict__.update(snap),
        history_size=history_size,
    )
    return manager


def measure(history_size, frames):
    manager = make_manager(history_size)
    tracemalloc.start()
    # A busy frame: the remote player does something every frame, so the
    # vectors are as big as they ever get.
    for i in range(frames):
        manager.submit_local("control 12\norder 0 0 go 34\n")
        manager.advance()
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    tracemalloc.clear_traces()
    kept = len(manager._applied_inputs)
    return current, peak, kept


def main():
    print("=== the applied input vectors, with a busy remote player ===")
    for history_size in (64,):
        for frames in (200, 1000, 2000):
            current, peak, kept = measure(history_size, frames)
            print(
                "  history=%-4d frames=%-5d kept=%-5d retained=%7.1f KB "
                "peak=%7.1f KB  (%.2f KB/frame)"
                % (
                    history_size, frames, kept,
                    current / 1024.0, peak / 1024.0,
                    current / 1024.0 / max(1, kept),
                )
            )

    print()
    print("=== what that means for the default window (history=64) ===")
    manager = make_manager(64)
    print("  applied_inputs_window = %d frames" % manager.applied_inputs_window)
    print("  (= %.1f s of virtual time at 300 ms/frame)"
          % (manager.applied_inputs_window * 0.3))
    current, peak, kept = measure(64, 3000)
    print("  worst case (every frame busy): %.1f KB retained" % (current / 1024.0))
    print("  compare: the snapshot history alone is 15.2 MB")


if __name__ == "__main__":
    main()
