#!/usr/bin/env python3
"""Verify Cython accelerators actually help — self-contained A/B bench.

Runs TWO fresh subprocesses (must restart interpreter; ``SOUNDRTS_NO_CYTHON``
is resolved at import time):

  A) Cython enabled  (env unset / 0)
  B) Pure Python     (SOUNDRTS_NO_CYTHON=1)

Measures:
  1) Which backend is live (module name of hot functions)
  2) Micro-benches: nofloat geometry + combat_fast helpers
  3) Short headless World.update loop (cw1, few AIs)

Usage:
  python bench_cython_effect.py
  python bench_cython_effect.py --wall-seconds 25 --micro-iters 800000
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MAP = ROOT / "res" / "multi" / "cw1.txt"
OUT = ROOT / "bench_cython_effect_report.txt"


def _mean_ns(samples: list[float]) -> float:
    return statistics.fmean(samples) if samples else 0.0


def _run_micro(iters: int) -> dict:
    """Hot-path microbench. Caller already set SOUNDRTS_NO_CYTHON before import."""
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

    from soundrts.lib import nofloat as nf

    # When NO_CYTHON is set, do NOT import combat_fast .pyd — measure Python
    # fallbacks the game would use. (nofloat already selects backend at import.)
    no_cy = os.environ.get("SOUNDRTS_NO_CYTHON", "").strip() in ("1", "true", "True")
    cf = None
    has_cf = False
    if not no_cy:
        try:
            from soundrts.combat import combat_fast as cf

            has_cf = True
        except ImportError:
            cf = None
            has_cf = False

    backends = {
        "square_of_distance": getattr(nf.square_of_distance, "__module__", "?"),
        "int_distance": getattr(nf.int_distance, "__module__", "?"),
        "int_cos_1000": getattr(nf.int_cos_1000, "__module__", "?"),
        "combat_fast_imported": has_cf,
        "no_cython_env": os.environ.get("SOUNDRTS_NO_CYTHON", ""),
    }

    # Warm
    acc = 0
    for i in range(10000):
        acc += nf.square_of_distance(i, i + 1, i + 3, i + 7)
        acc += nf.int_distance(i, i + 2, i + 5, i + 9)
        acc += nf.int_cos_1000(i % 360)

    t0 = time.perf_counter()
    for i in range(iters):
        acc += nf.square_of_distance(i, i + 1, i + 3, i + 7)
    t_sod = time.perf_counter() - t0

    t0 = time.perf_counter()
    for i in range(iters):
        acc += nf.int_distance(i, i + 2, i + 5, i + 9)
    t_dist = time.perf_counter() - t0

    t0 = time.perf_counter()
    for i in range(iters):
        acc += nf.int_cos_1000(i % 360)
    t_cos = time.perf_counter() - t0

    vs = {"footman": 2000, "archer": 3000, "cavalry": 5000}
    isa = ("soldier", "cavalry")
    t_vs = 0.0
    t_range = 0.0
    if has_cf:
        t0 = time.perf_counter()
        for i in range(iters):
            acc += int(cf.resolve_vs_lookup(vs, "knight", isa) or 0)
        t_vs = time.perf_counter() - t0

        t0 = time.perf_counter()
        for i in range(iters):
            acc += 1 if cf.range_check(i * i, 12000, 0, 500) else 0
        t_range = time.perf_counter() - t0
    else:
        # Pure-Python equivalent used when combat_fast missing / disabled callers
        def _resolve_vs_py(vs_dict, type_name, expanded_is_a):
            if vs_dict is None:
                return None
            if type_name is not None:
                v = vs_dict.get(type_name)
                if v is not None:
                    return v
            if expanded_is_a is None:
                return None
            for t in expanded_is_a:
                v = vs_dict.get(t)
                if v is not None:
                    return v
            return None

        def _range_check_py(dist2, eff_range, min_range, collision):
            max_range2 = (eff_range + collision) ** 2
            if min_range > 0:
                min_range2 = (min_range + collision) ** 2
                if dist2 < min_range2:
                    return False
            return dist2 <= max_range2

        t0 = time.perf_counter()
        for i in range(iters):
            acc += int(_resolve_vs_py(vs, "knight", isa) or 0)
        t_vs = time.perf_counter() - t0

        t0 = time.perf_counter()
        for i in range(iters):
            acc += 1 if _range_check_py(i * i, 12000, 0, 500) else 0
        t_range = time.perf_counter() - t0

    return {
        "backends": backends,
        "iters": iters,
        "acc": acc,
        "micro_s": {
            "square_of_distance": t_sod,
            "int_distance": t_dist,
            "int_cos_1000": t_cos,
            "resolve_vs_lookup": t_vs,
            "range_check": t_range,
        },
        "micro_ns_per_call": {
            k: (v / iters) * 1e9 for k, v in {
                "square_of_distance": t_sod,
                "int_distance": t_dist,
                "int_cos_1000": t_cos,
                "resolve_vs_lookup": t_vs,
                "range_check": t_range,
            }.items()
        },
    }


def _run_world(wall_seconds: float, nb_ai: int, warmup: int) -> dict:
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

    from soundrts.definitions import rules
    from soundrts.lib.resource import res
    from soundrts.mapfile import Map
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient

    res.load_rules_and_ai()
    raw = MAP.read_bytes()
    world = World(seed=42)
    world.load_and_build_map(Map.loads(raw, MAP.name))
    human = DirectClient("p1", None)
    if rules.factions:
        human.faction = rules.factions[0]
    human.alliance = "1"
    clients = [human]
    for i in range(nb_ai):
        c = DummyClient("easy")
        if rules.factions:
            c.faction = rules.factions[0]
        c.alliance = "1" if i < nb_ai // 2 else "2"
        clients.append(c)
    world.populate_map(clients, random_starts=False)

    for _ in range(warmup):
        world.update()

    samples: list[float] = []
    wall0 = time.perf_counter()
    while (time.perf_counter() - wall0) < wall_seconds:
        t0 = time.perf_counter()
        world.update()
        samples.append(time.perf_counter() - t0)

    wall = time.perf_counter() - wall0
    game_s = world.time / 1000.0
    return {
        "ticks": len(samples),
        "wall_s": wall,
        "game_s": game_s,
        "speed_x": (game_s / wall) if wall > 0 else 0.0,
        "tick_ms_mean": _mean_ns(samples) * 1000.0,
        "tick_ms_median": statistics.median(samples) * 1000.0 if samples else 0.0,
        "n_units": sum(len(p.units) for p in world.players),
    }


def worker_main(args: argparse.Namespace) -> int:
    # soundrts.options parses sys.argv with optparse on import — strip our flags.
    sys.argv = [sys.argv[0]]

    label = "cython" if not args.no_cython else "python"
    if args.no_cython:
        os.environ["SOUNDRTS_NO_CYTHON"] = "1"
    else:
        os.environ.pop("SOUNDRTS_NO_CYTHON", None)

    micro = _run_micro(args.micro_iters)
    world = _run_world(args.wall_seconds, args.nb_ai, args.warmup_ticks)
    payload = {"label": label, "micro": micro, "world": world}
    print(json.dumps(payload), flush=True)
    return 0


def _spawn(no_cython: bool, args: argparse.Namespace) -> dict:
    env = os.environ.copy()
    env["SDL_VIDEODRIVER"] = "dummy"
    env["SDL_AUDIODRIVER"] = "dummy"
    if no_cython:
        env["SOUNDRTS_NO_CYTHON"] = "1"
    else:
        env.pop("SOUNDRTS_NO_CYTHON", None)

    cmd = [
        sys.executable,
        str(Path(__file__).resolve()),
        "--worker",
        "--micro-iters",
        str(args.micro_iters),
        "--wall-seconds",
        str(args.wall_seconds),
        "--nb-ai",
        str(args.nb_ai),
        "--warmup-ticks",
        str(args.warmup_ticks),
    ]
    if no_cython:
        cmd.append("--no-cython")

    proc = subprocess.run(
        cmd,
        cwd=str(ROOT),
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"worker failed (no_cython={no_cython}):\n"
            f"stdout:\n{proc.stdout[-2000:]}\n"
            f"stderr:\n{proc.stderr[-2000:]}"
        )
    # Last JSON line
    lines = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip().startswith("{")]
    if not lines:
        raise RuntimeError(f"no JSON from worker:\n{proc.stdout[-2000:]}\n{proc.stderr[-2000:]}")
    return json.loads(lines[-1])


def _speedup(python_t: float, cython_t: float) -> float:
    if cython_t <= 0:
        return 0.0
    return python_t / cython_t


def main_compare(args: argparse.Namespace) -> int:
    print("Running Cython-enabled worker...")
    cy = _spawn(False, args)
    print("Running pure-Python worker (SOUNDRTS_NO_CYTHON=1)...")
    py = _spawn(True, args)

    lines = [
        "=" * 72,
        "bench_cython_effect — Cython vs pure Python (fresh subprocesses)",
        "=" * 72,
        "",
        "Backends (must differ if .pyd is active):",
        f"  Cython   square_of_distance -> {cy['micro']['backends']['square_of_distance']}",
        f"  Python   square_of_distance -> {py['micro']['backends']['square_of_distance']}",
        f"  Cython   combat_fast_imported={cy['micro']['backends']['combat_fast_imported']}",
        f"  Python   combat_fast_imported={py['micro']['backends']['combat_fast_imported']}",
        "",
        f"Micro ({args.micro_iters} iters), ns/call:",
        f"  {'op':22} {'python':>12} {'cython':>12} {'speedup':>10}",
    ]
    for key in (
        "square_of_distance",
        "int_distance",
        "int_cos_1000",
        "resolve_vs_lookup",
        "range_check",
    ):
        pns = py["micro"]["micro_ns_per_call"][key]
        cns = cy["micro"]["micro_ns_per_call"][key]
        lines.append(
            f"  {key:22} {pns:12.1f} {cns:12.1f} {_speedup(pns, cns):9.2f}x"
        )

    lines += [
        "",
        f"Headless World.update (~{args.wall_seconds}s wall, {args.nb_ai} AI, map={MAP.name}):",
        f"  {'metric':22} {'python':>12} {'cython':>12} {'speedup':>10}",
    ]
    for key, higher_better in (
        ("tick_ms_mean", False),
        ("tick_ms_median", False),
        ("speed_x", True),
        ("ticks", True),
        ("game_s", True),
    ):
        pv = py["world"][key]
        cv = cy["world"][key]
        if higher_better:
            sp = _speedup(cv, pv) if pv else 0.0  # cy/py for speed
            # For higher-better, speedup = cython/python
            sp = (cv / pv) if pv else 0.0
        else:
            sp = _speedup(pv, cv)
        lines.append(f"  {key:22} {pv:12.3f} {cv:12.3f} {sp:9.2f}x")

    lines += [
        "",
        f"  units@end python={py['world']['n_units']}  cython={cy['world']['n_units']}",
        "",
        "Interpretation:",
        "  speedup > 1.0 means Cython path is faster for that metric.",
        "  If backends show the same module for both runs, .pyd was not used.",
        "",
    ]
    text = "\n".join(lines)
    print(text)
    OUT.write_text(text, encoding="utf-8")
    print(f"Wrote {OUT}")

    # Soft assert used by --check
    sod_ok = cy["micro"]["backends"]["square_of_distance"] != py["micro"][
        "backends"
    ]["square_of_distance"]
    sod_sp = _speedup(
        py["micro"]["micro_ns_per_call"]["square_of_distance"],
        cy["micro"]["micro_ns_per_call"]["square_of_distance"],
    )
    world_sp = _speedup(py["world"]["tick_ms_mean"], cy["world"]["tick_ms_mean"])
    if args.check:
        if not sod_ok:
            print("CHECK FAIL: backends identical — Cython not engaged?")
            return 2
        if sod_sp < 1.2:
            print(f"CHECK FAIL: square_of_distance speedup {sod_sp:.2f}x < 1.2")
            return 3
        print(f"CHECK OK: sod_speedup={sod_sp:.2f}x world_tick_speedup={world_sp:.2f}x")
    return 0


def parse_args(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    p.add_argument("--no-cython", action="store_true", help=argparse.SUPPRESS)
    p.add_argument("--micro-iters", type=int, default=500_000)
    p.add_argument("--wall-seconds", type=float, default=20.0)
    p.add_argument("--nb-ai", type=int, default=6)
    p.add_argument("--warmup-ticks", type=int, default=30)
    p.add_argument(
        "--check",
        action="store_true",
        help="exit non-zero if Cython not faster on micro sod (≥1.2x)",
    )
    return p.parse_args(argv)


if __name__ == "__main__":
    args = parse_args()
    if args.worker:
        raise SystemExit(worker_main(args))
    raise SystemExit(main_compare(args))
