# -*- coding: utf-8 -*-
"""Probe: a rollback to frame 0 permanently breaks the world.

The snapshot of frame 0 is taken when the rollback session is created,
which happens *before* the first ``world.update()``.  At that moment the
lazily-initialised counters do not exist yet, so the snapshot records
``None`` for them (see probe_snapshot_none.py).

Restoring that snapshot writes ``None`` into ``world.__dict__``, which
makes the lazy initialisation skip, and the next ``world.update()``
raises ``TypeError``.

This probe shows:
1. which snapshot in the history is poisoned;
2. that a rollback to that frame breaks the world for good;
3. that a rollback to a *later* frame is fine.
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
    from soundrts.lib.resource import res
    from soundrts.net.snapshot import capture_snapshot, restore_snapshot
    from soundrts.world import World
    from soundrts.worldclient import RemoteClient
sys.argv = _saved

logging.disable(logging.WARNING)

JL1 = os.path.join("res", "multi", "jl1.txt")
LAZY = (
    "_last_full_terrain_update",
    "_last_perception_cleanup",
    "previous_previous_state",
)


def default_triggers():
    return [
        ("players", ["no_enemy_player_left"], ["victory"]),
        ("players", ["no_building_left"], ["defeat"]),
        ("computers", ["no_unit_left"], ["defeat"]),
    ]


def build():
    res.set_mods("")
    res.load_rules_and_ai()
    map_obj = None
    for m in res.multiplayer_maps():
        if m.name == "jl1":
            map_obj = m
    clients = [RemoteClient("a"), RemoteClient("b")]
    world = World(default_triggers(), 1234)
    world.load_and_build_map(map_obj)
    world.populate_map(clients, equivalents=True)
    return world


def main():
    if not os.path.isfile(JL1):
        print("jl1 map not present")
        return

    print("=== 1. which snapshot is poisoned? ===")
    world = build()
    snaps = []
    # The session takes the frame-0 snapshot BEFORE the first update.
    snaps.append((0, capture_snapshot(world)))
    for i in range(5):
        world.update()
        snaps.append((i + 1, capture_snapshot(world)))

    for frame, snap in snaps:
        poisoned = [n for n in LAZY if snap.scalars.get(n, 0) is None]
        print("  snapshot of frame %d: poisoned counters = %s" % (frame, poisoned or "none"))

    print()
    print("=== 2. restoring the frame-0 snapshot breaks the world ===")
    world = build()
    snap0 = snaps[0][1]
    restore_snapshot(world, snap0)
    print("  world.__dict__['_last_full_terrain_update'] =",
          repr(world.__dict__.get("_last_full_terrain_update")))
    try:
        world.update()
        print("  first update after the restore: OK")
    except Exception as exc:
        print("  first update after the restore: %s: %s" % (type(exc).__name__, exc))
    try:
        world.update()
        print("  second update: OK")
    except Exception as exc:
        print("  second update: %s: %s" % (type(exc).__name__, exc))
        print("  => the world is BROKEN FOR GOOD: every frame raises.")

    print()
    print("=== 3. restoring a later snapshot is fine ===")
    world = build()
    for _ in range(3):
        world.update()
    snap3 = capture_snapshot(world)
    restore_snapshot(world, snap3)
    print("  world.__dict__['_last_full_terrain_update'] =",
          repr(world.__dict__.get("_last_full_terrain_update")))
    try:
        world.update()
        print("  update after the restore: OK")
    except Exception as exc:
        print("  update after the restore: %s: %s" % (type(exc).__name__, exc))


if __name__ == "__main__":
    main()
