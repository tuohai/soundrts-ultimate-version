#!/usr/bin/env python3
"""aoe2 / jl3: 检查 farm 实例的真实属性（resource_qty / volume_max / is_producing）。"""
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


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=10.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--every", type=float, default=45.0)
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
            from soundrts.definitions import rules
            from soundrts.worldplayercomputer import Computer

            fc = rules.unit_class("farm")
            print("CLASS farm: vmax=", fc.resource_volume_max, "vstart=",
                  fc.resource_volume_start, "pqty=", fc.production_qty,
                  "pcost=", fc.production_cost, "ptime=", fc.production_time,
                  "extraction_time=", fc.extraction_time,
                  "extraction_qty=", fc.extraction_qty)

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
                    print(
                        f"[{_fmt(world.time)}] food={res[2]/1000:.0f} "
                        f"wood={res[1]/1000:.0f} "
                        f"keep_farms={target._should_keep_farms_producing()} "
                        f"food_short={target._dark_age_food_still_short()} "
                        f"cult_wood={target._cultivate_missing_wood()}"
                    )
                    for u in getattr(target, "units", ()) or ():
                        if not getattr(u, "auto_cultivate", 0):
                            continue
                        print(
                            f"    FARM {type(u).__name__} "
                            f"tn={getattr(u, 'type_name', '?')} "
                            f"qty={getattr(u, 'resource_qty', None)} "
                            f"vmax={getattr(u, 'resource_volume_max', None)} "
                            f"vstart={getattr(u, 'resource_volume_start', None)} "
                            f"pqty={getattr(u, 'production_qty', None)} "
                            f"prod={getattr(u, 'is_producing', False)} "
                            f"mode={getattr(u, 'current_production_mode', None)} "
                            f"orders={[getattr(o, 'keyword', None) for o in (getattr(u, 'orders', ()) or ())]}"
                        )
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
