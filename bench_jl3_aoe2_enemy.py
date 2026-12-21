#!/usr/bin/env python3
"""aoe2 / jl3: 三个中级 AI 的敌我感知与互相攻击情况。"""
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
    p.add_argument("--minutes", type=float, default=16.0)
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
            world = _build(args.seed)
            comps = [
                c
                for c in world.players
                if getattr(c.client, "AI_type", None) == "intermediate"
            ]
            human = world.players[0]
            human_places = set(u.place.id for u in human.units if u.place)
            interval = int(args.every * 1000)
            last = -1
            while world.time < limit:
                world.update()
                if world.time - last >= interval:
                    last = world.time
                    print(f"=== t={_fmt(world.time)} ===")
                    for ai in comps:
                        from soundrts.worldunit.worldsoldier import Soldier

                        soldiers = [
                            u for u in ai.units if isinstance(u, Soldier)
                        ]
                        idle = list(getattr(ai, "_idle_fighters", ()) or ())
                        seen_enemies = set()
                        for u in list(ai.perception) + list(ai.memory):
                            if u.place is None:
                                continue
                            if ai.is_an_enemy(u):
                                seen_enemies.add(u.place.id)
                        r = ai.resources or ()
                        print(
                            f"  {ai.faction}: line={ai._line_nb} "
                            f"f={r[2]/1000:.0f} w={r[1]/1000:.0f} "
                            f"soldiers={len(soldiers)} idle_fighters={len(idle)} "
                            f"known_enemy_squares={len(seen_enemies)} "
                            f"enemy_menace={ai.enemy_menace} "
                            f"attack_ratio={ai._attack_ratio} "
                            f"up={list(ai.upgrades)}"
                        )
                        for s in soldiers:
                            orders = getattr(s, "orders", None) or ()
                            kw = getattr(orders[0], "keyword", None) if orders else None
                            tgt = getattr(orders[0], "target", None) if orders else None
                            tp = getattr(tgt, "place", None)
                            mark = ""
                            if tp is not None and getattr(tp, "id", None) in human_places:
                                mark = " <HUMAN>"
                            print(
                                f"      {getattr(s,'type_name','?')} {kw} -> "
                                f"{getattr(tgt,'type_name',None)}{mark}"
                            )
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
