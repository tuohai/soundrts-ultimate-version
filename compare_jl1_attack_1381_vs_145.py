#!/usr/bin/env python3
"""跨版本 jl1 挂机开攻时间对比（1.3.8.1 vs 1.4.5.1）。

每个版本用独立子进程跑（包名都叫 soundrts），多 seed 统计：
  - 开局分支
  - 首次进家 / 首次掉血 / 灭队

用法（在 1.4.5.1 根目录）:
  python compare_jl1_attack_1381_vs_145.py
  python compare_jl1_attack_1381_vs_145.py --seeds 42,43,44,45,46,47,48,49,50,51
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT_1381 = HERE.parent / "soundrts-1.3.8.1"
ROOT_145 = HERE
REPORT = HERE / "compare_jl1_attack_1381_vs_145_report.txt"

WORKER_SCRIPT = r'''
# -*- coding: utf-8 -*-
"""Auto-generated worker: run one version's jl1 idle attack timing."""
from __future__ import annotations

import json
import logging
import os
import sys
import time
import warnings
from pathlib import Path

ROOT = Path(os.environ["COMPARE_ROOT"]).resolve()
MAP_PATH = ROOT / "res" / "multi" / "jl1.txt"
AI_TYPE = os.environ["COMPARE_AI"]
SEEDS = [int(x) for x in os.environ["COMPARE_SEEDS"].split(",") if x.strip()]
MINUTES = float(os.environ.get("COMPARE_MINUTES", "25"))
VERSION_TAG = os.environ.get("COMPARE_TAG", ROOT.name)

OPENING_LABELS = ("very_early_rush", "early_rush", "rush", "phase2")

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))

logging.getLogger().setLevel(logging.CRITICAL)
for _n in ("warning", "info", "debug", "error"):
    setattr(logging, _n, lambda *a, **k: None)


class _StubInterface:
    def queue_srv_event(self, *a, **k):
        pass

    def __getattr__(self, name):
        return lambda *a, **k: None


def _is_combat_mobile(u) -> bool:
    if getattr(u, "is_a_building", False):
        return False
    tt = getattr(u, "type_name", "") or ""
    if tt in ("peasant", "worker"):
        return False
    dmg = getattr(u, "damage", 0) or 0
    menace = getattr(u, "menace", 0) or 0
    return bool(dmg > 0 or menace > 0)


def _hp_snapshot(player):
    return {u.id: getattr(u, "hp", 0) for u in list(player.units)}


def _detect_opening(comp):
    plan = getattr(comp, "_plan", None) or []
    line_nb = getattr(comp, "_line_nb", 0)
    for i in range(min(line_nb, len(plan) - 1), -1, -1):
        words = plan[i].split()
        if words and words[0] == "label" and len(words) > 1:
            name = words[1]
            if name in OPENING_LABELS:
                return name
            if name == "phase1":
                return "phase1(pending)"
    return None


def _build_world(ai_type: str, seed: int):
    from soundrts import config
    from soundrts.definitions import rules
    from soundrts.lib.resource import res
    from soundrts.mapfile import Map
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient

    config.debug_mode = 0
    if hasattr(config, "mods"):
        config.mods = ""
    res.load_rules_and_ai()

    default_triggers = [
        ("players", ["no_enemy_player_left"], ["victory"]),
        ("players", ["no_building_left"], ["defeat"]),
        ("computers", ["no_unit_left"], ["defeat"]),
    ]
    world = World(default_triggers, seed)
    world.load_and_build_map(Map(str(MAP_PATH)))

    human = DirectClient("idle_human", None)
    human.faction = rules.factions[0] if getattr(rules, "factions", None) else "human_faction"
    human.alliance = "1"
    human.interface = _StubInterface()
    ai = DummyClient(ai_type)
    ai.faction = getattr(human, "faction", "human_faction")
    ai.alliance = "2"
    world.populate_map([human, ai], random_starts=False)
    return world


