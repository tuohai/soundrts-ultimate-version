#!/usr/bin/env python3
"""插桩：feudal_age 的 get() 何时被调用、advance 订单由谁执行、在哪。"""

from __future__ import annotations

import argparse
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
    p.add_argument("--minutes", type=float, default=14.0)
    args = p.parse_args()

    saved = sys.argv[:]
    sys.argv = [sys.argv[0]]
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
        from soundrts.worldunit.worldcreature import Creature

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

        orig_get = Computer.get

        def patched_get(self, nb, *types):
            if any(t == "feudal_age" for t in types):
                print(
                    f"  t={world.time/1000:7.1f}s [{self.faction}] get(feudal_age) "
                    f"res={list(self.resources or [])}",
                    flush=True,
                )
            return orig_get(self, nb, *types)

        Computer.get = patched_get

        orig_explore = Creature.do_auto_explore

        def patched_explore(self):
            orig_explore(self)
            if getattr(self, "player", None) in comps and self.player.faction == "franks":
                pass

        Creature.do_auto_explore = patched_explore

        print(f"=== strategy={args.strategy} seed={args.seed} ===")
        limit = int(args.minutes * 60 * 1000)
        ticks = int(limit / VIRTUAL_TIME_INTERVAL)
        for _ in range(ticks):
            world.update()
            for c in comps:
                for u in c.units:
                    for o in getattr(u, "orders", ()) or ():
                        if getattr(o, "keyword", None) == "advance":
                            t = getattr(o, "type", None)
                            tn = getattr(t, "__name__", None) or getattr(t, "type_name", None)
                            if tn == "feudal_age":
                                print(
                                    f"  t={world.time/1000:7.1f}s [{c.faction}] "
                                    f"advance订单 on {u.type_name}#{u.id} pos=({u.x},{u.y}) "
                                    f"place={u.place.id}",
                                    flush=True,
                                )
                                raise SystemExit(0)
    finally:
        sys.argv = saved


if __name__ == "__main__":
    main()
