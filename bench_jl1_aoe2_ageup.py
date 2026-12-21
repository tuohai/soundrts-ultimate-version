#!/usr/bin/env python3
"""插桩 aoe2 AI 的时代升级决策：base vs cum。"""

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

        orig_click = Computer._click_plan_phase_if_ready

        def patched(self):
            before = (
                getattr(self, "_line_nb", None),
                list(self.resources or []),
                self._plan_unmet_phase_names(lookahead=True),
                self._should_click_plan_phase(),
            )
            orig_click(self)
            after_line = getattr(self, "_line_nb", None)
            if after_line != before[0]:
                print(
                    f"  t={world.time/1000:7.1f}s [{self.faction}] line {before[0]}->{after_line} "
                    f"res={before[1]} unmet={before[2]} should_click={before[3]}",
                    flush=True,
                )

        Computer._click_plan_phase_if_ready = patched

        print(f"=== strategy={args.strategy} seed={args.seed} ===")
        limit = int(args.minutes * 60 * 1000)
        ticks = int(limit / VIRTUAL_TIME_INTERVAL)
        for _ in range(ticks):
            world.update()
    finally:
        sys.argv = saved


if __name__ == "__main__":
    main()
