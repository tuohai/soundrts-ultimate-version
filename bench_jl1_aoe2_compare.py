#!/usr/bin/env python3
"""精确对照：per-player 食物曲线 + advance 订单时刻（base vs cum 探索策略）。"""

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
    p.add_argument("--minutes", type=float, default=15.0)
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

        def adv_types(c):
            out = []
            for u in c.units:
                for o in getattr(u, "orders", ()) or ():
                    if getattr(o, "keyword", None) == "advance":
                        t = getattr(o, "type", None)
                        out.append(
                            getattr(t, "__name__", None)
                            or getattr(t, "type_name", None)
                            or "?"
                        )
            return out

        print(f"=== strategy={args.strategy} seed={args.seed} ===")
        limit = int(args.minutes * 60 * 1000)
        ticks = int(limit / VIRTUAL_TIME_INTERVAL)
        last = 0
        for _ in range(ticks):
            world.update()
            if world.time - last > 20000:
                last = world.time
                parts = []
                for c in comps:
                    g = sum(
                        1
                        for u in c.units
                        if getattr(u, "orders", None)
                        and getattr(u.orders[0], "keyword", None) == "gather"
                    )
                    e = sum(
                        1
                        for u in c.units
                        if getattr(u, "orders", None)
                        and getattr(u.orders[0], "keyword", None) == "auto_explore"
                    )
                    parts.append(
                        f"[{c.faction}] food={c.resources[2]} gold={c.resources[0]} "
                        f"wood={c.resources[1]} g={g} e={e} line={c._line_nb} adv={adv_types(c)}"
                    )
                print(f"t={world.time/1000:7.1f}s  " + " | ".join(parts), flush=True)
            if any(
                "feudal_age" in adv_types(c) for c in comps
            ):
                print(f"  t={world.time/1000:7.1f}s  feudal advance 已下达")
                for c in comps:
                    print(f"      {c.faction}: food={c.resources[2]} adv={adv_types(c)}")
                break
        else:
            print("  超时")
    finally:
        sys.argv = saved


if __name__ == "__main__":
    main()
