# -*- coding: utf-8 -*-
"""Probe: is the *remaining* unrecoverable desync a true positive?

The "both sides issue orders" pause scenario still reports ``UNREC=1`` on
the host.  The digests match, so the question is whether the host's world
is really wrong, or whether the flag is still a false alarm.

The flagged frame is 10: the host applied ``guest: ''`` (the idle
prediction) while the server's authoritative content for that frame is a
real move order from the guest.  By the rule the host's world *is* wrong
for that frame.

But the digests match.  Why?  Two possibilities:

  * (A) the divergence was **repaired later** — the guest's order was
    re-applied when the guest caught up, and the host's world converged
    anyway, so the flag was a false alarm;
  * (B) the divergence is real but **invisible** to the digest — the guest
    moved a unit that had already arrived at its destination, so the move
    was a no-op and the two worlds really are identical.

This probe checks (B) by comparing the unit-level state in detail, and by
checking whether the host ever applied the guest's late order.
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
                place=getattr(u.place, "place_id", None) and getattr(u.place, "id", ""),
                orders=[str(o) for o in (getattr(u, "orders", ()) or ())],
                action=type(act).__name__ if act is not None else None,
            )
    return out


def diff(a, b):
    return [
        (k, a.get(k), b.get(k))
        for k in sorted(set(a) | set(b))
        if a.get(k) != b.get(k)
    ]


def run(pause_frames: int):
    instance = HeadlessMatch(map_name="jl1", logins=("host", "guest"))
    try:
        instance.connect("host")
        instance.connect("guest")
        instance.setup_room()
        instance.build_worlds()
        host = instance.clients["host"]
        guest = instance.clients["guest"]

        manager = host.rollback_session.manager
        flagged = []
        original = manager._trimmed_frame_is_a_desync

        def spy(frame, frame_obj):
            result = original(frame, frame_obj)
            if result:
                flagged.append((frame, dict(frame_obj.inputs)))
            return result

        manager._trimmed_frame_is_a_desync = spy

        # Record every input vector the host actually applied.
        applied_log = []
        real_advance = manager.advance

        def spy_advance():
            frame = manager.current_frame
            result = real_advance()
            applied_log.append((frame, dict(manager._applied_inputs.get(frame, {}))))
            return result

        manager.advance = spy_advance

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
        print("pause=%d" % pause_frames)
        print("  digests_equal=%s" % (digests["host"] == digests["guest"],))
        print("  detailed_unit_diffs=%d" % len(unit_diff))
        for k, a, b in unit_diff[:5]:
            print("    %s\n      host : %s\n      guest: %s" % (k, a, b))
        for frame, inputs in flagged:
            print("  FLAGGED frame=%d authoritative=%r" % (frame, inputs))
            # Did the host ever apply the guest's late order?
            hits = [
                (f, v) for (f, v) in applied_log
                if f == frame and v.get("guest")
            ]
            print("    host re-applied the guest order on frame %d? %s"
                  % (frame, bool(hits)))
            if hits:
                print("      %r" % (hits[:2],))
            # And the frames after it: did the host ever apply it at all?
            any_hit = [
                (f, v.get("guest")) for (f, v) in applied_log
                if v.get("guest")
            ]
            print("    frames where the host applied a guest order: %d"
                  % len(any_hit))
            for f, o in any_hit[:5]:
                print("      frame %d -> %r" % (f, o))
        return flagged
    finally:
        instance.close()


def main():
    for pause in (65, 90):
        run(pause)
        print()


if __name__ == "__main__":
    main()
