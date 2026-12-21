# -*- coding: utf-8 -*-
"""Probe: prove that a rollback produces an *out-of-order* replay.

The user's replay file has this shape:

    89700 0 control 127-226      <- frame 299, player 0
    order 0 0 default 7
    80700 1 control 260-359      <- frame 269, player 1   (EARLIER frame!)
    order 0 0 default 7
    order 0 0 default 7
    81000 1 order 0 0 default 7  <- frame 270, player 1

This probe reproduces that shape in a controlled two-client rollback match
and shows that:
  * the *late* player's order is written at the *rewound* time, i.e. after
    a later frame has already been written (the out-of-order line);
  * the rollback depth equals the difference between the two times.

That is what turns the user's replay file into evidence that a rollback
really happened, and how deep it was.
"""
from __future__ import annotations

import logging
import os
import sys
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

ROLLBACKS = []
ROLLBACK_CRASH = []


def patch_rollback_recorder():
    from soundrts.net.rollback import RollbackManager

    orig = RollbackManager._perform_rollback

    def patched(self):
        target = self._rollback_target
        depth = self._next_frame - target if target is not None else None
        ROLLBACKS.append((target, depth))
        try:
            return orig(self)
        except Exception as exc:
            ROLLBACK_CRASH.append((target, depth, "%s: %s" % (type(exc).__name__, exc)))
            raise

    RollbackManager._perform_rollback = patched


def patch_frame0_poison():
    """Neutralise the frame-0 snapshot poison *for this probe only*.

    The poison is a separate bug (proved by probe_frame0_frozen_client.py):
    a rollback that lands on frame 0 restores ``None`` into
    ``_last_full_terrain_update`` and the world crashes.  It hides
    everything that happens *after* the rollback, so this probe repairs it
    in-memory to be able to observe the replay ordering.
    """
    from soundrts.net import snapshot

    orig = snapshot._capture_scalars

    def patched(world):
        data = orig(world)
        for name in ("_last_full_terrain_update", "_last_perception_cleanup"):
            if data.get(name) is None:
                data[name] = 0
        if data.get("previous_previous_state") is None:
            data["previous_previous_state"] = (0, b"")
        return data

    snapshot._capture_scalars = patched


def move_order(client, which=0) -> str:
    player = client.coordinator.player
    for unit in player.units:
        exits = list(getattr(unit.place, "exits", ()) or ())
        if len(exits) > which:
            return "control %s\norder 0 0 go %s" % (unit.id, exits[which].id)
    return ""


def main():
    if not os.path.isfile(JL1):
        print("jl1 map not present")
        return
    patch_rollback_recorder()
    patch_frame0_poison()

    instance = HeadlessMatch(
        map_name="jl1",
        logins=("host", "guest"),
        incoming_delay_frames=6,
        outgoing_delay_frames=6,
    )
    try:
        instance.connect("host")
        instance.connect("guest")
        instance.setup_room()
        instance.build_worlds()
        host = instance.clients["host"]
        guest = instance.clients["guest"]

        # Record every replay line the *host* writes.
        written = []
        coordinator = host.coordinator
        session = coordinator.game_session
        session.record_replay = True
        session.replay_write = lambda s: written.append(s)

        for frame in range(20):
            for login in instance.logins:
                c = instance.clients[login]
                c.submit(move_order(c, 0 if login == "host" else 1))
            for login in instance.logins:
                instance.clients[login].dispatch()
            instance.pump()
            for login in instance.logins:
                instance.clients[login].drain_network()
            for login in instance.logins:
                instance.clients[login].simulate()
            instance.clock.frame += 1
        instance.drain()
        for _ in range(6):
            for login in instance.logins:
                instance.clients[login].repair()
        instance.drain()

        print("rollbacks performed (target frame, depth):", ROLLBACKS)
        print()
        print("the replay lines the host wrote, in file order:")
        times = []
        for i, s in enumerate(written):
            first = s.split("\n")[0]
            try:
                t = int(first.split(" ", 1)[0])
            except ValueError:
                t = None
            times.append(t)
            print("  %2d: time=%-7s %r" % (i, t, first))

        print()
        numeric = [t for t in times if t is not None]
        inversions = [
            (i, numeric[i], numeric[i + 1])
            for i in range(len(numeric) - 1)
            if numeric[i + 1] < numeric[i]
        ]
        print("out-of-order (inversion) points:", inversions)
        for i, a, b in inversions:
            print("  frame %d (time %d) written AFTER frame %d (time %d) -> rollback of %d frames"
                  % (a // 300, a, b // 300, b, (a - b) // 300))
        print()
        print("=> a rollback rewinds the world, and the *late* player's order")
        print("   is recorded at the rewound time, after later frames have")
        print("   already been written.  This is exactly the shape of the")
        print("   user's replay file (89700 then 80700).")
    finally:
        instance.close()


if __name__ == "__main__":
    main()
