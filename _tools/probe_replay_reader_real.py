# -*- coding: utf-8 -*-
"""Probe: replay the user's file through the REAL reader logic.

This drives ``soundrts.worldclient.ReplayClient._dispatch_orders`` — the
exact code, copied verbatim — against the user's actual replay file, with
a world clock that advances the way the real one does (300 ms per frame).

It reports, for the whole file:

* which records were applied;
* where the reader stopped and why;
* whether the records that come *after* the stall are ever applied.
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
    from soundrts.lib.resource import res
sys.argv = _saved

logging.disable(logging.WARNING)

REPLAY = os.path.join("user", "replays", "_base", "replay386_1794618056.txt")
VIRTUAL_TIME_INTERVAL = 300


class Session:
    """The bits of the game session the reader needs."""

    def __init__(self, path):
        self._file = open(path, encoding="utf-8")
        self.record_replay = False

    def replay_read(self):
        s = self._file.readline()
        if s and s.endswith("\n"):
            s = s[:-1]
        return s


class World:
    def __init__(self):
        self.time = 0
        self.players = [type("P", (), {"id": i})() for i in range(2)]


class Reader:
    """A verbatim copy of soundrts.worldclient.ReplayClient._dispatch_orders."""

    def __init__(self, session, world):
        self.game_session = session
        self.player = type("PL", (), {"world": world})()
        self._cmd = None
        self.applied = []
        self.error = None
        self.eof = False

    def _dispatch_orders(self):
        while True:
            if not getattr(self, "_cmd", None):
                self._cmd = self.game_session.replay_read()
                if not self._cmd:
                    self.eof = True
                    break
            time, player, command = self._cmd.split(" ", 2)
            if int(time) == self.player.world.time:
                self.applied.append((int(time), int(player), command))
                self._cmd = None
            else:
                break


def main():
    if not os.path.isfile(REPLAY):
        print("replay not found")
        return

    session = Session(REPLAY)
    # Consume the header, exactly like ReplayGame.__init__ does.
    header = [session.replay_read() for _ in range(10)]
    print("header consumed:")
    for i, h in enumerate(header):
        print("  %2d: %r" % (i, h))
    print()

    world = World()
    reader = Reader(session, world)

    print("--- the reader, driven frame by frame over the whole match ---")
    error = None
    frames = 0
    while frames < 3000:
        try:
            reader._dispatch_orders()
        except Exception as exc:
            error = exc
            break
        if reader.eof and not reader._cmd:
            break
        world.time += VIRTUAL_TIME_INTERVAL
        frames += 1
        if world.time > 400000:
            break

    print("frames simulated:", frames, " world time:", world.time)
    print("records applied :", len(reader.applied))
    for r in reader.applied:
        print("   time=%-8s player=%s order=%r" % r)
    print()
    if error is not None:
        print("THE READER CRASHED:")
        print("   %s: %s" % (type(error).__name__, error))
        for line in traceback.format_exc().splitlines()[-5:]:
            print("   " + line)
        print()
        print("This exception escapes ``_dispatch_orders`` -> ``get_orders()``")
        print("-> ``_ask_for_update()`` -> the clientgame main loop, which")
        print("catches it with ``exception('error in clientgame loop')``.")
        print("=> the replay is aborted at this point.")
    else:
        print("no crash")

    print()
    print("--- how many physical lines are left unread? ---")
    remaining = []
    while True:
        s = session.replay_read()
        if not s and not remaining:
            break
        if s == "":
            break
        remaining.append(s)
    print("lines left in the file: %d" % len(remaining))
    for s in remaining:
        print("   %r" % s)


if __name__ == "__main__":
    main()
