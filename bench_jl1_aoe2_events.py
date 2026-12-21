#!/usr/bin/env python3
"""base vs cum：aoe2 jl1 逐事件对比（采集/建造/战斗/死亡）。"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.chdir(_HERE)


def _install(strategy):
    from soundrts.worldunit.worldcreature import Creature

    if strategy == "base":
        return

    def _cum(self, max_n: int = 10):
        player = self.player
        observed = player.strictly_observed_before_squares
        return [p for p in player.world.squares if p not in observed][:max_n]

    Creature._pick_unknown_squares = _cum


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--strategy", default="base")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--minutes", type=float, default=13.0)
    p.add_argument("--out", default="")
    args = p.parse_args()

    saved = sys.argv[:]
    sys.argv = [sys.argv[0]]
    events = []
    try:
        import logging

        logging.disable(logging.WARNING)
        from soundrts import config
        from soundrts.definitions import VIRTUAL_TIME_INTERVAL
        from soundrts.lib.nofloat import PRECISION as P
        from soundrts.lib.resource import res
        from soundrts.world import World
        from soundrts.worldclient import DummyClient
        from soundrts.worldplayercomputer import Computer

        config.debug_mode = 0
        config.mods = "aoe2"
        res.set_mods("aoe2")
        res.load_rules_and_ai()
        _install(args.strategy)

        text = (_HERE / "mods" / "aoe2" / "multi" / "jl1.txt").read_text(encoding="utf-8")
        world = World([], args.seed)
        world._parse_map(text)
        world.square_width = int(world.square_width * P)
        world._build_map()
        p1 = DummyClient("intermediate")
        p1.faction = "britons"
        p1.alliance = "1"
        p2 = DummyClient("intermediate")
        p2.faction = "franks"
        p2.alliance = "2"
        world.populate_map([p1, p2], random_starts=False, equivalents=True)

        comps = [
            p
            for p in world.players
            if isinstance(p, Computer) and getattr(p, "AI_type", None) == "intermediate"
        ]
        fac = {id(c): c.faction for c in comps}

        def snap(c):
            out = []
            for u in c.units:
                o = u.orders[0] if getattr(u, "orders", None) else None
                out.append(
                    (
                        getattr(u, "type_name", "?"),
                        getattr(o, "keyword", None),
                        getattr(getattr(o, "target", None), "name", None)
                        if o is not None
                        else None,
                    )
                )
            out.sort(key=lambda x: tuple(str(i) for i in x))
            return out

        prev = {id(c): snap(c) for c in comps}
        prev_res = {id(c): tuple(c.resources) for c in comps}
        limit = int(args.minutes * 60 * 1000)
        ticks = int(limit / VIRTUAL_TIME_INTERVAL)
        for _ in range(ticks):
            world.update()
            for c in comps:
                cur = snap(c)
                if cur != prev[id(c)]:
                    for a, b in zip(prev[id(c)], cur):
                        if a != b:
                            events.append(
                                [round(world.time / 1000, 1), fac[id(c)], "unit", a, b]
                            )
                    prev[id(c)] = cur
                r = tuple(c.resources)
                if r != prev_res[id(c)]:
                    events.append(
                        [
                            round(world.time / 1000, 1),
                            fac[id(c)],
                            "res",
                            list(prev_res[id(c)]),
                            list(r),
                        ]
                    )
                    prev_res[id(c)] = r
    finally:
        sys.argv = saved

    out = args.out or f"_aoe2_events_{args.strategy}.json"
    Path(out).write_text(json.dumps(events, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {len(events)} events -> {out}")


if __name__ == "__main__":
    main()
