#!/usr/bin/env python3
"""精确定位 explore 抖动：记录 do_auto_explore 每帧的 place/_destination/action_target。"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.chdir(_HERE)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--start", type=float, default=3.0)
    p.add_argument("--end", type=float, default=5.0)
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
        from soundrts.worldunit.worldcreature import Creature

        config.debug_mode = 0
        res.load_rules_and_ai()

        orig = Creature.do_auto_explore

        def patched(self):
            before = (
                getattr(self, "place", None) and self.place.id,
                getattr(self, "_destination", None) and self._destination.id,
                getattr(self, "action_target", None) and getattr(self.action_target, "id", None),
            )
            orig(self)
            after = (
                getattr(self, "place", None) and self.place.id,
                getattr(self, "_destination", None) and self._destination.id,
                getattr(self, "action_target", None) and getattr(self.action_target, "id", None),
            )
            if before != after:
                print(
                    f"  t={self.world.time/1000:8.1f}s unit#{self.id}@{self.place.id} "
                    f"place:{before[0]}->{after[0]} dest:{before[1]}->{after[1]} "
                    f"target:{before[2]}->{after[2]} "
                    f"pos=({self.x},{self.y})",
                    flush=True,
                )

        Creature.do_auto_explore = patched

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

        lo = int(args.start * 60 * 1000)
        hi = int(args.end * 60 * 1000)
        while world.time < hi:
            world.update()
            if world.time > lo and world.time % 300 < 40:
                pass
    finally:
        sys.argv = saved


if __name__ == "__main__":
    main()
