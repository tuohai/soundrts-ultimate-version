#!/usr/bin/env python3
"""aoe2 / jl3: 打印 AI 工人当前采集目标分布，定位木材/食物优先级死锁。"""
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
    p.add_argument("--minutes", type=float, default=12.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--every", type=float, default=60.0)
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
            interval = int(args.every * 1000)
            last = -1
            while world.time < limit:
                world.update()
                if world.time - last >= interval:
                    last = world.time
                    print(f"=== t={_fmt(world.time)} ===")
                    for ai in comps:
                        res = getattr(ai, "resources", None) or ()
                        f = res[2] if len(res) > 2 else 0
                        w = res[1] if len(res) > 1 else 0
                        c = Counter()
                        details = []
                        for u in getattr(ai, "units", ()) or ():
                            if not getattr(u, "is_a_building", False) and type(
                                u
                            ).__name__ not in (
                                "Worker",
                            ) and not hasattr(u, "cargo"):
                                pass
                            orders = getattr(u, "orders", None) or ()
                            if not orders:
                                continue
                            o = orders[0]
                            kw = getattr(o, "keyword", None)
                            tgt = getattr(o, "target", None)
                            tn = getattr(tgt, "type_name", None)
                            if kw == "gather":
                                c[tn] += 1
                                details.append(f"{tn}")
                            else:
                                c[f"!{kw}"] += 1
                                details.append(f"!{kw}")
                        farms = [
                            getattr(u, "resource_qty", 0)
                            for u in getattr(ai, "units", ()) or ()
                            if getattr(u, "auto_cultivate", 0)
                        ]
                        print(
                            f"  {ai.faction}: f={f/1000:.0f} w={w/1000:.0f} "
                            f"line={getattr(ai,'_line_nb',None)} "
                            f"save={ai._saving_food_for_age()} "
                            f"needf={ai._need_wood_for_age_up_farms()} "
                            f"keep_lj={ai._keep_lumberjacks()} "
                            f"farms={farms} "
                            f"ratio_w={ai._resource_need_ratio(1)} "
                            f"ratio_f={ai._resource_need_ratio(2)} "
                            f"gathers={dict(c)}"
                        )
                        print(f"      {details}")
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
