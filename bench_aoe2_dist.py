#!/usr/bin/env python3
"""aoe2 / jl3：AI 与人类的最小距离随时间变化 —— 验证 _is_seeing 的距离门限。"""

from __future__ import annotations

import argparse
import logging
import os
import sys
import warnings
from pathlib import Path

_HERE = Path(__file__).resolve().parent
MAP = _HERE / "mods" / "aoe2" / "multi" / "jl3.txt"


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
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


def _build(seed):
    from soundrts.lib.nofloat import PRECISION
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
    human.faction = "britons"
    human.alliance = "1"
    human.interface = _StubInterface()
    ai = DummyClient("intermediate")
    ai.faction = "britons"
    ai.alliance = "2"
    world.populate_map([human, ai], random_starts=False, equivalents=True)
    return world


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=24.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--every", type=float, default=0.5)
    args = p.parse_args(argv)

    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    os.chdir(_HERE)
    limit = int(args.minutes * 60 * 1000)
    saved = sys.argv[:]
    sys.argv = [sys.argv[0]]
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            _silence_logs()
            from soundrts import config

            config.debug_mode = 0
            config.mods = "aoe2"
            from soundrts.lib.resource import res as _res

            _res.set_mods("aoe2")
            _res.load_rules_and_ai()
            from soundrts.worldplayercomputer import Computer

            world = _build(args.seed)
            human = next(p for p in world.players if not isinstance(p, Computer))
            comp = next(p for p in world.players if isinstance(p, Computer))
            hus = [u for u in human.units]
            seen_at = None
            interval = int(args.every * 60 * 1000)
            last = -1
            best = None
            while world.time < limit:
                world.update()
                # 最小中心距（人类单位 vs AI 单位）
                mind = None
                for hu in hus:
                    for au in comp.units:
                        if getattr(au, "is_inside", False):
                            continue
                        d = ((au.x - hu.x) ** 2 + (au.y - hu.y) ** 2) ** 0.5
                        if mind is None or d < mind:
                            mind = d
                if mind is not None and (best is None or mind < best):
                    best = mind
                if seen_at is None:
                    if any(
                        getattr(o, "player", None) is human for o in comp.perception
                    ):
                        seen_at = world.time
                if world.time - last >= interval:
                    last = world.time
                    print(
                        f"t={_fmt(world.time)} min_center_dist={mind:.0f} "
                        f"best={best:.0f} seen={_fmt(seen_at) if seen_at else '-'}"
                    )
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
