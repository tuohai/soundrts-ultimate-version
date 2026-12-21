#!/usr/bin/env python3
"""aoe2 / jl3：列出每个 AI 的单位构成 / 计划行 / 关键内部状态随时间变化。"""

from __future__ import annotations

import argparse
import logging
import os
import sys
import warnings
from collections import Counter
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


def _build(seed):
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
    for i, fac in enumerate(["britons", "franks", "chinese"]):
        c = DummyClient("intermediate")
        c.faction = fac
        c.alliance = str(i + 2)
        clients.append(c)
    world.populate_map(clients, random_starts=False, equivalents=True)
    return world


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=30.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--every", type=float, default=3.0)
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

            world = _build(args.seed)
            human = next(p for p in world.players if not isinstance(p, Computer))
            comps = [p for p in world.players if isinstance(p, Computer)]
            # 只保留有客户端的 AI
            comps = [c for c in comps if getattr(c.client, "AI_type", None) == "intermediate"]
            interval = int(args.every * 60 * 1000)
            last = -1
            while world.time < limit:
                world.update()
                if world.time - last >= interval:
                    last = world.time
                    print(f"--- t={_fmt(world.time)} ---")
                    for i, c in enumerate(comps[:3]):
                        units = list(c.units)
                        tc = Counter(
                            getattr(u, "type_name", "?")
                            for u in units
                            if not getattr(u, "is_a_building", False)
                        )
                        bl = Counter(
                            getattr(u, "type_name", "?")
                            for u in units
                            if getattr(u, "is_a_building", False)
                        )
                        res = list(getattr(c, "resources", []) or [])
                        res_s = "/".join(str(int(r / 1000)) for r in res[:4]) if res else "?"
                        plan = list(getattr(c, "_plan", ()) or ())
                        ln = getattr(c, "_line_nb", 0)
                        cur = plan[ln] if 0 <= ln < len(plan) else "?"
                        print(f"  AI{i}({c.faction}) ln={ln} [{cur}] res={res_s} up={sorted(getattr(c,'upgrades',[]) or [])}")
                        print(f"      units={dict(tc)} blds={dict(bl)}")
                        print(
                            f"      saving_food={c._saving_food_for_age()} "
                            f"before_exp={c._before_first_expensive_food_age()} "
                            f"wood_cap={c._wood_gather_worker_cap(len(getattr(c,'_workers',()) or ()))} "
                            f"keep_farms={c._should_keep_farms_producing()} "
                            f"plan_cost={c._plan_next_production_building_cost(ignore_age_defer=True)} "
                            f"presence={len(getattr(c,'_enemy_presence',[]) or [])}"
                        )
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
