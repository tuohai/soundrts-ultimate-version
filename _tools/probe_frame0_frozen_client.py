# -*- coding: utf-8 -*-
"""Probe: what a frame-0 rollback does in the *real* client.

The real client does not call ``session.step()`` directly: it queues it on
the world thread (``world.queue_command(None, session.step)``) and the
world's own loop runs it inside a ``try/except`` that only logs.

So the ``TypeError`` raised by the poisoned frame-0 snapshot is **swallowed**:
the world stops advancing, but the client keeps running and the player sees
a frozen game with no error message.

This probe reproduces that exact path.
"""
from __future__ import annotations

import logging
import os
import sys
import threading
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

JL1 = os.path.join("res", "multi", "jl1.txt")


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
        host = instance.clients["host"]
        world = host.world
        session = host.rollback_session

        # Run the match the way the client does, but *through* the world
        # thread: the session step is queued as a world command, and the
        # world's loop runs it inside a try/except that only logs.
        errors = []

        def world_loop():
            while not stop.is_set():
                if not world._command_queue.empty():
                    player, order = world._command_queue.get()
                    try:
                        if player is None:
                            order()
                        else:
                            player.execute_command(order)
                    except Exception as exc:
                        errors.append("%s: %s" % (type(exc).__name__, exc))
                else:
                    time.sleep(0.001)

        stop = threading.Event()
        t = threading.Thread(target=world_loop, daemon=True)
        t.start()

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
                c = instance.clients[login]
                c.world.queue_command(None, c.rollback_session.step)
            # Give the world thread time to run the queued step.
            time.sleep(0.02)
            instance.clock.frame += 1

        time.sleep(0.2)
        stop.set()

        print("errors swallowed by the world thread: %d" % len(errors))
        seen = []
        for e in errors:
            if e not in seen:
                seen.append(e)
        for e in seen[:5]:
            print("   %s" % e)
        print()
        print("world.time after 20 frames: %d (expected ~%d)"
              % (world.time, 20 * 300))
        if errors:
            print("the client kept running: the interface loop is not affected.")
            print("=> the game is FROZEN for the player, with no error shown.")
            return 1
        print("the world advanced normally: the frame-0 snapshot is not poisoned.")
        print("=> the game is NOT frozen.")
        return 0
    finally:
        instance.close()


if __name__ == "__main__":
    sys.exit(main() or 0)
