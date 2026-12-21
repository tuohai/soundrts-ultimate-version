#!/usr/bin/env python3
"""aoe2 / jl3：farm / 食物 / 采金 精细探针。"""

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
    for u in list(c.units):
        if getattr(u, "type_name", "") != "farm":
            continue
        print(
            f"      farm id={getattr(u,'id','?')} qty={int(getattr(u,'resource_qty',0))} "
            f"max={int(getattr(u,'resource_qty_max',0))} "
            f"prod={getattr(u,'is_producing',None)} "
            f"auto={getattr(u,'auto_cultivate',None)} "
            f"mode={getattr(u,'current_production_mode',None)} "
            f"orders={[getattr(o,'keyword','?') for o in (getattr(u,'orders',None) or ())]} "
            f"cost={getattr(u,'production_cost',None)}"
        )
    tg = Counter()
    for w in list(c.units):
        if getattr(w, "is_a_building", False):
            continue
        o = getattr(w, "orders", None)
        if not o:
            continue
        o0 = o[0]
        tgt = getattr(o0, "target", None)
        tg[(getattr(w, "type_name", "?"),
            getattr(o0, "keyword", "?"),
            getattr(tgt, "type_name", None),
            getattr(tgt, "resource_type", None))] += 1
    for k, v in sorted(tg.items(), key=lambda x: str(x[0])):
        print(f"      worker {k} x{v}")
    try:
        print(f"      keep_farms={c._should_keep_farms_producing()} "
              f"keep_lumberjacks={c._keep_lumberjacks()} "
              f"wood_cap={c._wood_gather_worker_cap(len(getattr(c,'_workers',()) or ()))} "
              f"before_first_age={c._before_first_expensive_food_age()} "
              f"need_wood_farms={c._need_wood_for_age_up_farms()}")
    except Exception as e:
        print(f"      flags ERR {e}")
    # perception 里真实的敌方（非自己）
    real = Counter()
    for o in list(getattr(c, "perception", ()) or ()):
        pl = getattr(o, "player", None)
        if pl is not None and pl is not c:
            real[(getattr(pl, "faction", "?"), getattr(o, "type_name", "?"))] += 1
    print(f"      real_enemy_perception={dict(real)}")


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=32.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--every", type=float, default=5.0)
    p.add_argument("--until", type=float, default=20.0)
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
