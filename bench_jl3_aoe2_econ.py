#!/usr/bin/env python3
"""aoe2 / jl3：食物/木头/兵营 生产链路探针。"""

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


def _dump(c, t):
    res = list(getattr(c, "resources", []) or [])
    res_s = "/".join(str(int(r / 1000)) for r in res[:4]) if res else "?"
    print(f"  AI({c.faction}) t={_fmt(t)} res(g/w/f/s)={res_s} "
          f"up={sorted(getattr(c,'upgrades',[]) or [])}")
    farms = []
    for u in list(c.units):
        if getattr(u, "type_name", "") == "farm":
            farms.append(
                f"qty={int(getattr(u, 'resource_qty', 0) / 1000)}"
                f"/{int(getattr(u, 'resource_qty_max', 175) / 1000)}"
                f" prod={getattr(u, 'is_producing', None)}"
                f" mode={getattr(u, 'current_production_mode', None)}"
            )
    print(f"      farms({len(farms)}): {farms}")
    # 工人采集目标
    tg = Counter()
    for w in list(c.units):
        if getattr(w, "is_a_building", False):
            continue
        o = getattr(w, "orders", None)
        if not o:
            continue
        o0 = o[0]
        kw = getattr(o0, "keyword", "?")
        tgt = getattr(o0, "target", None)
        rt = getattr(tgt, "resource_type", None) or getattr(tgt, "type_name", None)
        tg[(getattr(w, "type_name", "?"), kw, rt)] += 1
    for k, v in sorted(tg.items(), key=lambda x: str(x[0])):
        print(f"      worker {k} x{v}")
    # 军事建筑
    mil = [
        getattr(u, "type_name", "?")
        for u in list(c.units)
        if getattr(u, "is_a_building", False)
        and "barracks" in getattr(u, "type_name", "")
        or getattr(u, "type_name", "") in ("archery_range", "stables")
    ]
    print(f"      mil_buildings={mil}")
    # 战斗单位
    fighters = [
        getattr(u, "type_name", "?")
        for u in list(c.units)
        if not getattr(u, "is_a_building", False)
        and getattr(u, "type_name", "") not in ("peasant", "chinese_villager",
                                               "frank_villager", "mongol_herdsman")
    ]
    print(f"      fighters={Counter(fighters)}")
    # 敌方感知
    ep = []
    for o in list(getattr(c, "perception", ()) or ()):
        pl = getattr(o, "player", None)
        if pl is not None and getattr(pl, "neutral", False) is False:
            ep.append(getattr(o, "type_name", "?"))
    print(f"      perception_enemy={Counter(ep)}  "
          f"_enemy_presence={len(getattr(c,'_enemy_presence',()) or ())}")
    # 计划
    plan = list(getattr(c, "_plan", ()) or ())
    ln = getattr(c, "_line_nb", 0)
    print(f"      plan ln={ln} cur=[{plan[ln] if 0 <= ln < len(plan) else '?'}]")


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=32.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--every", type=float, default=4.0)
    p.add_argument("--until", type=float, default=32.0)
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

            world = _build(args.seed, 3)
            comps = [p for p in world.players if isinstance(p, Computer)][:3]
            interval = int(args.every * 60 * 1000)
            until = int(args.until * 60 * 1000)
            last = -1
            while world.time < limit:
                world.update()
                if world.time <= until and world.time - last >= interval:
                    last = world.time
                    print(f"===== t={_fmt(world.time)} =====")
                    for c in comps:
                        _dump(c, world.time)
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
