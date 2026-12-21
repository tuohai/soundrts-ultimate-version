# -*- coding: utf-8 -*-
"""Probe: the snapshot captures ``None`` for lazily-initialised counters.

``snapshot._WORLD_SCALARS`` lists counters that the world initialises
*lazily*, on first use, as **instance** attributes:

    world_game.py:283   if not hasattr(self, '_last_full_terrain_update'):
                            self._last_full_terrain_update = 0

``snapshot._capture_scalars`` falls back to the *class* attribute when the
name is not in ``world.__dict__``::

    value = getattr(type(world), name, None)
    if isinstance(value, (int, float, bool, str, bytes, type(None))):
        data[name] = value

``None`` passes that isinstance check (``type(None)`` is in the tuple!), so
the snapshot records ``None`` for a counter that does not exist yet, and
the restore writes it into ``world.__dict__``::

    world.__dict__[name] = value

After the restore, ``hasattr(self, '_last_full_terrain_update')`` is True
(the value is None, but it *exists*), so the lazy initialisation is
skipped and ``self.time - None`` raises ``TypeError``.

This probe demonstrates the capture/restore round-trip on its own.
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
    from soundrts.net.snapshot import (
        _WORLD_SCALARS,
        capture_snapshot,
        restore_snapshot,
    )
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


def main():
    if not os.path.isfile(JL1):
        print("jl1 map not present")
        return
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

    print("=== the lazily-initialised counters ===")
    lazy = []
    for name in _WORLD_SCALARS:
        in_dict = name in world.__dict__
        class_value = getattr(type(world), name, "<<no class attribute>>")
        if not in_dict:
            lazy.append((name, class_value))
    print("counters NOT in world.__dict__ (i.e. lazily initialised):")
    for name, cv in lazy:
        captured = None
        snap = capture_snapshot(world)
        captured = snap.scalars.get(name, "<<not captured>>")
        flag = "  <-- captured as None!" if captured is None else ""
        print("   %-32s class attr=%-28r captured=%r%s"
              % (name, cv, captured, flag))

    print()
    print("=== the damage ===")
    snap = capture_snapshot(world)
    print("before the restore, world.__dict__ has:",
          "_last_full_terrain_update" in world.__dict__)
    restore_snapshot(world, snap)
    print("after  the restore, world.__dict__ has:",
          "_last_full_terrain_update" in world.__dict__)
    print("   value:", world.__dict__.get("_last_full_terrain_update"))
    print()
    print("=== the crash ===")
    try:
        world.update()
        print("world.update() worked")
    except Exception as exc:
        print("world.update() raised %s: %s" % (type(exc).__name__, exc))


if __name__ == "__main__":
    main()
