#!/usr/bin/env python3
"""aoe2 jl1：base vs cum —— 追踪首次战斗、首个军事单位、村庄数。

目的：判定 cum 探索策略是否让 aoe2 AI 提前开战、从而拖慢时代升级。
"""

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
    p.add_argument("--minutes", type=float, default=13.0)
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
        from soundrts.worldunit.world_status_update import CreatureStatusUpdate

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

        first_combat = None
        first_mil = None
        seen_mil = set()
        orig_apply = CreatureStatusUpdate.apply_damage

        def patched(self, damage, attacker):
            global first_combat
            if first_combat is None and attacker is not None:
                try:
                    if self.player is not None and attacker.player is not None:
                        if self.player.player_is_an_enemy(attacker.player):
                            first_combat = world.time
                except Exception:
                    pass
            return orig_apply(self, damage, attacker)

        CreatureStatusUpdate.apply_damage = patched

        print(f"=== strategy={args.strategy} seed={args.seed} ===")
        limit = int(args.minutes * 60 * 1000)
        ticks = int(limit / VIRTUAL_TIME_INTERVAL)
        for _ in range(ticks):
            world.update()
            for c in comps:
                for u in c.units:
                    tn = getattr(u, "type_name", "")
                    if tn in ("militia", "aoe_archer", "scout_cavalry", "spearman"):
                        if tn not in seen_mil:
                            seen_mil.add(tn)
                            if first_mil is None:
                                first_mil = world.time
                                print(
                                    f"  t={world.time/1000:7.1f}s 首个军事单位 {tn} ({c.faction})",
                                    flush=True,
                                )
            if first_combat is not None:
                print(
                    f"  t={first_combat/1000:7.1f}s 首次战斗伤害",
                    flush=True,
                )
                first_combat = None
                break
        else:
            print("  13 分钟内无战斗伤害")
    finally:
        sys.argv = saved


if __name__ == "__main__":
    main()
