# -*- coding: utf-8 -*-
"""Probe: the decisive divergence test for the unrecoverable desync.

The earlier probes could not produce a divergence because *both* sides kept
issuing the same move order, so the "contradiction" was semantically
null: the unit was already heading to the same exit.

Here the host stays **idle** during the whole match, and the guest sends
exactly **one** distinctive order at the frame where it resumes.  The
host predicts "the guest did nothing"; the guest really did something.
The two worlds must then differ — unless the rollback repaired them.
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


def distinct_move(client, which=0):
    """A move to the *which*-th exit: a specific, reproducible destination."""
    player = client.coordinator.player
    units = list(player.units)
    for unit in units:
        exits = list(getattr(unit.place, "exits", ()) or ())
        if len(exits) > which:
            return "control %s\norder 0 0 go %s" % (unit.id, exits[which].id)
    for unit in units:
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

        def tick(guest_order=""):
            # The host is idle: it sends empty inputs.
            host.submit("")
            guest.submit(guest_order)
            host.dispatch()
            guest.dispatch()
            instance.pump()
            host.drain_network()
            guest.drain_network()
            host.simulate()
            guest.simulate()
            instance.clock.frame += 1

        # Ten idle frames on both sides.
        for _ in range(10):
            tick()

        # The guest "pauses": it does not simulate, does not send, does not
        # read its socket.  The host keeps going, predicting the guest idle.
        for _ in range(pause_frames):
            host.submit("")
            host.dispatch()
            instance.pump()
            host.drain_network()
            host.simulate()
            instance.clock.frame += 1

        host_frame, guest_frame = host.frame, guest.frame

        # The guest resumes with one distinctive order.
        order = distinct_move(guest, 0)
        guest.submit(order)
        guest.dispatch()
        instance.pump()
        host.drain_network()
        guest.drain_network()
        host.simulate()
        guest.simulate()
        instance.clock.frame += 1

        # The guest catches up.
        while guest.frame < host_frame + 1:
            instance.pump()
            host.drain_network()
            guest.drain_network()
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
            "guest": guest.stats.as_dict(),
            "diffs": diffs,
            "converged": digests["host"] == digests["guest"],
        }
    finally:
        instance.close()


def main():
    if not os.path.isfile(JL1):
        print("jl1 map not present")
        return
    for pause in (5, 30, 63, 64, 65, 80):
        r = run(pause)
        h = r["host"]
        print("=" * 72)
        print("pause=%d depth=%d order=%r" % (pause, r["depth"], r["order"]))
        print("  host: rb=%d resim=%d maxdepth=%d desync=%d UNREC=%d"
              % (h["rollbacks"], h["frames_resimulated"], h["max_rollback_depth"],
                 h["desync_detected"], h["unrecoverable_desyncs"]))
        print("  digests equal: %-5s | differing units: %d"
              % (r["converged"], len(r["diffs"])))
        for a, b in r["diffs"][:3]:
            print("     host : %s" % a)
            print("     guest: %s" % b)


if __name__ == "__main__":
    main()
