#!/usr/bin/env python3
"""jl1 决定性探针：AI「第一次看见人类」的确切观察者与几何原因。

严格不消耗 RNG（不调用 unknown_starting_squares / random.sample），
保证与 bench_jl1_idle_defeat.py 的随机流一致。

记录：
  - 第一次感知到人类单位的时刻、观察者（AI 单位 id/类型/位置/所在格）
  - 被观察的人类单位（类型/位置/所在格）
  - 两者距离、sight_range
  - AI 各兵种的位置随时间变化
  - explore 兵到达过的格子

用法:
  python bench_jl1_sight_probe.py --seeds 42,45,46,48 --minutes 20
"""

from __future__ import annotations

import argparse
import logging
import math
import os
import sys
import warnings
from pathlib import Path

_HERE = Path(__file__).resolve().parent
DEFAULT_MAP = _HERE / "res" / "multi" / "jl1.txt"


def _silence_logs() -> None:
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


def _build_world(map_path: Path, ai_type: str, seed: int):
    from soundrts.definitions import rules
    from soundrts.lib.nofloat import PRECISION
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient

    res.load_rules_and_ai()
    text = map_path.read_text(encoding="utf-8")
    triggers = [
        ("players", ["no_enemy_player_left"], ["victory"]),
        ("players", ["no_building_left"], ["defeat"]),
        ("computers", ["no_unit_left"], ["defeat"]),
    ]
    world = World(triggers, seed)
    world._parse_map(text)
    world.square_width = int(world.square_width * PRECISION)
    world._build_map()

    human = DirectClient("idle_human", None)
    human.faction = rules.factions[0]
    human.alliance = "1"
    human.interface = _StubInterface()
    ai = DummyClient(ai_type)
    ai.faction = rules.factions[0]
    ai.alliance = "2"
    world.populate_map([human, ai], random_starts=False)
    return world


def _fmt(ms):
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


def _who(o):
    return (
        f"{o.type_name}#{getattr(o, 'id', '?')} "
        f"@place={getattr(getattr(o, 'place', None), 'id', None)} "
        f"pos=({getattr(o, 'x', '?')},{getattr(o, 'y', '?')}) "
        f"sight={getattr(o, 'sight_range', '?')}"
    )


def _run_one(map_path, ai_type, seed, limit_ms, out):
    from soundrts.worldplayercomputer import Computer
    from soundrts.worldunit import Soldier

    world = _build_world(map_path, ai_type, seed)
    human = next(p for p in world.players if not isinstance(p, Computer))
    comp = next(p for p in world.players if isinstance(p, Computer))
    for _ in range(5):
        world.update()

    first = None
    observer = None
    target = None
    dist = None
    explore_squares = []
    last_explore_place = None
    soldier_log = []
    next_log = 0

    while world.time < limit_ms:
        world.update()
        if first is None:
            for o in comp.perception:
                if o.player is human:
                    first = world.time
                    target = o
                    # find nearest AI unit that could see it
                    best = None
                    bestd = None
                    for a in comp.units:
                        d = math.hypot(
                            getattr(a, "x", 0) - getattr(o, "x", 0),
                            getattr(a, "y", 0) - getattr(o, "y", 0),
                        )
                        if bestd is None or d < bestd:
                            bestd = d
                            best = a
                    observer = best
                    dist = bestd
                    break
        # explorer places
        for u in comp.units:
            if u.orders and u.orders[0].keyword == "auto_explore":
                pid = getattr(u.place, "id", None)
                if pid != last_explore_place:
                    last_explore_place = pid
                    explore_squares.append((world.time, pid))
                break
        if world.time >= next_log:
            next_log += 120000
            soldiers = [
                f"{u.type_name}#{u.id}@p{getattr(u.place, 'id', None)}"
                f"({getattr(u, 'x', '?')},{getattr(u, 'y', '?')})"
                for u in comp.units
                if isinstance(u, Soldier)
            ]
            soldier_log.append((world.time, list(soldiers)))
        if human.has_been_defeated:
            break

    out(f"SEED {seed}")
    out(f"  首次发现人类: {_fmt(first)}")
    if target is not None:
        out(f"    目标: {_who(target)}")
        out(f"    最近AI单位: {_who(observer)}  距离={dist}")
    out("  AI 士兵位置采样:")
    for t, s in soldier_log:
        out(f"    {_fmt(t):>9}: {s}")
    out("  explore 兵到达的格 (time, place):")
    # compress consecutive duplicates
    compact = []
    for t, p in explore_squares:
        if compact and compact[-1][1] == p:
            compact[-1] = (compact[-1][0], p, t)
        else:
            compact.append((t, p, t))
    out("    " + ", ".join(f"{_fmt(a)}-{_fmt(c)}@p{b}" for a, b, c in compact))
    out("")


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--map", type=Path, default=DEFAULT_MAP)
    p.add_argument("--ai", default="intermediate")
    p.add_argument("--seeds", default="42,45,46,48")
    p.add_argument("--minutes", type=float, default=20.0)
    p.add_argument("--out", type=Path, default=_HERE / "bench_jl1_sight_probe_log.txt")
    args = p.parse_args(argv)

    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    os.chdir(_HERE)

    seeds = [int(x) for x in args.seeds.split(",") if x.strip()]
    limit = int(args.minutes * 60 * 1000)
    saved = sys.argv[:]
    sys.argv = [sys.argv[0]]
    chunks = []
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            _silence_logs()
            from soundrts import config

            config.debug_mode = 0
            config.mods = ""
            for seed in seeds:
                _run_one(args.map, args.ai, seed, limit, chunks.append)
    finally:
        sys.argv = saved

    text = "\n".join(chunks) + "\n"
    args.out.write_text(text, encoding="utf-8")
    print(text)
    print(f"[sight-probe] 写入 {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
