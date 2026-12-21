# -*- coding: utf-8 -*-
"""Probe: what really happens on a *wall-clock* pause of ~58 seconds?

The frame-based probes answer the question in frames.  The question a
player actually asks is in seconds: "if I press F10 for 58 seconds, does
the match survive?"

Two things make the seconds question different from the frames question:

1. **58 seconds of wall clock is ~193 frames** (300 ms per frame), so the
   host is 193 frames ahead — three times the 64-frame history window.

2. **The server has a wall-clock timeout.**  ``config.timeout`` is 60.0
   seconds, and it is checked against ``last_input_time``, which only
   moves when a player sends an *input*.  The paused player sends nothing
   while the menu blocks the input loop, so it goes silent.

The frame-based probes never exercise (2): the headless harness never
sends the "timeout" command, so the server-side timeout check is never
triggered by the clock.

This probe therefore does two things:

  * it measures the *frame* consequence of a 193-frame pause (the part the
    previous fix covers);
  * it measures the *server timeout* consequence directly, by calling the
    server's own timeout check with the real elapsed time.

It reports the two separately, because they are separate mechanisms and
only one of them was fixed.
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

VIRTUAL_TIME_INTERVAL = 300  # ms per frame


def move_order(client) -> str:
    player = client.coordinator.player
    for unit in player.units:
        exits = list(getattr(unit.place, "exits", ()) or ())
        if exits:
            return "control %s\norder 0 0 go %s" % (unit.id, exits[0].id)
    return ""


def run_pause(pause_frames: int, order_on_resume: bool = False):
    """Pause the guest for *pause_frames* frames; report what happened."""
    instance = HeadlessMatch(map_name="jl1", logins=("host", "guest"))
    try:
        instance.connect("host")
        instance.connect("guest")
        instance.setup_room()
        instance.build_worlds()
        host = instance.clients["host"]
        guest = instance.clients["guest"]

        def tick(acting, simulating):
            for c in acting:
                c.submit(move_order(c))
            for c in acting:
                c.dispatch()
            instance.pump()
            for c in simulating:
                c.drain_network()
            for c in simulating:
                c.simulate()
            instance.clock.frame += 1

        for _ in range(10):
            tick([host, guest], [host, guest])

        for _ in range(pause_frames):
            tick([host], [host])

        if order_on_resume:
            guest.submit(move_order(guest))
        guest.dispatch()
        instance.pump()
        for c in (host, guest):
            c.drain_network()
        host.simulate()
        guest.simulate()
        instance.clock.frame += 1

        for _ in range(600):
            instance.pump()
            guest.drain_network()
            guest.simulate()
            guest.repair()
            instance.clock.frame += 1
            if guest.frame >= host.frame:
                break

        instance.drain()
        for _ in range(4):
            for c in (host, guest):
                c.repair()
        instance.drain()

        digests = instance.digests()
        h, g = host.stats.as_dict(), guest.stats.as_dict()
        return {
            "host": h,
            "guest": g,
            "converged": digests["host"] == digests["guest"],
            "host_frame": host.frame,
            "guest_frame": guest.frame,
        }
    finally:
        instance.close()


def check_server_timeout(pause_seconds: float):
    """Ask the server what it would do after a pause of *pause_seconds*.

    This is the real server code path: ``Game.check_timeout()`` with the
    real ``config.timeout``, against a real input stream whose
    ``last_input_time`` is as old as the pause.
    """
    from soundrts.serverroom import InputStreamGame

    class _Player:
        def __init__(self, login):
            self.login = login
            self.closed = False

        def handle_close(self):
            self.closed = True

    class _Game:
        """The bits of ``Game`` that the timeout check touches."""

        def __init__(self, protocol, players):
            self.protocol = protocol
            self.human_players = players
            self._input_stream = None
            self._timeout_reference = None

        def check_timeout(self):
            # This is the *real* server code path: the actual
            # ``Game._check_input_timeout`` from soundrts/serverroom.py is
            # invoked, unbound, with this stand-in game as ``self``.
            from soundrts.serverroom import Game

            Game._check_input_timeout(self)

    from soundrts.version import ROLLBACK_PROTOCOL

    host = _Player("host")
    guest = _Player("guest")
    game = _Game(ROLLBACK_PROTOCOL, [host, guest])

    # The real server-side input stream.
    stream = InputStreamGame(game)
    game._input_stream = stream

    # The host kept playing; the guest went silent for *pause_seconds*.
    stream.last_input_time = {
        "host": time.time(),
        "guest": time.time() - pause_seconds,
    }

    game.check_timeout()
    return {"host_closed": host.closed, "guest_closed": guest.closed}


def main():
    print("=" * 72)
    print("PART 1 — the frame consequence (what the fix covers)")
    print("=" * 72)
    print()
    print("  history window = 64 frames = %d ms = %.1f s of game time"
          % (64 * VIRTUAL_TIME_INTERVAL, 64 * VIRTUAL_TIME_INTERVAL / 1000.0))
    print()
    for pause in (64, 90, 193, 200):
        r = run_pause(pause)
        h, g = r["host"], r["guest"]
        print("  pause=%3d frames (%5.1f s of game time)"
              % (pause, pause * VIRTUAL_TIME_INTERVAL / 1000.0))
        print("     HOST  rb=%d resim=%d UNREC=%d | GUEST rb=%d resim=%d UNREC=%d"
              % (h["rollbacks"], h["frames_resimulated"], h["unrecoverable_desyncs"],
                 g["rollbacks"], g["frames_resimulated"], g["unrecoverable_desyncs"]))
        print("     worlds_equal=%s  (host frame %d, guest frame %d)"
              % (r["converged"], r["host_frame"], r["guest_frame"]))
    print()

    print("=" * 72)
    print("PART 2 — the server timeout (a SEPARATE mechanism)")
    print("=" * 72)
    print()
    print("  config.timeout = %.1f s" % config.timeout)
    print()
    for seconds in (10, 30, 55, 58, 59, 61, 65):
        r = check_server_timeout(seconds)
        print("  pause=%4.0f s -> host_disconnected=%-5s guest_disconnected=%s"
              % (seconds, r["host_closed"], r["guest_closed"]))
    print()
    print("  The guest is the one that paused, so it is the one that goes")
    print("  silent — and it is the one the server disconnects.")


if __name__ == "__main__":
    main()
