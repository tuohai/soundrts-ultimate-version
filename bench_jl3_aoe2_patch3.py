#!/usr/bin/env python3
"""aoe2 / jl3: 实验 —— 修复「补种木预留」导致的食物采集死锁。"""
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


def _install_patch():
    from soundrts import worldplayercomputer as wpc
    from soundrts.definitions import rules
    from soundrts.worldplayercomputer import Computer

    # --- 1) 补种木预留：农场还没被采空时不预留 ---
    def _age_up_farm_wood_reserve(self):
        if self._wood_below_pending_building():
            return 0
        need = self._cultivate_missing_wood()
        if need:
            return need
        for u in getattr(self, "units", ()) or ():
            if not getattr(u, "auto_cultivate", 0):
                continue
            prod = getattr(u, "production_cost", None)
            if prod is None:
                prod = getattr(getattr(u, "type", None), "production_cost", None)
            prod = prod or ()
            wood = prod[1] if len(prod) > 1 else 0
            if not wood:
                continue
            qty = int(getattr(u, "resource_qty", 0) or 0)
            cap = int(getattr(u, "resource_volume_max", 0) or 0)
            if cap and qty > cap // 2:
                # 农场还满着：先把里面的食物采回来，不要把人锁在木头上
                continue
            return wood
        return 0

    Computer._age_up_farm_wood_reserve = _age_up_farm_wood_reserve

    # --- 2) 木材优先级例外：用「升代确实缺食物」判断 ---
    orig_ratio = Computer._resource_need_ratio_compute

    def _ratio(self, resource_index):
        r = orig_ratio(self, resource_index)
        if resource_index == 1 and r <= -3.0:
            try:
                missing = self._age_up_missing_resource_types()
                harvestable = self._has_harvestable_food_buildings()
            except Exception:
                missing, harvestable = frozenset(), False
            if "resource3" in missing and harvestable:
                return 2.0
        return r

    Computer._resource_need_ratio_compute = _ratio

    # --- 3) idle worker：同样的例外 ---
    orig_idle = Computer._idle_workers_gather

    def _idle(self):
        return orig_idle(self)

    Computer._idle_workers_gather = _idle


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=20.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--every", type=float, default=120.0)
    p.add_argument("--patch", action="store_true")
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

            if args.patch:
                _install_patch()

            world = _build(args.seed)
            comps = [
                c
                for c in world.players
                if getattr(c.client, "AI_type", None) == "intermediate"
            ]
            interval = int(args.every * 1000)
            last = -1
            while world.time < limit:
                world.update()
                if world.time - last >= interval:
                    last = world.time
                    print(f"=== t={_fmt(world.time)} ===")
                    for ai in comps:
                        res = list(ai.resources)
                        kinds = collections.Counter()
                        for u in list(ai.units):
                            if getattr(u, "is_a_building", False):
                                continue
                            if {"peasant", "villager", "herdsman"} & set(
                                getattr(u, "expanded_is_a", ()) or ()
                            ):
                                continue
                            kinds[getattr(u, "type_name", "?")] += 1
                        farms = [
                            u for u in list(ai.units) if getattr(u, "auto_cultivate", 0)
                        ]
                        assign = collections.Counter()
                        for w in list(getattr(ai, "_workers", ()) or ()):
                            o = getattr(w, "orders", None) or ()
                            kw = getattr(o[0], "keyword", "?") if o else "idle"
                            tgt = getattr(o[0], "target", None) if o else None
                            assign[f"{kw}:{getattr(tgt,'type_name',None)}"] += 1
                        print(
                            f"  {ai.faction}: ln={getattr(ai,'_line_nb',-1)} "
                            f"w={res[1]/1000:.0f} f={res[2]/1000:.0f} "
                            f"up={sorted(getattr(ai,'upgrades',()) or ())} "
                            f"army={dict(kinds)} "
                            f"farms={[(int(getattr(f,'resource_qty',0))) for f in farms]}"
                        )
                        print(f"      assign={dict(assign)}")
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
