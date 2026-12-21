#!/usr/bin/env python3
"""精确对照 base vs cum：aoe2 jl1 的 villager/兵种/资源/战斗事件。"""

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

        print(f"=== strategy={args.strategy} seed={args.seed} ===")
        limit = int(args.minutes * 60 * 1000)
        ticks = int(limit / VIRTUAL_TIME_INTERVAL)
        last = 0
        for _ in range(ticks):
            world.update()
            if world.time - last > 45000:
                last = world.time
                for c in comps:
                    vil = sum(1 for u in c.units if "villager" in getattr(u, "type_name", "") or getattr(u, "type_name", "") == "peasant")
                    scout = sum(1 for u in c.units if "scout" in getattr(u, "type_name", ""))
                    army = [
                        u.type_name
                        for u in c.units
                        if getattr(u, "type_name", "") not in ("peasant", "frank_villager", "scout_cavalry", "sheep", "deer", "boar")
                    ]
                    print(
                        f"t={world.time/1000:7.1f}s [{c.faction}] res={list(c.resources)} "
                        f"vil={vil} scout={scout} army={sorted(set(army))} "
                        f"line={c._line_nb} pres={len(getattr(c,'_enemy_presence',None) or ())}",
                        flush=True,
                    )
    finally:
        sys.argv = saved


if __name__ == "__main__":
    main()
