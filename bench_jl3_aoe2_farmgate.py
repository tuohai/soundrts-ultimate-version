#!/usr/bin/env python3
"""aoe2 / jl3: 追踪 _ensure_resource_buildings 为何不建 farm/mill。"""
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
    p.add_argument("--every", type=float, default=30.0)
    p.add_argument("--ai", type=int, default=1)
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
            target = comps[args.ai]

            orig_ensure = Computer._ensure_resource_buildings

            def patched_ensure(self, missing_indices):
                if self is target:
                    res = list(self.resources or [])
                    names = []
                    for i in missing_indices:
                        rt = f"resource{i + 1}"
                        for tn in self._resource_building_types(rt):
                            t = rules.unit_class(tn)
                            if t is None:
                                continue
                            reasons = []
                            if self.future_nb([tn]) >= self._target_resource_building_count(i):
                                reasons.append("at_target")
                            if self.missing_resources(t.cost):
                                reasons.append(f"no_res cost={t.cost}")
                            if self._would_spend_past_plan_building(
                                t.cost, ignore_age_defer=True
                            ):
                                reasons.append("past_plan_building")
                            if i == 2 and self._should_defer_food_building_expansion(t.cost):
                                reasons.append("defer_food_expansion")
                            names.append(f"{tn}:{reasons or ['BUILD']}")
                    print(
                        f"  [{_fmt(self.world.time)}] ensure missing={list(missing_indices)} "
                        f"res={res} store={self._storage_type_for_resource(2)} "
                        f"cands={names} "
                        f"save={self._saving_food_for_age()} "
                        f"needfood={self._age_up_needs_food()} "
                        f"reserve={self._plan_expensive_wood_reserve(ignore_age_defer=True)} "
                        f"unlock_w={self._next_plan_phase_building_wood_need()}"
                    )
                return orig_ensure(self, missing_indices)

            Computer._ensure_resource_buildings = patched_ensure

            interval = int(args.every * 1000)
            last = -1
            while world.time < limit:
                world.update()
                if world.time - last >= interval:
                    last = world.time
                    res = list(target.resources or [])
                    print(
                        f"=== t={_fmt(world.time)} {target.faction} "
                        f"f={res[2]/1000:.0f} w={res[1]/1000:.0f} "
                        f"ln={target._line_nb} "
                        f"thr={target._resource_low_threshold(2)} "
                        f"tf={target._target_resource_building_count(2)} "
                        f"nbfarm={target.nb('farm')} nbmill={target.nb('mill')} "
                        f"nbfarm_future={target.future_nb(['farm'])}"
                    )
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
