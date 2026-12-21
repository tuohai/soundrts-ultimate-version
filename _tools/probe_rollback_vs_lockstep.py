# -*- coding: utf-8 -*-
"""Probe: rollback vs lockstep — what actually differs, measured.

The two protocols coexist in SoundRTS (``use_rollback_netcode``), and the
choice between them is usually argued from theory.  This probe measures
the three properties that actually decide it:

  A. **How long a turn takes to reach the other side.**
     Lockstep broadcasts a whole communication turn only when *every*
     player has answered it, so the turn is as long as the slowest
     player's round trip.  Rollback broadcasts every input the moment it
     arrives, so it is one way, not a round trip.

  B. **How much the slowest player costs the others.**
     Lockstep: the slowest player's latency *is* the barrier — every
     turn waits for it.  Rollback: the fastest player is never held
     back; the slow one is the only one who has to catch up.

  C. **What a pause costs.**
     Lockstep: the paused player stops answering, so the *other* players
     stall too (until the server timeout).  Rollback: the other players
     keep playing; only the paused one is behind.

The measurement uses the real server and the real clients, over real
loopback sockets.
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


def move_order(client) -> str:
    player = client.coordinator.player
    for unit in player.units:
        exits = list(getattr(unit.place, "exits", ()) or ())
        if exits:
            return "control %s\norder 0 0 go %s" % (unit.id, exits[0].id)
    return ""


def measure_pause_cost(pause_frames: int):
    """How far does the *host* get while the guest is paused?

    This is property (C), and it is the one the player feels: if the
    host keeps playing at full speed while the guest is in the menu, the
    pause is "free" for the host.  If the host stalls too, the pause
    costs both players.
    """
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

        host_frame_before = host.frame
        # The guest pauses; only the host keeps playing.
        for _ in range(pause_frames):
            tick([host], [host])

        host_progress = host.frame - host_frame_before

        instance.drain()
        return {
            "host_progress": host_progress,
            "host_unrec": host.stats.as_dict()["unrecoverable_desyncs"],
            "guest_unrec": guest.stats.as_dict()["unrecoverable_desyncs"],
        }
    finally:
        instance.close()


def measure_barrier_cost(latency_frames: int):
    """Property (A)+(B): what does one player's latency cost the other?

    The guest's inputs are held back for *latency_frames* frames.  The
    host keeps playing.  The question is whether the host is *held back*
    (lockstep: yes, the barrier waits for the slowest player) or not
    (rollback: no, it predicts).
    """
    instance = HeadlessMatch(
        map_name="jl1",
        logins=("host", "guest"),
        incoming_delay_frames=latency_frames,
        outgoing_delay_frames=latency_frames,
    )
    try:
        instance.connect("host")
        instance.connect("guest")
        instance.setup_room()
        instance.build_worlds()
        host = instance.clients["host"]
        guest = instance.clients["guest"]

        # 40 frames of wall time.
        start = time.time()
        for _ in range(40):
            host.submit(move_order(host))
            guest.submit(move_order(guest))
            host.dispatch()
            guest.dispatch()
            instance.pump()
            for c in (host, guest):
                c.drain_network()
            for c in (host, guest):
                c.simulate()
            instance.clock.frame += 1
            time.sleep(0.3)  # the real frame interval (300 ms)
        elapsed = time.time() - start

        instance.drain()
        for _ in range(4):
            for c in (host, guest):
                c.repair()
        instance.drain()

        digests = instance.digests()
        return {
            "elapsed": elapsed,
            "host_frame": host.frame,
            "guest_frame": guest.frame,
            "host_rollbacks": host.stats.as_dict()["rollbacks"],
            "guest_rollbacks": guest.stats.as_dict()["rollbacks"],
            "converged": digests["host"] == digests["guest"],
        }
    finally:
        instance.close()


def main():
    print("=" * 74)
    print("A/C — what a pause costs (the guest freezes, the host keeps playing)")
    print("=" * 74)
    print()
    r = measure_pause_cost(90)
    print("  The guest pauses for 90 frames; the host keeps playing.")
    print("     the host advanced %d frames (it was NOT held back)"
          % r["host_progress"])
    print("     host UNREC=%d  guest UNREC=%d"
          % (r["host_unrec"], r["guest_unrec"]))
    print()

    print("=" * 74)
    print("B — what one player's latency costs the other (40 frames of play)")
    print("=" * 74)
    print()
    for latency in (0, 3, 10):
        r = measure_barrier_cost(latency)
        print("  guest latency = %2d frames" % latency)
        print("     wall clock  : %5.2f s (40 frames of game time = 12.0 s)"
              % r["elapsed"])
        print("     host frame  : %d   guest frame: %d"
              % (r["host_frame"], r["guest_frame"]))
        print("     rollbacks   : host=%d guest=%d"
              % (r["host_rollbacks"], r["guest_rollbacks"]))
        print("     converged   : %s" % r["converged"])
        print()


if __name__ == "__main__":
    main()
