#!/usr/bin/env python3
"""aoe2 模组：jl1 vs jl3 对照（1 人类 + 1 中级电脑）。"""

from __future__ import annotations

import argparse
import logging
import os
import sys
import warnings
from collections import Counter
from pathlib import Path

_HERE = Path(__file__).resolve().parent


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


NON_FIGHTER = {
    "peasant", "chinese_villager", "frank_villager", "mongol_herdsman",
    "sheep", "deer", "boar", "cow",
}


def _run(map_path, seed, limit_ms, ai_count=1):
    from soundrts.lib.nofloat import PRECISION
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient
    from soundrts.worldplayercomputer import Computer

    world = World(
        [
            ("players", ["no_enemy_player_left"], ["victory"]),
            ("players", ["no_building_left"], ["defeat"]),
            ("computers", ["no_unit_left"], ["defeat"]),
        ],
        seed,
    )
    world._parse_map(map_path.read_text(encoding="utf-8"))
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

    comps = [p for p in world.players if isinstance(p, Computer)][:ai_count]
    human = next(p for p in world.players if not isinstance(p, Computer))
    log = {
        "feudal": [None] * ai_count,
        "barracks": [None] * ai_count,
        "first_fighter": [None] * ai_count,
        "first_enter": None,
        "first_damage": None,
        "send_units": 0,
        "attack_calls": 0,
        "seen_human": [None] * ai_count,
        "wood_trace": [],
        "food_trace": [],
    }
    for i, c in enumerate(comps):
        o_ea = c._eventually_attack
        o_su = c._send_units

        def ea(places, o_ea=o_ea):
            log["attack_calls"] += 1
            return o_ea(places)

        def su(units, place, o_su=o_su):
            log["send_units"] += len(list(units or ()))
            return o_su(units, place)

        c._eventually_attack = ea
        c._send_units = su

    human_start = None
    for u in human.units:
        if getattr(u, "is_a_building", False):
            human_start = u.place
            break
    hp0 = {u.id: getattr(u, "hp", 0) for u in list(human.units)}

    last = -1
    interval = 120000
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
                    if (
                        not getattr(u, "is_a_building", False)
                        and getattr(u, "type_name", "") not in NON_FIGHTER
                    ):
                        log["first_fighter"][i] = world.time
                        break
            if log["seen_human"][i] is None:
                for o in getattr(c, "perception", ()) or ():
                    if getattr(o, "player", None) is human:
                        log["seen_human"][i] = world.time
                        break
        if log["first_enter"] is None and human_start is not None:
            for c2 in comps:
                for u in list(c2.units):
                    if (
                        not getattr(u, "is_a_building", False)
                        and getattr(u, "type_name", "") not in NON_FIGHTER
                        and u.place is human_start
                    ):
                        log["first_enter"] = world.time
                        break
        if log["first_damage"] is None:
            cur = {u.id: getattr(u, "hp", 0) for u in list(human.units)}
            if any(uid not in cur or cur[uid] < v for uid, v in hp0.items()):
                log["first_damage"] = world.time
            hp0 = cur
        if world.time - last >= interval:
            last = world.time
            c0 = comps[0]
            r = list(getattr(c0, "resources", []) or [])
            log["wood_trace"].append(
                (world.time, int(r[1] / 1000) if len(r) > 1 else 0,
                 int(r[2] / 1000) if len(r) > 2 else 0)
            )
        if getattr(human, "has_been_defeated", False):
            break
    return log


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=30.0)
    p.add_argument("--seeds", default="42,43")
    p.add_argument("--ai-count", type=int, default=1)
    p.add_argument("--maps", default="jl1,jl3")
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
            for m in args.maps.split(","):
                mp = _HERE / "mods" / "aoe2" / "multi" / f"{m.strip()}.txt"
                for seed in [int(x) for x in args.seeds.split(",") if x.strip()]:
                    r = _run(mp, seed, limit, args.ai_count)
                    print(f"--- {m.strip()} seed={seed} ai={args.ai_count} ---")
                    print(f"  seen_human={[_fmt(x) for x in r['seen_human']]}")
                    print(f"  feudal={[_fmt(x) for x in r['feudal']]}")
                    print(f"  barracks={[_fmt(x) for x in r['barracks']]}")
                    print(f"  first_fighter={[_fmt(x) for x in r['first_fighter']]}")
                    print(f"  first_enter={_fmt(r['first_enter'])} "
                          f"first_damage={_fmt(r['first_damage'])}")
                    print(f"  attack_calls={r['attack_calls']} send_units={r['send_units']}")
                    if args.ai_count == 1:
                        print(
                            "  wood/food: "
                            + " ".join(
                                f"{_fmt(t)}:{w}/{f}" for t, w, f in r["wood_trace"]
                            )
                        )
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
