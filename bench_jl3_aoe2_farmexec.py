#!/usr/bin/env python3
"""aoe2: 逐 tick 打印 gather order 的 target / flags。"""
from __future__ import annotations

import logging
import os
import sys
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
            from soundrts.worldorders.gathering import GatherOrder
            from soundrts.worldunit.worldworker import Worker

            orig_exec = GatherOrder.execute

            def ex(self):
                r = orig_exec(self)
                print(
                    f"    exec mode={getattr(self,'mode',None)} "
                    f"target={getattr(self,'target',None)} "
                    f"complete={self.is_complete} impossible={self.is_impossible} "
                    f"cargo={getattr(self.unit,'cargo',None)}"
                )
                return r

            GatherOrder.execute = ex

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
            w.take_order(["gather", farm.id])
            for i in range(10):
                print(f"tick {i} t={world.time}")
                world.update()
                o = getattr(w, "orders", None) or ()
                print(
                    f"  orders={len(o)} "
                    + (
                        f"mode={getattr(o[0],'mode',None)} "
                        f"target={getattr(o[0],'target',None)} "
                        f"complete={getattr(o[0],'is_complete',None)} "
                        f"impossible={getattr(o[0],'is_impossible',None)}"
                        if o else ""
                    )
                    + f" cargo={getattr(w,'cargo',None)}"
                )
    finally:
        sys.argv = saved


if __name__ == "__main__":
    main()
