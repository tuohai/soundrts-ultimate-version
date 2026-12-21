# -*- coding: utf-8 -*-
"""Probe: is the ``unrecoverable_desync`` after a long pause a REAL divergence?

The pause probe showed that the client that kept playing is the one that
ends up flagged with ``unrecoverable_desync``.  Two very different readings
are possible:

  * (A) it is a **real** divergence: the host's world really is different
    from the guest's, and ending the match is correct;
  * (B) it is a **false alarm**: the two worlds are actually identical (the
    guest did nothing, so there was nothing to diverge), and the match is
    being killed for no reason.

This probe measures the worlds unit by unit, in detail, after the match
has settled -- position, orders, action, hp, plus the resource counts.
If the detailed comparison is empty, the alarm is false.

It also runs a **control**: the same long pause, but the two sides never
issue any order at all, so there is provably nothing to diverge.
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
    from soundrts.net.headless import HeadlessMatch
sys.argv = _saved

logging.disable(logging.WARNING)


def detailed(world):
    out = {}
    for p in world.players:
        for u in p.units:
            act = getattr(u, "action", None)
            out["%s/%s" % (p.id, u.id)] = dict(
                x=round(getattr(u, "x", 0), 3),
                y=round(getattr(u, "y", 0), 3),
                hp=getattr(u, "hp", 0),
                place=getattr(u.place, "place_id", None) and getattr(u.place, "id", ""),
                orders=[str(o) for o in (getattr(u, "orders", ()) or ())],
                action=type(act).__name__ if act is not None else None,
            )
    for p in world.players:
        out["res/%s" % p.id] = (
            getattr(p, "food", 0),
            getattr(p, "wood", 0),
            getattr(p, "gold", 0),
            getattr(p, "stone", 0),
        )
    return out


def diff(a, b):
    out = []
    for k in sorted(set(a) | set(b)):
        if a.get(k) != b.get(k):
            out.append((k, a.get(k), b.get(k)))
    return out


def move_order(client) -> str:
    player = client.coordinator.player
    for unit in player.units:
        exits = list(getattr(unit.place, "exits", ()) or ())
        if exits:
            return "control %s\norder 0 0 go %s" % (unit.id, exits[0].id)
    return ""


def run(pause_frames: int, mode: str):
    """mode: "host_plays" (the guest pauses and stays silent) or "all_play"."""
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
                c.submit(move_order(c) if mode == "all_play" else "")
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

        # The guest resumes.  In "host_plays" it stays silent (the player
        # has just closed the menu and has not clicked anything yet).
        if mode == "all_play":
            guest.submit(move_order(guest))
        guest.dispatch()
        instance.pump()
        for c in (host, guest):
            c.drain_network()
        host.simulate()
        guest.simulate()
        instance.clock.frame += 1

        for _ in range(400):
            instance.pump()
            guest.drain_network()
            guest.simulate()
            guest.repair()
            instance.clock.frame += 1
            if guest.frame >= host.frame:
                break

        instance.drain()
        for _ in range(4):
            for c in (host, guest):
                c.repair()
        instance.drain()

        digests = instance.digests()
        unit_diff = diff(detailed(host.world), detailed(guest.world))
        h, g = host.stats.as_dict(), guest.stats.as_dict()
        return {
            "host_unrec": h["unrecoverable_desyncs"],
            "guest_unrec": g["unrecoverable_desyncs"],
            "host_rb": h["rollbacks"],
            "converged": digests["host"] == digests["guest"],
            "unit_diff": unit_diff,
        }
    finally:
        instance.close()


def main():
    for mode in ("host_plays", "all_play"):
        print("=== %s ===" % (
            "the guest pauses and stays SILENT; the host keeps playing"
            if mode == "host_plays"
            else "both sides issue orders"
        ))
        for pause in (64, 65, 90):
            r = run(pause, mode)
            print(
                "pause=%3d | HOST rb=%d UNREC=%d | GUEST UNREC=%d | digests_equal=%-5s "
                "| detailed_unit_diffs=%d"
                % (
                    pause,
                    r["host_rb"], r["host_unrec"], r["guest_unrec"],
                    r["converged"], len(r["unit_diff"]),
                )
            )
            for k, a, b in r["unit_diff"][:3]:
                print("     %s" % k)
                print("       host : %s" % (a,))
                print("       guest: %s" % (b,))
        print()


if __name__ == "__main__":
    main()
