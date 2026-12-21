# -*- coding: utf-8 -*-
"""Probe: build a house for real, so that the unrecoverable case diverges.

The previous probe's "build house" order came out empty (the order
function found no suitable square), so it proved nothing.

This probe finds a *worker* (a unit that can build), picks a free square
next to it, and issues a real build order.  It then checks that the
house really appears (the object count grows), and repeats the pause
experiment with it.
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


def find_buildable(client):
    """Return (unit, square) where the unit can build a house."""
    player = client.coordinator.player
    for unit in player.units:
        place = getattr(unit, "place", None)
        if place is None:
            continue
        # The neighbours of the square the unit stands on.
        for sq in list(getattr(place, "neighbors", ()) or ()):
            if sq is None:
                continue
            if list(getattr(sq, "objects", ()) or ()):
                continue
            return unit, sq
    return None, None


def build_house(client) -> str:
    unit, sq = find_buildable(client)
    if unit is None:
        return ""
    return "control %s\norder 0 0 build house %s" % (unit.id, sq.id)


def move_order(client) -> str:
    player = client.coordinator.player
    for unit in player.units:
        exits = list(getattr(unit.place, "exits", ()) or ())
        if exits:
            return "control %s\norder 0 0 go %s" % (unit.id, exits[0].id)
    return ""


def table(world):
    rows = []
    for p in sorted(world.players, key=lambda p: str(p.id)):
        for u in sorted(p.units, key=lambda u: str(u.id)):
            rows.append(
                "%s/%s x=%.2f y=%.2f place=%s orders=%s"
                % (p.id, u.id, getattr(u, "x", 0), getattr(u, "y", 0),
                   getattr(u, "place", None) and getattr(u.place, "id", ""),
                   len(getattr(u, "orders", ()) or ()))
            )
    return rows


def run(pause_frames):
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

        for _ in range(pause_frames):
            tick([host], [host])

        host_frame, guest_frame = host.frame, guest.frame

        objects_before = len(guest.world.objects)
        order = build_house(guest)
        guest.submit(order)
        guest.dispatch()
        instance.pump()
        for c in (host, guest):
            c.drain_network()
        host.simulate()
        guest.simulate()
        instance.clock.frame += 1
        objects_after = len(guest.world.objects)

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

        h_rows, g_rows = table(host.world), table(guest.world)
        diffs = [(a, b) for a, b in zip(h_rows, g_rows) if a != b]
        digests = instance.digests()
        return {
            "order": order.replace("\n", " | "),
            "depth": host_frame - guest_frame,
            "host": host.stats.as_dict(),
            "objects_before": objects_before,
            "objects_after": objects_after,
            "host_objects": len(host.world.objects),
            "guest_objects": len(guest.world.objects),
            "diffs": diffs,
            "converged": digests["host"] == digests["guest"],
        }
    finally:
        instance.close()


def main():
    if not os.path.isfile(JL1):
        print("jl1 map not present")
        return
    for pause in (10, 65):
        r = run(pause)
        h = r["host"]
        print("=" * 72)
        print("pause=%d depth=%d" % (pause, r["depth"]))
        print("  order sent by the guest : %r" % r["order"])
        print("  guest objects: %d -> %d | host objects: %d"
              % (r["objects_before"], r["objects_after"], r["host_objects"]))
        print("  host: rb=%d resim=%d maxdepth=%d UNREC=%d"
              % (h["rollbacks"], h["frames_resimulated"], h["max_rollback_depth"],
                 h["unrecoverable_desyncs"]))
        print("  digests equal: %-5s | differing units: %d"
              % (r["converged"], len(r["diffs"])))
        for a, b in r["diffs"][:4]:
            print("     host : %s" % a)
            print("     guest: %s" % b)
        print()


if __name__ == "__main__":
    main()
