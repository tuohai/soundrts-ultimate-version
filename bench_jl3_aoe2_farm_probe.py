#!/usr/bin/env python3
"""aoe2 / jl3 1v3: instrument the farm-recultivate decision path."""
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
    p.add_argument("--minutes", type=float, default=14.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--every", type=float, default=3.0)
    p.add_argument("--ai", type=int, default=0)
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
            target = comps[args.ai]

            events = []
            orig = Computer._idle_resource_buildings_produce

            def patched(self):
                farms = [
                    u
                    for u in self.units
                    if getattr(u, "is_a_building", False)
                    and getattr(u, "auto_cultivate", 0)
                ]
                if farms:
                    res = list(getattr(self, "resources", []) or [])
                    wood = res[1] / 1000 if len(res) > 1 else 0
                    food = res[2] / 1000 if len(res) > 2 else 0
                    try:
                        unlock_w = self._next_plan_phase_building_wood_need()
                    except Exception:
                        unlock_w = "ERR"
                    try:
                        pg, pw = self._plan_next_production_building_cost(
                            ignore_age_defer=True
                        )
                    except Exception:
                        pg, pw = ("ERR", "ERR")
                    try:
                        keep = self._should_keep_farms_producing()
                    except Exception:
                        keep = "ERR"
                    try:
                        fs = self._dark_age_food_still_short()
                    except Exception:
                        fs = "ERR"
                    events.append(
                        (
                            self.world.time,
                            self._line_nb,
                            wood,
                            food,
                            keep,
                            fs,
                            unlock_w,
                            pg,
                            pw,
                            [
                                (
                                    int(getattr(u, "resource_qty", 0) / 1000),
                                    getattr(u, "current_production_mode", None),
                                    bool(getattr(u, "is_producing", False)),
                                    len(getattr(u, "orders", ()) or ()),
                                )
                                for u in farms
                            ],
                        )
                    )
                return orig(self)

            Computer._idle_resource_buildings_produce = patched

            interval = int(args.every * 60 * 1000)
            last = -1
            while world.time < limit:
                world.update()
                if world.time - last >= interval:
                    last = world.time
                    print(f"--- t={_fmt(world.time)} ---")
            print("=== farm-decision events (AI%d) ===" % args.ai)
            prev = None
            for ev in events:
                key = ev[5:]
                if key == prev:
                    continue
                prev = key
                print(
                    f"t={_fmt(ev[0])} ln={ev[1]} w={ev[2]:.0f} f={ev[3]:.0f} "
                    f"keep={ev[4]} foodshort={ev[5]} unlock_w={ev[6]} "
                    f"pg={ev[7]} pw={ev[8]} farms={ev[9]}"
                )
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
