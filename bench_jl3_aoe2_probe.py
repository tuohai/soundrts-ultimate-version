#!/usr/bin/env python3
"""Probe: per-AI worker allocation + economy gating flags on aoe2/jl3."""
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


class _StubInterface:
    def queue_srv_event(self, *args, **kwargs):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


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


RES_NAMES = {0: "gold", 1: "wood", 2: "food", 3: "stone"}


def _res_idx(ai, target):
    try:
        idx = ai._target_resource_index(target)
    except Exception:
        idx = None
    if idx is not None:
        return idx
    place = getattr(target, "place", None)
    if place is not None:
        try:
            return ai._target_resource_index(place)
        except Exception:
            pass
    return None


def _order_desc(u):
    if not u.orders:
        return "-"
    o = u.orders[0]
    kw = o.keyword
    if kw == "gather":
        idx = _res_idx(u, o.target)
        mode = getattr(o, "mode", None)
        tname = getattr(o.target, "type_name", None) or getattr(
            getattr(o.target, "type", None), "type_name", None
        )
        return f"gather:{RES_NAMES.get(idx, idx)}:{mode}:{tname}"
    if kw == "build":
        return f"build:{getattr(o, 'target', '?')}"
    if kw == "pickup":
        return "pickup"
    return str(kw)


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
                    print(f"=== t={world.time/60000:.1f}m ===")
                    for ai in comps:
                        r = list(ai.resources or [])
                        food = r[2] / 1000 if len(r) > 2 else 0
                        wood = r[1] / 1000 if len(r) > 1 else 0
                        workers = list(getattr(ai, "_workers", ()) or ())
                        tally = {}
                        for w in workers:
                            d = _order_desc(w)
                            tally[d] = tally.get(d, 0) + 1
                        flags = {
                            "saving_food": ai._saving_food_for_age(),
                            "age_needs_food": ai._age_up_needs_food(),
                            "food_outranks": ai._dark_age_food_outranks_wood(),
                            "keep_lumber": ai._keep_lumberjacks(),
                            "wood_reserve": ai._plan_expensive_wood_reserve(
                                ignore_age_defer=True
                            ),
                            "cult_missing_wood": ai._cultivate_missing_wood(),
                        }
                        phases = ai._plan_unmet_phase_names()
                        try:
                            cur_line = ai._plan[ai._line_nb]
                        except Exception:
                            cur_line = "?"
                        print(
                            f"  {ai.faction:9s} food={food:.0f} wood={wood:.0f} "
                            f"workers={len(workers)} phases={phases} "
                            f"line={ai._line_nb}:{cur_line}"
                        )
                        print(f"      flags={flags}")
                        print(f"      orders={tally}")
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
