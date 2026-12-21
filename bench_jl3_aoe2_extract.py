#!/usr/bin/env python3
"""aoe2 / jl3: how much food do AI workers actually extract, and from where."""
from __future__ import annotations

import argparse
import collections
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
            from soundrts.worldorders.gathering import GatherOrder

            world = _build(args.seed)
            comps = [
                c
                for c in world.players
                if isinstance(c, Computer)
                and getattr(c.client, "AI_type", None) == "intermediate"
            ]
            ai = comps[args.ai]
            ai_ids = {id(u) for u in list(ai.units)}

            got = collections.Counter()
            stored = collections.Counter()
            dts = []
            caps = collections.Counter()

            orig_tick = GatherOrder._continuous_gather_tick

            def patched_tick(self):
                if id(self.unit) not in ai_ids:
                    return orig_tick(self)
                before = self._cargo_amount()
                t0 = getattr(self, "_cont_last_t", None)
                now = self.unit.place.world.time
                if t0 is not None and now > t0:
                    dts.append(now - t0)
                r = orig_tick(self)
                after = self._cargo_amount()
                if after != before:
                    got[getattr(self.target, "type_name", "?")] += after - before
                return r

            GatherOrder._continuous_gather_tick = patched_tick

            orig_store = GatherOrder._store_cargo

            def patched_store(self):
                amt = self._cargo_amount()
                r = orig_store(self)
                if amt:
                    stored[
                        getattr(self.unit.cargo, "x", None)
                        and "stored"
                    ] += amt
                return r

            GatherOrder._store_cargo = patched_store

            while world.time < limit:
                world.update()

            print(f"AI{args.ai} ({ai.faction})")
            print("  extracted (internal):", dict(got))
            print("  stored (internal):", dict(stored))
            if dts:
                print(
                    f"  dt samples: n={len(dts)} avg={sum(dts)/len(dts):.0f}ms "
                    f"min={min(dts)} max={max(dts)}"
                )
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
