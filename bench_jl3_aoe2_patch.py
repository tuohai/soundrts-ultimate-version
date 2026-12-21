#!/usr/bin/env python3
"""aoe2 / jl3: 实验 —— 把「有可收获农场 + 升时代缺食物」时的食物优先级提到木材之上。"""
from __future__ import annotations

import argparse
import logging
import os
import sys
import warnings
from pathlib import Path

_HERE = Path(__file__).resolve().parent
MAP = _HERE / "mods" / "aoe2" / "multi" / "jl3.txt"


def _silence_logs():
    logging.getLogger().setLevel(logging.CRITICAL)
    for name in ("warning", "info", "debug", "error"):
        setattr(logging, name, lambda *a, **k: None)
    try:
        from soundrts.lib import log as _log

        for name in ("warning", "info", "debug", "error"):
            setattr(_log, name, lambda *a, **k: None)
    except Exception:
        pass


class _StubInterface:
    def queue_srv_event(self, *args, **kwargs):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


def _fmt(ms):
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


def _build(seed, ai_count=3):
    from soundrts.lib.nofloat import PRECISION
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient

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
    human.faction = "britons"
    human.alliance = "1"
    human.interface = _StubInterface()
    clients = [human]
    factions = ["franks", "chinese", "mongols"]
    for i in range(ai_count):
        c = DummyClient("intermediate")
        c.faction = factions[i % len(factions)]
        c.alliance = str(i + 2)
        clients.append(c)
    world.populate_map(clients, random_starts=False, equivalents=True)
    return world


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=20.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--every", type=float, default=60.0)
    p.add_argument("--patch", action="store_true")
    args = p.parse_args(argv)

    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    os.chdir(_HERE)
    limit = int(args.minutes * 60 * 1000)
    saved = sys.argv[:]
    sys.argv = [sys.argv[0]]
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            _silence_logs()
            from soundrts import config

            config.debug_mode = 0
            config.mods = "aoe2"
            from soundrts.lib.resource import res as _res

            _res.set_mods("aoe2")
            _res.load_rules_and_ai()
            from soundrts.worldplayercomputer import Computer

            if args.patch:
                _orig = Computer._resource_need_ratio_compute

                def _patched(self, resource_index):
                    r = _orig(self, resource_index)
                    if resource_index == 2:
                        age_missing = self._age_up_missing_resource_types()
                        if (
                            "resource3" in age_missing
                            and self._has_harvestable_food_buildings()
                        ):
                            return -4.0
                    return r

                Computer._resource_need_ratio_compute = _patched

            world = _build(args.seed)
            comps = [
                c
                for c in world.players
                if getattr(c.client, "AI_type", None) == "intermediate"
            ]
            interval = int(args.every * 1000)
            last = -1
            while world.time < limit:
                world.update()
                if world.time - last >= interval:
                    last = world.time
                    print(f"=== t={_fmt(world.time)} ===")
                    for ai in comps:
                        res = list(ai.resources)
                        up = sorted(getattr(ai, "upgrades", ()) or ())
                        army = [
                            u
                            for u in list(ai.units)
                            if not getattr(u, "is_a_building", False)
                            and not getattr(u, "is_a_worker", False)
                            and "peasant" not in getattr(u, "expanded_is_a", ())
                            and "villager" not in getattr(u, "expanded_is_a", ())
                            and "herdsman" not in getattr(u, "expanded_is_a", ())
                        ]
                        farms = [
                            u for u in list(ai.units) if getattr(u, "auto_cultivate", 0)
                        ]
                        print(
                            f"  {ai.faction}: ln={getattr(ai,'_line_nb',-1)} "
                            f"w={res[1]/1000:.0f} f={res[2]/1000:.0f} "
                            f"up={up} army={len(army)} "
                            f"farms={[(int(getattr(f,'resource_qty',0)), getattr(f,'current_production_mode',None)) for f in farms]}"
                        )
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
