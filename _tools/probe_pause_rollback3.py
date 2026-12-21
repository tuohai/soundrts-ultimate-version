# -*- coding: utf-8 -*-
"""Probe: does the rollback actually restore the *same* world?

The previous probe showed that the rollback fires and re-simulates the
right number of frames, but it compared the two clients while the guest
was still 60 frames behind — so "converged=False" there said nothing about
the correctness of the rollback.

This probe does the comparison properly:

1. the guest pauses (it neither simulates nor sends inputs);
2. the host keeps simulating and predicts the guest as idle;
3. the guest resumes and sends a *real* order for the frame it was on;
4. the host rolls back to that frame and re-simulates;
5. the guest now simulates forward, frame by frame, with the same inputs
   the host used;
6. the two worlds are compared.

If the rollback is exact, the two digests match.  If the snapshot is
lossy, they never will.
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
    from soundrts.net.headless import HeadlessMatch, match_digest
sys.argv = _saved

logging.disable(logging.WARNING)

JL1 = os.path.join("res", "multi", "jl1.txt")


def move_order(client) -> str:
    player = client.coordinator.player
    for unit in player.units:
        exits = list(getattr(unit.place, "exits", ()) or ())
        if exits:
            return "control %s\norder 0 0 go %s" % (unit.id, exits[0].id)
    return ""


def scenario(pause_frames: int):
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

        # --- normal play ------------------------------------------------
        for _ in range(10):
            tick([host, guest], [host, guest])

        # --- the guest pauses -------------------------------------------
        for _ in range(pause_frames):
            tick([host], [host])

        host_frame = host.frame
        guest_frame = guest.frame

        # --- the guest resumes, with a real order ------------------------
        # The order is for the frame the guest is on: that frame was
        # predicted as "idle" by the host, so this is the contradiction.
        guest.submit(move_order(guest))
        guest.dispatch()
        instance.pump()
        for c in (host, guest):
            c.drain_network()
        # The host rolls back and re-simulates; the guest simulates forward.
        host.simulate()
        guest.simulate()
        instance.clock.frame += 1

        # --- the guest catches up ---------------------------------------
        # It simulates the frames the host already simulated, with the same
        # (empty) inputs for the guest.
        while guest.frame < host_frame + 1:
            instance.pump()
            for c in (host, guest):
                c.drain_network()
            guest.simulate()
            instance.clock.frame += 1

        instance.drain()
        for _ in range(4):
            for c in (host, guest):
                c.repair()
        instance.drain()

        digests = instance.digests()
        return {
            "pause": pause_frames,
            "depth": host_frame - guest_frame,
            "host": host.stats.as_dict(),
            "guest": guest.stats.as_dict(),
            "converged": digests["host"] == digests["guest"],
            "digests": digests,
        }
    finally:
        instance.close()


def main():
    if not os.path.isfile(JL1):
        print("jl1 map not present")
        return
    for pause in (1, 5, 20, 40, 60, 64, 65, 80):
        r = scenario(pause)
        h, g = r["host"], r["guest"]
        print(
            "pause=%3d | depth=%3d | host: rb=%d resim=%d maxdepth=%d desync=%d UNREC=%d "
            "| guest: rb=%d unrec=%d | CONVERGED=%s"
            % (
                r["pause"],
                r["depth"],
                h["rollbacks"],
                h["frames_resimulated"],
                h["max_rollback_depth"],
                h["desync_detected"],
                h["unrecoverable_desyncs"],
                g["rollbacks"],
                g["unrecoverable_desyncs"],
                r["converged"],
            )
        )


if __name__ == "__main__":
    main()
