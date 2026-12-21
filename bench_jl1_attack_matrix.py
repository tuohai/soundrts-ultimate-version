#!/usr/bin/env python3
"""当前工作区 AI 进攻时间的归因实验矩阵。

对每个 seed，测量：
  - 首次发现人类（discovery）
  - 敌军进入我方出生格（enter_base）
  - 我方首次掉血（damage）
  - 我方灭队（defeat）

可选干预（都是运行期 monkeypatch，不改仓库文件）：
  --sight-bump N      把所有单位的 sight_range 改成 N（1.3.8.1 默认是 8.5）
  --random-explore    用 1.3.8.1 的 random.sample 随机选未知格（当前版是确定性顺序）
  --both

用法:
  python bench_jl1_attack_matrix.py --seeds 42,43,44,45,46,47,48,49,50,51 --sight-bump 8.5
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


def _fmt(ms):
    if ms is None:
        return "-"
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


def _is_combat_mobile(u):
    if getattr(u, "is_a_building", False):
        return False
    if getattr(u, "type_name", "") in ("peasant", "worker"):
        return False
    return (getattr(u, "damage", 0) or 0) > 0 or (getattr(u, "menace", 0) or 0) > 0


def _apply_sight_bump(value):
    from soundrts.definitions import rules
    from soundrts.lib.nofloat import PRECISION

    n = 0
    for name in rules.classnames():
        try:
            cls = rules.unit_class(name)
        except Exception:
            continue
        if getattr(cls, "sight_range", 0):
            cls.sight_range = int(value * PRECISION)
            n += 1
    return n


def _apply_random_explore():
    """把 AI 探索的未知格选取换成 1.3.8.1 的 random.sample 版本。"""
    from soundrts.worldunit.worldcreature import Creature

    def _pick_unknown_squares(self, max_n: int = 10):
        player = self.player
        observed = player.strictly_observed_before_squares
        result = [p for p in player.world.squares if p not in observed]
        # 1.3.8.1 行为：world.random.sample 打乱后取前 N
        result = player.world.random.sample(result, len(result))
        return result[:max_n]

    Creature._pick_unknown_squares = _pick_unknown_squares


def _apply_explore_fix():
    """修掉 2<->3 抖动：只从"曾经观察过就永久排除"的集合里挑目标。"""
    from soundrts.worldunit.worldcreature import Creature

    def _pick_unknown_squares(self, max_n: int = 10):
        player = self.player
        observed = player.strictly_observed_before_squares
        result = [p for p in player.world.squares if p not in observed]
        return result[:max_n]

    Creature._pick_unknown_squares = _pick_unknown_squares


def _build(seed):
    from soundrts.definitions import rules
    from soundrts.lib.nofloat import PRECISION
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient

    world = World(
        [
            ("players", ["no_enemy_player_left"], ["victory"]),
            ("players", ["no_building_left"], ["defeat"]),
            ("computers", ["no_unit_left"], ["defeat"]),
        ],
        seed,
    )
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


def _run_one(seed, limit_ms):
    from soundrts.worldplayercomputer import Computer

    world = _build(seed)
    hp = next(pl for pl in world.players if not isinstance(pl, Computer))
    comp = next(pl for pl in world.players if isinstance(pl, Computer))

    human_start = None
    for u in hp.units:
        if getattr(u, "is_a_building", False):
            human_start = u.place
            break
    hp0 = {u.id: getattr(u, "hp", 0) for u in list(hp.units)}

    disc = enter = dmg = defeat = None
    for _ in range(5):
        world.update()
    t0 = time.perf_counter()
    while world.time < limit_ms:
        world.update()
        if disc is None:
            for o in comp.perception:
                if getattr(o, "player", None) is hp:
                    disc = world.time
                    break
        if enter is None and human_start is not None:
            for u in list(comp.units):
                if _is_combat_mobile(u) and u.place is human_start:
                    enter = world.time
                    break
        if dmg is None:
            cur = {u.id: getattr(u, "hp", 0) for u in list(hp.units)}
            if any(uid not in cur or cur[uid] < v for uid, v in hp0.items()):
                dmg = world.time
            hp0 = cur
        if hp.has_been_defeated:
            defeat = world.time
            break
    return {
        "seed": seed,
        "disc": disc,
        "enter": enter,
        "dmg": dmg,
        "defeat": defeat,
        "wall": time.perf_counter() - t0,
    }


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--seeds", default="42,43,44,45,46,47,48,49,50,51")
    p.add_argument("--minutes", type=float, default=25.0)
    p.add_argument("--sight-bump", type=float, default=None)
    p.add_argument("--random-explore", action="store_true")
    p.add_argument("--explore-fix", action="store_true")
    args = p.parse_args(argv)

    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    os.chdir(_HERE)
    seeds = [int(x) for x in args.seeds.split(",") if x.strip()]
    limit = int(args.minutes * 60 * 1000)

    saved = sys.argv[:]
    sys.argv = [sys.argv[0]]
    rows = []
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            _silence_logs()
            from soundrts import config

            config.debug_mode = 0
            config.mods = ""
            # 先加载规则再打补丁，否则 load_rules_and_ai() 会覆盖掉修改
            from soundrts.lib.resource import res as _res

            _res.load_rules_and_ai()
            if args.sight_bump is not None:
                n = _apply_sight_bump(args.sight_bump)
                print(f"[matrix] sight_range -> {args.sight_bump} ({n} classes)")
            if args.random_explore:
                _apply_random_explore()
                print("[matrix] explore 使用 random.sample")
            if args.explore_fix:
                _apply_explore_fix()
                print("[matrix] explore 使用 strictly_observed_before_squares 排除")
            for seed in seeds:
                r = _run_one(seed, limit)
                rows.append(r)
                print(
                    f"seed={seed:>3}  disc={_fmt(r['disc']):>11}  "
                    f"enter={_fmt(r['enter']):>11}  dmg={_fmt(r['dmg']):>11}  "
                    f"defeat={_fmt(r['defeat']):>11}  (wall={r['wall']:.1f}s)",
                    flush=True,
                )
    finally:
        sys.argv = saved

    print("\n=== summary ===")
    for key in ("disc", "enter", "dmg", "defeat"):
        vals = [r[key] for r in rows if r[key] is not None]
        if vals:
            print(
                f"  {key:>7}: min={_fmt(min(vals))}  max={_fmt(max(vals))}  "
                f"span={(max(vals) - min(vals)) / 60000:.1f} min  n={len(vals)}/{len(rows)}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
