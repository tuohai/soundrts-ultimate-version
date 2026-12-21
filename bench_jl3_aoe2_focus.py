#!/usr/bin/env python3
"""aoe2 / jl3：为什么 AI 停在 dark_age —— 聚焦探针。"""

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
    if ms is None:
        return "-"
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


def _build(seed, ai_count=3):
    from soundrts.lib.nofloat import PRECISION
    from soundrts.lib.resource import res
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
    factions = ["britons", "franks", "chinese"]
    for i in range(ai_count):
        c = DummyClient("intermediate")
        c.faction = factions[i % len(factions)]
        c.alliance = str(i + 2)
        clients.append(c)
    world.populate_map(clients, random_starts=False, equivalents=True)
    return world


def _dump(c, tag, t):
    res = list(getattr(c, "resources", []) or [])
    res_s = "/".join(str(int(r / 1000)) for r in res[:4]) if res else "?"
    plan = list(getattr(c, "_plan", ()) or ())
    ln = getattr(c, "_line_nb", 0)
    cur = plan[ln] if 0 <= ln < len(plan) else "?"
    print(f"  {tag} t={_fmt(t)} ln={ln} cur=[{cur}]")
    print(
        f"      res(g/w/f/s)={res_s} up={sorted(getattr(c,'upgrades',[]) or [])}"
    )
    try:
        print(
            f"      unmet_cur={c._plan_unmet_phase_names()} "
            f"unmet_all={c._plan_unmet_phase_names(lookahead=True)}"
        )
    except Exception as e:
        print(f"      unmet ERR {e}")
    # 城镇中心上的研究/升级订单
    for u in list(c.units):
        if not getattr(u, "is_a_building", False):
            continue
        tn = getattr(u, "type_name", "?")
        orders = [
            (getattr(o, "keyword", "?"), getattr(getattr(o, "type", None), "__name__", None)
             or getattr(o, "type", None))
            for o in (getattr(u, "orders", None) or ())
        ]
        if orders:
            print(f"      {tn}: orders={orders}")
    # phase advance in progress?
    for ph in ("feudal_age", "castle_age"):
        try:
            if c._phase_advance_in_progress(ph):
                print(f"      phase_advance_in_progress({ph})=True")
        except Exception:
            pass
    try:
        print(
            f"      age_up_needs_food={c._age_up_needs_food()} "
            f"saving_food={c._saving_food_for_age()} "
            f"should_click={c._should_click_plan_phase()}"
        )
    except Exception as e:
        print(f"      flags ERR {e}")
    # 工人
    ws = [u for u in list(c.units) if getattr(u, "is_a_building", False) is False]
    oc = Counter()
    for w in ws:
        o = getattr(w, "orders", None)
        oc[(getattr(w, "type_name", "?"),
            getattr(o[0], "keyword", "none") if o else "idle")] += 1
    print(f"      units={len(ws)} {dict(oc)}")
    bld = Counter(
        getattr(u, "type_name", "?")
        for u in list(c.units)
        if getattr(u, "is_a_building", False)
    )
    print(f"      blds={dict(bld)}")


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=30.0)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--every", type=float, default=3.0)
    p.add_argument("--until", type=float, default=24.0)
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

            world = _build(args.seed, 3)
            comps = [p for p in world.players if isinstance(p, Computer)][:3]
            interval = int(args.every * 60 * 1000)
            until = int(args.until * 60 * 1000)
            last = -1
            while world.time < limit:
                world.update()
                if world.time <= until and world.time - last >= interval:
                    last = world.time
                    print(f"===== t={_fmt(world.time)} =====")
                    for i, c in enumerate(comps):
                        _dump(c, f"AI{i}({c.faction})", world.time)
                    sys.stdout.flush()
    finally:
        sys.argv = saved
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
