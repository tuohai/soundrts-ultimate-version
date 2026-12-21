# -*- coding: utf-8 -*-
"""End-to-end: a client that falls too far behind must be told.

Simulates the real production scenario: the client pauses (F10) for longer
than the rollback history window (64 frames = 19.2 s), the server confirms
an input for a frame that has been trimmed from the history, and the
client's session flags an unrecoverable desync.

The probe then checks that:
1. the session flags the desync;
2. the coordinator exposes it;
3. the interface announces it and ends the match.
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
    from soundrts.net.rollback import RollbackManager
    from soundrts.worldclient import Coordinator
sys.argv = _saved


def main():
    failures = []

    # -- 1. the session flags the desync ---------------------------------
    print("=== the session flags the unrecoverable desync ===")

    class FakeWorld:
        def __init__(self):
            self.time = 0
            self.restores = 0

        def update(self):
            self.time += 300

    world = FakeWorld()
    manager = RollbackManager(
        local_player="me",
        players=["me", "you"],
        world=world,
        step=world.update,
        apply_inputs=lambda inputs: None,
        capture=lambda: {"time": world.time},
        restore=lambda snap: None,
        history_size=64,
    )
    # Simulate 100 frames.
    for _ in range(100):
        manager.advance()
    print("  frames simulated: %d" % manager.stats.frames_simulated)
    print("  unrecoverable_desync: %s" % manager.unrecoverable_desync)
    if manager.unrecoverable_desync:
        failures.append("the desync was flagged too early")

    # The server confirms an input for frame 0, which is long gone from the
    # 64-frame history window.
    manager.confirm_input(0, "you", "order 0 0 default 7")
    print("  after the late confirmation:")
    print("    unrecoverable_desync: %s" % manager.unrecoverable_desync)
    print("    unrecoverable_desyncs: %d"
          % manager.stats.unrecoverable_desyncs)
    if not manager.unrecoverable_desync:
        failures.append("the desync was not flagged")
    if manager.stats.unrecoverable_desyncs != 1:
        failures.append(
            "the desync was not counted: %d"
            % manager.stats.unrecoverable_desyncs
        )

    # -- 2. the coordinator exposes it -----------------------------------
    print()
    print("=== the coordinator exposes it ===")
    coord = Coordinator.__new__(Coordinator)
    coord.rollback_session = manager
    print("  has_unrecoverable_desync: %s"
          % coord.has_unrecoverable_desync())
    if not coord.has_unrecoverable_desync():
        failures.append("the coordinator did not expose the desync")
    stats = coord.unrecoverable_desync_stats()
    print("  stats: rollbacks=%d max_depth=%d desyncs=%d"
          % (stats.rollbacks, stats.max_rollback_depth,
             stats.unrecoverable_desyncs))

    # -- 3. the interface announces it and ends the match ----------------
    print()
    print("=== the interface announces it and ends the match ===")
    from soundrts.clientgame.game_interface_base import GameInterface
    import soundrts.clientgame.game_interface_base as gib

    spoken = []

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

    class FakeServer:
        def __init__(self):
            self.written = []

        def has_unrecoverable_desync(self):
            return coord.has_unrecoverable_desync()

        def unrecoverable_desync_stats(self):
            return coord.unrecoverable_desync_stats()

        def write_line(self, s):
            self.written.append(s)

    original_voice = gib.voice
    gib.voice = FakeVoice
    try:
        server = FakeServer()
        iface = GameInterface.__new__(GameInterface)
        iface.server = server
        iface._desync_announced = False
        iface.end_loop = False
        iface.forced_quit = False
        detected = iface.check_unrecoverable_desync()
        print("  detected: %s" % detected)
        print("  end_loop: %s | forced_quit: %s"
              % (iface.end_loop, iface.forced_quit))
        print("  quit sent: %s" % server.written)
        print("  spoken: %s" % spoken)
        if not detected:
            failures.append("the interface did not detect the desync")
        if not iface.end_loop:
            failures.append("the match was not ended")
        if "quit" not in server.written:
            failures.append("the server was not told to quit")
        if not spoken:
            failures.append("the player was told nothing")
    finally:
        gib.voice = original_voice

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
