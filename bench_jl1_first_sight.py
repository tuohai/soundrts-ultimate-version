#!/usr/bin/env python3
"""jl1：精确记录 AI 「首次发现人类」的观察者与几何关系。

同时记录 explore 兵的抖动模式（2↔3 往返）与探索目标选择逻辑。

用法:
  python bench_jl1_first_sight.py --seeds 42,45,46,48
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
        return "never"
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
    seen_by = None
    place_visits = {}  # place_id -> count of explorer arrivals
    explorer_ids = set()
    # track unknown_starting_squares over time
    unk_samples = []
    next_log = 0

    while world.time < limit_ms:
        world.update()
        if first_seen is None:
            for o in comp.perception:
                if o.player is human:
                    first_seen = world.time
                    seen_by = o
                    break
        # explorer place visits
        for u in comp.units:
            if u.orders and u.orders[0].keyword == "auto_explore":
                explorer_ids.add(u.id)
                pid = getattr(u.place, "id", None)
                place_visits[pid] = place_visits.get(pid, 0) + 1
                break
        if world.time >= next_log:
            next_log += 300000
            unk = [getattr(s, "id", "?") for s in comp.unknown_starting_squares]
            unk_samples.append((world.time, unk))
        if human.has_been_defeated:
            break

    out(f"SEED {seed}")
    out(f"  首次发现人类单位: {_fmt(first_seen)}")
    if seen_by is not None:
        out(
            f"    被发现的单位: {seen_by.type_name} @ place="
            f"{getattr(seen_by.place, 'id', '?')} pos="
            f"({getattr(seen_by, 'x', '?')},{getattr(seen_by, 'y', '?')}) "
            f"sight={getattr(seen_by, 'sight_range', '?')}"
        )
    out(f"  explore 单位 id 集合: {sorted(explorer_ids)}")
    out(f"  explore 到达各格的次数: {dict(sorted(place_visits.items()))}")
    out("  unknown_starting_squares 采样:")
    for t, u in unk_samples:
        out(f"    {_fmt(t):>9}: {u}")
    out("")


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--map", type=Path, default=DEFAULT_MAP)
    p.add_argument("--ai", default="intermediate")
    p.add_argument("--seeds", default="42,45,46,48")
    p.add_argument("--minutes", type=float, default=20.0)
    p.add_argument("--out", type=Path, default=_HERE / "bench_jl1_first_sight_log.txt")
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
    print(f"[first-sight] 写入 {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
