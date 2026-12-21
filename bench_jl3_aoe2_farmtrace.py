#!/usr/bin/env python3
"""aoe2: 逐 tick 追踪农场采集 order 生命周期。"""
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
            print("worker:", w.type_name, "place", w.place.id, "x,y", w.x, w.y,
                  "radius", w.radius, "inside", w.is_inside)
            farm_cls = rules.unit_class("farm")
            farm = farm_cls(p, w.place, w.x, w.y)
            p.units.append(farm)
            print("farm x,y", farm.x, farm.y, "radius", farm.radius,
                  "storable", getattr(farm, "storable_resource_types", None))
            tc = [u for u in p.units if getattr(u, "type_name", "") == "town_center"]
            print("tc:", tc, "storable",
                  getattr(tc[0], "storable_resource_types", None) if tc else None)
            print("nearest_warehouse(resource3):",
                  p.nearest_warehouse(w.place, "resource3"))
            print("nearest_warehouse(resource1):",
                  p.nearest_warehouse(w.place, "resource1"))
            w.take_order(["gather", farm.id])
            for i in range(40):
                world.update()
                o = getattr(w, "orders", None) or ()
                if o:
                    od = o[0]
                    print(
                        f"  t={world.time} kw={od.keyword} mode={getattr(od,'mode',None)} "
                        f"cargo={getattr(w,'cargo',None)} "
                        f"accum={getattr(od,'_cont_accum',None)} "
                        f"last_t={getattr(od,'_cont_last_t',None)} "
                        f"farm_qty={farm.resource_qty} food={p.resources[2]}"
                    )
                else:
                    print(
                        f"  t={world.time} no-orders cargo={getattr(w,'cargo',None)} "
                        f"farm_qty={farm.resource_qty} food={p.resources[2]}"
                    )
    finally:
        sys.argv = saved


if __name__ == "__main__":
    main()
