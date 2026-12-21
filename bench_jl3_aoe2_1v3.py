#!/usr/bin/env python3
"""aoe2 / jl3：1 人类 + 3 中级电脑，无头诊断。

记录每个 AI 的：
  - 发现敌人（perception 中出现敌方单位）
  - 第一批战斗单位
  - 第一个军事建筑（barracks / archery / stables）
  - 时代升级（feudal / castle）
  - 进攻派遣（constant_attacks 生效后单位开始向敌方移动）
  - 敌军进入我方出生格
  - 我方首次掉血

用法:
  python bench_jl3_aoe2_1v3.py --minutes 30 --seeds 42,43
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
import time
import warnings
from pathlib import Path

_HERE = Path(__file__).resolve().parent
DEFAULT_MAP = _HERE / "mods" / "aoe2" / "multi" / "jl3.txt"
REPORT = _HERE / "bench_jl3_aoe2_1v3_report.txt"

MIL_BUILDINGS = {
    "barracks", "briton_barracks", "frank_barracks", "chinese_barracks",
    "archery_range", "briton_archery", "frank_archery", "chinese_archery",
    "stables", "briton_stable", "frank_stable", "chinese_stable",
    "workshop", "siege_workshop", "monastery",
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
    if ms is None:
        return "-"
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


def _is_combat_mobile(u):
    if getattr(u, "is_a_building", False):
        return False
    if getattr(u, "type_name", "") in ("peasant", "worker"):
        return False
    return (getattr(u, "damage", 0) or 0) > 0 or (getattr(u, "menace", 0) or 0) > 0


def _build(seed, ai_count=3):
    from soundrts.definitions import rules
    from soundrts.lib.nofloat import PRECISION
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient

    res.load_rules_and_ai()
    world = World(
        [
            ("players", ["no_enemy_player_left"], ["victory"]),
            ("players", ["no_building_left"], ["defeat"]),
            ("computers", ["no_unit_left"], ["defeat"]),
        ],
        seed,
    )
    world._parse_map(DEFAULT_MAP.read_text(encoding="utf-8"))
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


def _run_one(seed, limit_ms, ai_count=3, trace=False):
    from soundrts.worldplayercomputer import Computer

    world = _build(seed, ai_count)
    human = next(p for p in world.players if not isinstance(p, Computer))
    comps = [p for p in world.players if isinstance(p, Computer)]

    human_start = None
    for u in human.units:
        if getattr(u, "is_a_building", False):
            human_start = u.place
            break
    hp0 = {u.id: getattr(u, "hp", 0) for u in list(human.units)}

    st = [
        {
            "disc": None, "soldier": None, "milbld": None, "feudal": None,
            "castle": None, "dispatch": None, "enter": None, "dmg": None,
            "line_nb": None, "plan": None,
        }
        for _ in comps
    ]
    trace_rows = []

    for _ in range(5):
        world.update()

    t0 = time.perf_counter()
    last_trace = 0
    while world.time < limit_ms:
        world.update()

        for i, c in enumerate(comps):
            s = st[i]
            if s["disc"] is None:
                for o in getattr(c, "perception", ()) or ():
                    if getattr(o, "player", None) is human:
                        s["disc"] = world.time
                        break
            if s["soldier"] is None:
                if any(_is_combat_mobile(u) for u in list(c.units)):
                    s["soldier"] = world.time
            if s["milbld"] is None:
                for u in list(c.units):
                    if getattr(u, "is_a_building", False) and (
                        getattr(u, "type_name", "") in MIL_BUILDINGS
                        or getattr(u, "type_name", "") in getattr(
                            getattr(u, "type", None), "expanded_is_a", ()
                        ) or ()
                    ):
                        s["milbld"] = world.time
                        break
            ups = set(getattr(c, "upgrades", ()) or ())
            if s["feudal"] is None and "feudal_age" in ups:
                s["feudal"] = world.time
            if s["castle"] is None and "castle_age" in ups:
                s["castle"] = world.time
            if s["line_nb"] is None:
                s["line_nb"] = getattr(c, "_line_nb", 0)
                s["plan"] = list(getattr(c, "_plan", ()) or ())

            # 进攻派遣：军事单位离开展开点，向敌方靠近
            if s["dispatch"] is None and s["milbld"] is not None:
                for u in list(c.units):
                    if not _is_combat_mobile(u):
                        continue
                    o = getattr(u, "orders", None)
                    if o and getattr(o[0], "keyword", None) in ("attack", "go"):
                        tgt = getattr(o[0], "target", None)
                        if tgt is not None and getattr(tgt, "player", None) is not c:
                            s["dispatch"] = world.time
                            break

        if s is not None:
            if human_start is not None:
                for i, c in enumerate(comps):
                    if st[i]["enter"] is None:
                        for u in list(c.units):
                            if _is_combat_mobile(u) and u.place is human_start:
                                st[i]["enter"] = world.time
                                break

        if st[0]["dmg"] is None:
            cur = {u.id: getattr(u, "hp", 0) for u in list(human.units)}
            if any(uid not in cur or cur[uid] < v for uid, v in hp0.items()):
                st[0]["dmg"] = world.time
            hp0 = cur

        if trace and world.time - last_trace >= 60000:
            last_trace = world.time
            row = [f"t={_fmt(world.time)}"]
            for i, c in enumerate(comps):
                u = list(c.units)
                row.append(
                    f"AI{i}: u={len(u)} s={sum(1 for x in u if _is_combat_mobile(x))} "
                    f"b={sum(1 for x in u if getattr(x, 'is_a_building', False))} "
                    f"ln={getattr(c, '_line_nb', 0)} "
                    f"res={list(getattr(c, 'resources', []) or [])[:3]} "
                    f"up={sorted(getattr(c, 'upgrades', []) or [])}"
                )
            trace_rows.append("  ".join(row))

        if human.has_been_defeated:
            break

    return {
        "seed": seed,
        "world_time": world.time,
        "wall": time.perf_counter() - t0,
        "st": st,
        "trace": trace_rows,
        "human_defeated": bool(getattr(human, "has_been_defeated", False)),
    }


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--minutes", type=float, default=30.0)
    p.add_argument("--seeds", default="42,43")
    p.add_argument("--ai-count", type=int, default=3)
    p.add_argument("--trace", action="store_true")
    args = p.parse_args(argv)

    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    os.chdir(_HERE)
    seeds = [int(x) for x in args.seeds.split(",") if x.strip()]
    limit = int(args.minutes * 60 * 1000)

    saved = sys.argv[:]
    sys.argv = [sys.argv[0]]
    lines = []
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

            for seed in seeds:
                print(f"[jl3] seed={seed} running {args.minutes}min ...", flush=True)
                r = _run_one(seed, limit, args.ai_count, args.trace)
                lines.append(f"=== seed {seed} (wall {r['wall']:.1f}s) ===")
                for i, s in enumerate(r["st"]):
                    lines.append(
                        f"  AI{i}: disc={_fmt(s['disc'])} soldier={_fmt(s['soldier'])} "
                        f"milbld={_fmt(s['milbld'])} feudal={_fmt(s['feudal'])} "
                        f"castle={_fmt(s['castle'])} dispatch={_fmt(s['dispatch'])} "
                        f"enter={_fmt(s['enter'])}"
                    )
                    lines.append(f"       line_nb={s['line_nb']}")
                lines.append(f"  human_defeated={r['human_defeated']}")
                for t in r["trace"]:
                    lines.append("    " + t)
                print("\n".join(lines[-len(r['st']) * 2 - 2:]), flush=True)
    finally:
        sys.argv = saved

    text = "\n".join(lines) + "\n"
    REPORT.write_text(text, encoding="utf-8")
    print(text)
    print(f"[jl3] 报告写入 {REPORT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
