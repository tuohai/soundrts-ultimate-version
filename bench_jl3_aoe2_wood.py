#!/usr/bin/env python3
"""aoe2 / jl3：木材采集探针 —— 采木工人在哪、采什么、多久回来一次。"""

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


def _build(seed):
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
    for i, fac in enumerate(["britons", "franks", "chinese"]):
        c = DummyClient("intermediate")
        c.faction = fac
        c.alliance = str(i + 2)
        clients.append(c)
    world.populate_map(clients, random_starts=False, equivalents=True)
    return world


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=16.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--every", type=float, default=2.0)
    p.add_argument("--ai", type=int, default=0)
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
                p
                for p in world.players
                if isinstance(p, Computer)
                and getattr(p, "AI_type", None) == "intermediate"
            ]
            c = comps[args.ai]
            print(
                "start place:",
                getattr(getattr(c, "start_place", None), "name", "?"),
                flush=True,
            )
            # 出生格附近的所有格子
            sp = getattr(c, "start_place", None)
            if sp is not None:
                for nb in getattr(sp, "neighbors", ()) or ():
                    print(
                        "  neighbor",
                        getattr(nb, "name", "?"),
                        "deposits:",
                        [
                            (
                                getattr(d, "type_name", "?"),
                                getattr(d, "qty", 0),
                            )
                            for d in getattr(nb, "deposits", ()) or ()
                        ],
                    )
            interval = int(args.every * 60 * 1000)
            last = -1
            while world.time < limit:
                world.update()
                if world.time - last >= interval:
                    last = world.time
                    res = list(getattr(c, "resources", []) or [])
                    w = res[1] / 1000 if len(res) > 1 else 0
                    print(f"--- t={_fmt(world.time)} wood={w:.0f} ---")
                    for u in getattr(c, "_workers", ()) or ():
                        o = getattr(u, "orders", None) or []
                        kw = getattr(o[0], "keyword", "idle") if o else "idle"
                        tgt = getattr(o[0], "target", None) if o else None
                        tdesc = "-"
                        if tgt is not None:
                            tdesc = (
                                f"{getattr(tgt, 'type_name', '?')}@"
                                f"{getattr(getattr(tgt, 'place', None), 'name', '?')}"
                            )
                        cargo = getattr(u, "cargo", None)
                        print(
                            f"    w#{getattr(u,'id','?')} place={getattr(getattr(u,'place',None),'name','?')} "
                            f"order={kw} tgt={tdesc} cargo={cargo}"
                        )
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
