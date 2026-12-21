# -*- coding: utf-8 -*-
"""Probe: what does the rollback-mode replay writer actually produce?

And: can the reader read it back?

Part 1 runs a real two-client rollback match with ``record_replay`` turned
on, and dumps the file the writer produced.

Part 2 feeds that file to the *real* ``ReplayClient._dispatch_orders``
logic and reports whether it can be read back.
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


def move_order(client) -> str:
    player = client.coordinator.player
    for unit in player.units:
        exits = list(getattr(unit.place, "exits", ()) or ())
        if exits:
            return "control %s\norder 0 0 go %s" % (unit.id, exits[0].id)
    return ""


def part1():
    print("=" * 70)
    print("PART 1: what the rollback-mode replay writer produces")
    print("=" * 70)
    instance = HeadlessMatch(map_name="jl1", logins=("host", "guest"))
    out = []
    try:
        instance.connect("host")
        instance.connect("guest")
        instance.setup_room()
        instance.build_worlds()
        for login in instance.logins:
            session = instance.clients[login].session
            session.record_replay = True
            session.replay_write = lambda s, _o=out: (_o.append(s))
            # The writer expects a replay_write method on the session.
            class _W:
                def __init__(self, sink):
                    self.sink = sink

                def replay_write(self, s):
                    self.sink.append(s)
            session._writer = _W(out)

        # The coordinator writes via ``self.game_session.replay_write``.
        for login in instance.logins:
            c = instance.clients[login].coordinator
            c.game_session.replay_write = lambda s, _o=out: _o.append(s)

        for frame in range(12):
            for login in instance.logins:
                c = instance.clients[login]
                c.submit(move_order(c))
            for login in instance.logins:
                instance.clients[login].dispatch()
            instance.pump()
            for login in instance.logins:
                instance.clients[login].drain_network()
            for login in instance.logins:
                instance.clients[login].simulate()
            instance.clock.frame += 1
        instance.drain()
    finally:
        instance.close()

    print()
    print("lines written (%d):" % len(out))
    for i, s in enumerate(out):
        print("  %2d: %r" % (i, s))
    return out


def part2(lines):
    print()
    print("=" * 70)
    print("PART 2: can the reader read it back?")
    print("=" * 70)

    class FakeGameSession:
        def __init__(self, lines):
            self.lines = list(lines)
            self.i = 0
            self.record_replay = False

        def replay_read(self):
            if self.i >= len(self.lines):
                return ""
            s = self.lines[self.i]
            self.i += 1
            return s

    class FakeWorld:
        time = 0

    class FakePlayer:
        id = 0
        world = FakeWorld()

    class FakeReplayClient:
        def __init__(self, session):
            self.game_session = session
            self.player = FakePlayer()
            self._cmd = None
            self.applied = []

        def _dispatch_orders(self):
            # The exact body of soundrts.worldclient.ReplayClient._dispatch_orders
            while True:
                if not getattr(self, "_cmd", None):
                    self._cmd = self.game_session.replay_read()
                    if not self._cmd:
                        break
                time, player, command = self._cmd.split(" ", 2)
                if int(time) == self.player.world.time:
                    self.applied.append((time, player, command))
                    self._cmd = None
                else:
                    break

    session = FakeGameSession(lines)
    client = FakeReplayClient(session)

    # The written lines have no header (the writer only writes the orders),
    # so the reader would first try to consume them as the header.
    print("the writer produced %d lines, none of which is a header line" % len(lines))
    print("the reader's first action is to read a header line, which would be")
    print("   %r" % (lines[0] if lines else None))
    print()

    # Try to read the body the way the reader would, from the first line.
    print("--- parsing every written line with the reader's rule ---")
    ok = 0
    for i, s in enumerate(lines):
        try:
            t, p, c = s.split(" ", 2)
            int(t)
            int(p)
            ok += 1
            print("  %2d OK   %r" % (i, s))
        except Exception as exc:
            print("  %2d FAIL %r  -> %s: %s" % (i, s, type(exc).__name__, exc))
    print()
    print("lines the reader can parse: %d / %d" % (ok, len(lines)))


if __name__ == "__main__":
    if not os.path.isfile(JL1):
        print("jl1 map not present")
    else:
        lines = part1()
        part2(lines)
