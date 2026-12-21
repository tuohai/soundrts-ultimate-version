# -*- coding: utf-8 -*-
"""Probe: the poisoned frame-0 snapshot fires in a *live* rollback match.

The live harness with a 4-frame latency triggers the crash.  This probe
isolates *why*: it prints the rollback target frame of every rollback, so
that we can see a rollback landing on frame 0 — the one poisoned frame.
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
    from soundrts.net.headless import HeadlessMatch
    from soundrts.net.rollback import RollbackManager
sys.argv = _saved

logging.disable(logging.WARNING)

JL1 = os.path.join("res", "multi", "jl1.txt")

# Record every rollback target.
ROLLBACK_TARGETS = []
_orig_perform = RollbackManager._perform_rollback


def _patched(self):
    target = self._rollback_target
    ROLLBACK_TARGETS.append(target)
    return _orig_perform(self)


RollbackManager._perform_rollback = _patched


def move_order(client) -> str:
    player = client.coordinator.player
    for unit in player.units:
        exits = list(getattr(unit.place, "exits", ()) or ())
        if exits:
            return "control %s\norder 0 0 go %s" % (unit.id, exits[0].id)
    return ""


def main():
    if not os.path.isfile(JL1):
        print("jl1 map not present")
        return
    instance = HeadlessMatch(
        map_name="jl1",
        logins=("host", "guest"),
        incoming_delay_frames=4,
        outgoing_delay_frames=4,
    )
    try:
        instance.connect("host")
        instance.connect("guest")
        instance.setup_room()
        instance.build_worlds()
        print("the frame-0 snapshot is taken during the first advance(),")
        print("before the first world.update():")
        session = instance.clients["host"].rollback_session

        crash = None
        try:
            for frame in range(20):
                for login in instance.logins:
                    c = instance.clients[login]
                    c.submit(move_order(c))
                for login in instance.logins:
                    instance.clients[login].dispatch()
                instance.pump()
                for login in instance.logins:
                    instance.clients[login].drain_network()
                for login in instance.logins:
                    instance.clients[login].simulate()
                instance.clock.frame += 1
        except Exception as exc:
            crash = exc
            print("CRASH during the match:")
            for line in traceback.format_exc().splitlines()[-8:]:
                print("   " + line)
        else:
            print("no crash")
        print()
        print("rollback target frames:", ROLLBACK_TARGETS)
        for login in instance.logins:
            m = instance.clients[login].rollback_session.manager
            for rec in m.history[:3]:
                snap = rec.snapshot
                poisoned = [n for n in ("_last_full_terrain_update",
                                        "_last_perception_cleanup",
                                        "previous_previous_state")
                            if snap.scalars.get(n, 0) is None]
                print("  %s history frame %d: poisoned=%s"
                      % (login, rec.frame, poisoned or "none"))
    finally:
        instance.close()


if __name__ == "__main__":
    main()
