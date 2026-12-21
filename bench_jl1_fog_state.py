#!/usr/bin/env python3
"""jl1：AI 迷雾状态演化 —— 解释 explore 兵为什么不去人类老家(place 6)。

关键问题：
  - place 6（人类出生格）何时进入 strictly_observed / strictly_observed_before？
  - `_pick_unknown_squares` 返回什么？（do_auto_explore 的第二选择源）
  - explore 兵每轮的出发顺序与目标选择。

用法:
  python bench_jl1_fog_state.py --seeds 42,45 --minutes 20
"""

from __future__ import annotations

import argparse
import logging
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

    out(f"SEED {seed}   (AI @9, HUMAN @6)")
    out(f"{'time':>9} {'obs_before':<28} {'unknown_starts':<16} {'pick_unknown(10)':<40} explore@")
    next_log = 0
    last_explorer = None
    while world.time < limit_ms:
        world.update()
        if world.time >= next_log:
            next_log += 60000
            obs_before = sorted(
                getattr(s, "id", "?")
                for s in getattr(comp, "strictly_observed_before_squares", ())
            )
            unk = [getattr(s, "id", "?") for s in comp.unknown_starting_squares]
            # emulate _pick_unknown_squares
            pu = None
            for u in comp.units:
                if u.orders and u.orders[0].keyword == "auto_explore":
                    pu = getattr(u.place, "id", "?")
                    break
            # call the real helper
            picked = None
            for u in comp.units:
                if u.orders and u.orders[0].keyword == "auto_explore":
                    try:
                        picked = [
                            getattr(s, "id", "?")
                            for s in u._pick_unknown_squares(max_n=10)
                        ]
                    except Exception as e:
                        picked = f"err {e}"
                    break
            out(
                f"{_fmt(world.time):>9} {str(obs_before):<28} {str(unk):<16} "
                f"{str(picked):<40} {pu}"
            )
        if human.has_been_defeated:
            break
    out("")


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--map", type=Path, default=DEFAULT_MAP)
    p.add_argument("--ai", default="intermediate")
    p.add_argument("--seeds", default="42,45")
    p.add_argument("--minutes", type=float, default=20.0)
    p.add_argument("--out", type=Path, default=_HERE / "bench_jl1_fog_state_log.txt")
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
    print(f"[fog] 写入 {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
