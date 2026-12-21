"""bench_treaty_headless_v1510.py - 1.5.1.0 发行版, m2/cw1 + 条约 90 + speed=100, 无头.

复用 main 项目的 bench_*_treaty_headless.py 模式, 但用 sys.path 注入 1.5.1.0 lib.
支持地图名作为第一个参数: m2 (默认) / cw1.

用法:
  cd D:\\Documents\\Downloads\\Compressed\\soundrts-ultimate-version-main
  python bench_treaty_headless_v1510.py m2 20
  python bench_treaty_headless_v1510.py cw1 20
"""

from __future__ import annotations

import os
import sys
import time
import traceback
from pathlib import Path

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["SOUNDRTS_NO_VOICE"] = "1"

# 在 import 任何 soundrts.* 之前注入 1.5.1.0 的 lib
_HERE = os.path.dirname(os.path.abspath(__file__))
_V1510_ROOT = os.environ.get(
    "SOUNDRTS_V1510_ROOT",
    r"D:\Documents\Downloads\Compressed\soundrts-1.5.1.0-windows",
)
for p in (
    _V1510_ROOT,
    os.path.join(_V1510_ROOT, "lib"),
    os.path.join(_V1510_ROOT, "lib", "soundrts"),
):
    if p not in sys.path:
        sys.path.insert(0, p)

# 切到 1.5.1.0 的工作目录 (保证 res/ cfg/ 等相对路径能找到)
os.chdir(_V1510_ROOT)

# 解析参数
_MAP_NAME = sys.argv[1] if len(sys.argv) > 1 else "m2"
try:
    _user_min = float(sys.argv[2]) if len(sys.argv) > 2 else 20.0
except (ValueError, IndexError):
    _user_min = 20.0

TREATY_MINUTES = 90
SPEED = 100

# 地图路径优先 1.5.1.0, 然后回退到主工程
MAP_CANDIDATES = {
    "m2": [
        os.path.join(_V1510_ROOT, "res", "multi", "m2.txt"),
        os.path.join(_HERE, "res", "multi", "m2.txt"),
    ],
    "cw1": [
        os.path.join(_V1510_ROOT, "res", "multi", "cw1.txt"),
        os.path.join(_HERE, "res", "multi", "cw1.txt"),
    ],
}
MAP_PATH = next(
    (p for p in MAP_CANDIDATES[_MAP_NAME] if os.path.isfile(p)),
    MAP_CANDIDATES[_MAP_NAME][0],
)
assert os.path.isfile(MAP_PATH), f"{_MAP_NAME}.txt not found: {MAP_PATH}"

REPORT_PATH = os.path.join(_HERE, f"bench_{_MAP_NAME}_treaty_headless_v1510_report.txt")

# 玩家配置按地图选择
if _MAP_NAME == "m2":
    AI_LIST = ["easy"] * 8
    NB_TOTAL = 9
elif _MAP_NAME == "cw1":
    AI_LIST = ["easy"] * 4 + ["aggressive"] * 5 + ["ai2"] * 5
    NB_TOTAL = 15
else:
    raise SystemExit(f"unknown map: {_MAP_NAME}")

import logging

logging.getLogger().setLevel(logging.CRITICAL)
logging.warning = lambda *a, **k: None
logging.info = lambda *a, **k: None

_err_log = open(
    os.path.join(_HERE, f"bench_errors_{_MAP_NAME}_treaty_headless_v1510.log"),
    "w", buffering=1, encoding="utf-8",
)


def _format_args(args):
    if not args:
        return ""
    if len(args) == 1:
        return str(args[0])
    try:
        return str(args[0]) % args[1:]
    except Exception:
        return " ".join(str(a) for a in args)


def _err_sink(*args, **_kwargs):
    _err_log.write("[error] " + _format_args(args) + "\n")


def _exc_sink(*args, **_kwargs):
    _err_log.write("[exception] " + _format_args(args) + "\n")
    traceback.print_exc(file=_err_log)
    _err_log.write("\n")


logging.error = _err_sink
logging.exception = _exc_sink

from soundrts import config

config.debug_mode = 0
config.mods = ""

from soundrts.lib import log as _log

_log.warning = lambda *a, **k: None
_log.info = lambda *a, **k: None
_log.debug = lambda *a, **k: None
_log.error = _err_sink
_log.exception = _exc_sink

# 触发 clientmedia import, 然后反向把 SDL_VIDEODRIVER 改回 dummy
import soundrts.clientmedia as _cm
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
try:
    import pygame
    if pygame.display.get_init():
        pygame.display.quit()
    pygame.display.init()
except Exception:
    pass

from soundrts.world import world_core

world_core.PROFILE = True

from soundrts.lib import sound

sound.main_volume = 0.0

# voice 旁路: 1.5.1.0 走 accessible_output2 + 老 platform_utils
from soundrts.lib import voice as _voice_mod
import threading


