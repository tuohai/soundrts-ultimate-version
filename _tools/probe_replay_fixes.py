# -*- coding: utf-8 -*-
"""Probe: the replay writer and the replay reader.

Covers the three replay defects:

1. the writer used to write a *multi-line* order string as one physical
   line, which put a raw newline in the replay file and produced
   continuation lines the reader could not parse (``ValueError: invalid
   literal for int() with base 10: 'order'``);
2. the writer used to write ``world.time``, which goes *backwards* when a
   rollback rewinds the world — the replay's timestamps were then not
   monotonic;
3. the reader used to wait for an *exact* time match, so it stalled on the
   first record it could not apply.
"""
from __future__ import annotations

import os
import sys
import warnings

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

_saved = sys.argv
sys.argv = [_saved[0] if _saved else "pytest"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts.worldclient import ReplayClient, Coordinator
sys.argv = _saved


class FakeSession:
    """The bits of the game session the reader/writer needs."""

    def __init__(self, lines=None):
        self._lines = list(lines or [])
        self.record_replay = False
        self.written = []

    def replay_read(self):
        if not self._lines:
            return ""
        return self._lines.pop(0)

    def replay_read_line(self):
        if not self._lines:
            return None
        return self._lines.pop(0)

    def replay_write(self, s):
        self.written.append(s)


class FakePlayer:
    def __init__(self, world):
        self.world = world


class FakeWorld:
    def __init__(self):
        self.time = 0
        self.players = [FakePlayer(self), FakePlayer(self)]


class FakeClient(ReplayClient):
    """A ReplayClient that records what it applies instead of playing it."""

    def __init__(self, session, world):
        self.game_session = session
        self.player = FakePlayer(world)
        self.applied = []

    def queue_command(self, player, s):
        self.applied.append((player, s))


class FakeCoordinator(Coordinator):
    """A Coordinator that only exercises the replay recorder."""

    def __init__(self, session, world):
        self.game_session = session
        self.world = world
        self._fake_clients = []
        self.rollback_session = None
        self._replay_written = set()
        self._frame = 0

    @property
    def clients(self):
        return self._fake_clients

    def _rollback_current_frame(self):
        return self._frame


def main():
    failures = []

    print("=== defect 2: the writer must not write a multi-line order ===")
    session = FakeSession()
    session.record_replay = True
    world = FakeWorld()
    coord = FakeCoordinator(session, world)
    player = world.players[0]
    coord._fake_clients = [type("C", (), {"login": "p0", "player": player})()]
    coord._record_rollback_replay("p0", "control 127-226\norder 0 0 default 7")
    print("  lines written:")
    for line in session.written:
        print("    %r" % line)
    if len(session.written) != 2:
        failures.append("expected 2 lines, got %d" % len(session.written))
    for line in session.written:
        if "\n" in line:
            failures.append("a written line contains a newline: %r" % line)
        if len(line.split(" ", 2)) != 3:
            failures.append("a written line is not <time> <player> <order>: %r" % line)

    print()
    print("=== defect 3: the writer's timestamps must be monotonic ===")
    session = FakeSession()
    session.record_replay = True
    coord = FakeCoordinator(session, world)
    coord._fake_clients = [type("C", (), {"login": "p0", "player": player})()]
    # Simulate a rollback: the frame goes back, then forward again.
    for frame in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9):
        coord._frame = frame
        coord._record_rollback_replay("p0", "order 0 0 default %d" % frame)
    # Now rewind: the frames 5..9 are simulated again.
    for frame in (5, 6, 7, 8, 9):
        coord._frame = frame
        coord._record_rollback_replay("p0", "order 0 0 default %d" % frame)
    times = [int(line.split(" ", 1)[0]) for line in session.written]
    print("  timestamps: %s" % times)
    if times != sorted(times):
        failures.append("the timestamps are not monotonic: %s" % times)
    # The re-simulated frames must not be written twice.
    if len(times) != len(set(times)):
        failures.append("a frame was written twice: %s" % times)

    print()
    print("=== defect 3 (reader): an out-of-order replay must be played ===")
    # The real replay of the user's match: 89700 comes before 80700.
    lines = [
        "89700 0 control 127-226",
        "order 0 0 default 7",
        "",
        "80700 1 control 260-359",
        "order 0 0 default 7",
        "order 0 0 default 7",
        "",
        "81000 1 order 0 0 default 7",
        "",
        "207000 0 control 187-188",
        "order 0 0 default 10",
        "",
    ]
    session = FakeSession(lines)
    client = FakeClient(session, world)
    world.time = 90000
    client._dispatch_orders()
    print("  applied at t=90000: %s"
          % [(s) for (_p, s) in client.applied])
    if not client.applied:
        failures.append("nothing was applied")
    for _p, s in client.applied:
        if not s.startswith(("control", "order")):
            failures.append("a continuation line was applied: %r" % s)

    world.time = 300000
    client._dispatch_orders()
    print("  applied in total: %d orders" % len(client.applied))
    if len(client.applied) < 4:
        failures.append(
            "expected the remaining records to be applied, got %d"
            % len(client.applied)
        )

    print()
    print("=== the reader must not stall on a non-multiple-of-300 time ===")
    lines = [
        "1234 0 order 0 0 default 1",
        "600 0 order 0 0 default 2",
        "900 0 order 0 0 default 3",
    ]
    session = FakeSession(lines)
    client = FakeClient(session, world)
    world.time = 3000
    client._dispatch_orders()
    print("  applied: %s" % [s for (_p, s) in client.applied])
    if len(client.applied) != 3:
        failures.append(
            "expected 3 orders to be applied, got %d" % len(client.applied)
        )

    print()
    print("=== the reader must survive a malformed line ===")
    lines = [
        "not a record at all",
        "600",
        "",
        "900 0 order 0 0 default 3",
    ]
    session = FakeSession(lines)
    client = FakeClient(session, world)
    world.time = 3000
    client._dispatch_orders()
    print("  applied: %s" % [s for (_p, s) in client.applied])
    if len(client.applied) != 1:
        failures.append(
            "expected 1 order to be applied, got %d" % len(client.applied)
        )

    print()
    if failures:
        print("FAILURES:")
        for f in failures:
            print("  - %s" % f)
        sys.exit(1)
    print("ALL OK")


if __name__ == "__main__":
    main()
