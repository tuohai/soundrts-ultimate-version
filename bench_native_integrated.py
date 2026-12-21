"""bench_native_integrated.py — 安全的 headless 集成基准。

纯模拟（无音视频 / 无人类界面 / 无线程游戏循环），直接驱动 ``World.update()``，
测量每 tick 平均耗时。由命令行选择后端（native / no_native / pure_python），
便于对比 C++ native 默认路径 vs Cython vs 纯 Python 的集成吞吐。

用法：
    python bench_native_integrated.py [ticks] [backend] [map_path] [seed]
    backend ∈ {native, no_native, pure_python}
"""
from __future__ import annotations

import logging
import os
import sys
import time

logging.getLogger().setLevel(logging.CRITICAL)
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

_HERE = os.path.dirname(os.path.abspath(__file__))

ticks = int(sys.argv[1]) if len(sys.argv) > 1 else 200
backend = sys.argv[2] if len(sys.argv) > 2 else "native"
map_path = sys.argv[3] if len(sys.argv) > 3 else os.path.join(_HERE, "res", "multi", "jl1.txt")
seed = int(sys.argv[4]) if len(sys.argv) > 4 else 12345

if backend == "no_native":
    os.environ["SOUNDRTS_NO_NATIVE"] = "1"
elif backend == "pure_python":
    os.environ["SOUNDRTS_NO_NATIVE"] = "1"
    os.environ["SOUNDRTS_NO_CYTHON"] = "1"


def main() -> int:
    from soundrts import config

    config.debug_mode = 0
    config.mods = ""
    from soundrts.lib import log as _log

    for _n in ("warning", "info", "debug", "error", "exception"):
        setattr(_log, _n, lambda *a, **k: None)

    from soundrts.mapfile import Map
    from soundrts.world import World
    from soundrts.worldclient import DummyClient

    clients = [DummyClient("aggressive"), DummyClient("aggressive")]
    clients[0].alliance = "1"
    clients[1].alliance = "2"
    for c in clients:
        c.faction = "random_faction"

    world = World([], seed)
    world.load_and_build_map(Map(map_path))
    world.populate_map(clients, equivalents=True)

    cq = world._command_queue
    samples = []
    for _ in range(ticks):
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
        except Exception:
            pass
        samples.append(time.perf_counter() - t0)

    samples.sort()
    n = len(samples)
    total = sum(samples) * 1000.0
    avg = total / n
    p50 = samples[n // 2] * 1000.0
    p95 = samples[min(n - 1, int(n * 0.95))] * 1000.0
    print(
        "[%s] ticks=%d total=%.1fms avg=%.3fms p50=%.3fms p95=%.3fms"
        % (backend, n, total, avg, p50, p95)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