def _run_one(ai_type: str, seed: int, game_limit_ms: int):
    from soundrts.worldplayercomputer import Computer

    world = _build_world(ai_type, seed)
    human = next(p for p in world.players if not isinstance(p, Computer))
    comp = next(p for p in world.players if isinstance(p, Computer))
    human_start = getattr(human, "start_place", None) or (
        human.units[0].place if human.units else None
    )

    hp0 = _hp_snapshot(human)
    opening = None
    enter_ms = None
    damage_ms = None
    defeat_ms = None
    stop_reason = "timeout"

    for _ in range(5):
        world.update()
    opening = _detect_opening(comp)

    wall0 = time.perf_counter()
    ticks = 0
    while world.time < game_limit_ms:
        world.update()
        ticks += 1
        if opening is None or str(opening).endswith("(pending)"):
            opening = _detect_opening(comp)

        if enter_ms is None and human_start is not None:
            for u in list(comp.units):
                if _is_combat_mobile(u) and u.place is human_start:
                    enter_ms = world.time
                    break

        if damage_ms is None:
            cur = _hp_snapshot(human)
            if any(uid in cur and cur[uid] < hp for uid, hp in hp0.items()) or any(
                uid not in cur for uid in hp0
            ):
                damage_ms = world.time
            hp0 = cur

        if getattr(human, "has_been_defeated", False):
            defeat_ms = world.time
            stop_reason = "human_defeated"
            break
        if getattr(comp, "has_been_defeated", False):
            defeat_ms = world.time
            stop_reason = "ai_defeated_unexpected"
            break

    return {
        "version": VERSION_TAG,
        "ai": ai_type,
        "seed": seed,
        "opening": opening or "?",
        "enter_ms": enter_ms,
        "damage_ms": damage_ms,
        "defeat_ms": defeat_ms,
        "stop_reason": stop_reason,
        "game_ms": world.time,
        "ticks": ticks,
        "wall_s": time.perf_counter() - wall0,
        "ai_soldiers_end": sum(1 for u in getattr(comp, "units", []) or [] if _is_combat_mobile(u)),
        "ai_units_end": len(getattr(comp, "units", []) or []),
    }


def main():
    game_limit_ms = int(MINUTES * 60 * 1000)
    saved = sys.argv[:]
    sys.argv = [sys.argv[0]]
    results = []
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            print(
                f"[{VERSION_TAG}] ai={AI_TYPE} seeds={SEEDS} timeout={MINUTES}min",
                flush=True,
            )
            for seed in SEEDS:
                print(f"[{VERSION_TAG}] seed={seed} ...", flush=True)
                r = _run_one(AI_TYPE, seed, game_limit_ms)
                results.append(r)
                def fmt(ms):
                    if ms is None:
                        return "-"
                    s = ms / 1000.0
                    return f"{int(s//60)}m{s%60:04.1f}s"
                print(
                    f"  opening={r['opening']} enter={fmt(r['enter_ms'])} "
                    f"damage={fmt(r['damage_ms'])} defeat={fmt(r['defeat_ms'])} "
                    f"({r['stop_reason']}, wall={r['wall_s']:.1f}s)",
                    flush=True,
                )
    finally:
        sys.argv = saved
    print("JSON_RESULT_START")
    print(json.dumps(results, ensure_ascii=False))
    print("JSON_RESULT_END")


if __name__ == "__main__":
    main()
