"""bench_cw1.py - 自动跑一局 cw1 14 AI 大乱斗, 收集真实负载下的 profile 数据。

设计:
* 不修改任何游戏代码; 仅 monkey-patch 当前进程的 World.update 用于:
    1. 每 tick 记录 chronometer.value("update") 单帧时长
    2. 检测 world.time >= 5 min 时自动 world.stop() + 各 player.quit_game()
* world_core.PROFILE=True -> 自动写 world_profile.tmp / world_profile.txt
* 静音: sound.main_volume = 0.0

输出:
* world_profile.tmp / world_profile.txt (cProfile 钩子自动写入)
* bench_cw1_report.txt (本脚本汇总)

退出码 0 = 成功; 非 0 = 异常, traceback 在 stderr.
用法: python bench_cw1.py
"""

from __future__ import annotations

import argparse
import logging
import os
import sys as _sys
import sys
import threading
import time
import traceback
from pathlib import Path

# --- 0. 解析命令行参数 ---
# 必须在任何 from soundrts import 之前完成, 避免 clientmain 等模块的 argparse
# 把 --game-minutes / --setup 当成未识别选项.
# 用法: python bench_cw1.py --game-minutes 20 --setup 15ai
_parser = argparse.ArgumentParser(add_help=False)
_parser.add_argument(
    "--game-minutes", type=float, default=5.0,
    help="Game-time duration (minutes). Default 5.",
)
_parser.add_argument(
    "--setup", default="15ai",
    choices=["15ai", "default", "6beginner"],
    help="Player setup. 15ai = 15 beginner AIs (no human). default = 1 human + 14 mixed AIs. 6beginner = 6 beginner AIs (3v3).",
)
_args, _rest = _parser.parse_known_args()
DURATION_GAME_MS = int(_args.game_minutes * 60 * 1000)
# 把剩余参数留给 clientmain 等下游 argparse.
_sys.argv = [_sys.argv[0]] + _rest

_HERE = os.path.dirname(os.path.abspath(__file__))
CW1_PATH = os.path.join(_HERE, "res", "multi", "cw1.txt")

# --- 0. 静音 logging 避免数百 MB 的 WARNING 输出 ---
#    SoundRTS 在大乱斗下会刷"is in memory or perception yet place is None"
#    等海量警告 (上次实测 5 分钟产出 562 MB stdout)。
#    这些 warning 不在 cProfile 测量范围 (cProfile 在 world thread, warning
#    多在 interface thread), 但会让脚本结尾读 stdout 卡死。
#
#    error / exception 不静音, 改成写到 bench_errors.log 文件 sink:
#    既不会刷屏(避免 stdout 暴涨 / 主循环 read 阻塞), 又能保留 traceback
#    供事后排查 (历史教训: 静音 _log.error 让 ZoomTarget/TempTarget 的
#    AttributeError 整整 5 分钟悄无声息, bench 跑出 0 tick).
logging.getLogger().setLevel(logging.CRITICAL)
logging.warning = lambda *a, **k: None
logging.info = lambda *a, **k: None

# error / exception sink: 一次性打开, line-buffered, 全程附加
_err_log = open(
    os.path.join(_HERE, "bench_errors.log"), "w", buffering=1, encoding="utf-8"
)


def _format_args(args):
    """logging.error 的位置参数可能是 (msg, *fmt_args). 复刻最小化拼装."""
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

# --- 1. 游戏配置必须先于 import 业务模块 set ---
from soundrts import config

config.debug_mode = 0  # debug_mode=1 会更啰嗦
config.mods = ""

# 进一步压制 soundrts.lib.log 的 wrappers (error/exception -> file sink)
from soundrts.lib import log as _log

_log.warning = lambda *a, **k: None
_log.info = lambda *a, **k: None
_log.debug = lambda *a, **k: None
_log.error = _err_sink
_log.exception = _exc_sink

# --- 2. 启用 World cProfile (world_core.PROFILE 在 world.loop() 内被 local-import 读取) ---
from soundrts.world import world_core

world_core.PROFILE = True

# --- 3. 静音 ---
from soundrts.lib import sound

sound.main_volume = 0.0

# --- 4. 业务 import ---
from soundrts.mapfile import Map
from soundrts import clientmain
from soundrts.lib import chronometer as chrono
from soundrts.world import World


# --- 5. Monkey-patch World.update ---
# (DURATION_GAME_MS 已在文件顶部从命令行解析得到.)

# 可选 wall-clock cap (秒); 用于"短窗口排错"模式. 触发时与正常 5min 到时
# 走同一路径: quit_game + world.stop + force-exit timer.
# 用法: $env:BENCH_WALL_TIMEOUT_S = "60"; python bench_cw1.py
try:
    BENCH_WALL_TIMEOUT_S = float(os.environ.get("BENCH_WALL_TIMEOUT_S", "0"))
