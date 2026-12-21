# -*- coding: utf-8 -*-
"""Probe: the desync is now *announced* and ends the match.

Before the fix, an unrecoverable desync was a counter nobody read: the
client kept playing with a provably wrong world, and the player was never
told.

This probe drives the real interface code path: it builds a real
``GameInterface``-like object with the real ``check_unrecoverable_desync``
method, and a coordinator whose session reports an unrecoverable desync.
"""
from __future__ import annotations

import logging
import os
import sys
import types
import warnings

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

_saved = sys.argv
sys.argv = [_saved[0] if _saved else "pytest"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts.clientgame.game_interface_base import GameInterface
sys.argv = _saved

logging.disable(logging.WARNING)


class FakeStats:
    rollbacks = 3
    max_rollback_depth = 70
    unrecoverable_desyncs = 1


class FakeSession:
    unrecoverable_desync = True
    stats = FakeStats()


class FakeServer:
    def __init__(self, desync):
        self.rollback_session = FakeSession()
        if not desync:
            self.rollback_session.unrecoverable_desync = False
        self.written = []
        self.interface = None

    def has_unrecoverable_desync(self):
        return self.rollback_session.unrecoverable_desync

    def unrecoverable_desync_stats(self):
        return self.rollback_session.stats

    def write_line(self, s):
        self.written.append(s)


def make_interface(server):
    # Build a bare object with the real method bound, so the real code path
    # is exercised without a full pygame interface.
    iface = GameInterface.__new__(GameInterface)
    iface.server = server
    iface._desync_announced = False
    iface.end_loop = False
    iface.forced_quit = False
    return iface


def main():
    spoken = []
    import soundrts.clientgame.game_interface_base as gib

    class FakeVoice:
        @staticmethod
        def confirmation(msg):
            spoken.append(msg)

        @staticmethod
        def info(msg):
            spoken.append(msg)

        @staticmethod
        def discard_pending():
            pass

    original_voice = gib.voice
    gib.voice = FakeVoice
    try:
        print("=== case 1: no desync ===")
        server = FakeServer(desync=False)
        iface = make_interface(server)
        result = iface.check_unrecoverable_desync()
        print("  detected: %s" % result)
        print("  end_loop: %s | forced_quit: %s" % (iface.end_loop, iface.forced_quit))
        print("  spoken: %s" % spoken)
        assert result is False
        assert iface.end_loop is False

        print()
        print("=== case 2: unrecoverable desync ===")
        spoken.clear()
        server = FakeServer(desync=True)
        iface = make_interface(server)
        result = iface.check_unrecoverable_desync()
        print("  detected: %s" % result)
        print("  end_loop: %s | forced_quit: %s" % (iface.end_loop, iface.forced_quit))
        print("  quit sent to the server: %s" % server.written)
        print("  spoken: %s" % spoken)
        assert result is True
        assert iface.end_loop is True
        assert iface.forced_quit is True
        assert "quit" in server.written
        assert spoken, "the player was told nothing!"

        print()
        print("=== case 3: the announcement happens only once ===")
        spoken.clear()
        server = FakeServer(desync=True)
        iface = make_interface(server)
        iface.check_unrecoverable_desync()
        iface.check_unrecoverable_desync()
        iface.check_unrecoverable_desync()
        print("  times spoken: %d (expected 1)" % len(spoken))
        assert len(spoken) == 1
        print()
        print("ALL OK")
    finally:
        gib.voice = original_voice


if __name__ == "__main__":
    main()
