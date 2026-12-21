# -*- coding: utf-8 -*-
"""Probe: the *realistic* 58-second pause, with the player clicking after it.

The first fix removed the false alarm: a late but harmless confirmation no
longer ends the match.  But that is only half of the story, and this probe
measures the half that remains.

A player who presses F10 for 58 seconds and then *clicks something* when
they come back is the normal case, not the exotic one.  That click is the
guest's first non-empty input for a frame the host simulated 193 frames
ago — a frame whose snapshot the host no longer has.

So the questions are:

  A. does the silent case still work?  (it should: the fix)
  B. what happens when the player clicks on resume?
  C. would a deeper history window fix B?  (this is the whole argument
     for deepening the window, so it has to be measured)
  D. how fast does the guest catch up in real time?  (the harness runs the
     guest flat out, so it never shows this)

The history window is changed by patching the manager, because the client
creates its session with the default of 64 frames.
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

VIRTUAL_TIME_INTERVAL = 300  # ms per frame


def move_order(client) -> str:
    """A *real* order: move a unit to a different place."""
    player = client.coordinator.player
    for unit in player.units:
        exits = list(getattr(unit.place, "exits", ()) or ())
        if exits:
            return "control %s\norder 0 0 go %s" % (unit.id, exits[0].id)
    return ""


def run(pause_frames: int, click_on_resume: bool, history_size=None):
    instance = HeadlessMatch(map_name="jl1", logins=("host", "guest"))
    try:
        instance.connect("host")
        instance.connect("guest")
        instance.setup_room()
        instance.build_worlds()
        host = instance.clients["host"]
        guest = instance.clients["guest"]

        if history_size is not None:
            for c in (host, guest):
                c.rollback_session.manager.history_size = history_size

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

        # The guest freezes (F10): no orders, no simulation, no input.
        for _ in range(pause_frames):
            tick([host], [host])

        # The guest resumes.
        if click_on_resume:
            guest.submit(move_order(guest))
        guest.dispatch()
        instance.pump()
        for c in (host, guest):
            c.drain_network()
        host.simulate()
        guest.simulate()
        instance.clock.frame += 1

        # Let the guest catch up.
        for _ in range(800):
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


def catch_up_rate(pause_frames: int):
    """How fast does the guest catch up, in *real time*?

    The harness lets the guest simulate flat out, which is not what the
    game does: the interface throttles the client to one frame per
    ``VIRTUAL_TIME_INTERVAL`` of wall clock, and only spectators get the
    fast-forward.  This measures the real, throttled rate.
    """
    from soundrts.worldclient import Coordinator

    # The catch-up fast-forward is for spectators only.
    class _FakeSession:
        is_spectator_session = False

    coordinator = Coordinator.__new__(Coordinator)
    coordinator.game_session = _FakeSession()
    coordinator.rollback_session = None

    print("  the fast-forward (has_catch_up_backlog) applies to spectators "
          "only: a player gets %s"
          % coordinator.has_catch_up_backlog())
    print("  the interface throttles a player to one frame per %.3f s"
          % (VIRTUAL_TIME_INTERVAL / 1000.0))
    print("  => a guest that is %d frames behind needs %d frames to catch "
          "up, i.e. %.1f s of real time,"
          % (pause_frames, pause_frames, pause_frames * VIRTUAL_TIME_INTERVAL / 1000.0))
    print("     and the host keeps playing at the same rate meanwhile.")


def main():
    print("=" * 74)
    print("A/B — the 58-second pause (193 frames), silent vs. clicking")
    print("=" * 74)
    print()
    for label, click in (("silent (the player does not click)", False),
                          ("clicks on resume (the normal case)", True)):
        print("  %s" % label)
        r = run(193, click)
        h, g = r["host"], r["guest"]
        print("     HOST  rb=%d resim=%d UNREC=%d | GUEST rb=%d resim=%d UNREC=%d"
              % (h["rollbacks"], h["frames_resimulated"], h["unrecoverable_desyncs"],
                 g["rollbacks"], g["frames_resimulated"], g["unrecoverable_desyncs"]))
        print("     worlds_equal=%s  (host frame %d, guest frame %d)"
              % (r["converged"], r["host_frame"], r["guest_frame"]))
        print()

    print("=" * 74)
    print("C — would a deeper history window fix the clicking case?")
    print("=" * 74)
    print()
    for history in (64, 128, 256):
        r = run(193, True, history_size=history)
        h = r["host"]
        print("  history_size=%3d (%5.1f s of game time) -> HOST rb=%d resim=%d "
              "UNREC=%d | worlds_equal=%s"
              % (history, history * VIRTUAL_TIME_INTERVAL / 1000.0,
                 h["rollbacks"], h["frames_resimulated"],
                 h["unrecoverable_desyncs"], r["converged"]))
    print()

    print("=" * 74)
    print("D — how fast does the guest catch up in real time?")
    print("=" * 74)
    print()
    catch_up_rate(193)


if __name__ == "__main__":
    main()