'''


def _parse_args():
    p = argparse.ArgumentParser()
    p.add_argument(
        "--seeds",
        default="42,43,44,45,46,47,48,49,50,51",
        help="comma-separated seeds",
    )
    p.add_argument("--minutes", type=float, default=25.0)
    p.add_argument("--report", type=Path, default=REPORT)
    return p.parse_args()


def _fmt_ms(ms):
    if ms is None:
        return "-"
    s = ms / 1000.0
    return f"{int(s // 60)}m{s % 60:04.1f}s"


def _run_version(root: Path, tag: str, ai: str, seeds: str, minutes: float) -> list:
    env = os.environ.copy()
    env["COMPARE_ROOT"] = str(root)
    env["COMPARE_AI"] = ai
    env["COMPARE_SEEDS"] = seeds
    env["COMPARE_MINUTES"] = str(minutes)
    env["COMPARE_TAG"] = tag
    env["SDL_VIDEODRIVER"] = "dummy"
    env["SDL_AUDIODRIVER"] = "dummy"
    env["PYTHONUTF8"] = "1"

    worker = root / "_tmp_jl1_attack_worker.py"
    worker.write_text(WORKER_SCRIPT, encoding="utf-8")
    try:
        print(f"\n======== RUN {tag} ({ai}) @ {root} ========", flush=True)
        t0 = time.perf_counter()
        proc = subprocess.run(
            [sys.executable, str(worker)],
            cwd=str(root),
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        wall = time.perf_counter() - t0
        # stream child stdout for progress visibility was captured; print it
        if proc.stdout:
            print(proc.stdout, flush=True)
        if proc.returncode != 0:
            print(proc.stderr, file=sys.stderr, flush=True)
            raise RuntimeError(f"{tag} failed rc={proc.returncode}")
        out = proc.stdout or ""
        if "JSON_RESULT_START" not in out:
            raise RuntimeError(f"{tag}: no JSON result\n{out[-2000:]}")
        raw = out.split("JSON_RESULT_START", 1)[1].split("JSON_RESULT_END", 1)[0].strip()
        results = json.loads(raw)
        print(f"[{tag}] done in {wall:.1f}s wall", flush=True)
        return results
    finally:
        try:
            worker.unlink()
        except OSError:
            pass


def _summarize(label: str, rows: list) -> list[str]:
    lines = [f"### {label}", ""]
    lines.append(
        f"{'seed':>6}  {'opening':<18}  {'enter':>10}  {'damage':>10}  {'defeat':>10}  result"
    )
    lines.append("-" * 78)
    for r in rows:
        lines.append(
            f"{r['seed']:>6}  {str(r.get('opening','?')):<18}  "
            f"{_fmt_ms(r.get('enter_ms')):>10}  "
            f"{_fmt_ms(r.get('damage_ms')):>10}  "
            f"{_fmt_ms(r.get('defeat_ms')):>10}  {r.get('stop_reason')}"
        )
    lines.append("-" * 78)

    by = {}
    for r in rows:
        by.setdefault(str(r.get("opening", "?")), []).append(r)
    lines.append("按开局分支:")
    for name in ("very_early_rush", "early_rush", "rush", "phase2", "?"):
        g = by.get(name)
        if not g:
            continue
        dmgs = [x["damage_ms"] for x in g if x.get("damage_ms") is not None]
        defs = [x["defeat_ms"] for x in g if x.get("defeat_ms") is not None]
        lines.append(f"  {name}: n={len(g)}")
        if dmgs:
            lines.append(
                f"    掉血: min={_fmt_ms(min(dmgs))} avg={_fmt_ms(int(sum(dmgs)/len(dmgs)))} "
                f"max={_fmt_ms(max(dmgs))}"
            )
        if defs:
            lines.append(
                f"    灭队: min={_fmt_ms(min(defs))} avg={_fmt_ms(int(sum(defs)/len(defs)))} "
                f"max={_fmt_ms(max(defs))}"
            )
    all_d = [r["damage_ms"] for r in rows if r.get("damage_ms") is not None]
    all_f = [r["defeat_ms"] for r in rows if r.get("defeat_ms") is not None]
    lines.append("全体:")
    if all_d:
        lines.append(
            f"  掉血: min={_fmt_ms(min(all_d))} max={_fmt_ms(max(all_d))} "
            f"span={(max(all_d)-min(all_d))/60000:.1f}min"
        )
    if all_f:
        lines.append(
            f"  灭队: min={_fmt_ms(min(all_f))} max={_fmt_ms(max(all_f))} "
            f"span={(max(all_f)-min(all_f))/60000:.1f}min"
        )
    lines.append("")
    return lines


def main() -> int:
    args = _parse_args()
    if not ROOT_1381.is_dir():
        print(f"missing 1.3.8.1 at {ROOT_1381}", file=sys.stderr)
        return 2

    rows_1381 = _run_version(
        ROOT_1381, "1.3.8.1", "aggressive", args.seeds, args.minutes
    )
    rows_145 = _run_version(
        ROOT_145, "1.4.5.1", "intermediate", args.seeds, args.minutes
    )

    lines = [
        "=" * 78,
        "jl1 挂机开攻对比: 1.3.8.1 aggressive vs 1.4.5.1 intermediate",
        "=" * 78,
        "",
        f"seeds: {args.seeds}",
        f"timeout: {args.minutes} game minutes",
        "指标: enter=敌兵踩进出生格; damage=我方首次掉血; defeat=灭队",
        "",
    ]
    lines.extend(_summarize("1.3.8.1 / aggressive", rows_1381))
    lines.extend(_summarize("1.4.5.1 / intermediate", rows_145))

    # side-by-side per seed
    lines.append("### 同 seed 对照 (damage)")
    lines.append("")
    lines.append(
        f"{'seed':>6}  {'1381_opening':<18}  {'1381_dmg':>10}  "
        f"{'145_opening':<18}  {'145_dmg':>10}  delta"
    )
    lines.append("-" * 90)
    m145 = {r["seed"]: r for r in rows_145}
    for r in rows_1381:
        o = m145.get(r["seed"], {})
        d1 = r.get("damage_ms")
        d2 = o.get("damage_ms")
        if d1 is not None and d2 is not None:
            delta = f"{(d2 - d1)/1000:+.0f}s"
        else:
            delta = "?"
        lines.append(
            f"{r['seed']:>6}  {str(r.get('opening','?')):<18}  {_fmt_ms(d1):>10}  "
            f"{str(o.get('opening','?')):<18}  {_fmt_ms(d2):>10}  {delta}"
        )
    lines.append("")

    # known script diff notes
    lines.extend(
        [
            "### ai.txt 已知差异 (aggressive/intermediate)",
            "",
            "两边都有: goto_random very_early_rush early_rush rush phase2",
            "1.4.5.1 intermediate 额外:",
            "  - starting_resources 50 50",
            "  - starting_population 10",
            "  - workers 12",
            "  - phase2 多一行: get ... lumbermill shipyard boat destroyer",
            "",
        ]
    )

    text = "\n".join(lines) + "\n"
    args.report.write_text(text, encoding="utf-8")
    print(text)
    print(f"[compare] wrote {args.report}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
