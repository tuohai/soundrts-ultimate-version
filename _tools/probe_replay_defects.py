# -*- coding: utf-8 -*-
"""Probe: the two replay defects, demonstrated on the user's actual file.

Defect A — a record spans several physical lines.
    The rollback-mode writer stores the *whole* order blob of a frame, and
    the blob contains embedded newlines.  The legacy reader reads one
    physical line at a time and does ``int(time)``, so the continuation
    line raises ``ValueError``.

Defect B — the records are not time-ordered.
    After a rollback the client re-simulates the rewound frames and
    applies the authoritative orders of those *old* frames, so the file
    ends up with an old frame's record *after* a newer frame's record.
    The legacy reader applies a record only when
    ``int(time) == world.time``, and the world clock only moves forward:
    an out-of-order record blocks the reader forever.

This probe checks both on the user's file.
"""
from __future__ import annotations

import os
import sys

REPLAY = os.path.join("user", "replays", "_base", "replay386_1794618056.txt")
VIRTUAL_TIME_INTERVAL = 300


def main():
    if not os.path.isfile(REPLAY):
        print("replay not found")
        return
    raw = open(REPLAY, encoding="utf-8").read()
    lines = raw.split("\n")
    header = 10
    body = [l.rstrip("\r") for l in lines[header:]]

    print("=" * 72)
    print("DEFECT A: a record spans several physical lines")
    print("=" * 72)
    print("The writer stores:  <time> <player> <the whole order blob>")
    print("The blob contains newlines, so it spans several physical lines.")
    print()
    records = []   # (start_line_number, time, player, [physical lines])
    current = None
    for i, line in enumerate(body):
        if not line:
            continue
        parts = line.split(" ", 2)
        if len(parts) == 3:
            try:
                t = int(parts[0])
                p = int(parts[1])
            except ValueError:
                # A continuation line of the record above.
                if current is not None:
                    current[3].append(line)
                continue
            current = (header + i + 1, t, p, [line])
            records.append(current)
        else:
            if current is not None:
                current[3].append(line)
    for start, t, p, phys in records:
        if len(phys) > 1:
            print("record at line %d (time=%d player=%d) spans %d physical lines:"
                  % (start, t, p, len(phys)))
            for x in phys:
                print("     %r" % x)
            print()
    multi = [r for r in records if len(r[3]) > 1]
    print("records that span several lines: %d / %d" % (len(multi), len(records)))
    print("=> the reader does ``int(line.split(' ', 2)[0])`` on the SECOND")
    print("   physical line of each of those records -> ValueError.")

    print()
    print("=" * 72)
    print("DEFECT B: the records are not time-ordered")
    print("=" * 72)
    prev = None
    for start, t, p, phys in records:
        flag = ""
        if prev is not None and t < prev:
            flag = "   <== OUT OF ORDER (the previous record was time=%d)" % prev
        print("  line %-3d time=%-8d player=%d%s" % (start, t, p, flag))
        prev = t
    times = [r[1] for r in records]
    print()
    print("times in file order:", times)
    print("monotonic:", times == sorted(times))
    if times != sorted(times):
        for i in range(1, len(times)):
            if times[i] < times[i - 1]:
                print("   record #%d has time=%d, but the record before it had"
                      " time=%d" % (i, times[i], times[i - 1]))
                print("   => the reader is stuck: it waits for a time that has")
                print("      already passed, and the world clock only moves forward.")

    print()
    print("=" * 72)
    print("THE TWO DEFECTS COMBINE")
    print("=" * 72)
    print("The reader applies a record only when int(time) == world.time.")
    print("world.time advances by %d ms per frame." % VIRTUAL_TIME_INTERVAL)
    print()
    world_time = 0
    i = 0
    applied = 0
    while i < len(records):
        start, t, p, phys = records[i]
        if t == world_time:
            applied += 1
            i += 1
        elif t < world_time:
            print("STUCK at the record of line %d (time=%d): the world clock is"
                  % (start, t))
            print("already at %d." % world_time)
            break
        else:
            world_time = t
    print("records applied before stopping: %d / %d" % (applied, len(records)))
    print("records that never get applied: %d" % (len(records) - applied))


if __name__ == "__main__":
    main()
