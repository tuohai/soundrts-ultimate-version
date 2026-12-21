#!/usr/bin/env python3
"""aoe2 / jl3: farm lifecycle probe (qty/mode/orders + wood) for one AI."""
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
    p.add_argument("--every", type=float, default=1.0)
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
            c = comps[args.ai]
            interval = int(args.every * 60 * 1000)
            last = -1
            while world.time < limit:
                world.update()
                if world.time - last >= interval:
                    last = world.time
                    res = list(getattr(c, "resources", []) or [])
                    farms = [
                        u
                        for u in list(c.units)
                        if getattr(u, "auto_cultivate", 0)
                    ]
                    info = []
                    for u in farms:
                        info.append(
                            f"cls={type(u).__name__} tn={getattr(u,'type_name','?')}"
                            f" site={getattr(u,'is_a_building_site',None)}"
                            f" qty={int(getattr(u,'resource_qty',0)/1000)}"
                            f"/{int(getattr(u,'resource_volume_max',0)/1000)}"
                            f" mode={getattr(u,'current_production_mode',None)}"
                            f" prod={getattr(u,'is_producing',False)}"
                            f" orders={[getattr(o,'keyword','?') for o in (getattr(u,'orders',None) or ())]}"
                            f" stopped={getattr(u,'_user_manually_stopped',None)}"
                        )
                    try:
                        afford = [
                            c._can_afford_production_cost(u) for u in farms
                        ]
                    except Exception as e:
                        afford = f"ERR {e}"
                    try:
                        cmw = c._cultivate_missing_wood()
                    except Exception as e:
                        cmw = f"ERR {e}"
                    try:
                        far = c._age_up_farm_wood_reserve()
                    except Exception as e:
                        far = f"ERR {e}"
                    try:
                        wres = c._plan_expensive_wood_reserve(ignore_age_defer=True)
                    except Exception as e:
                        wres = f"ERR {e}"
                    print(
                        f"t={_fmt(world.time)} w={res[1]/1000:.0f} f={res[2]/1000:.0f} "
                        f"cult_missing_w={cmw} farm_reserve={far} plan_reserve={wres} "
                        f"afford={afford}"
                    )
                    for i in info:
                        print(f"      farm {i}")
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
