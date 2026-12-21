#!/usr/bin/env python3
"""aoe2 / jl3: 为什么工人不去采农场？候选与 ratio 明细。"""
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
    p.add_argument("--minutes", type=float, default=12.0)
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
            from soundrts.worldplayercomputer import Computer

            world = _build(args.seed)
            comps = [
                c for c in world.players
                if getattr(c.client, "AI_type", None) == "intermediate"
            ]
            while world.time < limit:
                world.update()
                if world.time >= at:
                    break
            print(f"=== t={_fmt(world.time)} 快照 ===")
            for ai in comps:
                print(f"--- {ai.faction} ---")
                print(
                    f"  res={list(ai.resources)} "
                    f"ratio_food={ai._resource_need_ratio(2):.3f} "
                    f"ratio_wood={ai._resource_need_ratio(1):.3f} "
                    f"ratio_gold={ai._resource_need_ratio(0):.3f}"
                )
                print(
                    f"  keep_lj={ai._keep_lumberjacks()} "
                    f"need_wood_farms={ai._need_wood_for_age_up_farms()} "
                    f"farm_reserve={ai._age_up_farm_wood_reserve()} "
                    f"age_up_needs_food={ai._age_up_needs_food()} "
                    f"harvestable={ai._has_harvestable_food_buildings()} "
                    f"cult_missing_wood={ai._cultivate_missing_wood()}"
                )
                for w in list(getattr(ai, "_workers", ()) or ()):
                    if not getattr(w, "is_inside", False):
                        continue
                for w in list(getattr(ai, "units", ()) or ()):
                    if not getattr(w, "is_inside", False):
                        continue
                    from soundrts.worldunit.worldworker import Worker

                    if not issubclass(type(w), Worker):
                        continue
                    blds = ai._gatherable_building_targets(w)
                    bdesc = []
                    for b in blds:
                        bdesc.append(
                            f"{getattr(b,'type_name',None)}@"
                            f"{b.place.id if b.place else None}"
                            f"(qty={getattr(b,'resource_qty',0)},"
                            f"rt={getattr(b,'resource_type',None)},"
                            f"idx={ai._target_resource_index(b)},"
                            f"ratio={ai._resource_need_ratio(ai._target_resource_index(b)):.2f})"
                        )
                    tgt = ai._choose_gather_target(w)
                    print(
                        f"    w@{w.place.id if w.place else None} "
                        f"can_gather_building={getattr(w,'can_gather_building',None)} "
                        f"-> {getattr(tgt,'type_name',None)}"
                    )
                    print(f"        blds={bdesc}")
                    break  # 只看第一个工人
                # 存款点
                deps = []
                for o in ai._known_ok_deposits():
                    idx = ai._target_resource_index(o)
                    deps.append(
                        f"{getattr(o,'type_name',None)}@"
                        f"{o.place.id if o.place else None}"
                        f"(ratio={ai._resource_need_ratio(idx):.2f})"
                    )
                print(f"    deposits={deps}")
            sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
