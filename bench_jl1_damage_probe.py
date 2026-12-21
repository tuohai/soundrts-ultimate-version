#!/usr/bin/env python3
"""探测：发现人类之后，谁在掉血？哪个单位死了？"""

from __future__ import annotations

import os
import sys
import time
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
        comp = next(pl for pl in world.players if isinstance(pl, Computer))

        prev = {}
        disc = None
        for _ in range(5):
            world.update()
        for u in hp.units:
            prev[u.id] = (u.type_name, u.hp, u.hp_max)
        limit = int(12 * 60 * 1000)
        last = 0
        while world.time < limit:
            world.update()
            cur = {u.id: (u.type_name, u.hp, u.hp_max) for u in hp.units}
            for uid, (tn, h, hm) in cur.items():
                old = prev.get(uid)
                if old is None:
                    print(f"  t={world.time/1000:7.1f}s  新增单位 {tn}#{uid}")
                    continue
                if h != old[1]:
                    print(
                        f"  t={world.time/1000:7.1f}s  {tn}#{uid} hp {old[1]}->{h} (max {hm})"
                    )
            gone = [uid for uid in prev if uid not in cur]
            for uid in gone:
                print(f"  t={world.time/1000:7.1f}s  单位死亡 {prev[uid][0]}#{uid}")
            prev = cur
            if disc is None:
                for o in comp.perception:
                    if getattr(o, "player", None) is hp:
                        disc = world.time
                        print(f"  t={world.time/1000:7.1f}s  首次发现人类单位")
                        break
            if world.time - last > 30000:
                last = world.time
                print(
                    f"  [t={world.time/1000:7.1f}s] AIunits={len(comp.units)} "
                    f"fighters={len(comp._idle_fighters)} presence={len(comp._enemy_presence or ())} "
                    f"human_units={len(hp.units)}",
                    flush=True,
                )
            if hp.has_been_defeated:
                print(f"  t={world.time/1000:7.1f}s  人类被消灭")
                break
    finally:
        sys.argv = argv


if __name__ == "__main__":
    main()
