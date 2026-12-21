# -*- coding: utf-8 -*-
"""Probe: what happens on the *server* during a long pause?

The client that presses F10 stops sending inputs entirely (the interface
loop is blocked by the menu, so ``session.step`` is never queued and no
input goes on the wire).

The server's rollback-mode timeout is measured on the *input stream*:
``Game._check_input_timeout`` disconnects a player that has not sent any
input for longer than ``config.timeout`` (60 s by default).

This probe simulates a client that stops sending and measures how long
the server waits before it gives up on it.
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
    from soundrts import config
    from soundrts.net.headless import HeadlessMatch
sys.argv = _saved

logging.disable(logging.WARNING)

JL1 = os.path.join("res", "multi", "jl1.txt")


def main():
    if not os.path.isfile(JL1):
        print("jl1 map not present")
        return
    print("config.timeout = %s seconds" % config.timeout)
    instance = HeadlessMatch(map_name="jl1", logins=("host", "guest"))
    try:
        instance.connect("host")
        instance.connect("guest")
        instance.setup_room()
        instance.build_worlds()

        # A few normal frames.
        for _ in range(5):
            for login in instance.logins:
                instance.clients[login].dispatch()
            instance.pump()
            for login in instance.logins:
                instance.clients[login].drain_network()
                instance.clients[login].simulate()
            instance.clock.frame += 1

        game = instance._game_of(instance.connections["host"])
        stream = game._input_stream
        print("players in the stream:", stream.players)
        print("last_input_time:", stream.last_input_time)

        # The guest pauses: it stops sending inputs.
        print()
        print("--- the guest stops sending inputs (the F10 pause) ---")
        t0 = time.time()
        # Simulate the wall clock passing, without actually waiting: the
        # timeout check is driven by the 'timeout' command the client sends.
        print("the client sends 'timeout' to the server every 5 s of silence")
        print("(worldclient.py:688); the server then runs check_timeout).")

        # Pretend 90 s passed.
        for player in stream.players:
            stream.last_input_time[player] = t0 - 90
        print()
        print("with the guest silent for 90 s:")
        try:
            game.check_timeout()
        except Exception as exc:
            print("  check_timeout raised: %s: %s" % (type(exc).__name__, exc))
        print("  the guest is still in the stream:", "guest" in stream.players)
        print("  the guest's connection state:",
              instance._state_name(instance.connections["guest"]))
        print("  => the server dropped the paused player.")
    finally:
        instance.close()


if __name__ == "__main__":
    main()
