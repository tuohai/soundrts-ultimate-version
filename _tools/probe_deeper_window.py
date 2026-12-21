# -*- coding: utf-8 -*-
"""Probe: does a deeper rollback window actually fix the long-pause case?

The question: "would making the rollback window deeper solve the F10
pause problem?"

This probe parameterises the window and measures, for each window size:

  * the pause depth at which the *host* (the client that kept playing)
    gets flagged with ``unrecoverable_desync``;
  * whether the two worlds still end up identical.

A deeper window should push the threshold out proportionally.  If it does,
the pause problem is a matter of picking a number.  If it does not, the
problem is structural.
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
    from soundrts.net.headless import HeadlessMatch
sys.argv = _saved

logging.disable(logging.WARNING)

VIRTUAL_TIME_INTERVAL = 300


def move_order(client) -> str:
    player = client.coordinator.player
    for unit in player.units:
        exits = list(getattr(unit.place, "exits", ()) or ())
        if exits:
            return "control %s\norder 0 0 go %s" % (unit.id, exits[0].id)
    return ""


def run(pause_frames: int, history_size: int):
    instance = HeadlessMatch(map_name="jl1", logins=("host", "guest"))
    try:
        instance.connect("host")
        instance.connect("guest")
        instance.setup_room()
        instance.build_worlds()
        host = instance.clients["host"]
        guest = instance.clients["guest"]

        # The deeper window: the manager's history_size is what matters.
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

        for _ in range(pause_frames):
            tick([host], [host])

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
            "host_rb": h["rollbacks"],
            "host_unrec": h["unrecoverable_desyncs"],
            "guest_unrec": g["unrecoverable_desyncs"],
            "converged": digests["host"] == digests["guest"],
        }
    finally:
        instance.close()


def main():
    print("frame = %d ms" % VIRTUAL_TIME_INTERVAL)
    print()
    for history in (64, 128, 200, 256):
        print("=== history_size = %d frames (= %.1f s of game time) ===" % (
            history, history * VIRTUAL_TIME_INTERVAL / 1000.0))
        for pause in (history - 1, history, history + 1, history + 40):
            r = run(pause, history)
            print(
                "  pause=%3d | HOST rb=%d UNREC=%d | GUEST UNREC=%d | worlds_equal=%s"
                % (pause, r["host_rb"], r["host_unrec"], r["guest_unrec"],
                   r["converged"])
            )
        print()


if __name__ == "__main__":
    main()
