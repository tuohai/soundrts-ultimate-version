#!/usr/bin/env python3
"""1.3.8.1 版本 jl1 无头对照：挂机玩家 vs 攻击型电脑（aggressive）。

目的：测量 1.3.8.1 的进攻/灭队时间分布，与当前工作区的 intermediate 对比。

必须在 1.3.8.1 目录下运行（脚本自己 chdir 并把 1.3.8.1 放到 sys.path 首位）。
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
import time
import warnings
from pathlib import Path

OLD_ROOT = Path(r"C:\Users\Administrator\Desktop\soundrts1.3.8.1项目\soundrts-1.3.8.1")
OLD_MAP = OLD_ROOT / "res" / "multi" / "jl1.txt"


def _parse_args(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--seeds", default="42,43,44,45,46,47,48,49,50,51")
    p.add_argument("--minutes", type=float, default=25.0)
    p.add_argument("--ai", default="aggressive")
    return p.parse_args(argv)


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


def _fmt_ms(ms):
    if ms is None:
        return "-"
    s = ms / 1000.0
    m = int(s // 60)
    return f"{m:d}m{s - m * 60:04.1f}s"


def _is_combat_mobile(u):
    if getattr(u, "is_a_building", False):
        return False
    if getattr(u, "type_name", "") in ("peasant", "worker"):
        return False
    return (getattr(u, "damage", 0) or 0) > 0 or (getattr(u, "menace", 0) or 0) > 0


class _StubInterface:
    """DirectClient.push 需要 interface（玩家被判负/退出时会被调用）。"""

    def queue_srv_event(self, *args, **kwargs):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


def _build_world(ai_type, seed):
    from soundrts.definitions import rules
    from soundrts.lib.nofloat import PRECISION
    from soundrts.mapfile import Map
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient

    default_triggers = [
        ("players", ["no_enemy_player_left"], ["victory"]),
        ("players", ["no_building_left"], ["defeat"]),
        ("computers", ["no_unit_left"], ["defeat"]),
    ]
    world = World(default_triggers, seed)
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


def _run_one(ai_type, seed, limit_ms):
    from soundrts.worldplayercomputer import Computer

    world = _build_world(ai_type, seed)
    human = next(p for p in world.players if not isinstance(p, Computer))
    comp = next(p for p in world.players if isinstance(p, Computer))

    human_start = None
    for u in list(human.units):
        if getattr(u, "is_a_building", False):
            human_start = u.place
            break
    if human_start is None and human.units:
        human_start = human.units[0].place
    hp0 = {u.id: getattr(u, "hp", 0) for u in list(human.units)}

    enter_ms = None
    dmg_ms = None
    defeat_ms = None
    stop = "timeout"

    for _ in range(5):
        world.update()

    wall0 = time.perf_counter()
    while world.time < limit_ms:
        world.update()

        if enter_ms is None:
            for u in list(comp.units):
                if _is_combat_mobile(u) and u.place is human_start:
                    enter_ms = world.time
                    break
        if dmg_ms is None:
            cur = {u.id: getattr(u, "hp", 0) for u in list(human.units)}
            if any(uid not in cur or cur[uid] < hp for uid, hp in hp0.items()):
                dmg_ms = world.time
            hp0 = cur

        if human.has_been_defeated:
            defeat_ms = world.time
            stop = "human_defeated"
            break
        if comp.has_been_defeated:
            defeat_ms = world.time
            stop = "ai_defeated"
            break

    return {
        "seed": seed,
        "enter_ms": enter_ms,
        "dmg_ms": dmg_ms,
        "defeat_ms": defeat_ms,
        "stop": stop,
        "game_ms": world.time,
        "wall_s": time.perf_counter() - wall0,
        "ai_soldiers": sum(1 for u in comp.units if _is_combat_mobile(u)),
    }


def main(argv=None):
    args = _parse_args(argv)
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    os.chdir(OLD_ROOT)
    sys.path.insert(0, str(OLD_ROOT))
    # 1.3.8.1 的 soundrts/options.py 在 import 时用 optparse 解析 sys.argv，
    # 会把本脚本自己的参数当成未知选项报错 —— 先把 argv 收干净。
    saved_argv = sys.argv
    sys.argv = [saved_argv[0]]

    seeds = [int(x) for x in args.seeds.split(",") if x.strip()]
    limit_ms = int(args.minutes * 60 * 1000)

    rows = []
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            _silence_logs()
            from soundrts import config

            config.debug_mode = 0
            for seed in seeds:
                r = _run_one(args.ai, seed, limit_ms)
                rows.append(r)
                print(
                    f"seed={seed:>3}  enter={_fmt_ms(r['enter_ms']):>12}  "
                    f"dmg={_fmt_ms(r['dmg_ms']):>12}  defeat={_fmt_ms(r['defeat_ms']):>12}  "
                    f"({r['stop']}, wall={r['wall_s']:.1f}s)",
                    flush=True,
                )
    finally:
        sys.argv = saved_argv

    print("\n=== 1.3.8.1 aggressive on jl1 ===")
    for key in ("enter_ms", "dmg_ms", "defeat_ms"):
        vals = [r[key] for r in rows if r[key] is not None]
        if vals:
            print(
                f"  {key}: min={_fmt_ms(min(vals))}  max={_fmt_ms(max(vals))}  "
                f"span={(max(vals) - min(vals)) / 60000:.1f} min  n={len(vals)}/{len(rows)}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