class _DummyChannel:
    def __getattr__(self, name):
        return lambda *a, **k: _DummyChannel()

    def stop(self, *a, **k):
        pass
    def say(self, *a, **k):
        pass
    def say_wait(self, *a, **k):
        pass
    def is_busy(self):
        return False
    def get_busy(self):
        return False
    def wait(self, *a, **k):
        pass
    def play(self, *a, **k):
        return _DummyChannel()


_voice_mod.voice.init = lambda *a, **kw: (
    setattr(_voice_mod.voice, "lock", threading.Lock())
    or setattr(_voice_mod.voice, "channel", _DummyChannel())
)

try:
    from soundrts.lib import voice_libs as _voice_libs_mod

    _voice_libs_mod.apply_all = lambda: None
    _voice_libs_mod.apply_speech_enabled = lambda: None
except Exception:
    pass

from soundrts.mapfile import Map
from soundrts import clientmain
from soundrts.lib import chronometer as chrono
from soundrts.world import World

DURATION_GAME_MS = int(_user_min * 60 * 1000)

try:
    BENCH_WALL_TIMEOUT_S = float(os.environ.get("BENCH_WALL_TIMEOUT_S", "0"))
except ValueError:
    BENCH_WALL_TIMEOUT_S = 0.0

tick_samples: list[float] = []
realtime_start_ts: float = 0.0
realtime_end_ts: float = 0.0
final_game_time_ms: int = 0
_quit_signaled = False

_orig_update = World.update


def _force_exit_after_grace():
    time.sleep(3.0)
    try:
        emit_report(tick_samples)
        print(
            f"[bench_v1510] force-exit after report ({len(tick_samples)} ticks)",
            flush=True,
        )
    except Exception:
        traceback.print_exc()
    os._exit(0)


def _trigger_quit(world_self, reason: str) -> None:
    global _quit_signaled, final_game_time_ms, realtime_end_ts
    if _quit_signaled:
        return
    _quit_signaled = True
    final_game_time_ms = int(world_self.time)
    realtime_end_ts = time.perf_counter()
    print(
        f"[bench_v1510] quit: {reason} (game_time={final_game_time_ms}ms, "
        f"ticks={len(tick_samples)})",
        flush=True,
    )
    for p in list(world_self.players):
        try:
            p.quit_game()
        except Exception:
            pass
    try:
        world_self.stop()
    except Exception:
        pass
    threading.Thread(target=_force_exit_after_grace, daemon=True).start()


def _bench_update(self):
    _orig_update(self)
    tick_samples.append(chrono.value("update"))
    if self.time >= DURATION_GAME_MS:
        _trigger_quit(self, f"game-time>={DURATION_GAME_MS}ms")
    elif BENCH_WALL_TIMEOUT_S > 0:
        elapsed = time.perf_counter() - realtime_start_ts
        if elapsed >= BENCH_WALL_TIMEOUT_S:
            _trigger_quit(self, f"wall-clock>={BENCH_WALL_TIMEOUT_S}s")


World.update = _bench_update

players = ["bench_human"] + AI_LIST
factions = ["random_faction"] * NB_TOTAL
if _MAP_NAME == "m2":
    alliances = [str(i + 1) for i in range(NB_TOTAL)]
else:  # cw1
    alliances = ["1"] + (["1"] * 7 + ["2"] * 7)

assert len(players) == NB_TOTAL
assert len(factions) == NB_TOTAL
assert len(alliances) == NB_TOTAL


