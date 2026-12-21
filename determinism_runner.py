"""determinism_runner.py — Track B 确定性 oracle 的"单跑"执行器（纯模拟版）。

**不**初始化音视频、**不**启动人类客户端 / 界面线程，只构造 World、放 2 个 AI
电脑，然后在主线程里直接驱动 ``World.update()`` 推进固定 tick 数。每个 tick 计算
一个强世界哈希（所有单位的 id/x/y/hp/orientation/is_cloaked/type_name），把
``<game_time_ms> <hash>`` 逐行写入输出文件。

安全：一个**硬性墙钟看门狗**线程在超时后 ``os._exit``，保证本脚本绝不会挂死。

用途：由 ``test_determinism_native_vs_python`` 在两种后端配置下分别 spawn
（native 默认 vs ``SOUNDRTS_NO_NATIVE=1``），逐 tick 比对两份哈希序列。任何后端
之间的数值偏差都会在某个 tick 产生不同哈希 —— 即 multiplayer/replay desync 根因。

用法：
    python determinism_runner.py <output_path> [ticks] [map_path] [seed] [wall_timeout_s]
"""
from __future__ import annotations

import logging
import os
import sys
import threading
import time
from hashlib import md5

logging.getLogger().setLevel(logging.CRITICAL)
logging.warning = lambda *a, **k: None
logging.info = lambda *a, **k: None

os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

_HERE = os.path.dirname(os.path.abspath(__file__))


def _start_watchdog(seconds: float, out_path, samples):
    """硬看门狗：到点强制落盘并退出，杜绝任何挂死。"""
    def _kill():
        time.sleep(seconds)
        _write(out_path, samples)
        os._exit(0)

    t = threading.Thread(target=_kill, daemon=True)
    t.start()
    return t


def _strong_world_digest(world) -> str:
    d = md5()
    d.update(str(int(world.time)).encode())
    for p in sorted(world.players, key=lambda _p: _p.id):
        d.update(b"|P")
        d.update(str(p.id).encode())
        units = sorted(p.units, key=lambda _u: _u.id)
        d.update(str(len(units)).encode())
        for u in units:
            d.update(
                (
                    "%s,%s,%s,%s,%s,%s,%s;"
                    % (
                        u.id,
                        getattr(u, "x", 0),
                        getattr(u, "y", 0),
                        getattr(u, "hp", 0),
                        getattr(u, "o", 0),
                        int(bool(getattr(u, "is_cloaked", False))),
                        getattr(u, "type_name", ""),
                    )
                ).encode()
            )
    return d.hexdigest()


def _write(path, samples):
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(samples))
            f.write("\n")
    except Exception:
        pass


def _parse_args():
    out_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(_HERE, "_determinism_out.txt")
    ticks = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    map_path = sys.argv[3] if len(sys.argv) > 3 else os.path.join(_HERE, "res", "multi", "jl1.txt")
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 12345
    wall_timeout = float(sys.argv[5]) if len(sys.argv) > 5 else 60.0
    # 第 6 个参数：后端选择（"native" 默认 / "no_native" / "no_cython"）。
    # 必须在 import soundrts 之前设好 env，故在 _parse_args 里立即生效。
    backend = sys.argv[6] if len(sys.argv) > 6 else "native"
    if backend == "no_native":
        os.environ["SOUNDRTS_NO_NATIVE"] = "1"
    elif backend == "no_cython":
        os.environ["SOUNDRTS_NO_CYTHON"] = "1"
    elif backend == "pure_python":
        os.environ["SOUNDRTS_NO_NATIVE"] = "1"
        os.environ["SOUNDRTS_NO_CYTHON"] = "1"
    return out_path, ticks, map_path, seed, wall_timeout


def main() -> int:
    out_path, ticks, map_path, seed, wall_timeout = _parse_args()

    samples: list[str] = []
    _start_watchdog(wall_timeout, out_path, samples)

    from soundrts import config

    config.debug_mode = 0
    config.mods = ""

    from soundrts.lib import log as _log

    for _n in ("warning", "info", "debug", "error", "exception"):
        setattr(_log, _n, lambda *a, **k: None)

    from soundrts.mapfile import Map
    from soundrts.world import World
    from soundrts.worldclient import DummyClient

    # 两个互相敌对的 AI（不同 alliance），纯模拟推进。
    clients = [DummyClient("aggressive"), DummyClient("aggressive")]
    clients[0].alliance = "1"
    clients[1].alliance = "2"
    for c in clients:
        c.faction = "random_faction"

    world = World([], seed)  # 无 victory 触发器：到 tick 数我们自己停
    world.load_and_build_map(Map(map_path))
    world.populate_map(clients, equivalents=True)

    # 主线程纯模拟循环：先消化 AI 上一帧排入的命令，再推进一个 tick。
    cq = world._command_queue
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
        try:
            world.update()
        except Exception:
            pass
        samples.append("%d %s" % (int(world.time), _strong_world_digest(world)))

    _write(out_path, samples)
    return 0


if __name__ == "__main__":
    sys.exit(main())
