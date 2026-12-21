#!/usr/bin/env python3
"""两版本 jl1「首次发现人类」探针（1.3.8.1 vs 当前工作区）。

同一套探针逻辑，两套构建代码：
  --version old   → 1.3.8.1 (soundrts1.3.8.1项目)
  --version new   → 当前工作区

只读观察，不消耗 RNG（不调用 unknown_starting_squares / unknown_squares 等
会做 random.sample 的 property），以免污染随机流。

记录：
  - 首次发现人类单位的时刻
  - explore 兵走过的格子序列（压缩连续重复）
  - AI 士兵每 60s 的位置采样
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
OLD_ROOT = Path(r"C:\Users\Administrator\Desktop\soundrts1.3.8.1项目\soundrts-1.3.8.1")
OLD_MAP = OLD_ROOT / "res" / "multi" / "jl1.txt"
NEW_MAP = _HERE / "res" / "multi" / "jl1.txt"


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


def _build_old(ai_type, seed):
    from soundrts.definitions import rules
    from soundrts.mapfile import Map
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient

    triggers = [
        ("players", ["no_enemy_player_left"], ["victory"]),
        ("players", ["no_building_left"], ["defeat"]),
        ("computers", ["no_unit_left"], ["defeat"]),
    ]
    world = World(triggers, seed)
    world.load_and_build_map(Map(str(OLD_MAP)))
    human = DirectClient("idle_human", None)
    human.faction = rules.factions[0]
    human.alliance = "1"
    human.interface = _StubInterface()
    ai = DummyClient(ai_type)
    ai.faction = rules.factions[0]
    ai.alliance = "2"
    world.populate_map([human, ai], random_starts=False)
    return world


def _build_new(ai_type, seed):
    from soundrts.definitions import rules
    from soundrts.lib.nofloat import PRECISION
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient

    res.load_rules_and_ai()
    text = NEW_MAP.read_text(encoding="utf-8")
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
    if ms is None:
        return "-"
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


def _run_one(version, ai_type, seed, limit_ms, out):
    from soundrts.worldplayercomputer import Computer
    from soundrts.worldunit import Soldier

    builder = _build_old if version == "old" else _build_new
    world = builder(ai_type, seed)
    human = next(p for p in world.players if not isinstance(p, Computer))
    comp = next(p for p in world.players if isinstance(p, Computer))
    for _ in range(5):
        world.update()

    first = None
    observer_info = None
    explore_path = []
    last_place = None
    next_log = 0
    soldier_log = []

    while world.time < limit_ms:
        world.update()
        if first is None:
            for o in comp.perception:
                if getattr(o, "player", None) is human:
                    first = world.time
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
                    observer_info = (
                        getattr(o, "type_name", "?"),
                        getattr(best, "type_name", "?"),
                        getattr(best, "id", "?"),
                        getattr(getattr(best, "place", None), "id", None),
                        round(bestd, 1) if bestd is not None else None,
                    )
                    break
        for u in comp.units:
            if u.orders and u.orders[0].keyword == "auto_explore":
                pid = getattr(u.place, "id", None)
                if pid != last_place:
                    explore_path.append((world.time, pid))
                    last_place = pid
                break
        if world.time >= next_log:
            next_log += 60000
            soldiers = [
                f"{u.type_name}@p{getattr(u.place, 'id', None)}"
                for u in comp.units
                if isinstance(u, Soldier)
            ]
            soldier_log.append((world.time, len(soldiers), soldiers))
        if human.has_been_defeated:
            break

    out(f"SEED {seed}")
    out(f"  首次发现: {_fmt(first)}   目标/观察者={observer_info}")
    out("  explore 路径: " + ", ".join(f"{_fmt(t)}@p{p}" for t, p in explore_path))
    out("  士兵采样:")
    for t, n, s in soldier_log:
        out(f"    {_fmt(t):>9}: n={n} {s}")
    out("")


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--version", choices=["old", "new"], default="new")
    p.add_argument("--ai", default="intermediate")
    p.add_argument("--seeds", default="42,43,44,45,46,47,48,49,50,51")
    p.add_argument("--minutes", type=float, default=20.0)
    p.add_argument("--out", type=Path, default=None)
    args = p.parse_args(argv)

    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    if args.version == "old":
        os.chdir(OLD_ROOT)
        sys.path.insert(0, str(OLD_ROOT))
        if args.ai == "intermediate":
            args.ai = "aggressive"
    else:
        os.chdir(_HERE)

    out_path = args.out or (_HERE / f"bench_jl1_discovery_{args.version}.txt")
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
            try:
                config.mods = ""
            except Exception:
                pass
            for seed in seeds:
                _run_one(args.version, args.ai, seed, limit, chunks.append)
    finally:
        sys.argv = saved

    text = "\n".join(chunks) + "\n"
    out_path.write_text(text, encoding="utf-8")
    print(text)
    print(f"[discovery-{args.version}] 写入 {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
