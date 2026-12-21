#!/usr/bin/env python3
"""追踪 cum 策略下 res jl1 的探索路径与发现时刻。"""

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
    p.add_argument("--minutes", type=float, default=6.0)
    args = p.parse_args()

    saved = sys.argv[:]
    sys.argv = [sys.argv[0]]
    try:
        import logging

        logging.disable(logging.WARNING)
        from soundrts import config
        from soundrts.definitions import rules
        from soundrts.lib.nofloat import PRECISION
        from soundrts.lib.resource import res
        from soundrts.world import World
        from soundrts.worldclient import DirectClient, DummyClient
        from soundrts.worldplayercomputer import Computer

        config.debug_mode = 0
        res.load_rules_and_ai()
        _install(args.strategy)

        world = World(
            [
                ("players", ["no_enemy_player_left"], ["victory"]),
                ("players", ["no_building_left"], ["defeat"]),
                ("computers", ["no_unit_left"], ["defeat"]),
            ],
            args.seed,
        )
        world._parse_map(
            (_HERE / "res" / "multi" / "jl1.txt").read_text(encoding="utf-8")
        )
        world.square_width = int(world.square_width * PRECISION)
        world._build_map()
        human = DirectClient("idle_human", None)
        human.faction = rules.factions[0]
        human.alliance = "1"
        ai = DummyClient("intermediate")
        ai.faction = rules.factions[0]
        ai.alliance = "2"
        world.populate_map([human, ai], random_starts=False)

        hp = next(pl for pl in world.players if not isinstance(pl, Computer))
        comp = next(pl for pl in world.players if isinstance(pl, Computer))
        print(f"=== strategy={args.strategy} seed={args.seed} ===")
        for u in hp.units:
            print(
                f"  human {u.type_name}#{u.id} x={u.x} y={u.y} "
                f"place={u.place.id}/{u.place.name} sight={u.sight_range}"
            )
        last = {}
        disc = None
        limit = int(args.minutes * 60 * 1000)
        while world.time < limit:
            world.update()
            if disc is None:
                for o in comp.perception:
                    if getattr(o, "player", None) is hp:
                        disc = world.time
                        print(f"  t={world.time/1000:7.1f}s 首次发现人类")
                        break
            for u in comp.units:
                if getattr(u, "orders", None) and u.orders[0].keyword == "auto_explore":
                    key = u.id
                    st = (u.place.id, u.x, u.y)
                    if last.get(key) != st:
                        last[key] = st
                        print(
                            f"  t={world.time/1000:7.1f}s explorer#{u.id} "
                            f"place={u.place.id} pos=({u.x},{u.y}) "
                            f"dest={getattr(u._destination,'id',None)}",
                            flush=True,
                        )
            if disc is not None:
                break
    finally:
        sys.argv = saved


if __name__ == "__main__":
    main()
