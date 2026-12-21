#!/usr/bin/env python3
"""检查无头世界里人类玩家到底有没有单位/建筑（AI 是否感知得到敌人）。"""
from __future__ import annotations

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


def main():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    os.chdir(_HERE)
    saved = sys.argv[:]
    sys.argv = [sys.argv[0]]
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            _silence_logs()
            from soundrts import config

            config.debug_mode = 0
            config.mods = "aoe2"
            from soundrts.lib.nofloat import PRECISION
            from soundrts.lib.resource import res as _res
            from soundrts.world import World
            from soundrts.worldclient import DirectClient, DummyClient

            _res.set_mods("aoe2")
            _res.load_rules_and_ai()

            world = World(
                [
                    ("players", ["no_enemy_player_left"], ["victory"]),
                    ("players", ["no_building_left"], ["defeat"]),
                    ("computers", ["no_unit_left"], ["defeat"]),
                ],
                42,
            )
            world._parse_map(MAP.read_text(encoding="utf-8"))
            world.square_width = int(world.square_width * PRECISION)
            world._build_map()
            human = DirectClient("idle_human", None)
            human.faction = "britons"
            human.alliance = "1"
            human.interface = _StubInterface()
            clients = [human]
            for i, f in enumerate(["franks", "chinese", "mongols"]):
                c = DummyClient("intermediate")
                c.faction = f
                c.alliance = str(i + 2)
                clients.append(c)
            world.populate_map(clients, random_starts=False, equivalents=True)
            for p in world.players:
                print(
                    f"player {p.faction} num={p.number} units={len(list(p.units))} "
                    f"types={sorted({getattr(u,'type_name','?') for u in p.units})} "
                    f"res={[int(r/1000) for r in p.resources]} "
                    f"up={sorted(getattr(p,'upgrades',()) or ())}"
                )
    finally:
        sys.argv = saved


if __name__ == "__main__":
    main()
