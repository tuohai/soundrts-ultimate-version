# -*- coding: utf-8 -*-
"""Probe: does the user's replay file parse?

The file is ``user/replays/_base/replay386_1794618056.txt``.

The replay format is one record per physical line::

    <world time> <player index> <order>

``ReplayClient._dispatch_orders`` reads the file line by line and does::

    time, player, command = self._cmd.split(" ", 2)
    if int(time) == self.player.world.time:

This probe replays the *exact* parsing code on the file and reports every
line that does not fit the format.
"""
from __future__ import annotations

import os
import sys

REPLAY = os.path.join("user", "replays", "_base", "replay386_1794618056.txt")


def main():
    if not os.path.isfile(REPLAY):
        print("replay not found:", REPLAY)
        return
    with open(REPLAY, encoding="utf-8") as f:
        raw = f.read()
    lines = raw.split("\n")

    # The header is consumed by ReplayGame.__init__ (10 reads for a
    # multiplayer game: type, name, version, mods, compat, map digest,
    # players, alliances, factions, seed).
    header = 10
    body = lines[header:]

    print("total physical lines:", len(lines))
    print("header lines consumed:", header)
    print()
    print("--- parsing the body the way ReplayClient._dispatch_orders does ---")
    ok = 0
    bad = []
    for i, line in enumerate(body):
        stripped = line.rstrip("\r")
        if stripped == "":
            bad.append((i + header + 1, repr(stripped), "empty line"))
            continue
        try:
            t, player, command = stripped.split(" ", 2)
            int(t)
            int(player)
            ok += 1
        except Exception as exc:
            bad.append((i + header + 1, repr(stripped), "%s: %s" % (type(exc).__name__, exc)))
    print("lines that fit the format :", ok)
    print("lines that do NOT fit     :", len(bad))
    for lineno, content, why in bad:
        print("   line %-3d %-45s  %s" % (lineno, content, why))

    print()
    print("--- how many logical orders does the file contain? ---")
    # Count the "<time> <player> <order>" records.
    records = []
    for line in body:
        stripped = line.rstrip("\r")
        parts = stripped.split(" ", 2)
        if len(parts) == 3:
            try:
                int(parts[0])
                int(parts[1])
            except ValueError:
                continue
            records.append(parts)
    print("records:", len(records))
    for r in records:
        print("   time=%s player=%s order=%r" % (r[0], r[1], r[2]))

    print()
    print("--- the continuation lines belong to the record above them ---")
    print("In rollback mode the writer stores the WHOLE order blob of a")
    print("frame, and the blob contains embedded newlines, so one logical")
    print("record spans several physical lines:")
    for i, line in enumerate(body):
        s = line.rstrip("\r")
        if s and not s[0].isdigit():
            print("   continuation line %d: %r" % (header + i + 1, s))


if __name__ == "__main__":
    main()
