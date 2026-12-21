#!/usr/bin/env python3
"""aoe2 / jl3 1v3 setup: per-AI plan line, worker count and defer reasons."""
from __future__ import annotations

import argparse
import logging
import os
import sys
import warnings
from collections import Counter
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
    p.add_argument("--minutes", type=float, default=26.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--every", type=float, default=4.0)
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
            from soundrts.worldunit import Soldier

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
                        units = list(c.units)
                        workers = list(getattr(c, "_workers", ()) or ())
                        soldiers = [u for u in units if isinstance(u, Soldier)]
                        bl = Counter(
                            getattr(u, "type_name", "?")
                            for u in units
                            if getattr(u, "is_a_building", False)
                        )
                        res = list(getattr(c, "resources", []) or [])
                        res_s = (
                            "/".join(str(int(r / 1000)) for r in res[:4])
                            if res
                            else "?"
                        )
                        plan = list(getattr(c, "_plan", ()) or ())
                        ln = getattr(c, "_line_nb", 0)
                        cur = plan[ln] if 0 <= ln < len(plan) else "?"
                        saving = c._saving_food_for_age()
                        defers = []
                        for tok in ("peasant", "militia", "aoe_archer"):
                            try:
                                d = c._defer_plan_get_token(
                                    tok, saving_for_feudal=saving
                                )
                            except Exception as exc:
                                d = f"ERR {exc}"
                            defers.append(
                                f"{tok}={'DEF' if d is True else ('ok' if d is False else d)}"
                            )
                        print(
                            f"  AI{i}({c.faction}) ln={ln} [{cur}] res={res_s} "
                            f"up={sorted(getattr(c, 'upgrades', []) or [])}"
                        )
                        print(
                            f"      workers={len(workers)} "
                            f"soldiers={Counter(getattr(u, 'type_name', '?') for u in soldiers)} "
                            f"blds={dict(bl)}"
                        )
                        print(
                            f"      saving_food={saving} "
                            f"before_exp={c._before_first_expensive_food_age()} "
                            f"wood_cap={c._wood_gather_worker_cap(len(workers))} "
                            f"keep_farms={c._should_keep_farms_producing()} "
                            f"hold_wk={c._should_hold_extra_workers(len(workers), c._primary_worker_type_name())} "
                            f"food_short={c._dark_age_food_still_short()} "
                            f"presence={len(getattr(c, '_enemy_presence', []) or [])} "
                            f"idle_fighters={len(c._idle_fighters)}"
                        )
                        print(f"      defer: {' '.join(defers)}")
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
