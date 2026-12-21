#!/usr/bin/env python3
"""aoe2 / jl3：AI 经济速率探针（木材/食物/黄金 + 工人分配 + 农田状态）。"""

from __future__ import annotations

import argparse
import logging
import os
import sys
import warnings
from collections import Counter
from pathlib import Path

_HERE = Path(__file__).resolve().parent
MAP = _HERE / "mods" / "aoe2" / "multi" / "jl3.txt"

WORKER_TYPES = {
    "peasant",
    "frank_villager",
    "chinese_villager",
    "mongol_herdsman",
    "britons_villager",
    "worker",
}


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


def _build(seed):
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
    for i, fac in enumerate(["britons", "franks", "chinese"]):
        c = DummyClient("intermediate")
        c.faction = fac
        c.alliance = str(i + 2)
        clients.append(c)
    world.populate_map(clients, random_starts=False, equivalents=True)
    return world


def _gather_kind(u):
    """工人当前采集的资源种类。"""
    for o in (getattr(u, "orders", None) or []):
        kw = getattr(o, "keyword", None)
        if kw == "gather":
            tgt = getattr(o, "target", None)
            rt = getattr(tgt, "resource_type", None)
            return rt or "?"
    return "idle"


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=30.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--every", type=float, default=2.0)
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
            human = next(p for p in world.players if not isinstance(p, Computer))
            comps = [p for p in world.players if isinstance(p, Computer)][:3]
            prev = {}
            interval = int(args.every * 60 * 1000)
            last = -1
            while world.time < limit:
                world.update()
                if world.time - last >= interval:
                    last = world.time
                    dt = args.every * 60.0
                    print(f"--- t={_fmt(world.time)} ---")
                    for i, c in enumerate(comps):
                        res = list(getattr(c, "resources", []) or [])
                        g, w, f = (res[0] / 1000, res[1] / 1000, res[2] / 1000) if len(res) > 2 else (0, 0, 0)
                        workers = [u for u in c.units if getattr(u, "type_name", "") in WORKER_TYPES]
                        kinds = Counter(_gather_kind(u) for u in workers)
                        farms = [u for u in c.units if getattr(u, "type_name", "") == "farm"]
                        alive = sum(1 for u in farms if getattr(u, "resource_qty", 0) > 0)
                        pr = prev.get(i)
                        rates = ""
                        if pr:
                            rates = (
                                f"d_gold={g - pr[0]:+.1f} d_wood={w - pr[1]:+.1f} "
                                f"d_food={f - pr[2]:+.1f} per_min="
                                f"{(g - pr[0]) / dt:+.1f}/{(w - pr[1]) / dt:+.1f}/{(f - pr[2]) / dt:+.1f}"
                            )
                        prev[i] = (g, w, f)
                        print(
                            f"  AI{i}({c.faction}) g={g:.0f} w={w:.0f} f={f:.0f} {rates}"
                        )
                        print(
                            f"      workers={len(workers)} kinds={dict(kinds)} "
                            f"farms={len(farms)} alive={alive} "
                            f"ln={getattr(c,'_line_nb',0)} up={sorted(getattr(c,'upgrades',[]) or [])}"
                        )
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
