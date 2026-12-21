# -*- coding: utf-8 -*-
"""Probe: is the 'unrecoverable desync' really unrecoverable?

The previous probe reported CONVERGED=True even for the pause lengths
that produce an *unrecoverable* desync.  That is suspicious: if the
rollback could not be repaired, the two worlds should differ.

Two possibilities:

* the order that was sent was a no-op (so there was nothing to repair);
* the digests do not cover what the order changed.

This probe uses an order that certainly changes the world (building a
house) and checks the digests *before* and *after* the order, so that a
"no-op order" cannot masquerade as a successful rollback.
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


def build_order(client) -> str:
    """Build a house: it changes the world in a way the digest sees."""
    player = client.coordinator.player
    for unit in player.units:
        place = getattr(unit, "place", None)
        if place is None:
            continue
        for other in getattr(place, "neighbors", ()) or ():
            for sq in getattr(other, "neighbors", ()) or ():
                if getattr(sq, "terrain", None) is not None:
                    return "control %s\norder 0 0 build house %s" % (unit.id, sq.id)
    return ""


def move_order(client) -> str:
    player = client.coordinator.player
    for unit in player.units:
        exits = list(getattr(unit.place, "exits", ()) or ())
        if exits:
            return "control %s\norder 0 0 go %s" % (unit.id, exits[0].id)
    return ""


def scenario(pause_frames: int, order_fn):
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
                c.submit(order_fn(c))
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

        # Sanity: does the order change the digest at all?
        d_before = match_digest(guest.world)

        for _ in range(pause_frames):
            tick([host], [host])

        host_frame = host.frame
        guest_frame = guest.frame

        guest.submit(order_fn(guest))
        guest.dispatch()
        instance.pump()
        for c in (host, guest):
            c.drain_network()
        host.simulate()
        guest.simulate()
        instance.clock.frame += 1

        d_after = match_digest(guest.world)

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
            "order_had_effect": d_before != d_after,
            "converged": digests["host"] == digests["guest"],
            "digests": digests,
        }
    finally:
        instance.close()


def main():
    if not os.path.isfile(JL1):
        print("jl1 map not present")
        return
    for name, fn in (("move", move_order), ("build-house", build_order)):
        print("--- order kind: %s ---" % name)
        for pause in (1, 20, 60, 64, 65, 80):
            r = scenario(pause, fn)
            h, g = r["host"], r["guest"]
            print(
                "  pause=%3d depth=%3d | order_had_effect=%-5s | host: rb=%d resim=%d "
                "maxdepth=%d UNREC=%d | guest unrec=%d | CONVERGED=%s"
                % (
                    r["pause"],
                    r["depth"],
                    r["order_had_effect"],
                    h["rollbacks"],
                    h["frames_resimulated"],
                    h["max_rollback_depth"],
                    h["unrecoverable_desyncs"],
                    g["unrecoverable_desyncs"],
                    r["converged"],
                )
            )


if __name__ == "__main__":
    main()
