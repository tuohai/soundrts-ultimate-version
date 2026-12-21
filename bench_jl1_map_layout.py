#!/usr/bin/env python3
"""jl1 地图结构 + 「AI 首次发现人类」时间分布。

用法:
  python bench_jl1_map_layout.py            # 打印地图结构
  python bench_jl1_map_layout.py --seeds 40..60   # 统计发现时间
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
import warnings
from pathlib import Path

_HERE = Path(__file__).resolve().parent
DEFAULT_MAP = _HERE / "res" / "multi" / "jl1.txt"


def _silence_logs() -> None:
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


def _build_world(map_path: Path, ai_type: str, seed: int):
    from soundrts.definitions import rules
    from soundrts.lib.nofloat import PRECISION
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient

    res.load_rules_and_ai()
    text = map_path.read_text(encoding="utf-8")
    triggers = [
        ("players", ["no_enemy_player_left"], ["victory"]),
        ("players", ["no_building_left"], ["defeat"]),
        ("computers", ["no_unit_left"], ["defeat"]),
    ]
    world = World(triggers, seed)
    world._parse_map(text)
    world.square_width = int(world.square_width * PRECISION)
    world._build_map()

    human = DirectClient("idle_human", None)
    human.faction = rules.factions[0]
    human.alliance = "1"
    human.interface = _StubInterface()
    ai = DummyClient(ai_type)
    ai.faction = rules.factions[0]
    ai.alliance = "2"
    world.populate_map([human, ai], random_starts=False)
    return world


def _fmt(ms):
    if ms is None:
        return "   never"
    s = ms / 1000.0
    return f"{int(s // 60):>2}m{s % 60:04.1f}s"


def _dump_layout(world, human, comp):
    out = []
    out.append("---- jl1 square layout ----")
    for sq in world.squares:
        dep = []
        if getattr(sq, "is_a_deposit", False):
            dep.append(f"{sq.deposit_type}={sq.deposit_quantity}")
        tags = []
        if sq in [world.grid[n] for n in world.starting_squares]:
            tags.append("START")
        out.append(
            f"  id={sq.id:>3} ({sq.x},{sq.y}) "
            f"terrain={getattr(sq, 'terrain', '?'):<12} "
            f"{','.join(dep)} {' '.join(tags)}"
        )
    out.append(f"  human start place: {getattr(getattr(human, 'start_place', None), 'id', '?')}")
    out.append(f"  ai    start place: {getattr(getattr(comp, 'start_place', None), 'id', '?')}")
    out.append("  human units:")
    for u in human.units:
        out.append(
            f"    {u.type_name} at place={getattr(u.place, 'id', '?')} "
            f"pos=({getattr(u, 'x', '?')},{getattr(u, 'y', '?')}) "
            f"sight={getattr(u, 'sight_range', '?')}"
        )
    return "\n".join(out)


def _run_one(map_path, ai_type, seed, limit_ms):
    from soundrts.worldplayercomputer import Computer
    from soundrts.worldunit import Soldier

    world = _build_world(map_path, ai_type, seed)
    human = next(p for p in world.players if not isinstance(p, Computer))
    comp = next(p for p in world.players if isinstance(p, Computer))
    for _ in range(5):
        world.update()

    first_seen = None
    first_attack_target = None
    defeat = None
    # human unit places over time (only when changed)
    human_places = {}
    last_places = None

    while world.time < limit_ms:
        world.update()
        if first_seen is None:
            for o in comp.perception:
                if o.player is human:
                    first_seen = world.time
                    break
        if first_attack_target is None and comp._enemy_presence:
            first_attack_target = world.time
        places = tuple(
            (u.type_name, getattr(u.place, "id", None)) for u in human.units
        )
        if places != last_places:
            last_places = places
            human_places[world.time] = places
        if human.has_been_defeated:
            defeat = world.time
            break
    return {
        "seed": seed,
        "seen": first_seen,
        "attack": first_attack_target,
        "defeat": defeat,
        "human_places": human_places,
    }


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--map", type=Path, default=DEFAULT_MAP)
    p.add_argument("--ai", default="intermediate")
    p.add_argument("--seeds", default="")
    p.add_argument("--minutes", type=float, default=22.0)
    p.add_argument("--out", type=Path, default=_HERE / "bench_jl1_discovery_report.txt")
    args = p.parse_args(argv)

    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    os.chdir(_HERE)

    saved = sys.argv[:]
    sys.argv = [sys.argv[0]]
    chunks = []
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            _silence_logs()
            from soundrts import config

            config.debug_mode = 0
            config.mods = ""

            if not args.seeds:
                world = _build_world(args.map, args.ai, 42)
                from soundrts.worldplayercomputer import Computer

                human = next(p for p in world.players if not isinstance(p, Computer))
                comp = next(p for p in world.players if isinstance(p, Computer))
                chunks.append(_dump_layout(world, human, comp))
            else:
                seeds = [int(x) for x in args.seeds.split(",") if x.strip()]
                limit = int(args.minutes * 60 * 1000)
                chunks.append(f"{'seed':>5} {'发现':>10} {'有目标':>10} {'灭队':>10}")
                seen_list = []
                for seed in seeds:
                    r = _run_one(args.map, args.ai, seed, limit)
                    seen_list.append(r["seen"])
                    chunks.append(
                        f"{r['seed']:>5} {_fmt(r['seen']):>10} "
                        f"{_fmt(r['attack']):>10} {_fmt(r['defeat']):>10}"
                    )
                    chunks.append(
                        "      human units: "
                        + "; ".join(
                            f"{_fmt(t)} {pl}"
                            for t, pl in r["human_places"].items()
                        )
                    )
                ok = [s for s in seen_list if s is not None]
                if ok:
                    chunks.append("")
                    chunks.append(
                        f"发现时间: min={_fmt(min(ok))} max={_fmt(max(ok))} "
                        f"span={(max(ok) - min(ok)) / 60000:.1f} min"
                    )
                    chunks.append(
                        "  " + ", ".join(_fmt(s) for s in sorted(ok))
                    )
    finally:
        sys.argv = saved

    text = "\n".join(chunks) + "\n"
    args.out.write_text(text, encoding="utf-8")
    print(text)
    print(f"[discovery] 写入 {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