def _stats(samples_s: list[float]) -> dict:
    if not samples_s:
        return {"count": 0}
    ms = sorted(s * 1000.0 for s in samples_s)
    n = len(ms)
    return {
        "count": n,
        "min": ms[0],
        "p50": ms[n // 2],
        "p95": ms[min(n - 1, int(n * 0.95))],
        "p99": ms[min(n - 1, int(n * 0.99))],
        "max": ms[-1],
        "avg": sum(ms) / n,
    }


def _early_game_speed(samples_s: list[float], game_minute_cap: float) -> float | None:
    if not samples_s or final_game_time_ms <= 0:
        return None
    cap_ms = int(game_minute_cap * 60 * 1000)
    n_in_window = min(len(samples_s), max(1, cap_ms // 300))
    if n_in_window < 2:
        return None
    window_s = sum(samples_s[:n_in_window])
    window_game_s = n_in_window * 0.300
    if window_s <= 0:
        return None
    return window_game_s / window_s


def emit_report(samples_s: list[float]) -> None:
    realtime_s = (realtime_end_ts - realtime_start_ts) if realtime_end_ts else 0.0
    game_s = final_game_time_ms / 1000.0
    speed_actual = (game_s / realtime_s) if realtime_s else 0.0
    st = _stats(samples_s)

    out = []
    out.append("=" * 78)
    out.append(
        f"bench_{_MAP_NAME}_treaty_headless (1.5.1.0 打包版) - {NB_TOTAL - 1} AI, "
        f"条约 {TREATY_MINUTES} min, speed={SPEED}, 游戏内 {_user_min} min (无头)"
    )
    out.append("=" * 78)
    out.append("")
    out.append("v1.5.1.0 路径:  " + _V1510_ROOT)
    out.append("配置:")
    out.append(f"  地图:        multi/{_MAP_NAME}.txt")
    out.append(f"  玩家:        1 占位人类 + {NB_TOTAL - 1} AI ({', '.join(AI_LIST[:4])}...)")
    if _MAP_NAME == "m2":
        out.append("  联盟:        FFA")
    else:
        out.append("  联盟:        7v7 (占位人类 + 7 AI vs 7 AI)")
    out.append(f"  条约:        {TREATY_MINUTES} 分钟")
    out.append(f"  speed:       {SPEED} (目标实时倍速)")
    out.append(f"  目标时长:    {_user_min} min 游戏内")
    out.append("  无头:        SDL_VIDEODRIVER=dummy, SDL_AUDIODRIVER=dummy, 跳过 SAPI/TTS")
    out.append("")
    out.append("实测:")
    out.append(f"  总 tick:     {st.get('count', 0)}")
    out.append(f"  游戏时间:    {game_s:.1f} s ({final_game_time_ms} ms)")
    out.append(f"  实时耗时:    {realtime_s:.1f} s")
    out.append(f"  实测倍速:    {speed_actual:.2f}x")
    out.append("")
    out.append("早期倍速 (按 tick 窗口估, 300 ms/tick):")
    for k in (1, 2, 3, 5, 10, 15, 20):
        v = _early_game_speed(samples_s, float(k))
        if v is None:
            out.append(f"  前 {k:>2d} min:  (无样本)")
        else:
            out.append(f"  前 {k:>2d} min:  {v:.2f}x")
    if samples_s:
        first_window = min(len(samples_s), 1000)
        sorted_window = sorted(samples_s[:first_window])
        fastest_100 = sorted_window[: max(1, first_window // 100)]
        if fastest_100:
            avg_fastest = sum(fastest_100) / len(fastest_100)
            out.append(
                f"  前 {first_window * 0.3 / 60:.1f} min 内最快 1% 帧:  "
                f"{(0.300 / avg_fastest):.2f}x  (avg={avg_fastest * 1000:.2f}ms)"
            )
    if len(samples_s) >= 200:
        last_window_s = sum(samples_s[-200:])
        out.append(
            f"  最后 1 min (200 ticks):  {(200 * 0.300 / last_window_s):.2f}x  "
            f"(avg={last_window_s * 1000 / 200:.2f}ms)"
        )
    out.append("")
    out.append("-" * 78)
    out.append("chrono.value('update') 单帧时长 (ms)")
    out.append("-" * 78)
    if st.get("count", 0) > 0:
        out.append(f"  count={st['count']}  min={st['min']:.3f}  avg={st['avg']:.3f}")
        out.append(
            f"  p50={st['p50']:.3f}  p95={st['p95']:.3f}  "
            f"p99={st['p99']:.3f}  max={st['max']:.3f}"
        )
    else:
        out.append("  (无样本)")

    Path(REPORT_PATH).write_text("\n".join(out), encoding="utf-8")
    print(f"[bench_v1510] 报告已写入 {REPORT_PATH}", flush=True)


def main() -> int:
    global realtime_start_ts, realtime_end_ts

    print(f"[bench_v1510] cwd={os.getcwd()}", flush=True)
    print(
        f"[bench_v1510] SDL_VIDEODRIVER={os.environ.get('SDL_VIDEODRIVER')}, "
        f"SDL_AUDIODRIVER={os.environ.get('SDL_AUDIODRIVER')}",
        flush=True,
    )
    print("[bench_v1510] init_media() ...", flush=True)
    try:
        from soundrts.clientmedia import minimal_init  # type: ignore

        minimal_init()
    except Exception as e:
        print(f"[bench_v1510] WARN: minimal_init failed: {e!r}", flush=True)
    print(
        f"[bench_v1510] TrainingGame: {_MAP_NAME}, 1 human + {NB_TOTAL - 1} AI, "
        f"treaty={TREATY_MINUTES} min, {_user_min} min @ speed={SPEED}",
        flush=True,
    )

    game = clientmain.TrainingGame(Map(MAP_PATH), players, factions, alliances)
    game.treaty_minutes = TREATY_MINUTES
    print(f"[bench_v1510] set game.treaty_minutes={game.treaty_minutes}", flush=True)

    # 1.5.1.0 post_run 在 quit 之后会 AttributeError, 包一层
    from soundrts import game as _game_mod  # type: ignore

    if hasattr(_game_mod, "_Game"):
        _orig_post_run = _game_mod._Game.post_run
        def _safe_post_run(self):
            try:
                _orig_post_run(self)
            except Exception:
                pass
        _game_mod._Game.post_run = _safe_post_run

    realtime_start_ts = time.perf_counter()
    try:
        game.run(speed=SPEED)
    except SystemExit:
        pass
    except Exception:
        traceback.print_exc()
        return 1
    finally:
        if realtime_end_ts == 0.0:
            realtime_end_ts = time.perf_counter()

    print(f"[bench_v1510] 游戏结束, 采样 {len(tick_samples)} tick", flush=True)
    time.sleep(0.5)
    emit_report(tick_samples)
    return 0


if __name__ == "__main__":
    sys.exit(main())