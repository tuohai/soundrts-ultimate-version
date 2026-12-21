#!/usr/bin/env python3
"""aoe2 / jl3: tally gross resource income per AI (extracted from deposits)."""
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
    p.add_argument("--minutes", type=float, default=14.0)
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
            from soundrts.worldresource import Deposit

            world = _build(args.seed)
            comps = [
                c
                for c in world.players
                if isinstance(c, Computer)
                and getattr(c.client, "AI_type", None) == "intermediate"
            ]
            owner = {}
            for c in comps[:3]:
                owner[id(c)] = c

            tally = collections.defaultdict(collections.Counter)

            orig_extract = Deposit.extract_resource

            def patched(self, qty):
                res = orig_extract(self, qty)
                if res:
                    p = getattr(self, "player", None)
                    if p is not None and id(p) in owner:
                        tally[id(p)][
                            (getattr(self, "type_name", "?"), self.resource_type)
                        ] += res
                return res

            Deposit.extract_resource = patched

            interval = int(args.every * 60 * 1000)
            last = -1
            prev = {}
            while world.time < limit:
                world.update()
                if world.time - last >= interval:
                    last = world.time
                    dt = args.every * 60.0
                    for i, c in enumerate(comps[:3]):
                        res = list(getattr(c, "resources", []) or [])
                        w = res[1] / 1000 if len(res) > 1 else 0
                        f = res[2] / 1000 if len(res) > 2 else 0
                        t = tally[id(c)]
                        cur = collections.Counter()
                        for (tn, rt), v in t.items():
                            cur[rt] += v
                        prevv = prev.get(id(c), collections.Counter())
                        parts = []
                        for rt, v in sorted(cur.items()):
                            d = (v - prevv.get(rt, 0)) / 1000.0
                            parts.append(f"{rt}:{v/1000:.0f}(+{d/dt:.1f}/min)")
                        workers = list(getattr(c, "_workers", ()) or ())
                        print(
                            f"  t={_fmt(world.time)} AI{i}({c.faction}) "
                            f"ln={getattr(c,'_line_nb',0)} w={w:.0f} f={f:.0f} "
                            f"workers={len(workers)} | {' '.join(parts)}"
                        )
                        prev[id(c)] = collections.Counter(cur)
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
