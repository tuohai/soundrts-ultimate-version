#!/usr/bin/env python3
"""jl1 无头：玩家挂机，中级电脑灭队时间测量。

默认跑多个 seed，记录：
  - 中级 AI 开局随机分支（very_early_rush / early_rush / rush / phase2）
  - 首次进攻：敌方战斗单位进入我方出生点（或相邻格）
  - 首次造成伤害：我方单位/建筑 HP 下降
  - 我方败北（无建筑留下 → defeat）

用法:
  python bench_jl1_idle_defeat.py
  python bench_jl1_idle_defeat.py --seeds 42,43,44,45,46,47,48 --minutes 25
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
DEFAULT_MAP = _HERE / "res" / "multi" / "jl1.txt"
REPORT_PATH = _HERE / "bench_jl1_idle_defeat_report.txt"

# intermediate AI opening branches (res/ai.txt)
_OPENING_LABELS = (
    "very_early_rush",
    "early_rush",
    "rush",
    "phase2",
)


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="jl1 idle-vs-intermediate defeat timing")
    p.add_argument("--map", type=Path, default=DEFAULT_MAP)
    p.add_argument("--ai", default="intermediate", help="AI difficulty (default: intermediate)")
    p.add_argument("--minutes", type=float, default=25.0, help="game-time timeout minutes")
    p.add_argument(
        "--seeds",
        default="42,43,44,45,46,47,48,49,50,51",
        help="comma-separated RNG seeds",
    )
    p.add_argument("--report", type=Path, default=REPORT_PATH)
    return p.parse_args(argv)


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


def _fmt_ms(ms: int | None) -> str:
    if ms is None:
        return "-"
    s = ms / 1000.0
    m = int(s // 60)
    sec = s - m * 60
    return f"{m:d}m{sec:04.1f}s ({ms} ms)"


def _is_combat_mobile(u) -> bool:
    """Soldiers / siege / air that can leave base — not workers/buildings."""
    if getattr(u, "is_a_building", False):
        return False
    tt = getattr(u, "type_name", "") or ""
    if tt in ("peasant", "worker"):
        return False
    dmg = getattr(u, "damage", 0) or 0
    menace = getattr(u, "menace", 0) or 0
    return dmg > 0 or menace > 0


def _hp_snapshot(player) -> dict:
    return {u.id: getattr(u, "hp", 0) for u in list(player.units)}


class _StubInterface:
    """DirectClient.push needs interface when a player is defeated/quits."""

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
    default_triggers = [
        ("players", ["no_enemy_player_left"], ["victory"]),
        ("players", ["no_building_left"], ["defeat"]),
        ("computers", ["no_unit_left"], ["defeat"]),
    ]
    world = World(default_triggers, seed)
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


def _detect_opening(comp) -> str | None:
    """After AI has run its first goto_random, infer opening from _line_nb."""
    plan = getattr(comp, "_plan", None) or []
    line_nb = getattr(comp, "_line_nb", 0)
    # Walk backwards from current line to find nearest preceding label
    for i in range(line_nb, -1, -1):
        if i >= len(plan):
            continue
        words = plan[i].split()
        if words and words[0] == "label" and len(words) > 1:
            name = words[1]
            if name in _OPENING_LABELS:
                return name
            if name == "phase1":
                # still on phase1 — not jumped yet
                return "phase1(pending)"
    return None


def _run_one(map_path: Path, ai_type: str, seed: int, game_limit_ms: int) -> dict:
    from soundrts.worldplayercomputer import Computer

    world = _build_world(map_path, ai_type, seed)
    human = next(p for p in world.players if not isinstance(p, Computer))
    comp = next(p for p in world.players if isinstance(p, Computer))

    human_start = getattr(human, "start_place", None) or (
        human.units[0].place if human.units else None
    )
    human_start_name = getattr(human_start, "name", "?")
    ai_start_name = getattr(getattr(comp, "start_place", None), "name", "?")

    hp0 = _hp_snapshot(human)
    opening = None
    first_base_enter_ms = None  # combat unit stands on human start square
    first_damage_ms = None      # any human unit/building HP drop or death
    defeat_ms = None
    stop_reason = "timeout"

    # Let AI process initial script lines (goto_random etc.)
    for _ in range(5):
        world.update()
    opening = _detect_opening(comp)

    wall0 = time.perf_counter()
    ticks = 0
    while world.time < game_limit_ms:
        world.update()
        ticks += 1

        if opening is None or opening.endswith("(pending)"):
            opening = _detect_opening(comp)

        # combat unit inside human spawn square (= meaningful "进攻进家")
        if first_base_enter_ms is None and human_start is not None:
            for u in list(comp.units):
                if not _is_combat_mobile(u):
                    continue
                if u.place is human_start:
                    first_base_enter_ms = world.time
                    break

        # human took damage
        if first_damage_ms is None:
            cur = _hp_snapshot(human)
            for uid, hp in hp0.items():
                if uid in cur and cur[uid] < hp:
                    first_damage_ms = world.time
                    break
            # also detect deleted / dead units as damage
            if first_damage_ms is None and any(uid not in cur for uid in hp0):
                first_damage_ms = world.time
            hp0 = cur

        if human.has_been_defeated:
            defeat_ms = world.time
            stop_reason = "human_defeated"
            break
        if comp.has_been_defeated:
            defeat_ms = world.time
            stop_reason = "ai_defeated_unexpected"
            break
        if getattr(human, "has_victory", False):
            stop_reason = "human_victory_unexpected"
            break

    wall_s = time.perf_counter() - wall0
    return {
        "seed": seed,
        "opening": opening or "?",
        "human_start": human_start_name,
        "ai_start": ai_start_name,
        "first_approach_ms": first_base_enter_ms,
        "first_damage_ms": first_damage_ms,
        "defeat_ms": defeat_ms,
        "stop_reason": stop_reason,
        "game_ms": world.time,
        "ticks": ticks,
        "wall_s": wall_s,
        "human_units_end": len(getattr(human, "units", []) or []),
        "ai_units_end": len(getattr(comp, "units", []) or []),
        "ai_buildings": sum(
            1 for u in getattr(comp, "units", []) or []
            if getattr(u, "is_a_building", False)
        ),
        "ai_soldiers": sum(
            1 for u in getattr(comp, "units", []) or [] if _is_combat_mobile(u)
        ),
    }


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    os.chdir(_HERE)

    seeds = [int(x.strip()) for x in args.seeds.split(",") if x.strip()]
    game_limit_ms = int(args.minutes * 60 * 1000)

    saved = sys.argv[:]
    sys.argv = [sys.argv[0]]
    results = []
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            _silence_logs()
            from soundrts import config

            config.debug_mode = 0
            config.mods = ""

            if not args.map.is_file():
                print(f"map not found: {args.map}", file=sys.stderr)
                return 2

            print(
                f"[jl1-idle] map={args.map.name} ai=1x{args.ai} "
                f"seeds={seeds} timeout={args.minutes}min",
                flush=True,
            )
            for seed in seeds:
                print(f"[jl1-idle] seed={seed} running...", flush=True)
                r = _run_one(args.map, args.ai, seed, game_limit_ms)
                results.append(r)
                print(
                    f"  opening={r['opening']}  approach={_fmt_ms(r['first_approach_ms'])}  "
                    f"damage={_fmt_ms(r['first_damage_ms'])}  "
                    f"defeat={_fmt_ms(r['defeat_ms'])}  "
                    f"({r['stop_reason']}, wall={r['wall_s']:.1f}s)",
                    flush=True,
                )
    finally:
        sys.argv = saved

    # report
    lines = [
        "=" * 78,
        "jl1 挂机 vs 中级电脑 — 灭队时间多 seed 报告",
        "=" * 78,
        "",
        f"地图: {args.map}",
        f"AI:   1 x {args.ai}",
        f"超时: {args.minutes} 游戏分钟",
        f"seed: {seeds}",
        "",
        "说明: intermediate AI 开局 `goto_random very_early_rush early_rush rush phase2`",
        "      四选一，所以进攻/灭队时间会明显分叉。",
        "      approach = 敌军战斗单位首次踩进我方出生格；damage = 我方首次掉血/损兵。",
        "",
        "-" * 78,
        f"{'seed':>6}  {'opening':<18}  {'enter_base':>14}  {'damage':>14}  {'defeat':>14}  result",
        "-" * 78,
    ]
    for r in results:
        lines.append(
            f"{r['seed']:>6}  {str(r['opening']):<18}  "
            f"{_fmt_ms(r['first_approach_ms']):>14}  "
            f"{_fmt_ms(r['first_damage_ms']):>14}  "
            f"{_fmt_ms(r['defeat_ms']):>14}  {r['stop_reason']}"
        )
    lines.append("-" * 78)
    lines.append("")

    # group by opening
    by_open: dict[str, list] = {}
    for r in results:
        by_open.setdefault(str(r["opening"]), []).append(r)

    lines.append("按开局分支汇总:")
    for name in _OPENING_LABELS + ("?",):
        group = by_open.get(name, [])
        if not group:
            continue
        defeats = [r["defeat_ms"] for r in group if r["defeat_ms"] is not None]
        approaches = [r["first_approach_ms"] for r in group if r["first_approach_ms"] is not None]
        damages = [r["first_damage_ms"] for r in group if r["first_damage_ms"] is not None]
        lines.append(f"  {name}: n={len(group)}")
        if approaches:
            lines.append(
                f"    进家: min={_fmt_ms(min(approaches))}  "
                f"avg={_fmt_ms(int(sum(approaches)/len(approaches)))}  "
                f"max={_fmt_ms(max(approaches))}"
            )
        if damages:
            lines.append(
                f"    掉血: min={_fmt_ms(min(damages))}  "
                f"avg={_fmt_ms(int(sum(damages)/len(damages)))}  "
                f"max={_fmt_ms(max(damages))}"
            )
        if defeats:
            lines.append(
                f"    灭队: min={_fmt_ms(min(defeats))}  "
                f"avg={_fmt_ms(int(sum(defeats)/len(defeats)))}  "
                f"max={_fmt_ms(max(defeats))}"
            )
        else:
            lines.append("    灭队: (本组均未在超时内灭队)")
    lines.append("")

    # overall
    all_def = [r["defeat_ms"] for r in results if r["defeat_ms"] is not None]
    all_app = [r["first_approach_ms"] for r in results if r["first_approach_ms"] is not None]
    all_dmg = [r["first_damage_ms"] for r in results if r["first_damage_ms"] is not None]
    lines.append("全体:")
    if all_app:
        lines.append(
            f"  进家: min={_fmt_ms(min(all_app))}  max={_fmt_ms(max(all_app))}  "
            f"span={(max(all_app)-min(all_app))/60000:.1f} min"
        )
    if all_dmg:
        lines.append(
            f"  掉血: min={_fmt_ms(min(all_dmg))}  max={_fmt_ms(max(all_dmg))}  "
            f"span={(max(all_dmg)-min(all_dmg))/60000:.1f} min"
        )
    if all_def:
        lines.append(
            f"  灭队: min={_fmt_ms(min(all_def))}  max={_fmt_ms(max(all_def))}  "
            f"span={(max(all_def)-min(all_def))/60000:.1f} min"
        )
    timed_out = sum(1 for r in results if r["stop_reason"] == "timeout")
    lines.append(f"  超时未灭: {timed_out}/{len(results)}")
    lines.append("")

    text = "\n".join(lines) + "\n"
    args.report.write_text(text, encoding="utf-8")
    print(text)
    print(f"[jl1-idle] 报告已写入 {args.report}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
