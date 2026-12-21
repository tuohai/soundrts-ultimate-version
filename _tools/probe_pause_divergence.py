# -*- coding: utf-8 -*-
"""Probe: after an *unrecoverable* desync, are the two worlds really apart?

The earlier probes reported CONVERGED=True even when the rollback could
not be performed.  That has to be checked properly, because the whole
point of the ``unrecoverable_desync`` flag is "the client is now holding
a world that is provably wrong".

This probe:

* pauses the guest long enough to push the dirty frame out of the
  snapshot window (more than ``history_size`` = 64 frames);
* gives the guest an order that is *guaranteed* to change the world
  (a unit that visibly walks away);
* compares the two worlds **unit by unit**, in detail: position, orders,
  action, hp.

It also measures the pause window in *wall-clock* terms, because that is
what the player experiences: how long can the game stay paused before the
rollback becomes impossible?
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
VIRTUAL_TIME_INTERVAL = 300  # ms per frame, soundrts/definitions.py


def move_order(client) -> str:
    player = client.coordinator.player
    for unit in player.units:
        exits = list(getattr(unit.place, "exits", ()) or ())
        if exits:
            return "control %s\norder 0 0 go %s" % (unit.id, exits[0].id)
    return ""


def detailed(world):
    out = {}
    for p in world.players:
        for u in p.units:
            act = getattr(u, "action", None)
            out["%s/%s" % (p.id, u.id)] = dict(
                x=round(getattr(u, "x", 0), 3),
                y=round(getattr(u, "y", 0), 3),
                hp=getattr(u, "hp", 0),
                place=getattr(u, "place", None) and getattr(u.place, "id", ""),
                orders=[str(o) for o in (getattr(u, "orders", ()) or ())],
                action=type(act).__name__ if act is not None else None,
            )
    return out


def diff(a, b):
    out = []
    for k in sorted(set(a) | set(b)):
        if a.get(k) != b.get(k):
            out.append((k, a.get(k), b.get(k)))
    return out


def run(pause_frames: int):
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

        guest.submit(move_order(guest))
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

        digests = instance.digests()
        unit_diff = diff(detailed(host.world), detailed(guest.world))
        return {
            "pause": pause_frames,
            "depth": host_frame - guest_frame,
            "host": host.stats.as_dict(),
            "guest": guest.stats.as_dict(),
            "unit_diff": unit_diff,
            "converged": digests["host"] == digests["guest"],
        }
    finally:
        instance.close()


def main():
    if not os.path.isfile(JL1):
        print("jl1 map not present")
        return
    print("history_size = 64 frames = %d ms of game time" % (64 * VIRTUAL_TIME_INTERVAL))
    print()
    for pause in (10, 63, 64, 65, 70):
        r = run(pause)
        h = r["host"]
        print(
            "pause=%3d depth=%3d | host rb=%d resim=%d UNREC=%d | digests_equal=%-5s "
            "| unit_diffs=%d"
            % (
                r["pause"],
                r["depth"],
                h["rollbacks"],
                h["frames_resimulated"],
                h["unrecoverable_desyncs"],
                r["converged"],
                len(r["unit_diff"]),
            )
        )
        for k, a, b in r["unit_diff"][:2]:
            print("     %s" % k)
            print("       host : %s" % (a,))
            print("       guest: %s" % (b,))


if __name__ == "__main__":
    main()
