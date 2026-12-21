#!/usr/bin/env python3
"""jl1 中级 AI 攻击判定插桩（第二层）：为什么 AI 迟迟不进攻。

追踪 AI 每次尝试进攻时：
  - _eventually_attack 的 places（敌方存在格）
  - AI 可用兵力的 menace 之和
  - 目标格敌方 threat（enemy_menace）
  - attack_ratio 与「是否达标」(_is_powerful_enough)
  - assign_attack_groups_with_home 的分组结果
  - _units_should_attack 返回 False 的具体原因（兵力不足 / 不可达）

同时记录 AI 每分钟的资源/兵力，用于对齐“进攻时间点”与“经济到位时间”。

用法:
  python bench_jl1_ai_attack_trace.py --seeds 45,48 --minutes 20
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


def _fmt_ms(ms):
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

    log = []
    orig_eventually = comp._eventually_attack

    def patched(places):
        fighters = list(comp._idle_fighters)
        men = sum(
            int(getattr(u, "menace", 0) or 0)
            for u in fighters
            if getattr(u, "speed", 0) > 0
        )
        pres = list(comp._enemy_presence)
        threats = []
        for p in pres:
            try:
                threats.append((getattr(p, "id", "?"), comp.enemy_menace(p)))
            except Exception:
                pass
        ratio = getattr(comp, "_attack_ratio", 180)
        if comp.used_population < world.population_limit - 5:
            eff_ratio = ratio
        else:
            eff_ratio = min(100, ratio)
        need = 0
        for p in pres:
            need = max(need, comp.enemy_menace(p) * eff_ratio // 100)
        # per-place should_attack verdicts
        verdicts = []
        for p in pres:
            try:
                ok = comp._units_should_attack(fighters, p)
            except Exception as e:
                ok = f"err:{e}"
            verdicts.append((getattr(p, "id", "?"), ok))
        res = getattr(comp, "resources", ())
        log.append(
            f"[{_fmt_ms(world.time):>8}] attack_try places={[t[0] for t in threats]} "
            f"threat={[(t[0], int(t[1])) for t in threats]} "
            f"my_menace={int(men)} need>{int(need)} ratio={eff_ratio} "
            f"ok={verdicts} res={res} "
            f"fighters={len(fighters)}"
        )
        return orig_eventually(places)

    comp._eventually_attack = patched

    # attack dispatch detection
    first_go = None
    next_log = 0
    while world.time < limit_ms:
        world.update()
        if first_go is None:
            for u in comp.units:
                if isinstance(u, Soldier) and u.orders:
                    for o in u.orders:
                        if o.keyword == "go":
                            first_go = world.time
                            break
        if world.time >= next_log:
            next_log += 60000
            counts = {}
            for u in comp.units:
                if isinstance(u, Soldier) and getattr(u, "speed", 0) > 0:
                    counts[u.type_name] = counts.get(u.type_name, 0) + 1
            log.append(
                f"[{_fmt_ms(world.time):>8}] STATUS res={getattr(comp, 'resources', ())} "
                f"workers={sum(1 for u in comp.units if getattr(u, 'type_name', '') == 'peasant')} "
                f"soldiers={counts} "
                f"line={comp._line_nb}:{(comp._plan or ['?'])[comp._line_nb] if comp._plan else '?'}"
            )
        if human.has_been_defeated:
            log.append(f"*** HUMAN DEFEATED at {_fmt_ms(world.time)}")
            break

    log.append(f"first 'go' order issued at {_fmt_ms(first_go)}")
    out("\n".join(log))
    out("")


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--map", type=Path, default=DEFAULT_MAP)
    p.add_argument("--ai", default="intermediate")
    p.add_argument("--seeds", default="45,48")
    p.add_argument("--minutes", type=float, default=20.0)
    p.add_argument("--out", type=Path, default=_HERE / "bench_jl1_ai_attack_trace_log.txt")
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
    print(f"[attack-trace] 写入 {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
