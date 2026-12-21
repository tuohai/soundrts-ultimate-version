"""bench_m2_treaty_v1510.py - 在 soundrts-1.5.1.0 跑 m2 + 8 easy + 条约 90 + speed=100.

与 bench_m2_treaty.py 同等条件, 用于在 1.5.1.0 打包版上做对照跑测。
通过 sys.path 把 1.5.1.0 的 lib 提前注入, 然后用相同的 monkey-patch World.update。

用法:
  cd soundrts-1.5.1.0-windows  (即当前工作目录已切到 1.5.1.0 根目录)
  python ..\\soundrts-ultimate-version-main\\bench_m2_treaty_v1510.py

默认 _DURATION_GAME_MS 由命令行参数指定, 单位: 分钟。
"""

from __future__ import annotations

import os
import sys
import threading
import time
import traceback
from pathlib import Path

# 必须在 import 任何 soundrts.* 之前注入 1.5.1.0 的 lib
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

# 切到 1.5.1.0 的工作目录 (保证相对路径的 res/ cfg/ 等能找到)
os.chdir(_V1510_ROOT)

import logging

logging.getLogger().setLevel(logging.CRITICAL)
logging.warning = lambda *a, **k: None
logging.info = lambda *a, **k: None

_err_log = open(
    os.path.join(_HERE, "bench_errors_m2_treaty_v1510.log"),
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

from soundrts.world import world_core

world_core.PROFILE = True

from soundrts.lib import sound

sound.main_volume = 0.0

from soundrts.mapfile import Map
from soundrts import clientmain
from soundrts.lib import chronometer as chrono
from soundrts.world import World

TREATY_MINUTES = 90
SPEED = 100

# m2.txt 在 1.5.1.0 也得有, 优先 1.5.1.0 路径
M2_PATH_CANDIDATES = [
    os.path.join(_V1510_ROOT, "res", "multi", "m2.txt"),
    os.path.join(_HERE, "res", "multi", "m2.txt"),
]
M2_PATH = next((p for p in M2_PATH_CANDIDATES if os.path.isfile(p)), M2_PATH_CANDIDATES[0])
assert os.path.isfile(M2_PATH), f"m2.txt not found: {M2_PATH}"

REPORT_PATH = os.path.join(_HERE, "bench_m2_treaty_v1510_report.txt")

# 时长: 命令行参数 / 默认 20 min
try:
    _user_min = float(sys.argv[1]) if len(sys.argv) > 1 else 20.0
except (ValueError, IndexError):
    _user_min = 20.0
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
        print(f"[bench_v1510] force-exit after report ({len(tick_samples)} ticks)", flush=True)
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

ai_types = ["easy"] * 8
players = ["bench_human"] + ai_types
factions = ["random_faction"] * 9
alliances = [str(i + 1) for i in range(9)]

assert len(players) == 9
assert len(factions) == 9
assert len(alliances) == 9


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
    """按 tick 窗口估算前 N 分钟内的平均倍速 (假设 300 ms/tick).

    由于 world.time 实际上每 tick 加 300ms, ticks 数 = ms / 300.
    """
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
    early = {
        5: _early_game_speed(samples_s, 5.0),
        10: _early_game_speed(samples_s, 10.0),
        15: _early_game_speed(samples_s, 15.0),
        20: speed_actual,
    }

    out = []
    out.append("=" * 78)
    out.append(
        f"bench_m2_treaty (1.5.1.0 打包版) - m2 + 8 easy FFA, 条约 {TREATY_MINUTES} min, "
        f"speed={SPEED}, 游戏内 {_user_min} min"
    )
    out.append("=" * 78)
    out.append("")
    out.append("v1.5.1.0 路径:  " + _V1510_ROOT)
    out.append("配置:")
    out.append("  地图:        multi/m2.txt (15x15, max 9)")
    out.append("  玩家:        1 占位人类 + 8 easy")
    out.append("  联盟:        FFA (9 独立阵营)")
    out.append(f"  条约:        {TREATY_MINUTES} 分钟")
    out.append(f"  speed:       {SPEED} (目标实时倍速)")
    out.append(f"  目标时长:    {_user_min} min 游戏内")
    out.append("")
    out.append("实测:")
    out.append(f"  总 tick:     {st.get('count', 0)}")
    out.append(f"  游戏时间:    {game_s:.1f} s ({final_game_time_ms} ms)")
    out.append(f"  实时耗时:    {realtime_s:.1f} s")
    out.append(f"  实测倍速:    {speed_actual:.2f}x")
    out.append("")
    out.append("早期倍速 (按 tick 窗口估, 300 ms/tick):")
    for k in (5, 10, 15, 20):
        v = early[k]
        if v is None:
            out.append(f"  前 {k:>2d} min:  (无样本)")
        else:
            out.append(f"  前 {k:>2d} min:  {v:.2f}x")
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
    print("[bench_v1510] init_media() ...", flush=True)
    # 1.5.1.0 发行版的 clientmedia.minimal_init() 走 voice.init ->
    # VoiceChannel -> tts.init -> accessible_output2 -> 老 platform_utils.
    # 老 platform_utils 依赖 winpaths, 没装. 但我们要测的是 World.update 的
    # CPU 成本, 根本不需要 TTS. 直接把 voice.init 替换成 no-op, 并装一个
    # dummy channel, 让 GameInterfaceBase.__init__ 里 voice.channel.stop() 之类
    # 的调用安全通过.
    from soundrts.lib import voice as _voice_mod

    class _DummyChannel:
        def __getattr__(self, name):
            # 任何未列出的属性/方法都返回可调用的 dummy 或 False, 避免 AttributeError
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
        def pause(self, *a, **k):
            pass
        def resume(self, *a, **k):
            pass
        def cancel(self, *a, **k):
            pass
        def set_volume(self, *a, **k):
            pass
        def set_rate(self, *a, **k):
            pass
        def set_pitch(self, *a, **k):
            pass
        def set_voice(self, *a, **k):
            pass
        def set_language(self, *a, **k):
            pass
        def silence(self, *a, **k):
            pass
        def repeat_last(self, *a, **k):
            pass
        def silent_flush(self, *a, **k):
            pass
        def output(self, *a, **k):
            pass
        def speak(self, *a, **k):
            pass
        def speak_wait(self, *a, **k):
            pass

    _orig_voice_init = _voice_mod.voice.init

    def _noop_voice_init(*a, **kw):
        _voice_mod.voice.lock = threading.Lock()
        _voice_mod.voice.channel = _DummyChannel()

    _voice_mod.voice.init = _noop_voice_init
    try:
        from soundrts.clientmedia import minimal_init  # type: ignore

        minimal_init()
    except Exception as e:
        print(f"[bench_v1510] WARN: minimal_init failed: {e!r}", flush=True)
        import pygame

        pygame.init()
        from soundrts.lib import sound

        try:
            sound.init(8, mixer_buffer=4096, frequency=22050)
        except Exception:
            pass
    finally:
        _voice_mod.voice.init = _orig_voice_init
    print(
        f"[bench_v1510] TrainingGame: m2, 1 human + 8 easy FFA, treaty={TREATY_MINUTES} min, "
        f"{_user_min} min @ speed={SPEED}",
        flush=True,
    )

    game = clientmain.TrainingGame(Map(M2_PATH), players, factions, alliances)
    game.treaty_minutes = TREATY_MINUTES
    print(f"[bench_v1510] set game.treaty_minutes={game.treaty_minutes}", flush=True)

    realtime_start_ts = time.perf_counter()
    # 1.5.1.0 的 post_run 会调 say_score / scoring_player, 在我们 quit 之后 world
    # 已经停掉, 会 AttributeError. 包一层 run 让 post_run 不抛致命异常.
    from soundrts import game as _game_mod  # type: ignore

    _orig_post_run = _game_mod._Game.post_run if hasattr(_game_mod, "_Game") else None
    if _orig_post_run is not None:
        def _safe_post_run(self):
            try:
                _orig_post_run(self)
            except Exception:
                pass
        _game_mod._Game.post_run = _safe_post_run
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