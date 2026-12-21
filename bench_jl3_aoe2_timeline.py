#!/usr/bin/env python3
"""aoe2 / jl3: 关键指标时间线 —— 人口、农场数、食物增速、时代、军队。"""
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


SOLDIER_HINTS = (
    "militia",
    "scout_cavalry",
    "aoe_archer",
    "aoe_knight",
    "longbowman",
    "throwing_axeman",
    "chu_ko_nu",
    "cavalry_archer",
    "mangudai",
    "cataphract",
    "militia",
)


def _tname(u):
    return getattr(u, "type_name", None) or getattr(
        getattr(u, "type", None), "type_name", "?"
    )


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=20.0)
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
            from soundrts.worldplayercomputer import Computer

            world = _build(args.seed)
            comps = [
                c
                for c in world.players
                if isinstance(c, Computer)
                and getattr(c.client, "AI_type", None) == "intermediate"
            ]
            prev_food = {id(c): 0.0 for c in comps}
            prev_t = 0
            interval = int(args.every * 1000)
            last = -1
            while world.time < limit:
                world.update()
                if world.time - last >= interval:
                    last = world.time
                    dt = (world.time - prev_t) / 1000.0
                    prev_t = world.time
                    print(f"=== t={_fmt(world.time)} ===")
                    for ai in comps:
                        res = list(ai.resources or [])
                        food = res[2] / 1000 if len(res) > 2 else 0
                        rate = (food - prev_food[id(ai)]) / dt if dt else 0
                        prev_food[id(ai)] = food
                        counts = {}
                        soldiers = 0
                        for u in getattr(ai, "units", ()) or ():
                            tn = _tname(u)
                            counts[tn] = counts.get(tn, 0) + 1
                            if any(h in tn for h in SOLDIER_HINTS):
                                soldiers += 1
                        pop = getattr(ai, "used_population", 0)
                        popmax = getattr(ai, "available_population", 0)
                        print(
                            f"  {ai.faction:9s} ln={ai._line_nb} "
                            f"food={food:.0f} (+{rate:.1f}/s) w={res[1]/1000:.0f} "
                            f"g={res[0]/1000:.0f} pop={pop}/{popmax} "
                            f"workers={len(getattr(ai, '_workers', ()) or ())} "
                            f"up={list(ai.upgrades)} soldiers={soldiers}"
                        )
                        print(
                            f"      farms={counts.get('farm', 0)} "
                            f"mill={counts.get('frank_mill', 0) + counts.get('mill', 0)} "
                            f"pasture={counts.get('pasture', 0)} "
                            f"house={counts.get('house', 0)} "
                            f"barracks={counts.get('frank_barracks', 0) + counts.get('chinese_barracks', 0) + counts.get('mongol_barracks', 0)}"
                        )
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
