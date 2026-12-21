# -*- coding: utf-8 -*-
"""Probe: a decisive divergence test for the unrecoverable-desync case.

The earlier probes could not produce a divergence, because the order the
paused client sent (a unit walking to an adjacent exit) had *already*
been applied by the host in an earlier frame, or had no lasting effect.

This probe uses an order that is guaranteed to change the world in a way
the digest sees: it *trains a unit* (a new unit appears), and it runs long
enough for the new unit to be visible.

It then checks whether the host (which could not roll back) ends up with
a different world than the guest (which never had to roll back).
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


def unit_types(world):
    return sorted(str(getattr(u, "id", "?")) for p in world.players for u in p.units)


def counts(world):
    return {str(p.id): len(p.units) for p in world.players}


def train_order(client) -> str:
    """Order the first production building to train something."""
    player = client.coordinator.player
    # Find a building that can train.
    for unit in player.units:
        for order in getattr(unit, "orders", ()) or ():
            pass
        # Look for a unit with a "train" ability by checking the rules.
        t = getattr(unit, "type", None)
        if t is None:
            continue
        name = getattr(t, "name", None) or getattr(unit, "id", "")
        if "townhall" in str(name).lower() or "barracks" in str(name).lower():
            return "control %s\norder 0 0 train peasant" % unit.id
    return ""


def move_order(client) -> str:
    player = client.coordinator.player
    for unit in player.units:
        exits = list(getattr(unit.place, "exits", ()) or ())
        if exits:
            return "control %s\norder 0 0 go %s" % (unit.id, exits[0].id)
    return ""


def run(pause_frames: int, order_fn, label):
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

        # The guest catches up, simulating the same frames.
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
            "label": label,
            "pause": pause_frames,
            "depth": host_frame - guest_frame,
            "order": order.replace("\n", " | "),
            "host": host.stats.as_dict(),
            "guest": guest.stats.as_dict(),
            "host_counts": counts(host.world),
            "guest_counts": counts(guest.world),
            "converged": digests["host"] == digests["guest"],
            "digests": digests,
        }
    finally:
        instance.close()


def main():
    if not os.path.isfile(JL1):
        print("jl1 map not present")
        return
    for pause in (10, 65):
        r = run(pause, train_order, "train peasant")
        h = r["host"]
        print("=== %s, pause=%d (depth=%d) ===" % (r["label"], r["pause"], r["depth"]))
        print("  order sent by the guest : %s" % r["order"])
        print("  host stats  : rb=%d resim=%d maxdepth=%d desync=%d UNREC=%d"
              % (h["rollbacks"], h["frames_resimulated"], h["max_rollback_depth"],
                 h["desync_detected"], h["unrecoverable_desyncs"]))
        print("  host units  : %s" % r["host_counts"])
        print("  guest units : %s" % r["guest_counts"])
        print("  digests     : %s" % r["digests"])
        print("  CONVERGED   : %s" % r["converged"])
        print()


if __name__ == "__main__":
    main()
