#!/usr/bin/env python3
"""aoe2: 用 list 子类记录 orders 的每一次 pop，找出谁移除了 gather order。"""
from __future__ import annotations

import logging
import os
import sys
import traceback
import warnings
from pathlib import Path

_HERE = Path(__file__).resolve().parent
MAP = _HERE / "mods" / "aoe2" / "multi" / "jl3.txt"


def _silence_logs():
    logging.getLogger().setLevel(logging.CRITICAL)
    for name in ("warning", "info", "debug", "error"):
        setattr(logging, name, lambda *a, **k: None)
    try:
        from soundrts.lib import log as _log

        for name in ("warning", "info", "debug", "error"):
            setattr(_log, name, lambda *a, **k: None)
    except Exception:
        pass


class _StubInterface:
    def queue_srv_event(self, *args, **kwargs):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


class _TrackedList(list):
    def pop(self, *a):
        print(f"  >>> orders.pop({a})")
        traceback.print_stack(limit=12)
        return list.pop(self, *a)

    def remove(self, *a):
        print(f"  >>> orders.remove")
        traceback.print_stack(limit=12)
        return list.remove(self, *a)

    def clear(self):
        print("  >>> orders.clear()")
        traceback.print_stack(limit=12)
        return list.clear(self)


def main():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    os.chdir(_HERE)
    saved = sys.argv[:]
    sys.argv = [sys.argv[0]]
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            _silence_logs()
            from soundrts import config

            config.debug_mode = 0
            config.mods = "aoe2"
            from soundrts.lib.nofloat import PRECISION
            from soundrts.lib.resource import res as _res
            from soundrts.world import World
            from soundrts.worldclient import DirectClient

            _res.set_mods("aoe2")
            _res.load_rules_and_ai()
            from soundrts.definitions import rules
            from soundrts.worldunit.worldworker import Worker

            world = World(
                [
                    ("players", ["no_enemy_player_left"], ["victory"]),
                    ("players", ["no_building_left"], ["defeat"]),
                    ("computers", ["no_unit_left"], ["defeat"]),
                ],
                42,
            )
            world._parse_map(MAP.read_text(encoding="utf-8"))
            world.square_width = int(world.square_width * PRECISION)
            world._build_map()
            human = DirectClient("idle_human", None)
            human.faction = "franks"
            human.alliance = "1"
            human.interface = _StubInterface()
            world.populate_map([human], random_starts=False, equivalents=True)
            p = world.players[0]

            workers = [u for u in p.units if isinstance(u, Worker)]
            w = workers[0]
            farm_cls = rules.unit_class("farm")
            farm = farm_cls(p, w.place, w.x, w.y)
            p.units.append(farm)
            w.orders = _TrackedList()
            w.take_order(["gather", farm.id])
            for i in range(8):
                print(f"tick {i} orders={len(w.orders)}")
                world.update()
                print(
                    f"  after orders={len(w.orders)} "
                    f"cargo={getattr(w,'cargo',None)} "
                    f"food={p.resources[2]/1000:.2f}"
                )
    finally:
        sys.argv = saved


if __name__ == "__main__":
    main()
