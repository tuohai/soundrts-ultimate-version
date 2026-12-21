#!/usr/bin/env python3
"""aoe2 / jl3: 每个 AI 的工人分工（按采集目标统计）与生产队列。"""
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


def _tname(o):
    if o is None:
        return "?"
    return getattr(o, "type_name", None) or getattr(
        getattr(o, "type", None), "type_name", type(o).__name__
    )


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=20.0)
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
                if isinstance(c, Computer)
                and getattr(c.client, "AI_type", None) == "intermediate"
            ]
            interval = int(args.every * 1000)
            last = -1
            while world.time < limit:
                world.update()
                if world.time - last >= interval:
                    last = world.time
                    print(f"=== t={_fmt(world.time)} ===")
                    for ai in comps:
                        workers = list(getattr(ai, "_workers", ()) or ())
                        jobs = {}
                        for w in workers:
                            o = None
                            orders = getattr(w, "orders", ()) or ()
                            if orders:
                                o = orders[0]
                            kw = getattr(o, "keyword", None) if o else None
                            tgt = _tname(getattr(o, "target", None)) if o else None
                            key = f"{kw}:{tgt}"
                            jobs[key] = jobs.get(key, 0) + 1
                        res = list(getattr(ai, "resources", []) or [])
                        f = res[2] / 1000 if len(res) > 2 else 0
                        w_ = res[1] / 1000 if len(res) > 1 else 0
                        print(
                            f"  {ai.faction:9s} ln={ai._line_nb} f={f:.0f} w={w_:.0f} "
                            f"workers={len(workers)} up={list(ai.upgrades)}"
                        )
                        print(f"      jobs={jobs}")
                        print(
                            f"      food_thr={ai._resource_low_threshold(2)} "
                            f"target_farms={ai._target_resource_building_count(2)} "
                            f"wood_cap={ai._wood_gather_worker_cap(len(workers))} "
                            f"keep_lj={ai._keep_lumberjacks()} "
                            f"save_age={ai._saving_food_for_age()} "
                            f"needfood={ai._age_up_needs_food()}"
                        )
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
