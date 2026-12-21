"""bench_ms500.py - 在 ms500 巨型地图上跑 headless benchmark + cProfile。

ms500 = 500x500 = 250000 squares (比 cw1 256x256 大 ~4 倍)。
之前 cw1 上 OK 的代码路径在 ms500 上热键/F3 延迟会暴露：
- perception 大范围可见集
- AI 决策范围搜索
- UI/voice 队列刷新
"""
from __future__ import annotations

import argparse
import cProfile
import io
import logging
import os
import pstats
import sys
import time

logging.getLogger().setLevel(logging.CRITICAL)
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")


def _main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ticks", type=int, default=200)
    ap.add_argument("--warmup", type=int, default=30)
    ap.add_argument("--map", default="res/multi/ms500.txt")
    ap.add_argument("--players", type=int, default=4)
    ap.add_argument("--seed", type=int, default=12345)
    ap.add_argument("--backend", choices=("native", "no_native", "pure_python"), default="native")
    ap.add_argument("--profile", action="store_true", help="run cProfile and dump top-30")
    ap.add_argument("--profile-tick", type=int, default=-1, help="which tick to profile (-1 = none)")
    ap.add_argument("--profile-slowest", action="store_true", help="after the measured run, re-run and profile the slowest tick")
    args = ap.parse_args()

    # PowerShell on Windows mangles '--foo' to a path; fall back to env vars.
    for env_name, attr in (("MS500_TICKS", "ticks"), ("MS500_WARMUP", "warmup"),
                           ("MS500_PLAYERS", "players"), ("MS500_SEED", "seed"),
                           ("MS500_PROFILE_TICK", "profile_tick")):
        v = os.environ.get(env_name)
        if v:
            setattr(args, attr, int(v))
    if os.environ.get("MS500_PROFILE"):
        args.profile = True
    if os.environ.get("MS500_PROFILE_SLOWEST"):
        args.profile_slowest = True
    if os.environ.get("MS500_BACKEND"):
        args.backend = os.environ["MS500_BACKEND"]

    if args.backend == "no_native":
        os.environ["SOUNDRTS_NO_NATIVE"] = "1"
    elif args.backend == "pure_python":
        os.environ["SOUNDRTS_NO_NATIVE"] = "1"
        os.environ["SOUNDRTS_NO_CYTHON"] = "1"

    from soundrts import config
    config.debug_mode = 0
    config.mods = ""

    from soundrts.lib import log as _log
    for _n in ("warning", "info", "debug", "error", "exception"):
        setattr(_log, _n, lambda *a, **k: None)

    from soundrts.mapfile import Map
    from soundrts.world import World
    from soundrts.worldclient import DummyClient

    clients = []
    alliances = ("1", "2", "3", "4")
    for i in range(args.players):
        c = DummyClient("aggressive")
        c.alliance = alliances[i % len(alliances)]
        c.faction = "random_faction"
        clients.append(c)

    world = World([], args.seed)
    t_load0 = time.perf_counter()
    world.load_and_build_map(Map(args.map))
    t_load = time.perf_counter() - t_load0

    t_pop0 = time.perf_counter()
    world.populate_map(clients, equivalents=True)
    t_pop = time.perf_counter() - t_pop0

    # Count units / players after populate
    n_units_total = sum(len(p.units) for p in world.players if hasattr(p, 'units'))
    print(f"[ms500] map={args.map} players={args.players} seed={args.seed}")
    print(f"[ms500] n_squares={getattr(world, 'n_squares', '?')} "
          f"(grid={getattr(world, 'ncols', '?')}x{getattr(world, 'nlines', '?')})")
    print(f"[ms500] n_units_total={n_units_total}")
    print(f"[ms500] load={t_load * 1000:.0f}ms populate={t_pop * 1000:.0f}ms")

    cq = world._command_queue

    # warmup
    for _ in range(args.warmup):
        while not cq.empty():
            player, order = cq.get()
            try:
                if player is None:
                    order()
                else:
                    player.execute_command(order)
            except Exception:
                pass
        try:
            world.update()
        except Exception:
            pass

    # measured run.  Profile is enabled continuously; on slow ticks (>100ms)
    # we dump the partial snapshot and continue.  At the end we keep the last
    # captured slow-tick profile for inspection.
    samples = []
    slow_tick_idx = [-1]
    slow_tick_time = [0.0]
    slow_profiler = None
    slow_profiler_stats = None

    SLOW_THRESHOLD_MS = 100.0

    if args.profile:
        # Always-on profiler; cheap on top of world.update().
        active_profiler = cProfile.Profile()
        active_profiler.enable()

    for tick_idx in range(args.ticks):
        while not cq.empty():
            player, order = cq.get()
            try:
                if player is None:
                    order()
                else:
                    player.execute_command(order)
            except Exception:
                pass
        t0 = time.perf_counter()
        try:
            world.update()
        except Exception as e:
            print(f"[ms500] update failed at tick {tick_idx}: {e}")
        dt = time.perf_counter() - t0
        samples.append(dt)
        if dt * 1000.0 > SLOW_THRESHOLD_MS:
            # Capture a snapshot for this slow tick by stopping/starting the
            # profiler and dumping stats.
            if args.profile:
                active_profiler.disable()
                buf = io.StringIO()
                pstats.Stats(active_profiler, stream=buf).sort_stats("tottime").print_stats(50)
                if dt > slow_tick_time[0]:
                    slow_tick_time[0] = dt
                    slow_tick_idx[0] = tick_idx
                    slow_profiler_stats = buf.getvalue()
                active_profiler.enable()
        else:
            if dt > slow_tick_time[0]:
                slow_tick_time[0] = dt
                slow_tick_idx[0] = tick_idx

    samples.sort()
    n = len(samples)
    total = sum(samples) * 1000.0
    avg = total / n
    p50 = samples[n // 2] * 1000.0
    p95 = samples[min(n - 1, int(n * 0.95))] * 1000.0
    p99 = samples[min(n - 1, int(n * 0.99))] * 1000.0
    pmax = samples[-1] * 1000.0
    print(f"[{args.backend}] ticks={n} total={total:.1f}ms avg={avg:.3f}ms"
          f" p50={p50:.3f}ms p95={p95:.3f}ms p99={p99:.3f}ms pmax={pmax:.3f}ms")
    print(f"[ms500] slowest tick = #{slow_tick_idx[0]} ({slow_tick_time[0]*1000:.1f}ms)")

    if n >= 20:
        buckets = [0] * 10
        edges = (1, 5, 10, 20, 50, 100, 200, 500, 1000)
        for s in samples:
            ms = s * 1000.0
            placed = False
            for bi, e in enumerate(edges):
                if ms < e:
                    buckets[bi] += 1
                    placed = True
                    break
            if not placed:
                buckets[9] += 1
        print("[ms500] tick-time distribution (ms):")
        labels = ("<1", "1-5", "5-10", "10-20", "20-50", "50-100", "100-200", "200-500", "500-1000", ">1000")
        for lab, c in zip(labels, buckets):
            print(f"  {lab:>8}: {'#' * min(c, 60)} {c}")

    if args.profile:
        active_profiler.disable()
        if slow_profiler_stats:
            print(f"\n=== cProfile top-50 by tottime (slowest tick #{slow_tick_idx[0]}, "
                  f"{slow_tick_time[0]*1000:.1f}ms) ===")
            print(slow_profiler_stats)
        else:
            print("[ms500] no tick exceeded slow threshold; "
                  f"pmax was {samples[-1]*1000:.1f}ms; "
                  f"try raising ticks or lowering SLOW_THRESHOLD_MS.")


if __name__ == "__main__":
    _main()
