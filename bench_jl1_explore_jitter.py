#!/usr/bin/env python3
"""jl1：探查 explore 兵「每 tick 抖动」的确切原因。

对 do_auto_explore 做逐 tick 插桩，记录：
  - action_target / _destination
  - unknown_starting_squares
  - _pick_unknown_squares 结果
  - next_stage 对各候选目标返回什么、为什么返回 None

用法:
  python bench_jl1_explore_jitter.py --seed 42 --from-ms 200000 --to-ms 260000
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


def _run_one(map_path, ai_type, seed, limit_ms, from_ms, to_ms, out):
    from soundrts.worldplayercomputer import Computer

    world = _build_world(map_path, ai_type, seed)
    human = next(p for p in world.players if not isinstance(p, Computer))
    comp = next(p for p in world.players if isinstance(p, Computer))

    from soundrts.worldunit import worldcreature as wc

    orig = wc.Creature.do_auto_explore

    def patched(self):
        before = (
            getattr(self, "action_target", None),
            getattr(self, "_destination", None),
        )
        orig(self)
        after = (
            getattr(self, "action_target", None),
            getattr(self, "_destination", None),
        )
        if not (from_ms <= world.time <= to_ms):
            return
        if self.player is not comp:
            return
        def pid(x):
            return getattr(x, "id", None) if x is not None else None
        # why did next_stage fail for the candidates?
        probes = []
        for cand in (2, 3, 4, 5, 6, 7, 8, 9, 10, 11):
            sq = world.grid.get(cand)
            if sq is None:
                continue
            try:
                r = self.next_stage(sq, avoid=True)
                probes.append((cand, pid(r) if r is not None else None))
            except Exception as e:
                probes.append((cand, f"err:{e}"))
        out(
            f"[{_fmt(world.time):>9}] u{self.id} at={pid(self.place)} "
            f"act:{pid(before[0])}->{pid(after[0])} "
            f"dest:{pid(before[1])}->{pid(after[1])} "
            f"next_stage={probes}"
        )

    wc.Creature.do_auto_explore = patched
    try:
        for _ in range(5):
            world.update()
        while world.time < limit_ms:
            world.update()
            if human.has_been_defeated:
                break
    finally:
        wc.Creature.do_auto_explore = orig


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--map", type=Path, default=DEFAULT_MAP)
    p.add_argument("--ai", default="intermediate")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--minutes", type=float, default=20.0)
    p.add_argument("--from-ms", type=int, default=200000)
    p.add_argument("--to-ms", type=int, default=260000)
    p.add_argument("--out", type=Path, default=_HERE / "bench_jl1_explore_jitter_log.txt")
    args = p.parse_args(argv)

    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    os.chdir(_HERE)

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
            _run_one(
                args.map,
                args.ai,
                args.seed,
                limit,
                args.from_ms,
                args.to_ms,
                chunks.append,
            )
    finally:
        sys.argv = saved

    text = "\n".join(chunks) + "\n"
    args.out.write_text(text, encoding="utf-8")
    print(text)
    print(f"[jitter] 写入 {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
