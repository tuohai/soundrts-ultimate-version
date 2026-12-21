#!/usr/bin/env python3
"""aoe2 / jl3: 农场到底能不能被采到？AI 有没有把工人派到 farm。"""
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
    p.add_argument("--minutes", type=float, default=8.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--force", action="store_true")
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
            from soundrts.worldunit.worldworker import Worker
            from soundrts.worldplayercomputer import Computer

            world = _build(args.seed)
            comps = [
                c for c in world.players
                if getattr(c.client, "AI_type", None) == "intermediate"
            ]
            # 统计每 30 秒：有多少工人在采 farm
            farm_orders = collections.Counter()
            last = -1
            while world.time < limit:
                world.update()
                for ai in comps:
                    for w in list(getattr(ai, "_workers", ()) or ()):
                        o = getattr(w, "orders", None) or ()
                        if o and getattr(o[0], "keyword", None) == "gather":
                            farm_orders[
                                (ai.faction, getattr(o[0].target, "type_name", "?"))
                            ] += 1
                if world.time - last >= 30000:
                    last = world.time
                    print(f"=== t={_fmt(world.time)} 采集目标统计 ===")
                    for f in sorted({k[0] for k in farm_orders}):
                        sub = {
                            k[1]: v for k, v in farm_orders.items() if k[0] == f
                        }
                        print(f"  {f}: {sub}")
                    farm_orders.clear()

            print(f"=== t={_fmt(world.time)} 终局快照 ===")
            for ai in comps:
                print(f"--- {ai.faction} res={[int(r/1000) for r in ai.resources]}")
                farms = [
                    u for u in list(ai.units) if getattr(u, "auto_cultivate", 0)
                ]
                for f in farms:
                    print(
                        f"    farm@{f.place.id if f.place else None} "
                        f"qty={getattr(f,'resource_qty',0)} "
                        f"max={getattr(f,'resource_volume_max',0)} "
                        f"producing={getattr(f,'is_producing',None)} "
                        f"mode={getattr(f,'current_production_mode',None)}"
                    )
                workers = [
                    w
                    for w in list(ai.units)
                    if isinstance(w, Worker) and not getattr(w, "is_inside", False)
                ]
                for w in workers:
                    blds = ai._gatherable_building_targets(w)
                    bd = [
                        f"{getattr(b,'type_name',None)}@"
                        f"{b.place.id if b.place else None}"
                        f"(qty={getattr(b,'resource_qty',0)},"
                        f"ratio={ai._resource_need_ratio(ai._target_resource_index(b)):.2f})"
                        for b in blds
                    ]
                    o = getattr(w, "orders", None) or ()
                    cur = (
                        f"{getattr(o[0],'keyword',None)}:"
                        f"{getattr(getattr(o[0],'target',None),'type_name',None)}"
                        if o else "idle"
                    )
                    print(f"    w@{w.place.id if w.place else None} cur={cur} blds={bd}")
                if args.force:
                    # 强制一个工人去采农场，看食物是否增加
                    farm = farms[0] if farms else None
                    if farm is not None and workers:
                        w = workers[0]
                        f0 = ai.resources[2]
                        q0 = farm.resource_qty
                        w.take_order(["stop"])
                        w.take_order(["gather", farm.id])
                        print(f"    [强制] w 改采 farm@{farm.place.id}")
                        for _ in range(60):
                            world.update()
                        print(
                            f"    [强制] 60s 后 food {f0/1000:.1f} -> "
                            f"{ai.resources[2]/1000:.1f}, farm qty {q0} -> "
                            f"{farm.resource_qty}"
                        )
            sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
