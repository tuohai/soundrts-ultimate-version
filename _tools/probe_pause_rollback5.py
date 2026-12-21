# -*- coding: utf-8 -*-
"""Probe: is the unrecoverable-desync case really a divergence?

Probe 4 reported CONVERGED=True even for the pause lengths that produce
an *unrecoverable* desync (the rollback could not be performed).  If the
rollback could not be performed, the two worlds should differ — unless the
order that caused the contradiction turned out to have no effect on the
digest.

This probe isolates the question:

1. it checks whether the order the paused client sends actually changes
   the digest (measured across exactly one frame, so the world cannot
   move for another reason);
2. it dumps the per-unit difference between the two worlds, so that a
   difference in position/hp/action is visible even when the top-level
   digest agrees.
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


def unit_states(world):
    out = {}
    for p in sorted(world.players, key=lambda p: str(p.id)):
        for u in sorted(p.units, key=lambda u: str(u.id)):
            out["%s/%s" % (p.id, u.id)] = (
                round(getattr(u, "x", 0), 1),
                round(getattr(u, "y", 0), 1),
                getattr(u, "hp", 0),
                getattr(u, "place", None) and getattr(u.place, "id", ""),
                len(getattr(u, "orders", ()) or ()),
            )
    return out


def diff_units(a, b):
    keys = sorted(set(a) | set(b))
    diffs = []
    for k in keys:
        if a.get(k) != b.get(k):
            diffs.append((k, a.get(k), b.get(k)))
    return diffs


def move_order(client) -> str:
    player = client.coordinator.player
    for unit in player.units:
        exits = list(getattr(unit.place, "exits", ()) or ())
        if exits:
            return "control %s\norder 0 0 go %s" % (unit.id, exits[0].id)
    return ""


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

        # --- measure the effect of the order on the guest's world --------
        d_before = match_digest(guest.world)
        u_before = unit_states(guest.world)
        guest.submit(move_order(guest))
        guest.dispatch()
        instance.pump()
        for c in (host, guest):
            c.drain_network()
        # The host rolls back (or fails to); the guest applies its order.
        host.simulate()
        guest.simulate()
        instance.clock.frame += 1
        d_after = match_digest(guest.world)
        u_after = unit_states(guest.world)
        order_effect = diff_units(u_before, u_after)

        # --- the guest catches up ---------------------------------------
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

        h_units = unit_states(host.world)
        g_units = unit_states(guest.world)
        unit_diffs = diff_units(h_units, g_units)
        digests = instance.digests()
        return {
            "pause": pause_frames,
            "depth": host_frame - guest_frame,
            "host": host.stats.as_dict(),
            "guest": guest.stats.as_dict(),
            "order_changed_units": order_effect,
            "unit_diffs": unit_diffs,
            "converged": digests["host"] == digests["guest"],
        }
    finally:
        instance.close()


def main():
    if not os.path.isfile(JL1):
        print("jl1 map not present")
        return
    for pause in (5, 65):
        r = run(pause)
        print("=== pause=%d (depth=%d) ===" % (r["pause"], r["depth"]))
        print("  host stats:", r["host"])
        print("  guest stats:", r["guest"])
        print("  order changed units:", r["order_changed_units"][:3])
        print("  unit diffs host-vs-guest:", r["unit_diffs"][:3])
        print("  CONVERGED:", r["converged"])
        print()


if __name__ == "__main__":
    main()
