#!/usr/bin/env python3
"""aoe2 / jl3：为什么 AI 就在人类身边却"看不见"人类单位？

对每个敌方单位逐步调用 _is_seeing 并记录失败原因。
"""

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


def _why(comp, hu):
    """返回 (能否看见, 原因描述)。"""
    place = hu.place
    if place is None:
        return False, "no place"
    if hu.is_inside:
        return False, "is_inside"
    if hu.is_invisible or hu.is_cloaked:
        return False, "invisible"
    reasons = []
    nearest = None
    for avp in comp.allied_vision:
        for avu in avp._potential_neighbors(hu.x, hu.y):
            if avu.is_inside:
                continue
            sr = avu.sight_range
            if not sr:
                continue
            dx = avu.x - hu.x
            dy = avu.y - hu.y
            d2 = dx * dx + dy * dy
            if nearest is None or d2 < nearest[0]:
                nearest = (d2, sr, avu)
    if nearest is None:
        return False, "no observer unit near"
    d2, sr, avu = nearest
    if d2 >= sr * sr:
        return False, f"dist2={d2} >= sr2={sr * sr}"
    obs = avu.get_observed_squares()
    if place not in obs:
        return False, f"place {getattr(place,'name','?')} not in observed_squares"
    return True, "OK"


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=24.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--every", type=float, default=1.0)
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
            hu = next(u for u in human.units if getattr(u, "type_name", "") == "town_center")
            print(f"human tc place={getattr(hu.place,'name','?')} x={hu.x} y={hu.y}")
            print(f"ai scout: ", [
                (getattr(u, "type_name", "?"), getattr(getattr(u, "place", None), "name", "?"),
                 getattr(u, "sight_range", 0))
                for u in comp.units
            ])
            interval = int(args.every * 60 * 1000)
            last = -1
            while world.time < limit:
                world.update()
                if world.time - last >= interval:
                    last = world.time
                    ok, why = _why(comp, hu)
                    scouts = [
                        (getattr(u, "type_name", "?"), getattr(getattr(u, "place", None), "name", "?"),
                         getattr(u, "sight_range", 0))
                        for u in comp.units
                        if getattr(u, "sight_range", 0) and not getattr(u, "is_inside", False)
                    ]
                    inper = hu in comp.perception
                    print(f"t={_fmt(world.time)} seen_tc={ok} ({why}) in_perception={inper} scouts={scouts}")
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
