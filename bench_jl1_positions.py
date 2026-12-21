#!/usr/bin/env python3
"""jl1 最终探针：人类 peasant 的真实位置 vs AI explore 兵的位置。

回答：
  1. 挂机玩家的 peasant 到底待在哪（place + 坐标）？
  2. AI 的 explore 兵每个时刻在哪？
  3. 两者第一次「同格/进入视野」的时刻，与 AI 首次发现人类的时刻是否一致？
  4. AI 探访 place 6（人类出生格）的时刻 —— 为何没看到？

用法:
  python bench_jl1_positions.py --seeds 42,45 --minutes 20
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


def _run_one(map_path, ai_type, seed, limit_ms, out):
    from soundrts.worldplayercomputer import Computer

    world = _build_world(map_path, ai_type, seed)
    human = next(p for p in world.players if not isinstance(p, Computer))
    comp = next(p for p in world.players if isinstance(p, Computer))
    for _ in range(5):
        world.update()

    first_seen = None
    seen_pairs = set()
    hp_log = []
    last_hp = None
    explore_log = []
    last_ex = None
    visit6 = None
    place_ids = {s.id: s for s in world.squares}

    while world.time < limit_ms:
        world.update()
        # human peasant world position
        hp = None
        for u in human.units:
            if u.type_name == "peasant":
                hp = u
                break
        if hp is not None:
            key = (
                getattr(hp.place, "id", None),
                getattr(hp, "x", None),
                getattr(hp, "y", None),
            )
            if key != last_hp:
                last_hp = key
                hp_log.append((world.time, key))
        # AI explorer
        ex = None
        for u in comp.units:
            if u.orders and u.orders[0].keyword == "auto_explore":
                ex = u
                break
        if ex is not None:
            key = (getattr(ex.place, "id", None), getattr(ex, "x", None), getattr(ex, "y", None))
            if key != last_ex:
                last_ex = key
                explore_log.append((world.time, key, ex.id))
                if getattr(ex.place, "id", None) == 6 and visit6 is None:
                    visit6 = world.time
        else:
            last_ex = None
        # first perception
        if first_seen is None:
            for o in comp.perception:
                if o.player is human:
                    first_seen = world.time
                    for a in comp.units:
                        seen_pairs.add(
                            (a.id, getattr(a, "x", 0), getattr(a, "y", 0))
                        )
                    break
        if human.has_been_defeated:
            break

    out(f"SEED {seed}")
    out(f"  首次发现人类: {_fmt(first_seen)}")
    out(f"  explore 兵第一次到达人类出生格 place6: {_fmt(visit6)}")
    out("  人类 peasant 的位置轨迹:")
    for t, k in hp_log:
        out(f"    {_fmt(t):>9}: place={k[0]} pos=({k[1]},{k[2]})")
    out("  AI explore 兵位置轨迹:")
    for t, k, uid in explore_log:
        out(f"    {_fmt(t):>9}: u{uid} place={k[0]} pos=({k[1]},{k[2]})")
    out("")


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--map", type=Path, default=DEFAULT_MAP)
    p.add_argument("--ai", default="intermediate")
    p.add_argument("--seeds", default="42,45")
    p.add_argument("--minutes", type=float, default=20.0)
    p.add_argument("--out", type=Path, default=_HERE / "bench_jl1_positions_log.txt")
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
    print(f"[positions] 写入 {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
