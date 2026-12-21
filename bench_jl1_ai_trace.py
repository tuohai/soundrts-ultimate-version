#!/usr/bin/env python3
"""jl1 中级 AI 插桩：定位「为什么有时 10 分钟打过来、有时 17 分钟还没动静」。

对每个 seed 无头跑一局，每 30 游戏秒打印一次：
  - 当前 ai.txt 计划行号 + 行内容
  - 该行里每个 get token 的当前拥有数 / 目标数（=卡点）
  - 资源、人口、时代、兵种统计、敌方可见单位
  - 计划行切换事件（哪一行在什么时候被放弃）

用法:
  python bench_jl1_ai_trace.py --seeds 42,46,48 --minutes 20
  python bench_jl1_ai_trace.py --seeds 48 --minutes 20 --every 60
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
import time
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


def _fmt_ms(ms):
    if ms is None:
        return "-"
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


def _plan_line(comp):
    plan = getattr(comp, "_plan", None) or []
    nb = getattr(comp, "_line_nb", 0)
    if 0 <= nb < len(plan):
        return nb, plan[nb]
    return nb, "?"


def _token_progress(comp, line: str) -> str:
    """For a `get` line, report each token: have/need (+missing)."""
    words = line.split()
    if not words or words[0] != "get":
        return ""
    from soundrts.ai_brain import parse_get_pairs

    parts = []
    for n, w in parse_get_pairs(words[1:]):
        try:
            have = comp.nb(w)
        except Exception:
            have = -1
        fut = 0
        try:
            fut = comp.future_nb(w)
        except Exception:
            pass
        mark = "OK" if have >= n else f"need{n - have - fut}"
        parts.append(f"{w}:{have}/{n}(+{fut}){mark}")
    return "  ".join(parts)


def _army_summary(comp) -> str:
    from soundrts.worldunit import Soldier

    counts = {}
    menace = 0
    for u in comp.units:
        if isinstance(u, Soldier) and getattr(u, "speed", 0) > 0:
            counts[u.type_name] = counts.get(u.type_name, 0) + 1
            menace += getattr(u, "menace", 0) or 0
    workers = sum(1 for u in comp.units if getattr(u, "type_name", "") == "peasant")
    buildings = [
        u.type_name
        for u in comp.units
        if getattr(u, "is_a_building", False)
        and u.type_name not in ("house",)
    ]
    return (
        f"w={workers} soldiers={counts} menace={menace} "
        f"bldg={buildings}"
    )


def _run_one(map_path, ai_type, seed, game_limit_ms, every_s, out):
    from soundrts.worldplayercomputer import Computer

    world = _build_world(map_path, ai_type, seed)
    human = next(p for p in world.players if not isinstance(p, Computer))
    comp = next(p for p in world.players if isinstance(p, Computer))

    for _ in range(5):
        world.update()

    last_line = getattr(comp, "_line_nb", 0)
    next_log = 0
    events = []
    while world.time < game_limit_ms:
        world.update()
        line_nb, line = _plan_line(comp)
        if line_nb != last_line:
            events.append((world.time, last_line, line_nb))
            last_line = line_nb
        if world.time >= next_log:
            next_log += every_s * 1000
            res = getattr(comp, "resources", ())
            out(
                f"[{_fmt_ms(world.time):>8}] line={line_nb:>3} '{line}'\n"
                f"            tok: {_token_progress(comp, line)}\n"
                f"            res={res} pop={getattr(comp, 'used_population', '?')}"
                f"/{getattr(world, 'population_limit', '?')}  {_army_summary(comp)}\n"
                f"            seen_enemies={len(getattr(comp, 'perception', []) or [])}"
                f" const_att={getattr(comp, 'constant_attacks', 0)}"
                f" ratio={getattr(comp, '_attack_ratio', '?')}"
            )
        if human.has_been_defeated:
            out(f"*** HUMAN DEFEATED at {_fmt_ms(world.time)}")
            break

    out("plan line transitions:")
    for t, a, b in events:
        out(f"  {_fmt_ms(t):>8}  line {a} -> {b}")
    return world


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--map", type=Path, default=DEFAULT_MAP)
    p.add_argument("--ai", default="intermediate")
    p.add_argument("--seeds", default="42,46,48")
    p.add_argument("--minutes", type=float, default=20.0)
    p.add_argument("--every", type=float, default=30.0, help="log interval (game seconds)")
    p.add_argument("--out", type=Path, default=_HERE / "bench_jl1_ai_trace_log.txt")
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
                chunks.append(f"\n{'=' * 78}\nSEED {seed}\n{'=' * 78}\n")
                _run_one(
                    args.map,
                    args.ai,
                    seed,
                    limit,
                    args.every,
                    chunks.append,
                )
    finally:
        sys.argv = saved

    text = "\n".join(chunks) + "\n"
    args.out.write_text(text, encoding="utf-8")
    print(text)
    print(f"[trace] 写入 {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
