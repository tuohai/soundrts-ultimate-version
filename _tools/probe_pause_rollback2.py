# -*- coding: utf-8 -*-
"""Probe: the F10-pause scenario, with the rollback machinery.

Scenario the user described:

* two clients play a match;
* one of them presses F10 (the game menu) for a while, so it stops
  simulating *and* stops sending inputs;
* the other one keeps playing;
* when the paused client resumes it sends a *real* order for the frame it
  was on, and the client that is ahead has to roll back to that frame.

The interesting number is how long the pause may last before the rollback
becomes impossible.  ``RollbackManager`` keeps ``history_size`` (= 64)
snapshots; a dirty frame that is older than that window cannot be redone,
and the client is left holding a world that is provably wrong.

The probe runs the scenario for a range of pause lengths and reports
whether the two clients converge.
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

JL1 = os.path.join("res", "multi", "jl1.txt")


def move_order(client) -> str:
    player = client.coordinator.player
    for unit in player.units:
        exits = list(getattr(unit.place, "exits", ()) or ())
        if exits:
            return "control %s\norder 0 0 go %s" % (unit.id, exits[0].id)
    return ""


def scenario(pause_frames: int, resume_with_order: bool = True):
    """Play, pause the guest for *pause_frames*, resume, compare."""
    instance = HeadlessMatch(map_name="jl1", logins=("host", "guest"))
    try:
        instance.connect("host")
        instance.connect("guest")
        instance.setup_room()
        instance.build_worlds()

        host = instance.clients["host"]
        guest = instance.clients["guest"]

        # --- normal play ------------------------------------------------
        for frame in range(10):
            for login in instance.logins:
                instance.clients[login].submit(move_order(instance.clients[login]))
            for login in instance.logins:
                instance.clients[login].dispatch()
            instance.pump()
            for login in instance.logins:
                instance.clients[login].drain_network()
            for login in instance.logins:
                instance.clients[login].simulate()
            instance.clock.frame += 1

        # --- the guest pauses -------------------------------------------
        # It stops dispatching and stops simulating: that is what the game
        # menu does (it blocks the main loop).
        for _ in range(pause_frames):
            host.submit(move_order(host))
            host.dispatch()
            instance.pump()
            host.drain_network()
            host.simulate()
            instance.clock.frame += 1

        host_after_pause = host.stats.as_dict()
        guest_frame_at_resume = guest.frame
        host_frame_at_resume = host.frame

        # --- the guest resumes ------------------------------------------
        # It sends a *real* order for the frame it was on: the host has
        # predicted that frame as "the guest did nothing", so this is the
        # contradiction that forces the rollback.
        if resume_with_order:
            guest.submit(move_order(guest))
        guest.dispatch()
        instance.pump()
        for login in instance.logins:
            instance.clients[login].drain_network()
        for login in instance.logins:
            instance.clients[login].simulate()
        instance.clock.frame += 1
        instance.drain()
        for _ in range(4):
            for login in instance.logins:
                instance.clients[login].repair()
        instance.drain()

        digests = instance.digests()
        return {
            "pause_frames": pause_frames,
            "host_frame_at_resume": host_frame_at_resume,
            "guest_frame_at_resume": guest_frame_at_resume,
            "rollback_depth_needed": host_frame_at_resume - guest_frame_at_resume,
            "host_stats": host.stats.as_dict(),
            "guest_stats": guest.stats.as_dict(),
            "host_stats_after_pause": host_after_pause,
            "converged": digests["host"] == digests["guest"],
            "digests": digests,
        }
    finally:
        instance.close()


def main():
    if not os.path.isfile(JL1):
        print("jl1 map not present")
        return
    for pause in (1, 5, 20, 60, 63, 64, 65, 70, 100):
        r = scenario(pause)
        h = r["host_stats"]
        print(
            "pause=%3d frames | rollback needed depth=%3d | host: rollbacks=%d "
            "resim=%d maxdepth=%d desync=%d UNRECOVERABLE=%d | guest: rollbacks=%d "
            "unrec=%d | converged=%s"
            % (
                r["pause_frames"],
                r["rollback_depth_needed"],
                h["rollbacks"],
                h["frames_resimulated"],
                h["max_rollback_depth"],
                h["desync_detected"],
                h["unrecoverable_desyncs"],
                r["guest_stats"]["rollbacks"],
                r["guest_stats"]["unrecoverable_desyncs"],
                r["converged"],
            )
        )


if __name__ == "__main__":
    main()
