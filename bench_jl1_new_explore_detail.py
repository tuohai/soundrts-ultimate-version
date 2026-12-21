#!/usr/bin/env python3
"""当前工作区：AI 探索路径 + 视野距离诊断。

回答三个问题：
 1. AI 的 explore 兵访问了哪些格（place id + 坐标 + 名称）
 2. 人类的 peasant 在哪（坐标 + 格）
 3. explore 兵距离人类 peasant 多远？当前 sight_range 是否够？

可选 --sight-bump N：把所有单位的 sight_range 临时改成 N（模拟 1.3.8.1 的 8.5）
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
import warnings
from pathlib import Path

_HERE = Path(__file__).resolve().parent
MAP = _HERE / "res" / "multi" / "jl1.txt"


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


def _build(seed):
    from soundrts.definitions import rules
    from soundrts.lib.nofloat import PRECISION
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient

    res.load_rules_and_ai()
    world = World([], seed)
    world._parse_map(MAP.read_text(encoding="utf-8"))
    world.square_width = int(world.square_width * PRECISION)
    world._build_map()
    human = DirectClient("idle_human", None)
    human.faction = rules.factions[0]
    human.alliance = "1"
    human.interface = _StubInterface()
    ai = DummyClient("intermediate")
    ai.faction = rules.factions[0]
    ai.alliance = "2"
    world.populate_map([human, ai], random_starts=False)
    return world


def _fmt(ms):
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--minutes", type=float, default=20.0)
    p.add_argument("--sight-bump", type=float, default=None)
    args = p.parse_args(argv)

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
            from soundrts.definitions import rules
            from soundrts.lib.nofloat import PRECISION
            from soundrts.worldplayercomputer import Computer

            if args.sight_bump is not None:
                for name in rules.classnames():
                    try:
                        cls = rules.unit_class(name)
                    except Exception:
                        continue
                    if getattr(cls, "sight_range", 0):
                        cls.sight_range = int(args.sight_bump * PRECISION)

            world = _build(args.seed)
            hp = next(pl for pl in world.players if not isinstance(pl, Computer))
            comp = next(pl for pl in world.players if isinstance(pl, Computer))

            print(f"=== seed={args.seed} sight_bump={args.sight_bump} ===")
            print("square_width =", world.square_width)
            print("world.starting_squares =", world.starting_squares)
            for u in hp.units:
                print(
                    f"  human {u.type_name}#{u.id} x={u.x} y={u.y} "
                    f"place={u.place.id}/{u.place.name} sight={u.sight_range}"
                )
            for u in comp.units:
                print(
                    f"  ai    {u.type_name}#{u.id} x={u.x} y={u.y} "
                    f"place={u.place.id}/{u.place.name} sight={u.sight_range}"
                )
            print("  grid:", {k: v.id for k, v in world.grid.items() if isinstance(k, str)})

            first = None
            last_place = None
            path = []
            next_log = 0
            limit = int(args.minutes * 60 * 1000)
            while world.time < limit:
                world.update()
                if first is None:
                    for o in comp.perception:
                        if getattr(o, "player", None) is hp:
                            first = world.time
                            break
                for u in comp.units:
                    if u.orders and u.orders[0].keyword == "auto_explore":
                        pid = getattr(u.place, "id", None)
                        if pid != last_place:
                            path.append((world.time, pid, u.x, u.y))
                            last_place = pid
                        break
                if world.time >= next_log:
                    next_log += 30000
                    obs = sorted(s.id for s in comp.observed_squares)
                    print(
                        f"  t={_fmt(world.time):>8} obs={obs} "
                        f"ai_peasant="
                        f"{[(u.x, u.y, u.place.id) for u in comp.units if u.type_name == 'peasant']}"
                    )
                if first is not None:
                    break
            print(f"  >>> 首次发现: {_fmt(first)}")
            print("  explore 路径:", ", ".join(f"{_fmt(t)}@p{p}({x},{y})" for t, p, x, y in path))
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
