# -*- coding: utf-8 -*-
"""Probe: what happens to each side when one player pauses (F10) for a long time?

The question the F10 pause raises: if a player freezes their client for a
long time, who dies -- the one who paused, or the one who kept playing?

The intuition from lockstep is "the pauser is the problem".  Under
rollback the answer is the opposite, and this probe measures it.

The harness:

* the *guest* freezes: it neither acts nor simulates for N frames (this is
  what pressing F10 does -- the menu blocks the input loop, so the local
  simulation stops and no input is sent);
* the *host* keeps playing;
* then the guest resumes and the match is allowed to settle;
* both sides' rollback statistics and the two worlds' digests are compared.

The digests answer the important question: did the two sides end up with
the same world?  A false "equal" would mean the divergence was papered
over rather than repaired.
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

VIRTUAL_TIME_INTERVAL = 300  # ms per frame, soundrts/definitions.py


def move_order(client) -> str:
    player = client.coordinator.player
    for unit in player.units:
        exits = list(getattr(unit.place, "exits", ()) or ())
        if exits:
            return "control %s\norder 0 0 go %s" % (unit.id, exits[0].id)
    return ""


def run(pause_frames: int, order_on_resume: bool = True):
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

        # The guest freezes: no orders, no simulation, no input on the wire.
        for _ in range(pause_frames):
            tick([host], [host])

        # The guest resumes.
        if order_on_resume:
            guest.submit(move_order(guest))
        guest.dispatch()
        instance.pump()
        for c in (host, guest):
            c.drain_network()
        host.simulate()
        guest.simulate()
        instance.clock.frame += 1

        # Let everything settle: the guest is far behind, so it has to
        # catch up frame by frame.  The host must NOT simulate during the
        # catch-up -- it is already at the authoritative frame, and every
        # extra frame it simulates would open a new gap the guest has to
        # chase.
        for _ in range(400):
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
            "pause": pause_frames,
            "host": h,
            "guest": g,
            "converged": digests["host"] == digests["guest"],
            "host_unrec": h["unrecoverable_desyncs"],
            "guest_unrec": g["unrecoverable_desyncs"],
        }
    finally:
        instance.close()


def main():
    print("history window = 64 frames = %d ms of game time" % (64 * VIRTUAL_TIME_INTERVAL))
    print()
    print("=== the guest pauses; does the *guest* die, or the *host*? ===")
    for pause in (10, 63, 64, 65, 70, 90):
        r = run(pause)
        h, g = r["host"], r["guest"]
        print(
            "pause=%3d | HOST rb=%d resim=%d UNREC=%d | GUEST rb=%d resim=%d UNREC=%d "
            "| worlds_equal=%s"
            % (
                r["pause"],
                h["rollbacks"], h["frames_resimulated"], h["unrecoverable_desyncs"],
                g["rollbacks"], g["frames_resimulated"], g["unrecoverable_desyncs"],
                r["converged"],
            )
        )
    print()
    print("=== same, but the guest issues NO order when it resumes ===")
    for pause in (10, 64, 65, 90):
        r = run(pause, order_on_resume=False)
        h, g = r["host"], r["guest"]
        print(
            "pause=%3d | HOST rb=%d resim=%d UNREC=%d | GUEST rb=%d resim=%d UNREC=%d "
            "| worlds_equal=%s"
            % (
                r["pause"],
                h["rollbacks"], h["frames_resimulated"], h["unrecoverable_desyncs"],
                g["rollbacks"], g["frames_resimulated"], g["unrecoverable_desyncs"],
                r["converged"],
            )
        )


if __name__ == "__main__":
    main()
