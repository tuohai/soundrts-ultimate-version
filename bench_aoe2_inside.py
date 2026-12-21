#!/usr/bin/env python3
"""检查 human 单位是否一直 is_inside（藏在建筑里）导致永远看不见。"""

from __future__ import annotations

import argparse
import logging
import os
import sys
import warnings
from pathlib import Path

_HERE = Path(__file__).resolve().parent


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


def _run(map_path, seed, limit_ms):
    from soundrts.lib.nofloat import PRECISION
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient
    from soundrts.worldplayercomputer import Computer

    world = World(
        [
            ("players", ["no_enemy_player_left"], ["victory"]),
            ("players", ["no_building_left"], ["defeat"]),
            ("computers", ["no_unit_left"], ["defeat"]),
        ],
        seed,
    )
    world._parse_map(map_path.read_text(encoding="utf-8"))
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

    comp = next(p for p in world.players if isinstance(p, Computer))
    hp = next(p for p in world.players if not isinstance(p, Computer))

    last = -1
    while world.time < limit_ms:
        world.update()
        if world.time - last >= 30000:
            last = world.time
            hu = [
                (getattr(u, "type_name", "?"), getattr(u, "place", None) and getattr(u.place, "name", "?"),
                 bool(getattr(u, "is_inside", False)))
                for u in hp.units
            ]
            seen_hp = sorted(
                {
                    getattr(o.type_name, "name", getattr(o, "type_name", "?"))
                    for o in comp.perception
                    if getattr(o, "player", None) is hp
                }
            )
            seen_mem = sorted(
                {
                    getattr(o.type_name, "name", getattr(o, "type_name", "?"))
                    for o in comp.memory
                    if getattr(o, "player", None) is hp
                }
            )
            print(f"t={_fmt(world.time)} human_units={hu}")
            print(f"    perceived_human={seen_hp} memory_human={seen_mem}")
            sys.stdout.flush()


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=6.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--map", default="jl3")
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
            mp = _HERE / "mods" / "aoe2" / "multi" / f"{args.map}.txt"
            _run(mp, args.seed, limit)
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
