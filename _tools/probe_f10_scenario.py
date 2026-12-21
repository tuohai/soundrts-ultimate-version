# -*- coding: utf-8 -*-
"""Probe: the F10 pause, modelled the way the real game behaves.

What really happens when the player presses F10 (the game menu):

* the *interface* loop is blocked by ``Menu.run()`` — it waits for key
  events.  So ``interface.server.update()`` is not called: **the socket is
  not drained**; and ``_ask_for_rollback_update()`` is not called: **no
  new frame is queued and no local input is sent**;
* the *world* thread therefore has no ``session.step`` in its queue, so it
  idles: the world does not advance either.

So during the pause the client is completely inert, and the authoritative
inputs pile up in the socket buffer.

When the menu closes, the client reads the whole backlog at once.  The
earliest frame whose confirmed input differs from the prediction ("the
opponent did nothing") is the rollback target.  If the opponent's first
action was in the first frames, the target is frame 0 — and frame 0's
snapshot is the *poisoned* one (see probe_snapshot_poison.py).

This probe models exactly that: the socket is not drained during the
pause, and the backlog is delivered in one burst on resume.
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

ROLLBACK_TARGETS = []
_orig_perform = RollbackManager._perform_rollback


def _patched(self):
    ROLLBACK_TARGETS.append(self._rollback_target)
    return _orig_perform(self)


RollbackManager._perform_rollback = _patched


def move_order(client) -> str:
    player = client.coordinator.player
    for unit in player.units:
        exits = list(getattr(unit.place, "exits", ()) or ())
        if exits:
            return "control %s\norder 0 0 go %s" % (unit.id, exits[0].id)
    return ""


def scenario(pause_frames: int, opponent_orders_at_frame: int = 0):
    """The guest pauses for *pause_frames* frames; the host keeps playing.

    During the pause the guest:
      * does not simulate,
      * does not send inputs,
      * does NOT drain its socket.
    """
    instance = HeadlessMatch(map_name="jl1", logins=("host", "guest"))
    try:
        instance.connect("host")
        instance.connect("guest")
        instance.setup_room()
        instance.build_worlds()
        host = instance.clients["host"]
        guest = instance.clients["guest"]

        # --- normal play, the opponent acts on frame 0 ----------------
        for frame in range(6):
            for login in instance.logins:
                c = instance.clients[login]
                if login == "guest" and frame > opponent_orders_at_frame:
                    c.submit("")
                else:
                    c.submit(move_order(c))
            for login in instance.logins:
                instance.clients[login].dispatch()
            instance.pump()
            for login in instance.logins:
                instance.clients[login].drain_network()
            for login in instance.logins:
                instance.clients[login].simulate()
            instance.clock.frame += 1

        # --- the guest presses F10 -------------------------------------
        # The interface loop is blocked: no dispatch, no drain, no step.
        for _ in range(pause_frames):
            host.submit(move_order(host))
            host.dispatch()
            instance.pump()
            host.drain_network()
            host.simulate()
            instance.clock.frame += 1

        guest_frame_at_resume = guest.frame
        host_frame_at_resume = host.frame

        # --- the menu closes: the whole backlog arrives at once --------
        crash = None
        try:
            guest.drain_network()   # the burst
            for login in instance.logins:
                instance.clients[login].drain_network()
            for login in instance.logins:
                instance.clients[login].simulate()
            instance.clock.frame += 1
        except Exception as exc:
            crash = exc

        return {
            "pause": pause_frames,
            "guest_frame": guest_frame_at_resume,
            "host_frame": host_frame_at_resume,
            "crash": crash,
            "host": host.stats.as_dict(),
            "guest": guest.stats.as_dict(),
            "targets": list(ROLLBACK_TARGETS),
        }
    finally:
        instance.close()


def main():
    if not os.path.isfile(JL1):
        print("jl1 map not present")
        return
    for pause in (5, 20, 40):
        ROLLBACK_TARGETS.clear()
        r = scenario(pause)
        print("=== F10 pause of %d frames ===" % pause)
        print("  guest was at frame %d, host at frame %d"
              % (r["guest_frame"], r["host_frame"]))
        print("  rollback targets:", r["targets"])
        print("  host stats : %s" % r["host"])
        print("  guest stats: %s" % r["guest"])
        if r["crash"] is not None:
            print("  CRASH: %s: %s" % (type(r["crash"]).__name__, r["crash"]))
            for line in traceback.format_exc().splitlines()[-4:]:
                print("     " + line)
        else:
            print("  no crash")
        print()


if __name__ == "__main__":
    main()