except ValueError:
    BENCH_WALL_TIMEOUT_S = 0.0

tick_samples: list[float] = []  # 每 tick chrono.value("update") 秒
realtime_start_ts: float = 0.0
realtime_end_ts: float = 0.0
final_game_time_ms: int = 0
_quit_signaled = False

_orig_update = World.update


def _force_exit_after_grace():
    """守护线程: 让 world.loop 有 3 秒时间 flush cProfile,
    然后写 report + os._exit 跳过 interface 主循环 (它可能不会自然退出)."""
    time.sleep(3.0)
    try:
        profile_world = _read_or_none("world_profile.txt")
        profile_iface = _read_or_none("interface_profile.txt")
        emit_report(tick_samples, profile_world, profile_iface)
        print(f"[bench] force-exit after report ({len(tick_samples)} ticks)", flush=True)
    except Exception:
        traceback.print_exc()
    os._exit(0)


def _trigger_quit(world_self, reason: str) -> None:
    """统一退出路径: quit_game 所有玩家 + world.stop + force-exit timer."""
    global _quit_signaled, final_game_time_ms, realtime_end_ts
    if _quit_signaled:
        return
    _quit_signaled = True
    final_game_time_ms = int(world_self.time)
    realtime_end_ts = time.perf_counter()
    print(f"[bench] quit triggered: {reason} (game_time={final_game_time_ms}ms, "
          f"ticks={len(tick_samples)})", flush=True)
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
    """World.update 的 wrapper: 每 tick 记录时长 + 到时自动 stop + 强制退出."""
    _orig_update(self)
    tick_samples.append(chrono.value("update"))
    if self.time >= DURATION_GAME_MS:
        _trigger_quit(self, f"game-time>={DURATION_GAME_MS}ms")
    elif BENCH_WALL_TIMEOUT_S > 0:
        elapsed = time.perf_counter() - realtime_start_ts
        if elapsed >= BENCH_WALL_TIMEOUT_S:
            _trigger_quit(self, f"wall-clock>={BENCH_WALL_TIMEOUT_S}s")


World.update = _bench_update


# --- 6. 玩家配置 ---
if _args.setup == "15ai":
    ai_types = ["beginner"] * 15
    players = ai_types
    factions = ["random_faction"] * 15
    alliances = (["1"] * 8) + (["2"] * 7)  # 8 vs 7
    setup_label = "15 beginner AIs (8v7)"
elif _args.setup == "6beginner":
    ai_types = ["beginner"] * 6
    players = ai_types
    factions = ["random_faction"] * 6
    alliances = (["1"] * 3) + (["2"] * 3)  # 3 vs 3
    setup_label = "6 beginner AIs (3v3)"
else:
    ai_types = ["easy"] * 4 + ["aggressive"] * 5 + ["ai2"] * 5
    players = ["bench_human"] + ai_types
    factions = ["random_faction"] * 15
    alliances = ["1"] + (["1"] * 7 + ["2"] * 7)
    setup_label = "1 占位人类 + 14 AI (4 easy + 5 aggressive + 5 ai2)"

assert len(players) == 15 or _args.setup == "6beginner", f"players={len(players)}, setup={_args.setup}"
if _args.setup != "6beginner":
    assert len(players) == 15
assert len(factions) == len(players)
assert len(alliances) == len(players)


