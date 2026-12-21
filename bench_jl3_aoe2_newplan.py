#!/usr/bin/env python3
"""aoe2 / jl3: 实验 —— 把 intermediate 计划的黑暗时代波次拆开，验证进攻时机。"""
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


NEW_PLANS = {
    "franks_intermediate": [
        "def franks_intermediate",
        "defeat_score 20",
        "counter_skill 50",
        "starting_resources 100 200 0 200",
        "watchdog 720",
        "constant_attacks 1",
        "research 1",
        "workers 16",
        "attack_ratio 120",
        "label fi1",
        "get 8 peasant",
        "get 6 militia",
        "attack",
        "get 4 scout_cavalry 8 aoe_archer",
        "attack",
        "get 14 peasant 12 aoe_knight 8 throwing_axeman 3 battering_ram",
        "attack",
        "get 4 battering_ram 2 mangonel",
        "attack",
        "goto fi1",
    ],
    "chinese_intermediate": [
        "def chinese_intermediate",
        "defeat_score 20",
        "counter_skill 50",
        "starting_resources 100 200 0 200",
        "watchdog 720",
        "constant_attacks 1",
        "research 1",
        "workers 16",
        "attack_ratio 120",
        "label ci1",
        "get 12 chinese_villager",
        "get 4 militia",
        "attack",
        "get 8 aoe_archer",
        "attack",
        "get 16 chinese_villager 8 aoe_knight 8 chu_ko_nu 3 battering_ram",
        "attack",
        "get 4 battering_ram 2 mangonel",
        "attack",
        "goto ci1",
    ],
    "mongols_intermediate": [
        "def mongols_intermediate",
        "defeat_score 20",
        "counter_skill 50",
        "starting_resources 100 200 0 200",
        "watchdog 720",
        "constant_attacks 1",
        "research 1",
        "workers 16",
        "attack_ratio 120",
        "label mi1",
        "get 8 mongol_herdsman",
        "get 4 militia",
        "attack",
        "get 6 aoe_archer 3 scout_cavalry",
        "attack",
        "get 14 mongol_herdsman 8 cavalry_archer 8 aoe_knight 8 mangudai 3 battering_ram",
        "attack",
        "get 4 battering_ram 2 mangonel",
        "attack",
        "goto mi1",
    ],
}


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=22.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--every", type=float, default=60.0)
    p.add_argument("--newplan", action="store_true")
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
                if getattr(c.client, "AI_type", None) == "intermediate"
            ]
            if args.newplan:
                for ai in comps:
                    plan = NEW_PLANS.get(ai.AI_type)
                    if plan:
                        ai._plan = list(plan)
                        ai._line_nb = 0
            interval = int(args.every * 1000)
            last = -1
            first_attack = {}
            while world.time < limit:
                world.update()
                for ai in comps:
                    if ai.AI_type in first_attack:
                        continue
                    # 检测 AI 是否已派兵进攻玩家
                    for u in list(getattr(ai, "units", ()) or ()):
                        o = getattr(u, "orders", None) or ()
                        if o and getattr(o[0], "keyword", None) in (
                            "attack",
                            "auto_attack",
                        ):
                            tgt = getattr(o[0], "target", None)
                            if tgt is not None and getattr(tgt, "player", None) is not None:
                                pl = getattr(tgt, "player", None)
                                if getattr(pl, "faction", None) == "britons" or pl in world.players[:1]:
                                    first_attack[ai.AI_type] = world.time
                                    break
                if world.time - last >= interval:
                    last = world.time
                    print(f"=== t={_fmt(world.time)} ===")
                    for ai in comps:
                        res = list(ai.resources)
                        up = sorted(getattr(ai, "upgrades", ()) or ())
                        army = [
                            u
                            for u in list(ai.units)
                            if not getattr(u, "is_a_building", False)
                            and not (
                                {"peasant", "villager", "herdsman"}
                                & set(getattr(u, "expanded_is_a", ()) or ())
                            )
                        ]
                        print(
                            f"  {ai.faction}: ln={getattr(ai,'_line_nb',-1)} "
                            f"w={res[1]/1000:.0f} f={res[2]/1000:.0f} "
                            f"up={up} army={len(army)}"
                        )
                    sys.stdout.flush()
            print("first_attack:", {k: _fmt(v) for k, v in first_attack.items()})
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
