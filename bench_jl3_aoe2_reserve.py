#!/usr/bin/env python3
"""aoe2 / jl3: 拆解 _plan_expensive_wood_reserve 的每个组成项。"""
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
            setattr(logging, name, lambda *a, **k: None)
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
            from soundrts.definitions import rules
            from soundrts.worldplayercomputer import Computer

            world = _build(args.seed)
            comps = [
                c
                for c in world.players
                if isinstance(c, Computer)
                and getattr(c.client, "AI_type", None) == "intermediate"
            ]
            interval = int(args.every * 1000)
            last = -1
            while world.time < limit:
                world.update()
                if world.time - last >= interval:
                    last = world.time
                    for ai in comps:
                        pend = ai._pending_production_makers(ignore_age_defer=True)
                        pend_names = [
                            getattr(mc, "type_name", None) or getattr(mc, "__name__", "?")
                            for mc in pend
                        ]
                        later = ai._later_age_startable_production_wood()
                        trainer = ai._owned_trainer_wood_need()
                        unlock = ai._next_plan_phase_building_wood_need()
                        res = list(ai.resources or [])
                        print(
                            f"[{_fmt(world.time)}] {ai.faction:8s} ln={ai._line_nb} "
                            f"wood={res[1]/1000:.0f} food={res[2]/1000:.0f} "
                            f"reserve={ai._plan_expensive_wood_reserve(ignore_age_defer=True)/1000:.0f} "
                            f"plan_wood={ai._plan_wood_building_cost(ignore_age_defer=True)/1000:.0f} "
                            f"later={later/1000:.0f} trainer={trainer/1000:.0f} "
                            f"unlock={unlock/1000:.0f} pending={pend_names}"
                        )
                        # which buildings does the later-age scan see?
                        if later:
                            for name in ai._worker_buildable_type_names():
                                uc = rules.unit_class(name)
                                if uc is None:
                                    continue
                                cost = getattr(uc, "cost", None) or ()
                                w = cost[1] if len(cost) > 1 else 0
                                if w != later:
                                    continue
                                print(
                                    f"        later-candidate {name} reqs="
                                    f"{getattr(uc, 'requirements', ())}"
                                )
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
