#!/usr/bin/env python3
"""aoe2 / jl3: 军队构成 + 士兵命令 + 对人类的感知。"""
from __future__ import annotations

import argparse
import collections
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


def _build(seed, ai_count=3):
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
    clients = [human]
    factions = ["franks", "chinese", "mongols"]
    for i in range(ai_count):
        c = DummyClient("intermediate")
        c.faction = factions[i % len(factions)]
        c.alliance = str(i + 2)
        clients.append(c)
    world.populate_map(clients, random_starts=False, equivalents=True)
    return world


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=16.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--every", type=float, default=120.0)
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
            comps = [
                c
                for c in world.players
                if getattr(c.client, "AI_type", None) == "intermediate"
            ]
            human = world.players[0]
            print("human place:", [getattr(u, "place", None) for u in human.units])
            interval = int(args.every * 1000)
            last = -1
            while world.time < limit:
                world.update()
                if world.time - last >= interval:
                    last = world.time
                    print(f"=== t={_fmt(world.time)} ===")
                    for ai in comps:
                        kinds = collections.Counter()
                        ords = collections.Counter()
                        for u in list(ai.units):
                            if getattr(u, "is_a_building", False):
                                continue
                            if {"peasant", "villager", "herdsman"} & set(
                                getattr(u, "expanded_is_a", ()) or ()
                            ):
                                continue
                            kinds[getattr(u, "type_name", "?")] += 1
                            o = getattr(u, "orders", None) or ()
                            ords[getattr(o[0], "keyword", "?") if o else "idle"] += 1
                        per = [
                            o
                            for o in (getattr(ai, "perception", ()) or ())
                            if getattr(o, "player", None) is human
                        ]
                        mem = [
                            o
                            for o in (getattr(ai, "memory", ()) or ())
                            if getattr(o, "player", None) is human
                        ]
                        print(
                            f"  {ai.faction}: ln={getattr(ai,'_line_nb',-1)} "
                            f"units={dict(kinds)} orders={dict(ords)} "
                            f"perception_human={len(per)} memory_human={len(mem)}"
                        )
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
