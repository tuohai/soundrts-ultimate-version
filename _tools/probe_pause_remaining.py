# -*- coding: utf-8 -*-
"""Probe: is the remaining ``unrecoverable_desync`` after a long pause real?

After the false-alarm fix, the "both sides issue orders" scenario still
reports ``UNREC=1`` on the host.  The digests match and there is no
detailed unit difference, so the question is the same as before, but now
for the *remaining* case:

  * is the host's world actually different from the guest's (a real
    divergence that merely happens to compare equal), or
  * is the desync still a false alarm?

This probe instruments the manager: it records, for every frame, the input
vector that was applied, and it prints the frame that was flagged and what
the authoritative input for it was.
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


def run(pause_frames: int):
    instance = HeadlessMatch(map_name="jl1", logins=("host", "guest"))
    try:
        instance.connect("host")
        instance.connect("guest")
        instance.setup_room()
        instance.build_worlds()
        host = instance.clients["host"]
        guest = instance.clients["guest"]

        # Instrument the host's manager: remember the frames that were
        # flagged as unrecoverable, and what was applied on them.
        manager = host.rollback_session.manager
        flagged = []
        original = manager._trimmed_frame_is_a_desync

        def spy(frame, frame_obj):
            result = original(frame, frame_obj)
            if result:
                flagged.append((frame, dict(frame_obj.inputs)))
            return result

        manager._trimmed_frame_is_a_desync = spy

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

        # The guest resumes and issues an order.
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
        h = host.stats.as_dict()
        g = guest.stats.as_dict()
        print("pause=%d" % pause_frames)
        print("  host  UNREC=%d desync=%d rb=%d" % (
            h["unrecoverable_desyncs"], h["desync_detected"], h["rollbacks"]))
        print("  guest UNREC=%d desync=%d rb=%d" % (
            g["unrecoverable_desyncs"], g["desync_detected"], g["rollbacks"]))
        print("  digests_equal=%s" % (digests["host"] == digests["guest"],))
        print("  host frame=%d guest frame=%d" % (host.frame, guest.frame))
        for frame, inputs in flagged:
            applied = manager._applied_inputs.get(frame)
            print("  FLAGGED frame=%d" % frame)
            print("    authoritative: %r" % (inputs,))
            print("    applied      : %r" % (applied,))
        return flagged
    finally:
        instance.close()


def main():
    for pause in (65, 90):
        run(pause)
        print()


if __name__ == "__main__":
    main()
