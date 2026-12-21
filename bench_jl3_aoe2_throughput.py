#!/usr/bin/env python3
"""aoe2 / jl3: 采集吞吐对比 —— AI 工人 vs 手动工人（同一张图）。"""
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


def _fmt(ms):
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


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
            clients = [human]
            for i, f in enumerate(["chinese", "mongols"]):
                c = DummyClient("intermediate")
                c.faction = f
                c.alliance = str(i + 2)
                clients.append(c)
            world.populate_map(clients, random_starts=False, equivalents=True)
            p = world.players[0]

            # 手动工人：只派一个去最近的果园
            workers = [u for u in p.units if isinstance(u, Worker)]
            print("human workers:", [(w.type_name, w.place.id) for w in workers])
            w = workers[0]
            orchards = [
                o
                for o in w.place.objects
                if getattr(o, "type_name", None) == "orchard"
            ]
            print("orchards on worker square:", orchards)
            if orchards:
                w.take_order(["gather", orchards[0].id])
                print("manual gather ->", orchards[0].id)

            f0 = p.resources[2]
            last = 0
            for i in range(600):
                world.update()
                if world.time - last >= 60000:
                    last = world.time
                    o = getattr(w, "orders", None) or ()
                    cur = (
                        f"{getattr(o[0],'keyword',None)}:"
                        f"{getattr(getattr(o[0],'target',None),'type_name',None)}"
                        if o else "idle"
                    )
                    print(
                        f"  t={_fmt(world.time)} manual food={(p.resources[2]-f0)/1000:.1f} "
                        f"cur={cur} cargo={getattr(w,'cargo',None)}"
                    )
    finally:
        sys.argv = saved


if __name__ == "__main__":
    main()
