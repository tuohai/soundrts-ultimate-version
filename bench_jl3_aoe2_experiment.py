#!/usr/bin/env python3
"""aoe2 / jl3：根因验证实验。

A) 抬高农民人口上限 / 加速升时代 -> 看 AI 能否出兵进攻
B) 禁用 "为兵营存木头" 的保护 -> 看 farm 能否重新种植
"""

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
    if ms is None:
        return "-"
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


def _build(seed, ai_count=3):
    from soundrts.lib.nofloat import PRECISION
    from soundrts.lib.resource import res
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
    factions = ["britons", "franks", "chinese"]
    for i in range(ai_count):
        c = DummyClient("intermediate")
        c.faction = factions[i % len(factions)]
        c.alliance = str(i + 2)
        clients.append(c)
    world.populate_map(clients, random_starts=False, equivalents=True)
    return world


def _run(seed, limit_ms, mode, ai_count=3):
    from soundrts.worldplayercomputer import Computer

    world = _build(seed, ai_count)
    comps = [p for p in world.players if isinstance(p, Computer)][:ai_count]
    human = next(p for p in world.players if not isinstance(p, Computer))
    human_start = None
    for u in human.units:
        if getattr(u, "is_a_building", False):
            human_start = u.place
            break
    hp0 = {u.id: getattr(u, "hp", 0) for u in list(human.units)}
    log = {
        "attack_calls": 0, "send_units": 0,
        "first_enter": None, "first_damage": None,
        "feudal": [None] * ai_count, "barracks": [None] * ai_count,
        "first_fighter": [None] * ai_count,
    }
    for i, c in enumerate(comps):
        o_ea = c._eventually_attack
        o_su = c._send_units

        def ea(places, c=c, i=i, o_ea=o_ea):
            log["attack_calls"] += 1
            return o_ea(places)

        def su(units, place, c=c, o_su=o_su):
            log["send_units"] += len(list(units or ()))
            return o_su(units, place)

        c._eventually_attack = ea
        c._send_units = su

    def patch_mode():
        if mode == "no-wood-stash":
            # 让 AI 不再为兵营保留 175 木头
            from soundrts.worldplayercomputer import Computer as C

            C._plan_expensive_wood_reserve = lambda self, ignore_age_defer=False: 0
        elif mode == "more-workers":
            for c in comps:
                c.nb_workers_to_get = 30
                c._target_townhalls = 3

    patch_mode()

    for _ in range(5):
        world.update()
    t0 = world.time
    while world.time < limit_ms:
        world.update()
        for i, c in enumerate(comps):
            if log["feudal"][i] is None and "feudal_age" in (
                getattr(c, "upgrades", ()) or ()
            ):
                log["feudal"][i] = world.time
            if log["barracks"][i] is None:
                for u in list(c.units):
                    tn = getattr(u, "type_name", "")
                    if getattr(u, "is_a_building", False) and (
                        "barracks" in tn or tn in ("archery_range", "stables")
                    ):
                        log["barracks"][i] = world.time
                        break
            if log["first_fighter"][i] is None:
                for u in list(c.units):
                    tn = getattr(u, "type_name", "")
                    if (
                        not getattr(u, "is_a_building", False)
                        and tn not in ("peasant", "chinese_villager", "frank_villager",
                                       "mongol_herdsman", "sheep", "deer", "boar")
                    ):
                        log["first_fighter"][i] = world.time
                        break
            if log["first_enter"] is None and human_start is not None:
                for c2 in comps:
                    for u in list(c2.units):
                        tn = getattr(u, "type_name", "")
                        if (
                            not getattr(u, "is_a_building", False)
                            and tn not in ("peasant", "chinese_villager", "frank_villager",
                                           "mongol_herdsman", "sheep", "deer", "boar")
                            and u.place is human_start
                        ):
                            log["first_enter"] = world.time
                            break
        if log["first_damage"] is None:
            cur = {u.id: getattr(u, "hp", 0) for u in list(human.units)}
            if any(uid not in cur or cur[uid] < v for uid, v in hp0.items()):
                log["first_damage"] = world.time
            hp0 = cur
        if getattr(human, "has_been_defeated", False):
            break
    return log


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=30.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--mode", default="baseline",
                   choices=["baseline", "no-wood-stash", "more-workers"])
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
            r = _run(args.seed, limit, args.mode)
            print(f"mode={args.mode} seed={args.seed}")
            print(f"  attack_calls={r['attack_calls']} send_units={r['send_units']}")
            print(f"  feudal={[ _fmt(x) for x in r['feudal'] ]}")
            print(f"  barracks={[ _fmt(x) for x in r['barracks'] ]}")
            print(f"  first_fighter={[ _fmt(x) for x in r['first_fighter'] ]}")
            print(f"  first_enter={_fmt(r['first_enter'])} "
                  f"first_damage={_fmt(r['first_damage'])}")
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
