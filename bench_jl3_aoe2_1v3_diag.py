#!/usr/bin/env python3
"""aoe2 / jl3 1v3: dump AI eco decision internals every N seconds."""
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
    p.add_argument("--minutes", type=float, default=20.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--every", type=float, default=2.0)
    p.add_argument("--ai", type=int, default=-1)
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
            interval = int(args.every * 60 * 1000)
            last = -1
            while world.time < limit:
                world.update()
                if world.time - last >= interval:
                    last = world.time
                    print(f"--- t={_fmt(world.time)} ---")
                    for i, c in enumerate(comps[:3]):
                        if args.ai >= 0 and i != args.ai:
                            continue
                        res = list(getattr(c, "resources", []) or [])
                        w = res[1] / 1000 if len(res) > 1 else 0
                        f = res[2] / 1000 if len(res) > 2 else 0
                        workers = list(getattr(c, "_workers", ()) or ())
                        farms = [
                            u
                            for u in list(c.units)
                            if getattr(u, "auto_cultivate", 0)
                        ]
                        fstate = [
                            (
                                int(getattr(u, "resource_qty", 0) / 1000),
                                getattr(u, "current_production_mode", None),
                                bool(getattr(u, "is_producing", False)),
                            )
                            for u in farms
                        ]
                        try:
                            keep = c._should_keep_farms_producing()
                        except Exception as e:
                            keep = f"ERR {e}"
                        try:
                            fs = c._dark_age_food_still_short()
                        except Exception as e:
                            fs = f"ERR {e}"
                        try:
                            bfe = c._before_first_expensive_food_age()
                        except Exception as e:
                            bfe = f"ERR {e}"
                        try:
                            phases = list(c._plan_unmet_phase_names(lookahead=True))
                        except Exception as e:
                            phases = [f"ERR {e}"]
                        try:
                            cap = c._wood_gather_worker_cap(len(workers))
                        except Exception as e:
                            cap = f"ERR {e}"
                        try:
                            wres = c._plan_expensive_wood_reserve(ignore_age_defer=True)
                        except Exception as e:
                            wres = f"ERR {e}"
                        try:
                            keep_lj = c._keep_lumberjacks()
                        except Exception as e:
                            keep_lj = f"ERR {e}"
                        onwood = c._count_gatherers_for_resource(1)
                        print(
                            f"  AI{i}({c.faction}) ln={getattr(c, '_line_nb', 0)} "
                            f"w={w:.0f} f={f:.0f} workers={len(workers)}"
                        )
                        print(
                            f"      keep_farms={keep} food_short={fs} before_exp={bfe} "
                            f"phases={phases}"
                        )
                        print(
                            f"      woodcap={cap} woodreserve={wres} keep_lj={keep_lj} "
                            f"onwood={onwood}"
                        )
                        print(f"      farms={fstate}")
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
