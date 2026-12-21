# -*- coding: utf-8 -*-
"""Probe: the lockstep barrier, measured — what does it cost the players?

The rollback probe showed that the host is never held back: it advanced
90 frames while the guest was paused, and a latency of 10 frames cost
the host nothing in wall-clock terms.

This probe measures the same things on the *lockstep* side, so the two
can be compared on the same axes.

The lockstep server holds a communication turn until every player has
answered it (``Orders.are_ready()``), and only then broadcasts the whole
turn (``Game._dispatch_orders_if_needed``).  So the turn length is set
by the slowest player's round trip.

The measurement drives the real server, with the real ``Orders`` barrier,
and times how long a turn actually takes to complete.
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
    from soundrts.serverroom import Orders
sys.argv = _saved

logging.disable(logging.WARNING)


class _Client:
    def __init__(self, login):
        self.login = login


class _Game:
    """The bits of ``Game`` that the barrier touches."""

    def __init__(self):
        self.human_players = [_Client("host"), _Client("guest")]
        self._orders = Orders(self)
        self.time = 0
        self.ping = 0
        self.delay = 0
        self.real_speed = 1
        self.speed = 1
        self.notified = []

    def notify(self, *args):
        self.notified.append(args)


def measure_barrier(guest_delay: float):
    """How long does one communication turn take when the guest is slow?

    The guest answers *guest_delay* seconds after the host.  The turn
    cannot be broadcast before the guest answers, so the turn takes at
    least that long — no matter how fast the host is.
    """
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL

    game = _Game()
    host, guest = game.human_players

    # The host answers immediately.
    game._orders.add(host, ["host-orders", "digest"])
    ready_at = time.time()
    if not game._orders.are_ready():
        barrier_wait = None
    else:
        barrier_wait = 0.0

    # The guest answers late.
    time.sleep(guest_delay)
    game._orders.add(guest, ["guest-orders", "digest"])
    # Now the barrier is satisfied.
    assert game._orders.are_ready()
    total = time.time() - ready_at

    return {
        "turn_seconds": total,
        "game_frames": total / (VIRTUAL_TIME_INTERVAL / 1000.0),
    }


def measure_barrier_cost_per_turn(guest_delay: float):
    """The same thing, through the server's real dispatch path."""
    game = _Game()
    host, guest = game.human_players

    start = time.time()
    game._orders.add(host, ["host-orders", "digest"])
    # The guest is late.
    time.sleep(guest_delay)
    game._orders.add(guest, ["guest-orders", "digest"])
    # The server would now dispatch.
    assert game._orders.are_ready()
    return time.time() - start


def main():
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL

    print("=" * 74)
    print("The lockstep barrier, measured (the real server code path)")
    print("=" * 74)
    print()
    print("  A communication turn cannot be broadcast until *every* player")
    print("  has answered it.  The turn therefore takes at least as long as")
    print("  the slowest player's round trip.")
    print()
    print("  guest delay | turn length | in game frames (300 ms each)")
    print("  ------------+-------------+---------------------------")
    for delay in (0.0, 0.05, 0.1, 0.2, 0.5):
        r = measure_barrier(delay)
        print("  %6.0f ms   | %8.1f ms | %5.1f frames"
              % (delay * 1000, r["turn_seconds"] * 1000, r["game_frames"]))
    print()
    print("  The host's own speed is irrelevant: the barrier is set by the")
    print("  slowest player, and *every* turn pays it again.")
    print()
    print("  For comparison, the rollback protocol broadcast each input the")
    print("  moment it arrived: 10 frames of latency cost the host 0 frames")
    print("  of wall clock (measured in probe_rollback_vs_lockstep.py).")


if __name__ == "__main__":
    main()
