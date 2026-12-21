"""bench_cw1_treaty.py - cw1 + 14 AI (4 easy + 5 aggressive + 5 ai2), 条约 90 min, speed=100, 20 min.

与 bench_m2_treaty.py 同样套路. 压满 14 AI 7v7 联盟, 早期战斗 / 视野开销更大.
"""

from __future__ import annotations

import logging
import os
import sys
import threading
import time
import traceback
from pathlib import Path

_HERE = os.path.dirname(os.path.abspath(__file__))
CW1_PATH = os.path.join(_HERE, "res", "multi", "cw1.txt")
REPORT_PATH = os.path.join(_HERE, "bench_cw1_treaty_report.txt")
TREATY_MINUTES = 90
SPEED = 100

logging.getLogger().setLevel(logging.CRITICAL)
logging.warning = lambda *a, **k: None
logging.info = lambda *a, **k: None

_err_log = open(
    os.path.join(_HERE, "bench_errors_cw1_treaty.log"), "w", buffering=1, encoding="utf-8"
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
        print(f"[bench_cw1_treaty] force-exit after report ({len(tick_samples)} ticks)", flush=True)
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
        f"[bench_cw1_treaty] quit: {reason} (game_time={final_game_time_ms}ms, "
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

# 与 bench_cw1.py 一致: 1 占位人类 + 4 easy + 5 aggressive + 5 ai2 = 15
ai_types = ["easy"] * 4 + ["aggressive"] * 5 + ["ai2"] * 5
players = ["bench_human"] + ai_types
factions = ["random_faction"] * 15
alliances = ["1"] + (["1"] * 7 + ["2"] * 7)

assert len(players) == 15
assert len(factions) == 15
assert len(alliances) == 15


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
        f"bench_cw1_treaty 报告 - cw1 + 14 AI 7v7, 条约 {TREATY_MINUTES} min, speed={SPEED}, "
        f"游戏内 {_user_min} min"
    )
    out.append("=" * 78)
    out.append("")
    out.append("配置:")
    out.append("  地图:        multi/cw1.txt (24x24, max 15)")
    out.append("  玩家:        1 占位人类 + 4 easy + 5 aggressive + 5 ai2")
    out.append("  联盟:        7v7 (占位人类 + 7 AI vs 7 AI)")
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
        v = _early_game_speed(samples_s, float(k))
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
    print(f"[bench_cw1_treaty] 报告已写入 {REPORT_PATH}", flush=True)


def main() -> int:
    global realtime_start_ts, realtime_end_ts

    print("[bench_cw1_treaty] init_media() ...", flush=True)
    clientmain.init_media()
    print(
        f"[bench_cw1_treaty] TrainingGame: cw1, 1 human + 14 AI 7v7, treaty={TREATY_MINUTES} min, "
        f"{_user_min} min @ speed={SPEED}",
        flush=True,
    )

    game = clientmain.TrainingGame(Map(CW1_PATH), players, factions, alliances)
    game.treaty_minutes = TREATY_MINUTES
    print(f"[bench_cw1_treaty] set game.treaty_minutes={game.treaty_minutes}", flush=True)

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

    print(f"[bench_cw1_treaty] 游戏结束, 采样 {len(tick_samples)} tick", flush=True)
    time.sleep(0.5)
    emit_report(tick_samples)
    return 0


if __name__ == "__main__":
    sys.exit(main())