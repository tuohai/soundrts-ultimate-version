#!/usr/bin/env python3
"""jl1 中级 AI 侦查/发现插桩：AI 什么时候第一次“看见”玩家。

背景：
  intermediate AI 的 `constant_attacks 1` 一直在生效，但进攻目标来自
  `_enemy_presence`（= 感知/记忆中敌方单位所在的格）。若这个集合为空，
  `_eventually_attack` 立即返回，AI 永远不会进攻。

本脚本记录：
  - 第一次把人类单位放进 perception 的时刻（首次发现）
  - 那一刻侦查单位（auto_explore 的 peasant）所在位置与探索轨迹
  - 人类出生格何时被「视野」覆盖
  - 与进攻时刻的差

用法:
  python bench_jl1_ai_scout_trace.py --seeds 45,48 --minutes 20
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
    if ms is None:
        return "-"
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


def _run_one(map_path, ai_type, seed, limit_ms, out):
    from soundrts.worldplayercomputer import Computer
    from soundrts.worldunit import Soldier

    world = _build_world(map_path, ai_type, seed)
    human = next(p for p in world.players if not isinstance(p, Computer))
    comp = next(p for p in world.players if isinstance(p, Computer))
    for _ in range(5):
        world.update()

    human_start = getattr(human, "start_place", None)
    if human_start is None and human.units:
        human_start = human.units[0].place
    ai_start = getattr(comp, "start_place", None)
    if ai_start is None and comp.units:
        ai_start = comp.units[0].place

    out(f"AI start place id={getattr(ai_start, 'id', '?')}  "
        f"HUMAN start place id={getattr(human_start, 'id', '?')}")

    first_seen = None
    first_seen_what = None
    explorer_track = []
    last_explorer_pos = None
    attack_dispatch = None
    next_log = 0

    while world.time < limit_ms:
        world.update()

        # 侦查单位轨迹
        for u in comp.units:
            if u.orders and u.orders[0].keyword == "auto_explore":
                pid = getattr(u.place, "id", "?")
                if pid != last_explorer_pos:
                    last_explorer_pos = pid
                    explorer_track.append((world.time, pid))
                break

        if first_seen is None:
            for o in comp.perception:
                if o.player is human:
                    first_seen = world.time
                    first_seen_what = (o.type_name, getattr(o.place, "id", "?"))
                    break

        if attack_dispatch is None:
            for u in comp.units:
                if isinstance(u, Soldier) and u.orders:
                    if any(o.keyword == "go" for o in u.orders):
                        attack_dispatch = world.time
                        break

        if world.time >= next_log:
            next_log += 120000
            out(f"[{_fmt(world.time):>8}] perception={len(comp.perception)} "
                f"enemy_presence={[getattr(p, 'id', '?') for p in comp._enemy_presence]} "
                f"explorer_at={last_explorer_pos} "
                f"soldiers={sum(1 for u in comp.units if isinstance(u, Soldier))}")

        if human.has_been_defeated:
            out(f"*** HUMAN DEFEATED at {_fmt(world.time)}")
            break

    out(f"首次看到人类单位: {_fmt(first_seen)}  {first_seen_what}")
    out(f"首个士兵 'go' 命令: {_fmt(attack_dispatch)}")
    out("侦查轨迹 (time, place_id):")
    out("  " + ", ".join(f"{_fmt(t)}@{p}" for t, p in explorer_track))
    out("")


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--map", type=Path, default=DEFAULT_MAP)
    p.add_argument("--ai", default="intermediate")
    p.add_argument("--seeds", default="45,48")
    p.add_argument("--minutes", type=float, default=20.0)
    p.add_argument("--out", type=Path, default=_HERE / "bench_jl1_ai_scout_trace_log.txt")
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
                chunks.append(f"\n{'=' * 78}\nSEED {seed}\n{'=' * 78}")
                _run_one(args.map, args.ai, seed, limit, chunks.append)
    finally:
        sys.argv = saved

    text = "\n".join(chunks) + "\n"
    args.out.write_text(text, encoding="utf-8")
    print(text)
    print(f"[scout-trace] 写入 {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
