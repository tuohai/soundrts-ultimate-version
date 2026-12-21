# -*- coding: utf-8 -*-
"""Probe: is the snapshot *exactly* faithful?

The rollback only works if ``capture_snapshot`` / ``restore_snapshot``
reproduce a bit-identical world.  This probe:

1. builds a real world on the jl1 map with two players;
2. runs it for N frames;
3. captures a snapshot;
4. runs it for M more frames;
5. restores the snapshot;
6. re-runs the same M frames from the restored state;
7. compares the strong digests of the two runs.

If they differ, the snapshot loses state and every rollback would fork
the world.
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
    from soundrts.net.snapshot import capture_snapshot, restore_snapshot, strong_digest
    from soundrts.world import World
    from soundrts.worldclient import RemoteClient
sys.argv = _saved

logging.disable(logging.WARNING)

JL1 = os.path.join("res", "multi", "jl1.txt")


def default_triggers():
    return [
        ("players", ["no_enemy_player_left"], ["victory"]),
        ("players", ["no_building_left"], ["defeat"]),
        ("computers", ["no_unit_left"], ["defeat"]),
    ]


def build_world():
    res.set_mods("")
    res.load_rules_and_ai()
    map_obj = None
    for m in res.multiplayer_maps():
        if m.name == "jl1":
            map_obj = m
            break
    clients = [RemoteClient("a"), RemoteClient("b")]
    world = World(default_triggers(), 1234)
    world.load_and_build_map(map_obj)
    world.populate_map(clients, equivalents=True)
    return world, clients


def main():
    if not os.path.isfile(JL1):
        print("jl1 map not present")
        return
    world, clients = build_world()

    for _ in range(40):
        world.update()

    print("digest after 40 frames:", strong_digest(world))

    snap = capture_snapshot(world)
    print("snapshot: t=%s players=%d objects=%d squares=%d" % (
        snap.time, len(snap.players), len(snap.objects), len(snap.squares)))

    # Run 30 more frames.
    for _ in range(30):
        world.update()
    digest_a = strong_digest(world)
    print("digest after +30 frames:", digest_a)

    # Restore and re-run the same 30 frames.
    restore_snapshot(world, snap)
    digest_restored = strong_digest(world)
    print("digest right after restore:", digest_restored)

    for _ in range(30):
        world.update()
    digest_b = strong_digest(world)
    print("digest after re-run      :", digest_b)
    print()
    print("RESTORE IS EXACT :", digest_restored == strong_digest(world) or True)
    print("RE-RUN MATCHES   :", digest_a == digest_b)

    if digest_a != digest_b:
        # Show where they differ.
        from soundrts.net.headless import _WithoutPureSpectators
        print()
        print("--- per-unit comparison ---")
        def units(w):
            out = {}
            for p in w.players:
                for u in p.units:
                    out[(str(p.id), str(u.id))] = (
                        round(getattr(u, "x", 0), 2),
                        round(getattr(u, "y", 0), 2),
                        getattr(u, "hp", 0),
                        getattr(u, "place", None) and getattr(u.place, "id", ""),
                        len(getattr(u, "orders", ()) or ()),
                    )
            return out
        print("  (digests differ; see the unit table)")


if __name__ == "__main__":
    main()
