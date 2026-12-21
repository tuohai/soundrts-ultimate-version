# -*- coding: utf-8 -*-
"""Play the user's real rollback replay through the *fixed* reader.

The replay is ``user/replays/_base/replay386_1794618056.txt``: a 2-client
match in which one player paused the game (F10) during the final attack on
the enemy base.

Before the fix, playing this replay died with::

    ValueError: invalid literal for int() with base 10: 'order'

on the continuation line, and even after that was worked around, the
reader stalled on the record whose timestamp went backwards (89700 then
80700 — a 30-frame rollback).

This probe plays the file with the real ``ReplayClient`` and checks that
every record is dispatched, in chronological order, and that the
continuation lines are not mistaken for records.
"""
from __future__ import annotations

import os
import sys
import warnings

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

REPLAY = os.path.join(
    "user", "replays", "_base", "replay386_1794618056.txt"
)

_saved = sys.argv
sys.argv = [_saved[0] if _saved else "pytest"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts.worldclient import ReplayClient
sys.argv = _saved


class Session:
    def __init__(self, path):
        self._file = open(path, encoding="utf-8")
        self.record_replay = False

    def replay_read(self):
        s = self._file.readline()
        if s and s.endswith("\n"):
            s = s[:-1]
        return s

    def replay_read_line(self):
        s = self._file.readline()
        if s == "":
            return None
        if s.endswith("\n"):
            s = s[:-1]
        return s


class Player:
    def __init__(self, world):
        self.world = world


class World:
    def __init__(self):
        self.time = 0
        self.players = [Player(self), Player(self)]


class Client(ReplayClient):
    def __init__(self, session, world):
        self.game_session = session
        self.player = Player(world)
        self.applied = []

    def queue_command(self, player, s):
        self.applied.append((player, s))


def main():
    if not os.path.isfile(REPLAY):
        print("replay not found:", REPLAY)
        return 1
    session = Session(REPLAY)
    # Consume the header, exactly like ReplayGame.__init__ does.
    for _ in range(10):
        session.replay_read_line()

    world = World()
    client = Client(session, world)

    print("=== the replay is read with the fixed reader ===")
    client._dispatch_orders()
    print("  records read: %d" % len(client._pending_records))
    print("  pending times: %s"
          % [r[0] for r in client._pending_records])

    failures = []

    # The file has 6 records + 5 continuation lines.  The continuation
    # lines are reconstructed as records of the same (time, player), so
    # 11 records are recovered.
    if len(client._pending_records) != 11:
        failures.append(
            "expected 11 records, got %d" % len(client._pending_records)
        )

    # The pending records must be sorted by time.
    times = [r[0] for r in client._pending_records]
    if times != sorted(times):
        failures.append("the pending records are not sorted: %s" % times)

    # The continuation lines must NOT be records.
    for _t, _p, command in client._pending_records:
        if not command.startswith(("control", "order", "quit")):
            failures.append("a continuation line became a record: %r" % command)

    # Walk the world forward and check that every record is dispatched.
    print()
    print("=== the world advances, and the records are dispatched ===")
    total = 0
    for t in range(0, 240000, 300):
        world.time = t
        before = len(client.applied)
        client._dispatch_orders()
        now = len(client.applied)
        if now != before:
            print("  t=%-7d applied %d order(s): %s"
                  % (t, now - before,
                     [s for (_p, s) in client.applied[before:now]]))
            total += now - before
    print()
    print("  total orders dispatched: %d" % total)
    if total != 11:
        failures.append("expected 11 orders to be dispatched, got %d" % total)

    # Nothing must be left pending at the end.
    if client._pending_records:
        failures.append(
            "%d records were never dispatched" % len(client._pending_records)
        )

    print()
    if failures:
        print("FAILURES:")
        for f in failures:
            print("  - %s" % f)
        return 1
    print("ALL OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
