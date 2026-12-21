#!/usr/bin/env python3
"""aoe2 / jl3: 每回合打印关键经济开关 + 工人采集分配。"""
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
    p.add_argument("--minutes", type=float, default=12.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--every", type=float, default=30.0)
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
            ai = comps[args.ai]
            interval = int(args.every * 1000)
            last = -1
            while world.time < limit:
                world.update()
                if world.time - last >= interval:
                    last = world.time
                    res = list(ai.resources)
                    farms = [
                        u for u in list(ai.units) if getattr(u, "auto_cultivate", 0)
                    ]
                    assign = collections.Counter()
                    for w in list(getattr(ai, "_workers", ()) or ()):
                        o = getattr(w, "orders", None) or ()
                        kw = getattr(o[0], "keyword", "?") if o else "idle"
                        tgt = getattr(o[0], "target", None) if o else None
                        assign[f"{kw}:{getattr(tgt,'type_name',None)}"] += 1
                    try:
                        flags = (
                            f"keep_lj={ai._keep_lumberjacks()} "
                            f"need_wood_farms={ai._need_wood_for_age_up_farms()} "
                            f"farm_w={ai._age_up_farm_wood_reserve()} "
                            f"cult_wood={ai._cultivate_missing_wood()} "
                            f"ageup_food={ai._age_up_needs_food()} "
                            f"harvest_food={ai._has_harvestable_food_buildings()} "
                            f"plan_res={ai._plan_expensive_wood_reserve(ignore_age_defer=True)}"
                        )
                    except Exception as e:
                        flags = f"ERR {e}"
                    print(f"t={_fmt(world.time)} w={res[1]/1000:.0f} f={res[2]/1000:.0f} "
                          f"ln={getattr(ai,'_line_nb',-1)} "
                          f"farms={[(int(getattr(f,'resource_qty',0)), getattr(f,'current_production_mode',None)) for f in farms]}")
                    print(f"    {flags}")
                    print(f"    assign={dict(assign)}")
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
