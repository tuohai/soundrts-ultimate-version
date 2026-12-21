# -*- coding: utf-8 -*-
"""Probe: does the *unrecoverable* desync silently diverge the two worlds?

Earlier probes reported CONVERGED=True even when the rollback could not
be performed.  That has to be settled, because the whole point of the
``unrecoverable_desync`` flag is "this client is now holding a world that
is provably wrong".

The order used here is one that *certainly* changes the world: it makes
the worker build a house, so a new object appears.  The comparison is
done on the raw object counts and on the unit table, not only on the
digest.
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


def build_house(client) -> str:
    """Order the worker to build a house on a free neighbouring square."""
    player = client.coordinator.player
    for unit in player.units:
        place = getattr(unit, "place", None)
        if place is None:
            continue
        for sq in getattr(place, "neighbors", ()) or ():
            if sq is None:
                continue
            # A square with nothing on it.
            if not list(getattr(sq, "objects", ()) or ()):
                return "control %s\norder 0 0 build house %s" % (unit.id, sq.id)
    return ""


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
                "%s/%s x=%.2f y=%.2f hp=%s place=%s orders=%s"
                % (
                    p.id,
                    u.id,
                    getattr(u, "x", 0),
                    getattr(u, "y", 0),
                    getattr(u, "hp", 0),
                    getattr(u, "place", None) and getattr(u.place, "id", ""),
                    len(getattr(u, "orders", ()) or ()),
                )
            )
    return rows


def run(pause_frames: int, order_fn):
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

        for _ in range(pause_frames):
            tick([host], [host])

        host_frame, guest_frame = host.frame, guest.frame

        order = order_fn(guest)
        guest.submit(order)
        guest.dispatch()
        instance.pump()
        for c in (host, guest):
            c.drain_network()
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

        h_rows, g_rows = table(host.world), table(guest.world)
        diffs = [
            (a, b)
            for a, b in zip(h_rows, g_rows)
            if a != b
        ]
        digests = instance.digests()
        return {
            "order": order.replace("\n", " | "),
            "depth": host_frame - guest_frame,
            "host": host.stats.as_dict(),
            "guest": guest.stats.as_dict(),
            "host_rows": len(h_rows),
            "guest_rows": len(g_rows),
            "diffs": diffs,
            "converged": digests["host"] == digests["guest"],
        }
    finally:
        instance.close()


def main():
    if not os.path.isfile(JL1):
        print("jl1 map not present")
        return
    for name, fn in (("build house", build_house), ("move", move_order)):
        print("=" * 72)
        print("order kind: %s" % name)
        print("=" * 72)
        for pause in (10, 65):
            r = run(pause, fn)
            h = r["host"]
            print("  pause=%3d depth=%3d | order=%r" % (pause, r["depth"], r["order"]))
            print("     host: rb=%d resim=%d maxdepth=%d UNREC=%d | units h=%d g=%d"
                  % (h["rollbacks"], h["frames_resimulated"], h["max_rollback_depth"],
                     h["unrecoverable_desyncs"], r["host_rows"], r["guest_rows"]))
            print("     digests equal: %-5s | differing units: %d"
                  % (r["converged"], len(r["diffs"])))
            for a, b in r["diffs"][:4]:
                print("        host : %s" % a)
                print("        guest: %s" % b)
        print()


if __name__ == "__main__":
    main()