# --- 7. 报告生成 ---
def _read_or_none(path: str) -> str | None:
    try:
        return Path(path).read_text(encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return None


def _stats(samples_s: list[float]) -> dict:
    """秒输入, 返回 ms 统计."""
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


def _histogram(samples_ms: list[float]):
    buckets = (0.5, 1, 2, 5, 10, 25, 50, 100, 250)
    counts = [0] * (len(buckets) + 1)
    for s in samples_ms:
        placed = False
        for i, b in enumerate(buckets):
            if s < b:
                counts[i] += 1
                placed = True
                break
        if not placed:
            counts[-1] += 1
    labels = [f"<{b}ms" for b in buckets] + [f">={buckets[-1]}ms"]
    return list(zip(labels, counts))


def _extract_cython_calls(profile_txt: str) -> dict[str, list[str]]:
    """从 cProfile 文本里抓出我们 Cython 化模块的相关行."""
    cython_modules = [
        "nofloat_fast",
        "collision_fast",
        "combat_fast",
        "perception_fast",
        "worldroom_fast",
        "world_buckets_fast",
        "movement_fast",
    ]
    found: dict[str, list[str]] = {m: [] for m in cython_modules}
    seen: dict[str, set] = {m: set() for m in cython_modules}
    for line in profile_txt.splitlines():
        for m in cython_modules:
            if m in line:
                key = line.strip()
                if key not in seen[m]:
                    seen[m].add(key)
                    found[m].append(key)
                break
    return found


def emit_report(samples_s: list[float], profile_world_txt: str | None, profile_iface_txt: str | None) -> None:
    realtime_s = (realtime_end_ts - realtime_start_ts) if realtime_end_ts else 0.0
    game_s = final_game_time_ms / 1000.0
    speed_actual = (game_s / realtime_s) if realtime_s else 0.0

    samples_ms = [s * 1000.0 for s in samples_s]
    st = _stats(samples_s)
    hist = _histogram(samples_ms)

    out = []
    out.append("=" * 78)
    out.append("bench_cw1 报告 - SoundRTS cw1 + 14 AI 大乱斗 profile")
    out.append("=" * 78)
    out.append("")
    out.append("配置:")
    out.append("  地图:      multi/cw1.txt (24x24, max 15 players, 14 starting_squares)")
    out.append("  玩家:      1 占位人类 + 14 AI (4 easy + 5 aggressive + 5 ai2)")
    out.append("  联盟:      7v7 (占位人类与 7 AI 同盟, 另 7 AI 对抗)")
    out.append("  speed:     100 (目标实时倍速, 实测见下)")
    out.append("  目标时长:  " + f"{_args.game_minutes:.1f} min 游戏内")
    out.append("")
    out.append("实测:")
    out.append(f"  总 tick:   {st.get('count', 0)}")
    out.append(f"  游戏时间:  {game_s:.1f} s ({final_game_time_ms} ms)")
    out.append(f"  实时耗时:  {realtime_s:.1f} s")
    out.append(f"  实测倍速:  {speed_actual:.1f}x")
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
        out.append("")
        out.append("  直方图:")
        for label, cnt in hist:
            pct = 100.0 * cnt / st["count"]
            bar = "#" * int(pct / 2)
            out.append(f"    {label:>10s}  {cnt:>5d}  {pct:5.1f}%  {bar}")
    else:
        out.append("  (无样本; 游戏可能未真正启动)")
    out.append("")

    out.append("-" * 78)
    out.append("Cython 加速模块在 cProfile 中的实际出现")
    out.append("-" * 78)
    if profile_world_txt:
        cython_lines = _extract_cython_calls(profile_world_txt)
        for mod, lst in cython_lines.items():
            out.append("")
            out.append(f"  [{mod}]")
            if not lst:
                out.append("    (未出现 - 可能未命中此次跑局, 或被内联)")
            else:
                for line in lst[:8]:
                    out.append(f"    {line}")
    else:
        out.append("  (world_profile.txt 未生成)")
    out.append("")

    out.append("-" * 78)
    out.append("world_profile.txt 全文")
    out.append("-" * 78)
    if profile_world_txt:
        out.append(profile_world_txt)
    else:
        out.append("  (未生成 - PROFILE 钩子可能未触发)")
    out.append("")

    if profile_iface_txt:
        out.append("-" * 78)
        out.append("interface_profile.txt 全文")
        out.append("-" * 78)
        out.append(profile_iface_txt)

    Path("bench_cw1_report.txt").write_text("\n".join(out), encoding="utf-8")
    print(f"[bench] 报告已写入 bench_cw1_report.txt ({len(out)} 行)")


def main() -> int:
    global realtime_start_ts, realtime_end_ts

    print("[bench] init_media() ...")
    clientmain.init_media()
    print(f"[bench] 启动 TrainingGame: {setup_label}, 目标 {_args.game_minutes:.1f} min 游戏内")
    print(f"[bench] (cProfile 已启用, world_profile.txt 将在游戏结束后生成)")

    realtime_start_ts = time.perf_counter()
    try:
        clientmain.TrainingGame(
            Map(CW1_PATH), players, factions, alliances
        ).run(speed=100)
    except SystemExit:
        pass
    except Exception:
        traceback.print_exc()
        return 1
    finally:
        if realtime_end_ts == 0.0:
            realtime_end_ts = time.perf_counter()

    print(f"[bench] 游戏结束, 采样 {len(tick_samples)} tick")

    # 让 cProfile 完成 dump
    time.sleep(0.5)

    profile_world = _read_or_none("world_profile.txt")
    profile_iface = _read_or_none("interface_profile.txt")

    if profile_world is None:
        print("[bench] WARN: world_profile.txt 未生成; cProfile 可能未启动")

    emit_report(tick_samples, profile_world, profile_iface)
    return 0


if __name__ == "__main__":
    sys.exit(main())
