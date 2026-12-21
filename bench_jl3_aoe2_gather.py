#!/usr/bin/env python3
"""aoe2 / jl3: deep dive on one AI's worker gathering loop."""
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
    p.add_argument("--minutes", type=float, default=6.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--every", type=float, default=1.0)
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
            interval = int(args.every * 60 * 1000)
            last = -1
            while world.time < limit:
                world.update()
                if world.time - last >= interval:
                    last = world.time
                    c = comps[args.ai]
                    res = list(getattr(c, "resources", []) or [])
                    w = res[1] / 1000 if len(res) > 1 else 0
                    f = res[2] / 1000 if len(res) > 2 else 0
                    print(f"--- t={_fmt(world.time)} w={w:.0f} f={f:.0f} ---")
                    for u in list(c.units):
                        tn = getattr(u, "type_name", "?")
                        if tn not in ("peasant", "frank_villager", "chinese_villager",
                                      "mongol_herdsman"):
                            continue
                        o = getattr(u, "orders", None) or ()
                        desc = []
                        for order in o:
                            tgt = getattr(order, "target", None)
                            desc.append(
                                f"{getattr(order,'keyword','?')}->"
                                f"{getattr(tgt,'type_name',None)}"
                                f"(qty={int(getattr(tgt,'qty',0)/1000) if tgt is not None else '-'})"
                            )
                        cargo = getattr(u, "cargo", None)
                        cargo_desc = ""
                        if isinstance(cargo, dict):
                            cargo_desc = ",".join(
                                f"{k}:{v/1000:.0f}" for k, v in cargo.items()
                            )
                        elif cargo is not None:
                            cargo_desc = str(cargo)
                        pos = getattr(u, "x", None), getattr(u, "y", None)
                        print(
                            f"    {tn} pos={pos} cargo=[{cargo_desc}] "
                            f"orders={desc}"
                        )
                    # deposits near
                    for u in list(c.units):
                        tn = getattr(u, "type_name", "?")
                        if tn in ("orchard", "wood", "food_livestock", "farm", "pasture"):
                            print(
                                f"    *{tn} pos=({getattr(u,'x',None)},{getattr(u,'y',None)}) "
                                f"qty={int(getattr(u,'qty',getattr(u,'resource_qty',0))/1000)} "
                                f"mode={getattr(u,'current_production_mode',None)}"
                            )
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
