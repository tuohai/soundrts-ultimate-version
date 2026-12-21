#!/usr/bin/env python3
"""aoe2 / jl3: 检查 farm 是否进入 _choose_gather_target 的候选集合。"""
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
    p.add_argument("--minutes", type=float, default=8.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--at", type=float, default=8.0)
    args = p.parse_args(argv)

    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    os.chdir(_HERE)
    limit = int(args.minutes * 60 * 1000)
    at = int(args.at * 60 * 1000)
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
            world = _build(args.seed)
            comps = [
                c
                for c in world.players
                if getattr(c.client, "AI_type", None) == "intermediate"
            ]
            while world.time < limit:
                world.update()
                if world.time < at:
                    continue
                for ai in comps:
                    farms = [
                        u
                        for u in getattr(ai, "units", ()) or ()
                        if getattr(u, "auto_cultivate", 0)
                    ]
                    if not farms:
                        continue
                    print(f"=== t={_fmt(world.time)} {ai.faction} ===")
                    workers = list(getattr(ai, "_workers", ()) or ())
                    print(
                        f"  workers={len(workers)} "
                        f"keep_lj={ai._keep_lumberjacks()} "
                        f"needf={ai._need_wood_for_age_up_farms()} "
                        f"harvestable={ai._has_harvestable_food_buildings()} "
                        f"age_needs_food={ai._age_up_needs_food()} "
                        f"save={ai._saving_food_for_age()} "
                        f"ratio_w={ai._resource_need_ratio(1)} "
                        f"ratio_f={ai._resource_need_ratio(2)}"
                    )
                    for f in farms:
                        print(
                            f"  farm place={f.place.id} "
                            f"qty={getattr(f,'resource_qty',0)} "
                            f"max={getattr(f,'resource_volume_max',0)} "
                            f"dangerous={ai.square_is_dangerous(f.place)} "
                            f"orders={len(getattr(f,'orders',()) or ())} "
                            f"is_producing={getattr(f,'is_producing',None)}"
                        )
                    if not workers:
                        continue
                    w = workers[0]
                    origin = ai._world_place_for_unit(w)
                    print(f"  worker0 place={origin.id if origin else None}")
                    cands = ai._gatherable_building_targets(w)
                    print(
                        f"  building targets: "
                        f"{[(c.type_name, getattr(c,'resource_qty',0)) for c in cands]}"
                    )
                    deps = ai._known_ok_deposits()
                    print(
                        f"  deposits: "
                        f"{[(getattr(d,'type_name',None), getattr(d,'qty',None)) for d in deps]}"
                    )
                    from soundrts.worldunit.worldworker import Worker

                    for f in farms:
                        print(
                            f"  farm can_gather={Worker._can_gather_target(w, f)} "
                            f"stand={Worker.gather_stand_place(w, f)}"
                        )
                    pick = ai._choose_gather_target(w)
                    print(
                        f"  choose_gather_target -> "
                        f"{getattr(pick,'type_name',None)} "
                        f"qty={getattr(pick,'resource_qty',getattr(pick,'qty',None))}"
                    )
                break
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
