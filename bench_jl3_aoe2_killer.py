#!/usr/bin/env python3
"""aoe2 / jl3: find out what kills the AI villagers."""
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
    p.add_argument("--minutes", type=float, default=12.0)
    p.add_argument("--seed", type=int, default=42)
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
            from soundrts.worldunit.worldcreature import Creature

            world = _build(args.seed)
            comps = [
                c
                for c in world.players
                if isinstance(c, Computer)
                and getattr(c.client, "AI_type", None) == "intermediate"
            ]
            ai_ids = set()
            for c in comps[:3]:
                for u in list(c.units):
                    ai_ids.add(id(u))

            killer = collections.Counter()
            events = []

            orig_hit = Creature.receive_hit

            def patched_hit(self, amount, attacker=None, notify=True, **kw):
                if id(self) in ai_ids and "peasant" in (
                    getattr(self, "expanded_is_a", ()) or ()
                ):
                    an = getattr(attacker, "type_name", None) if attacker else None
                    ap = getattr(attacker, "player", None)
                    af = getattr(ap, "faction", None) if ap is not None else None
                    aid = getattr(attacker, "id", None)
                    self._last_attacker = attacker
                    events.append(
                        (
                            world.time,
                            getattr(self, "type_name", "?"),
                            getattr(self, "id", "?"),
                            an,
                            af,
                            aid,
                            amount,
                        )
                    )
                    killer[(an, af)] += 1
                return orig_hit(self, amount, attacker, notify=notify, **kw)

            Creature.receive_hit = patched_hit

            while world.time < limit:
                world.update()

            print("=== hits on AI workers ===")
            for e in events[:60]:
                print(
                    f"  t={_fmt(e[0])} {e[1]}(id={e[2]}) hit by {e[3]}"
                    f"/{e[4]} (id={e[5]}) dmg={e[6]}"
                )
            print("kill counts:", dict(killer))
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
