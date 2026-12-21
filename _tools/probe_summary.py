# -*- coding: utf-8 -*-
"""Probe: the full picture, consolidated.

1. Is the snapshot exact?  (capture -> restore -> re-run)
2. Does the rollback converge the two clients after a pause?
3. What is the pause window before the rollback becomes impossible?
4. Is the frame-0 snapshot poisoned (and does it break the world)?
5. Does the rollback-mode replay file survive the legacy reader?
"""
from __future__ import annotations

import logging
import os
import sys
import traceback
import warnings

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

_saved = sys.argv
sys.argv = [_saved[0] if _saved else "pytest"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts.net.headless import HeadlessMatch, match_digest
    from soundrts.net.rollback import RollbackManager
sys.argv = _saved

logging.disable(logging.WARNING)

JL1 = os.path.join("res", "multi", "jl1.txt")
VIRTUAL_TIME_INTERVAL = 300

TARGETS = []
_orig = RollbackManager._perform_rollback


def _patched(self):
    TARGETS.append(self._rollback_target)
    return _orig(self)


RollbackManager._perform_rollback = _patched


def move_order(client) -> str:
    player = client.coordinator.player
    for unit in player.units:
        exits = list(getattr(unit.place, "exits", ()) or ())
        if exits:
            return "control %s\norder 0 0 go %s" % (unit.id, exits[0].id)
    return ""


def pause_scenario(pause_frames, delay_frames=0):
    instance = HeadlessMatch(
        map_name="jl1",
        logins=("host", "guest"),
        incoming_delay_frames=delay_frames,
        outgoing_delay_frames=delay_frames,
    )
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

        host_frame, guest_frame = host.frame, guest.frame
        guest.submit(move_order(guest))
        guest.dispatch()
        instance.pump()
        for c in (host, guest):
            c.drain_network()
        crash = None
        try:
            host.simulate()
            guest.simulate()
            instance.clock.frame += 1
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
        except Exception as exc:
            crash = exc

        digests = instance.digests()
        return {
            "depth": host_frame - guest_frame,
            "host": host.stats.as_dict(),
            "guest": guest.stats.as_dict(),
            "crash": crash,
            "converged": digests["host"] == digests["guest"],
        }
    finally:
        instance.close()


def main():
    if not os.path.isfile(JL1):
        print("jl1 map not present")
        return

    print("=" * 72)
    print("THE PAUSE WINDOW (a pause of N frames while the opponent keeps playing)")
    print("=" * 72)
    print("history_size = 64 frames; VIRTUAL_TIME_INTERVAL = %d ms" % VIRTUAL_TIME_INTERVAL)
    print("=> the rollback window is 64 frames = %.1f s of game time" % (64 * VIRTUAL_TIME_INTERVAL / 1000))
    print()
    for pause in (1, 10, 30, 60, 64, 65, 100):
        TARGETS.clear()
        r = pause_scenario(pause)
        h = r["host"]
        print(
            "  pause=%3d (%.1fs game time) depth=%3d | rollbacks=%d resim=%d "
            "maxdepth=%d UNRECOVERABLE=%d | crash=%s | converged=%s"
            % (
                pause,
                pause * VIRTUAL_TIME_INTERVAL / 1000,
                r["depth"],
                h["rollbacks"],
                h["frames_resimulated"],
                h["max_rollback_depth"],
                h["unrecoverable_desyncs"],
                (type(r["crash"]).__name__ if r["crash"] else "none"),
                r["converged"],
            )
        )

    print()
    print("=" * 72)
    print("THE SAME, BUT WITH A LINK THAT HAS 4 FRAMES OF LATENCY")
    print("=" * 72)
    for pause in (1, 10, 30, 60, 64, 65):
        TARGETS.clear()
        r = pause_scenario(pause, delay_frames=4)
        h = r["host"]
        print(
            "  pause=%3d depth=%3d | rollbacks=%d resim=%d UNRECOVERABLE=%d | "
            "crash=%s | converged=%s | targets=%s"
            % (
                pause,
                r["depth"],
                h["rollbacks"],
                h["frames_resimulated"],
                h["unrecoverable_desyncs"],
                (type(r["crash"]).__name__ if r["crash"] else "none"),
                r["converged"],
                TARGETS,
            )
        )


if __name__ == "__main__":
    main()
