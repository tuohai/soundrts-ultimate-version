#!/usr/bin/env python3
"""探测2：谁在攻击人类单位？记录 attacker。"""

from __future__ import annotations

import os
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
MAP = _HERE / "res" / "multi" / "jl1.txt"

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.chdir(_HERE)


class _StubInterface:
    def queue_srv_event(self, *a, **k):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


def _apply_explore_fix():
    from soundrts.worldunit.worldcreature import Creature

    def _pick_unknown_squares(self, max_n: int = 10):
        player = self.player
        observed = player.strictly_observed_before_squares
        return [p for p in player.world.squares if p not in observed][:max_n]

    Creature._pick_unknown_squares = _pick_unknown_squares


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 42
    argv = sys.argv[:]
    sys.argv = [sys.argv[0]]
    try:
        from soundrts.definitions import rules
        from soundrts.lib.nofloat import PRECISION
        from soundrts.lib.resource import res
        from soundrts.world import World
        from soundrts.worldclient import DirectClient, DummyClient
        from soundrts.worldplayercomputer import Computer
        from soundrts.worldunit.world_status_update import CreatureStatusUpdate as Unit

        res.load_rules_and_ai()
        _apply_explore_fix()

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
        human.faction = rules.factions[0]
        human.alliance = "1"
        human.interface = _StubInterface()
        ai = DummyClient("intermediate")
        ai.faction = rules.factions[0]
        ai.alliance = "2"
        world.populate_map([human, ai], random_starts=False)

        hp = next(pl for pl in world.players if not isinstance(pl, Computer))

        orig = Unit.apply_damage

        def patched(self, damage, attacker):
            if self.player is hp:
                an = getattr(attacker, "type_name", None) if attacker else None
                ap = getattr(attacker, "place", None) if attacker else None
                print(
                    f"  t={world.time/1000:8.1f}s  DAMAGE {self.type_name}#{self.id} "
                    f"-{damage} from {an}#{getattr(attacker,'id','?')} place={ap}"
                )
            return orig(self, damage, attacker)

        Unit.apply_damage = patched

        limit = int(9 * 60 * 1000)
        for _ in range(5):
            world.update()
        while world.time < limit:
            world.update()
            if hp.has_been_defeated:
                print(f"  t={world.time/1000:8.1f}s  人类被消灭")
                break
    finally:
        sys.argv = argv


if __name__ == "__main__":
    main()
