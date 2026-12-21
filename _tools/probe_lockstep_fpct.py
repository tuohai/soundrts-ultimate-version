# -*- coding: utf-8 -*-
"""Probe: the lockstep barrier is *quantized* — how much latency does it
really cost, once the communication-turn size (fpct) is taken into account?

The raw barrier measurement (probe_lockstep_barrier.py) showed that a
turn cannot complete before the slowest player answers.  Taken alone
that looks catastrophic: 200 ms of ping -> 200 ms of stall per turn.

But the server does not turn per frame.  It groups ``fpct`` simulation
frames into one communication turn, and ``fpct`` grows with the ping
precisely so that the turn is long enough to *hide* the latency.  So the
real question is: after the quantization, how much extra delay does a
player actually feel?

This probe uses the server's real ``fpct()`` implementation.
"""
from __future__ import annotations

import logging
import os
import sys
import warnings

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

_saved = sys.argv
sys.argv = [_saved[0] if _saved else "pytest"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts.serverroom import Game, Orders
sys.argv = _saved

logging.disable(logging.WARNING)


class _Client:
    def __init__(self, login):
        self.login = login


class _Game:
    def __init__(self):
        self.human_players = [_Client("host"), _Client("guest")]
        self._orders = Orders(self)
        self.time = 0
        self.ping = 0
        self.delay = 0
        self.real_speed = 1
        self.speed = 1

    def notify(self, *args):
        pass

    fpct = Game.fpct
    max_ping = 0.5


def main():
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL
    import soundrts.config as config

    frame_ms = VIRTUAL_TIME_INTERVAL
    game = _Game()

    print("=" * 74)
    print("The lockstep turn, as the server actually sizes it")
    print("=" * 74)
    print()
    print("  config: fpct_coef=%s  fpct_max=%s  frame=%d ms"
          % (config.fpct_coef, config.fpct_max, frame_ms))
    print()
    print("   ping   | fpct (frames/turn) | turn length |  latency hidden")
    print("   -------+--------------------+-------------+----------------")
    for ping in (0.02, 0.05, 0.1, 0.2, 0.3, 0.5):
        game.ping = ping
        game.real_speed = 1
        fpct = game.fpct()
        turn_ms = fpct * frame_ms
        # The turn is long enough to hide the round trip if the round trip
        # fits inside it.  The visible latency is the part that does not.
        rtt_ms = ping * 1000
        hidden = min(rtt_ms, turn_ms)
        visible = rtt_ms - hidden
        print("  %5.0f ms | %18d | %8d ms | %6.0f ms of %5.0f ms"
              % (ping * 1000, fpct, turn_ms, hidden, rtt_ms))
        if visible > 0:
            print("           |                     |             |  NOT hidden: %5.0f ms"
                  % visible)
    print()
    print("  So with the default settings the lockstep barrier hides up to")
    print("  a %d ms round trip inside a %d ms turn, and the *extra* delay"
          % (config.fpct_max * frame_ms, config.fpct_max * frame_ms))
    print("  a player feels is the part that does not fit.")
    print()
    print("  This is the key point: the lockstep barrier is not a")
    print("  per-frame stall.  It is a periodic, quantized wait whose size")
    print("  the server deliberately adapts to the ping.")
    print()
    print("  The rollback protocol has no such barrier at all, but it pays")
    print("  for that with snapshot memory and re-simulation.")


if __name__ == "__main__":
    main()
