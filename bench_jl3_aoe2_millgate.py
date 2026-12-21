#!/usr/bin/env python3
"""aoe2 / jl3: 追踪 mill / farm 的建造请求与被拒原因。"""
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

            orig_build = Computer.build_or_train_or_upgradeto_or_summon
            orig_blocked = Computer._warehouse_spend_blocked_by_wood_reserve

            def patched_build(self, t, nb=1):
                tn = getattr(t, "type_name", None) or getattr(t, "__name__", None)
                if self is target and tn in ("mill", "farm", "pasture", "shipyard"):
                    res = list(self.resources or [])
                    blocked = self._warehouse_spend_blocked_by_wood_reserve(
                        getattr(t, "cost", None) or (),
                        stores=tuple(getattr(t, "storable_resource_types", ()) or ()),
                    )
                    print(
                        f"  [{_fmt(self.world.time)}] BUILD {tn} "
                        f"res={res} blocked_by_wood_reserve={blocked} "
                        f"reserve={self._plan_expensive_wood_reserve(ignore_age_defer=True)} "
                        f"below_pending={self._wood_below_pending_building()} "
                        f"owns_glp={self._owns_get_line_production_building()}"
                    )
                return orig_build(self, t, nb)

            Computer.build_or_train_or_upgradeto_or_summon = patched_build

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
                        f"nbmill={target.nb('mill')} nbfarm={target.nb('farm')} "
                        f"has_mill={target.has('mill')}"
                    )
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
