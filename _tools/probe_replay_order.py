# -*- coding: utf-8 -*-
"""Probe: the rollback-mode replay file is not time-ordered.

Hypothesis: when a rollback happens, the client re-simulates the rewound
frames and applies the *authoritative* orders of those old frames at
that point.  The replay writer records the world time of the frame, so
the file ends up with the orders of an *old* frame appearing *after* the
orders of a newer frame.

The legacy reader (``ReplayClient._dispatch_orders``) reads the file
sequentially and applies a record only when ``int(time) == world.time``.
An out-of-order record therefore blocks the reader forever, because the
world clock only moves forward.

This probe:
1. runs a match *with* latency, so a rollback really happens;
2. captures the replay lines the writer produced;
3. checks whether the times are monotonic;
4. shows what the legacy reader does with them.
"""
from __future__ import annotations

import logging
import os
import sys
import traceback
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

JL1 = os.path.join("res", "multi", "jl1.txt")
VIRTUAL_TIME_INTERVAL = 300


def move_order(client) -> str:
    player = client.coordinator.player
    for unit in player.units:
        exits = list(getattr(unit.place, "exits", ()) or ())
        if exits:
            return "control %s\norder 0 0 go %s" % (unit.id, exits[0].id)
    return ""


def run_with_rollback():
    instance = HeadlessMatch(
        map_name="jl1",
        logins=("host", "guest"),
        incoming_delay_frames=4,
        outgoing_delay_frames=4,
    )
    written = []
    try:
        instance.connect("host")
        instance.connect("guest")
        instance.setup_room()
        instance.build_worlds()
        for login in instance.logins:
            c = instance.clients[login].coordinator
            c.game_session.replay_write = lambda s, _o=written: _o.append(s)

        crash = None
        try:
            for frame in range(20):
                for login in instance.logins:
                    c = instance.clients[login]
                    # Only the host sends orders, and only from frame 3 on, so
                    # the first rollback target is > 0 (the frame-0 snapshot is
                    # the poisoned one, and rolling back to it crashes).
                    if login == "guest" and frame < 3:
                        c.submit("")
                    else:
                        c.submit(move_order(c))
                    for login in instance.logins:
                        instance.clients[login].dispatch()
                    instance.pump()
                    for login in instance.logins:
                        instance.clients[login].drain_network()
                    for login in instance.logins:
                        instance.clients[login].simulate()
                    instance.clock.frame += 1
        except Exception as exc:
            crash = exc
            print("CRASH during the match:")
            for line in traceback.format_exc().splitlines()[-8:]:
                print("   " + line)
        else:
            print("no crash")
        stats = {l: instance.clients[l].stats.as_dict() for l in instance.logins}
    finally:
        instance.close()
    return written, stats


def analyse(written):
    print("replay lines written: %d" % len(written))
    times = []
    for s in written:
        head = s.split(" ", 2)
        try:
            times.append(int(head[0]))
        except Exception:
            times.append(None)
    print()
    print("--- the recorded world times, in file order ---")
    prev = None
    out_of_order = []
    for i, (s, t) in enumerate(zip(written, times)):
        flag = ""
        if t is None:
            flag = "  <-- not a time (continuation line)"
        elif prev is not None and t < prev:
            flag = "  <-- OUT OF ORDER (previous was %d)" % prev
            out_of_order.append((i, t, prev))
        print("  %2d  time=%-8s %r%s" % (i, t, s, flag))
        if t is not None:
            prev = t
    print()
    print("out-of-order records: %d" % len(out_of_order))
    for i, t, prev in out_of_order[:5]:
        print("   line %d: time=%d after time=%d" % (i, t, prev))
    return times


def legacy_reader(written):
    """What the legacy reader does with these lines."""
    print()
    print("--- the legacy reader on these lines ---")
    lines = []
    for s in written:
        # The writer appends a newline; the blob itself contains newlines.
        lines.extend(s.split("\n"))
    lines = [l for l in lines if l != ""]

    world_time = 0
    i = 0
    applied = 0
    stuck = None
    while i < len(lines):
        line = lines[i]
        try:
            t, p, cmd = line.split(" ", 2)
            t = int(t)
        except Exception as exc:
            print("   CRASH at line %d: %r -> %s: %s" % (i, line, type(exc).__name__, exc))
            return applied, "crash"
        if t == world_time:
            applied += 1
            i += 1
        elif t < world_time:
            stuck = (i, t, world_time, line)
            break
        else:
            world_time = t
    print("   records applied before stopping: %d" % applied)
    if stuck:
        print("   STUCK at line %d: time=%d but the world clock is already at %d"
              % (i, stuck[1], stuck[2]))
        print("      line: %r" % stuck[3])
        print("      -> the reader waits for a time that has already passed,")
        print("         and the world clock only moves forward: DEADLOCK.")
    return applied, ("stuck" if stuck else "ok")


def main():
    if not os.path.isfile(JL1):
        print("jl1 map not present")
        return
    written, stats = run_with_rollback()
    print("stats:", stats)
    print()
    times = analyse(written)
    legacy_reader(written)


if __name__ == "__main__":
    main()
