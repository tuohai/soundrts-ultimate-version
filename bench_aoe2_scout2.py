#!/usr/bin/env python3
"""aoe2 / jl3：为什么观察了全部 49 格却 21 分钟才看到人类？"""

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


def _run(map_path, seed, limit_ms):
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
    ai = DummyClient("intermediate")
    ai.faction = "britons"
    ai.alliance = "2"
    world.populate_map([human, ai], random_starts=False, equivalents=True)

    comp = next(p for p in world.players if isinstance(p, Computer))
    hp = next(p for p in world.players if not isinstance(p, Computer))

    print(f"players_starts={[getattr(s,'name','?') for s in world.players_starts]}")
    print(f"human start_place={getattr(getattr(hp,'start_place',None),'name','?')}")
    print(f"ai    start_place={getattr(getattr(comp,'start_place',None),'name','?')}")
    print(f"human units={[(getattr(u,'type_name','?'), getattr(getattr(u,'place',None),'name','?')) for u in hp.units]}")
    print(f"ai    units={[(getattr(u,'type_name','?'), getattr(getattr(u,'place',None),'name','?')) for u in comp.units]}")
    obs = comp.strictly_observed_before_squares
    print(f"ai observed init={[getattr(s,'name','?') for s in obs]}")
    hpplace = getattr(hp, "start_place", None)
    print(f"human place in observed? {hpplace in obs if hpplace else '?'}")

    seen_at = None
    last = -1
    interval = 120000
    while world.time < limit_ms:
        world.update()
        if seen_at is None:
            for o in getattr(comp, "perception", ()) or ():
                if getattr(o, "player", None) is hp:
                    seen_at = world.time
                    break
        if world.time - last >= interval:
            last = world.time
            obs = comp.strictly_observed_before_squares
            names = sorted(getattr(s, "name", "?") for s in obs)
            per = Counter()
            for o in getattr(comp, "perception", ()) or ():
                pl = getattr(o, "player", None)
                per[(getattr(pl, "faction", "?"), getattr(o, "type_name", "?"))] += 1
            mem = Counter()
            for o in getattr(comp, "memory", ()) or ():
                pl = getattr(o, "player", None)
                mem[(getattr(pl, "faction", "?"), getattr(o, "type_name", "?"))] += 1
            print(f"t={_fmt(world.time)} seen={_fmt(seen_at)} "
                  f"observed={len(obs)}{names if len(names) <= 12 else names[:12]}")
            print(f"    perception={dict(per)}")
            print(f"    memory={dict(mem)}")
            sys.stdout.flush()
    return seen_at


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=24.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--map", default="jl3")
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
            mp = _HERE / "mods" / "aoe2" / "multi" / f"{args.map}.txt"
            seen = _run(mp, args.seed, limit)
            print(f"RESULT {args.map} seed={args.seed} seen_human={_fmt(seen)}")
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
