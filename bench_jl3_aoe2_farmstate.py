#!/usr/bin/env python3
"""aoe2 / jl3: farm 状态 + 每人采集目标 + 木头收支的细粒度追踪。"""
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
            setattr(logging, name, lambda *a, **k: None)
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


def _tname(o):
    if o is None:
        return "?"
    return getattr(o, "type_name", None) or getattr(
        getattr(o, "type", None), "type_name", type(o).__name__
    )


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=14.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--every", type=float, default=60.0)
    p.add_argument("--ai", type=int, default=0)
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
                if isinstance(c, Computer)
                and getattr(c.client, "AI_type", None) == "intermediate"
            ]
            target = comps[args.ai]
            interval = int(args.every * 1000)
            last = -1
            while world.time < limit:
                world.update()
                if world.time - last >= interval:
                    last = world.time
                    res = list(target.resources or [])
                    jobs = {}
                    for w in getattr(target, "_workers", ()) or ():
                        orders = getattr(w, "orders", ()) or ()
                        o = orders[0] if orders else None
                        kw = getattr(o, "keyword", None) if o else None
                        tgt = _tname(getattr(o, "target", None)) if o else None
                        key = f"{kw}:{tgt}"
                        jobs[key] = jobs.get(key, 0) + 1
                    farms = []
                    for u in getattr(target, "units", ()) or ():
                        if getattr(u, "auto_cultivate", 0):
                            farms.append(
                                f"qty={getattr(u, 'resource_qty', 0)/1000:.0f}"
                                f"/{getattr(u, 'resource_volume_max', 0)/1000:.0f}"
                                f" prod={getattr(u, 'is_producing', False)}"
                                f" mode={getattr(u, 'current_production_mode', None)}"
                                f" orders={len(getattr(u, 'orders', ()) or ())}"
                            )
                    print(
                        f"[{_fmt(world.time)}] {target.faction} ln={target._line_nb} "
                        f"food={res[2]/1000:.0f} wood={res[1]/1000:.0f} "
                        f"gold={res[0]/1000:.0f} "
                        f"workers={len(getattr(target, '_workers', ()) or ())}"
                    )
                    print(f"    jobs={jobs}")
                    print(f"    farms({len(farms)})={farms}")
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
