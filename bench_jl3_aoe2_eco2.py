#!/usr/bin/env python3
"""aoe2 / jl3: 诊断暗期经济 —— 农民数量、农场数、食物收入、工人订单。"""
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


def _counts(ai):
    c = Counter()
    for u in getattr(ai, "units", ()) or ():
        c[getattr(u, "type_name", "?")] += 1
    return c


def _states(ai):
    c = Counter()
    for u in getattr(ai, "_workers", ()) or ():
        orders = getattr(u, "orders", None) or ()
        if not orders:
            c["idle"] += 1
            continue
        o = orders[0]
        kw = getattr(o, "keyword", None)
        tgt = getattr(o, "target", None)
        if kw == "gather":
            c[f"g:{getattr(tgt, 'type_name', None)}"] += 1
        else:
            c[f"!{kw}"] += 1
    return dict(c)


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=15.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--every", type=float, default=60.0)
    p.add_argument("--faction", default=None)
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
            prev_food = {}
            interval = int(args.every * 1000)
            last = -1
            while world.time < limit:
                world.update()
                if world.time - last >= interval:
                    last = world.time
                    print(f"=== t={_fmt(world.time)} ===")
                    for ai in comps:
                        r = getattr(ai, "resources", None) or ()
                        f = r[2] if len(r) > 2 else 0
                        d = (f - prev_food.get(ai, f)) / 1000.0
                        prev_food[ai] = f
                        counts = _counts(ai)
                        print(
                            f"  {ai.faction}: line={getattr(ai,'_line_nb',None)} "
                            f"save={ai._saving_food_for_age()} "
                            f"f={f/1000:.0f} ({d:+.1f}/min) w={r[1]/1000:.0f} "
                            f"workers={len(getattr(ai,'_workers',()) or ())} "
                            f"vil={counts.get('frank_villager',0)+counts.get('chinese_villager',0)+counts.get('mongol_herdsman',0)} "
                            f"farms={counts.get('farm',0)} "
                            f"barracks={counts.get('barracks',0)+counts.get('frank_barracks',0)} "
                            f"states={_states(ai)}"
                        )
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
