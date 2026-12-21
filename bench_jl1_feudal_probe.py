#!/usr/bin/env python3
"""复现 test_jl1_intermediate_builds_mill_and_clicks_feudal 的失败，定位 feudal_age 未研究的原因。"""

from __future__ import annotations

import os
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.chdir(_HERE)

FIX = "--fix" in sys.argv
SEED = 42


def main():
    argv = sys.argv[:]
    sys.argv = [sys.argv[0]]
    try:
        from soundrts.lib.nofloat import PRECISION as P
        from soundrts.lib.resource import res
        from soundrts.definitions import VIRTUAL_TIME_INTERVAL
        from soundrts.world import World
        from soundrts.worldclient import DummyClient
        from soundrts.worldplayercomputer import Computer
        from soundrts.worldunit import BuildingSite
        from soundrts.worldunit.worldcreature import Creature

        if FIX:

            def _pick_unknown_squares(self, max_n: int = 10):
                player = self.player
                observed = player.strictly_observed_before_squares
                return [p for p in player.world.squares if p not in observed][:max_n]

            Creature._pick_unknown_squares = _pick_unknown_squares

        from soundrts import config

        config.mods = "aoe2"
        res.set_mods("aoe2")
        res.load_rules_and_ai()
        from soundrts.definitions import rules

        text = (_HERE / "mods" / "aoe2" / "multi" / "jl1.txt").read_text(encoding="utf-8")
        world = World([], SEED)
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

        def names(player):
            out = []
            for u in list(getattr(player, "units", []) or []):
                if isinstance(u, BuildingSite):
                    t = getattr(u, "type", None)
                    out.append(getattr(t, "__name__", None) or getattr(t, "type_name", None) or "site")
                else:
                    out.append(getattr(u, "type_name", "?"))
            return out

        limit = int(float(os.environ.get("LIMIT_MIN", "12")) * 60 * 1000)
        ticks = int(limit / VIRTUAL_TIME_INTERVAL)
        last = 0
        for _ in range(ticks):
            world.update()
            for c in comps:
                nm = names(c)
                adv = [
                    o
                    for o in (c.units[0].orders if c.units else [])
                    if getattr(o, "keyword", None) == "advance"
                ]
                if world.time - last > 60000:
                    last = world.time
                    res = getattr(c, "resources", None) or ()
                    print(
                        f"t={world.time/1000:7.1f}s  res={list(res)} "
                        f"pop={c.used_population}/{c.world.population_limit} "
                        f"units={len(c.units)} line={getattr(c,'_line_nb',None)} "
                        f"presence={len(getattr(c,'_enemy_presence',None) or ())} "
                        f"workers={len(getattr(c,'_workers',[]) or [])} "
                        f"avail_gather={getattr(c,'_available_resources',None)}",
                        flush=True,
                    )
                    print(f"      names={sorted(set(nm))}", flush=True)
                    for u in c.units:
                        tn = getattr(u, "type_name", "?")
                        if tn in ("peasant", "scout_cavalry"):
                            ords = [
                                getattr(o, "keyword", None) for o in (u.orders or [])
                            ]
                            print(
                                f"        {tn}#{u.id} pos=({u.x},{u.y}) "
                                f"place={getattr(u.place,'name','?')} orders={ords}",
                                flush=True,
                            )
                    print(
                        f"      unmet={c._plan_unmet_phase_names(lookahead=True)}"
                        f" should_click={c._should_click_plan_phase()}"
                        f" gather_target={getattr(c,'_gather_target',None)}"
                        f" missing={c.missing_resources(rules.unit_class('feudal_age').cost)}",
                        flush=True,
                    )
            if any(
                any(
                    getattr(o, "keyword", None) == "advance"
                    and (getattr(getattr(o, "type", None), "__name__", None)
                         or getattr(getattr(o, "type", None), "type_name", None))
                    == "feudal_age"
                    for u in c.units
                    for o in u.orders
                )
                for c in comps
            ):
                print(f"  t={world.time/1000:7.1f}s  feudal 被研究")
                break
        else:
            print("  12 分钟内没有研究 feudal_age")
    finally:
        sys.argv = argv


if __name__ == "__main__":
    main()
