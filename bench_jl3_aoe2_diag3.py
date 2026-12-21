#!/usr/bin/env python3
"""aoe2 / jl3: 逐分钟统计 AI 的食物收入/支出、工人分工与计划行进度。"""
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


def _worker_targets(ai):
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
            c["g:" + str(getattr(tgt, "type_name", None))] += 1
        else:
            c[str(kw)] += 1
    return dict(c)


def _units(ai):
    c = Counter()
    for u in getattr(ai, "units", ()) or ():
        c[getattr(u, "type_name", "?")] += 1
    return dict(c)


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=16.0)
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
            prev_units = {}
            prev_food = {}
            prev_gold = {}
            while world.time < limit:
                world.update()
                if world.time - last >= interval:
                    last = world.time
                    for ai in comps:
                        r = getattr(ai, "resources", None) or ()
                        f = r[2] if len(r) > 2 else 0
                        g = r[0] if len(r) > 0 else 0
                        df = f - prev_food.get(ai, f)
                        dg = g - prev_gold.get(ai, g)
                        prev_food[ai] = f
                        prev_gold[ai] = g
                        pop = _units(ai)
                        pu = prev_units.get(ai, {})
                        delta = {
                            k: pop.get(k, 0) - pu.get(k, 0)
                            for k in set(pop) | set(pu)
                            if pop.get(k, 0) != pu.get(k, 0)
                        }
                        prev_units[ai] = pop
                        plan = getattr(ai, "_plan", None) or ()
                        ln = getattr(ai, "_line_nb", 0)
                        line = plan[ln] if ln < len(plan) else None
                        try:
                            defer = ai._defer_plan_get_token("militia", saving_for_feudal=True)
                        except Exception:
                            defer = "?"
                        print(
                            f"=== t={_fmt(world.time)} {ai.faction} "
                            f"f={f / 1000:.0f}({df / 1000:+.0f}) g={g / 1000:.0f}({dg / 1000:+.0f}) "
                            f"w={r[1] / 1000:.0f} workers={len(getattr(ai, '_workers', ()) or ())} "
                            f"line={ln}:{line} "
                            f"save={ai._saving_food_for_age()} defer_militia={defer} "
                            f"targets={_worker_targets(ai)} dpop={delta}"
                        )
                        sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
