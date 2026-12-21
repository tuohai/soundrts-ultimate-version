#!/usr/bin/env python3
"""aoe2: 农场采集机制最小验证（无 AI 干扰）。"""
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
            from soundrts.worldclient import DirectClient, DummyClient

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
            print("workers:", [(w.type_name, w.place.id) for w in workers])
            w = workers[0]
            place = w.place
            farm_cls = rules.unit_class("farm")
            farm = farm_cls(p, place, place.x, place.y)
            p.units.append(farm)
            print("farm:", farm, "place:", farm.place.id)
            print(
                "perm:", w.can_gather_deposit, w.can_gather_building,
                "mode:", getattr(w, "gather_mode", None),
            )
            print("can_gather_target:", w._can_gather_target(farm))
            print("terrain_ok:", Worker._gather_terrain_ok_for_unit(w, farm))
            print("near_enough:", w._near_enough(farm))
            print("rate:", w.get_gather_rate("resource3", farm))
            print("farm qty:", farm.resource_qty, "max:", farm.resource_volume_max)

            f0 = p.resources[2]
            w.take_order(["gather", farm.id])
            for i in range(120):
                world.update()
                if i % 20 == 0:
                    o = getattr(w, "orders", None) or ()
                    print(
                        f"  t={world.time} mode={getattr(o[0],'mode',None) if o else None} "
                        f"farm_qty={farm.resource_qty} cargo={getattr(w,'cargo',None)} "
                        f"food={p.resources[2]/1000:.1f}"
                    )
            print(f"food {f0/1000:.1f} -> {p.resources[2]/1000:.1f}")
            print(f"farm qty {175} -> {farm.resource_qty}")
    finally:
        sys.argv = saved


if __name__ == "__main__":
    main()
