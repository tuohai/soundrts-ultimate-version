# -*- coding: utf-8 -*-
"""Probe: the *trimmed record* is what kills the match -- not the divergence.

The pause probe showed something counter-intuitive: the client that kept
playing (the "host") is the one that ends up with ``unrecoverable_desync``,
not the client that froze.  This probe isolates the mechanism at the
:class:`RollbackManager` level, with no network and no world.

Two questions:

1. Does a *late* input for a frame whose record was trimmed out of the
   history always raise ``unrecoverable_desync``, even when the input is
   **empty** and therefore contradicts nothing?
2. Is the manager's behaviour symmetric, or does it depend on who is late?

The manager keeps a snapshot per frame in a ring buffer of ``history_size``
frames.  A frame that was simulated but whose record has been trimmed can
no longer be compared against the truth -- and cannot be redone either.
The manager treats that as "the world I am holding is provably wrong".
"""
from __future__ import annotations

import os
import sys
import warnings

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

_saved = sys.argv
sys.argv = [_saved[0] if _saved else "pytest"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts.net.rollback import InputFrame, RollbackManager
sys.argv = _saved

HISTORY = 8


def make_manager():
    """A manager with a trivial world: the frame counter is the state."""
    class _World:
        def __init__(self):
            self.time = 0

    world = _World()

    def step():
        world.time += 300

    def apply_inputs(inputs):
        # The "remote" player's input changes the world when it is not empty.
        if inputs.get("p2"):
            world.time += 1000

    def capture():
        return {"time": world.time}

    def restore(snap):
        world.time = snap["time"]

    manager = RollbackManager(
        local_player="p1",
        players=("p1", "p2"),
        world=world,
        step=step,
        apply_inputs=apply_inputs,
        capture=capture,
        restore=restore,
        history_size=HISTORY,
    )
    return manager, world


def scenario(late_input: str, gap: int, label: str):
    """The local player runs *gap* frames ahead, then a late input arrives."""
    manager, world = make_manager()
    # Run ahead: the local player simulates `gap` frames, predicting the
    # remote player as idle.
    for _ in range(gap):
        manager.submit_local("")
        manager.advance()

    # Now the server finally delivers the remote player's input for frame 0.
    result = manager.confirm_input(0, "p2", late_input)
    stats = manager.stats.as_dict()
    print(
        "%-46s gap=%2d late=%-8r -> confirm=%-5s unrec=%d rb=%d world_time=%d"
        % (
            label,
            gap,
            late_input,
            result,
            stats["unrecoverable_desyncs"],
            stats["rollbacks"],
            world.time,
        )
    )
    return manager


def main():
    print("history_size = %d frames" % HISTORY)
    print()
    print("=== a late input for a frame whose record was trimmed ===")
    scenario("order 0 0 go 1", HISTORY + 4, "late + NON-EMPTY (a real divergence)")
    scenario("", HISTORY + 4, "late + EMPTY (contradicts nothing!)")
    print()
    print("=== the same late input, but the record is still in the history ===")
    scenario("order 0 0 go 1", HISTORY - 2, "late + NON-EMPTY (record kept)")
    scenario("", HISTORY - 2, "late + EMPTY (record kept)")
    print()
    print("=== is it symmetric? the *remote* player's view ===")
    # Swap the roles: now p1 is the remote one and p2 is local.
    class _World:
        def __init__(self):
            self.time = 0

    world = _World()

    def step():
        world.time += 300

    def apply_inputs(inputs):
        if inputs.get("p1"):
            world.time += 1000

    manager = RollbackManager(
        local_player="p2",
        players=("p1", "p2"),
        world=world,
        step=step,
        apply_inputs=apply_inputs,
        capture=lambda: {"time": world.time},
        restore=lambda s: world.__dict__.update(s),
        history_size=HISTORY,
    )
    for _ in range(HISTORY + 4):
        manager.submit_local("")
        manager.advance()
    result = manager.confirm_input(0, "p1", "")
    stats = manager.stats.as_dict()
    print(
        "%-46s gap=%2d late=%-8r -> confirm=%-5s unrec=%d rb=%d world_time=%d"
        % ("local=p2, remote p1 is late + EMPTY",
           HISTORY + 4, "", result, stats["unrecoverable_desyncs"],
           stats["rollbacks"], world.time)
    )


if __name__ == "__main__":
    main()
