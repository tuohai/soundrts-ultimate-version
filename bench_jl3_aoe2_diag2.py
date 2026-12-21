#!/usr/bin/env python3
"""aoe2 / jl3: 诊断黑暗时代食物引擎为何停滞（每分钟打印决策细节）。"""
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
    from soundrts.lib.nofloat import PRECISION as P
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
    world.square_width = int(world.square_width * P)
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


def _worker_states(ai):
    out = []
    for u in getattr(ai, "_workers", ()) or ():
        orders = getattr(u, "orders", None) or ()
        if not orders:
            out.append("idle")
            continue
        o = orders[0]
        kw = getattr(o, "keyword", None)
        tgt = getattr(o, "target", None)
        out.append(f"{kw}:{getattr(tgt, 'type_name', None)}")
    return out


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=14.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--every", type=float, default=60.0)
    p.add_argument("--faction", default="franks")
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
            world = _build(args.seed)
            comps = [
                c
                for c in world.players
                if getattr(c.client, "AI_type", None) == "intermediate"
            ]
            if args.faction:
                comps = [c for c in comps if c.faction == args.faction]
            interval = int(args.every * 1000)
            last = -1
            while world.time < limit:
                world.update()
                if world.time - last >= interval:
                    last = world.time
                    for ai in comps:
                        r = getattr(ai, "resources", None) or ()
                        nw = len(getattr(ai, "_workers", ()) or ())
                        try:
                            ratio_w = ai._resource_need_ratio(1)
                            ratio_f = ai._resource_need_ratio(2)
                        except Exception:
                            ratio_w = ratio_f = "?"
                        try:
                            cap = ai._wood_gather_worker_cap(nw)
                        except Exception:
                            cap = "?"
                        try:
                            hold = ai._should_hold_extra_workers(nw, "peasant")
                        except Exception:
                            hold = "?"
                        try:
                            outr = ai._dark_age_food_outranks_wood()
                        except Exception:
                            outr = "?"
                        try:
                            cmw = ai._cultivate_missing_wood()
                        except Exception:
                            cmw = "?"
                        try:
                            keep = ai._keep_lumberjacks()
                        except Exception:
                            keep = "?"
                        farms = [
                            u
                            for u in getattr(ai, "units", ()) or ()
                            if getattr(u, "type_name", None) == "farm"
                        ]
                        farm_info = [
                            f"qty={getattr(u, 'resource_qty', 0) / 1000:.0f}"
                            f"/{getattr(u, 'resource_volume_max', 0) / 1000:.0f}"
                            f"prod={getattr(u, 'is_producing', None)}"
                            for u in farms
                        ]
                        print(
                            f"=== t={_fmt(world.time)} {ai.faction} "
                            f"f={r[2] / 1000:.0f} w={r[1] / 1000:.0f} "
                            f"workers={nw} line={getattr(ai, '_line_nb', None)} "
                            f"save={ai._saving_food_for_age()} "
                            f"hold={hold} cap={cap} ratio_w={ratio_w} ratio_f={ratio_f} "
                            f"foodout={outr} cultivate_wood={cmw} keep_lj={keep} "
                            f"farms={farm_info} "
                            f"states={_worker_states(ai)}"
                        )
                        sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
