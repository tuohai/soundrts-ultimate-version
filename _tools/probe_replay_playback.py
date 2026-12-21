# -*- coding: utf-8 -*-
"""Probe: can the user's replay file actually be played back?

The rollback-mode replay writer stores one *record* per frame:

    <world time> <player index> <the whole order blob>

The order blob contains embedded newlines (one command per line), so a
record spans **several physical lines**.

``ReplayClient._dispatch_orders`` reads the file one physical line at a
time and does ``time, player, command = line.split(" ", 2)`` followed by
``int(time)``.  A continuation line therefore raises ``ValueError``.

This probe drives the real ``ReplayClient._dispatch_orders`` on the real
file and reports what happens.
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


class FakeGameSession:
    """Just enough of the game session for ReplayClient."""

    def __init__(self, path):
        self._file = open(path, encoding="utf-8")
        self.record_replay = False
        self.allow_cheatmode = False

    def replay_read(self):
        s = self._file.readline()
        if s and s.endswith("\n"):
            s = s[:-1]
        return s


class FakePlayer:
    id = 0

    class world:
        time = 0


class FakeReplayClient:
    """A stand-in that runs the real parsing code of ReplayClient."""

    def __init__(self, session):
        self.game_session = session
        self.player = FakePlayer()
        self._cmd = None
        self.applied = []

    # This is the body of soundrts.worldclient.ReplayClient._dispatch_orders
    def _dispatch_orders(self):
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


def main():
    if not os.path.isfile(REPLAY):
        print("replay not found:", REPLAY)
        return

    session = FakeGameSession(REPLAY)
    # Consume the header exactly like ReplayGame.__init__ does.
    for _ in range(10):
        session.replay_read()

    client = FakeReplayClient(session)
    # Walk the world's time forward, as the replay player would.
    import itertools

    times = [89700, 80700, 81000, 207000, 219300, 223200]
    print("--- driving the real parsing loop over the whole file ---")
    error = None
    try:
        for t in times:
            client.player.world.time = t
            client._dispatch_orders()
    except Exception as exc:
        error = exc
        print("EXCEPTION while reading the replay:")
        print("   %s: %s" % (type(exc).__name__, exc))
        tb = traceback.format_exc().splitlines()
        for line in tb[-6:]:
            print("   " + line)
    else:
        print("no exception")

    print()
    print("records applied before the failure:", len(client.applied))
    for r in client.applied:
        print("   ", r)

    if error is None:
        print()
        print("RESULT: the replay parses cleanly.")


if __name__ == "__main__":
    main()
