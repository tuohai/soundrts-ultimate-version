#!/usr/bin/env python3
"""aoe2 / jl3: 精确诊断暗期经济 —— 计划行推进原因、农民数、farm/wood 分配。"""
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
    p.add_argument("--minutes", type=float, default=10.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--every", type=float, default=60.0)
    p.add_argument("--faction", default="franks")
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
            world = _build(args.seed)
            comps = [
                c
                for c in world.players
                if getattr(c.client, "AI_type", None) == "intermediate"
                and c.faction == args.faction
            ]
            ai = comps[0]
            print("PLAN:")
            for i, ln in enumerate(ai._plan):
                print(f"  [{i}] {ln}")
            interval = int(args.every * 1000)
            last = -1
            while world.time < limit:
                world.update()
                if world.time - last >= interval:
                    last = world.time
                    r = getattr(ai, "resources", None) or ()
                    plan = ai._plan
                    ln = plan[ai._line_nb] if ai._line_nb < len(plan) else "?"
                    types = ai._iter_current_get_line_types()
                    defer = {}
                    for t in types:
                        defer[t] = ai._defer_plan_get_token(
                            t, saving_for_feudal=ai._saving_food_for_age()
                        )
                    print(f"=== t={_fmt(world.time)} ===")
                    print(
                        f"  line={ai._line_nb} [{ln}] "
                        f"f={r[2]/1000:.0f} w={r[1]/1000:.0f} g={r[0]/1000:.0f} "
                        f"up={list(ai.upgrades)} "
                        f"workers={len(ai._workers)} "
                        f"nb_peasant={ai.nb('peasant')} "
                        f"nb_vil={ai.nb(ai.faction + '_villager') if ai.faction != 'mongols' else ai.nb('mongol_herdsman')} "
                    )
                    print(f"      line_types={types} defer={defer}")
                    print(
                        f"      unmet_cur={ai._plan_unmet_phase_names()} "
                        f"unmet_look={ai._plan_unmet_phase_names(lookahead=True)} "
                        f"click={ai._should_click_plan_phase()} "
                        f"age_missing={ai._age_up_missing_resource_types()}"
                    )
                    print(
                        f"      keep_lj={ai._keep_lumberjacks()} "
                        f"needf={ai._need_wood_for_age_up_farms()} "
                        f"cult_missing_wood={ai._cultivate_missing_wood()} "
                        f"reserve={ai._plan_expensive_wood_reserve(ignore_age_defer=True)} "
                        f"target_farms={ai._target_resource_building_count(2)}"
                    )
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
