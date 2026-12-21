#!/usr/bin/env python3
"""量一量：格子中心间距 vs sight_range，确认视野标度是否错位。"""

from __future__ import annotations

import os
import sys
import warnings
from pathlib import Path

_HERE = Path(__file__).resolve().parent


def _silence_logs():
    import logging

    logging.getLogger().setLevel(logging.CRITICAL)
    for name in ("warning", "info", "debug", "error"):
        setattr(logging, name, lambda *a, **k: None)
    try:
        from soundrts.lib import log as _log

        for name in ("warning", "info", "debug", "error"):
            setattr(_log, name, lambda *a, **k: None)
    except Exception:
        pass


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

            _res.set_mods("aoe2")
            _res.load_rules_and_ai()
            from soundrts.definitions import rules
            from soundrts.lib.resource import res
            from soundrts.world import World

            world = World(
                [
                    ("players", ["no_enemy_player_left"], ["victory"]),
                    ("players", ["no_building_left"], ["defeat"]),
                    ("computers", ["no_unit_left"], ["defeat"]),
                ],
                42,
            )
            mp = _HERE / "mods" / "aoe2" / "multi" / "jl3.txt"
            world._parse_map(mp.read_text(encoding="utf-8"))
            world.square_width = int(world.square_width * PRECISION)
            world._build_map()

            print("PRECISION =", PRECISION)
            print("square_width =", world.square_width)
            # 相邻格中心距离
            byname = {getattr(s, "name", "?"): s for s in world.squares}
            for a, b in (("0,1", "1,1"), ("0,1", "0,2"), ("0,1", "1,2")):
                sa, sb = byname.get(a), byname.get(b)
                if not sa or not sb:
                    continue
                dx = sb.x - sa.x
                dy = sb.y - sa.y
                print(f"center dist {a}->{b}: dx={dx} dy={dy} d={(dx*dx+dy*dy) ** 0.5:.0f}")
            print()
            for t in ("peasant", "scout_cavalry", "town_center", "mill", "aoe_archer", "militia"):
                uc = rules.unit_class(t)
                if uc is None:
                    print(f"{t}: <none>")
                    continue
                sr = getattr(uc, "sight_range", None)
                print(f"{t}: sight_range={sr} ({None if sr is None else sr / PRECISION})")
            print()
            print("worldentity default sight_range = 85*PRECISION//10 =", 85 * PRECISION // 10)
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
