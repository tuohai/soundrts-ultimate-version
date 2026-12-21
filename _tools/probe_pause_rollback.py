# -*- coding: utf-8 -*-
"""Probe: what happens when one client stops sending inputs (a pause)?

The scenario the user described: one player presses F10 and the game is
paused for a while.  The question is whether the other client can still
simulate, and whether the paused client can recover when it resumes.

In the rollback protocol a client sends one input per frame, even an
empty one.  A paused client sends nothing, so:

* the server's ``InputStream`` never sees the paused player's input for
  the frames it missed, and those frames stay incomplete;
* the other client's ``_frame_is_complete`` is therefore never true for
  those frames, but it does *not* wait: it predicts the missing input
  as idle and keeps simulating;
* when the paused client resumes, its input for frame N arrives *late*,
  and the client that predicted "idle" has to roll back.

This probe reproduces that and measures what happens.
"""
from __future__ import annotations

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
    from soundrts.net.headless import HeadlessMatch, match_digest
sys.argv = _saved


JL1 = os.path.join("res", "multi", "jl1.txt")


def move_order(client) -> str:
    player = client.coordinator.player
    for unit in player.units:
        exits = list(getattr(unit.place, "exits", ()) or ())
        if exits:
            return "control %s\norder 0 0 go %s" % (unit.id, exits[0].id)
    return ""


def orders_for(match, frame):
    return {frame: {login: move_order(match.clients[login]) for login in match.logins}}


def main():
    if not os.path.isfile(JL1):
        print("jl1 map not present")
        return
    instance = HeadlessMatch(map_name="jl1", logins=("host", "guest"))
    try:
        instance.connect("host")
        instance.connect("guest")
        instance.setup_room()
        instance.build_worlds()

        print("=== phase 1: normal play, 10 frames ===")
        instance.run_frames(10, orders_for(instance, 3))
        instance.drain()
        print("digests:", instance.digests())
        for login in instance.logins:
            print(" ", login, instance.clients[login].stats.as_dict())

        print()
        print("=== phase 2: 'guest' pauses (sends nothing) for 30 frames ===")
        # The guest stages no orders and, crucially, sends no input at all.
        # We simulate the other side normally.
        paused = "guest"
        other = "host"
        for frame in range(30):
            # Only the host acts.
            instance.clients[other].submit(move_order(instance.clients[other]))
            instance.clients[other].dispatch()
            # The guest does not dispatch at all: it is paused.
            instance.pump()
            instance.clients[other].drain_network()
            instance.clients[other].simulate()
            instance.clock.frame += 1

        print("host stats after the pause:", instance.clients[other].stats.as_dict())
        print("guest stats after the pause:", instance.clients[paused].stats.as_dict())
        print("host frame:", instance.clients[other].frame,
              "guest frame:", instance.clients[paused].frame)

        print()
        print("=== phase 3: the guest resumes ===")
        instance.drain()
        # The guest now catches up: it sends inputs for the frames it missed.
        # In the real game the guest's frame counter has not moved (the world
        # thread was blocked), so its next input is for the frame it is on.
        instance.run_frames(10, orders_for(instance, 0))
        instance.drain()
        for _ in range(4):
            for client in instance.clients.values():
                client.repair()
        instance.drain()

        digests = instance.digests()
        print("digests:", digests)
        for login in instance.logins:
            print(" ", login, instance.clients[login].stats.as_dict())
        print()
        print("CONVERGED:", digests["host"] == digests["guest"])
    finally:
        instance.close()


if __name__ == "__main__":
    main()
