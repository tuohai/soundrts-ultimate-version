"""bench_ctrl_d_cw1.py - 模拟 cw1 经典 Ctrl+D 全图选农民的性能。

对比:
  * 1 人类 + 14 初级电脑 (cw1 满员)
  * 1 人类 + 1 初级电脑

每种配置:
  * 暖机若干 tick (speed=1000)
  * 确保人类方约 10 个 peasant
  * 重复 cmd_select_units('worker') 测客户端阻塞时长
  * 估算对 x1.0 游戏速度的瞬时影响 (单帧预算 300ms)

用法: python bench_ctrl_d_cw1.py
"""

from __future__ import annotations

import logging
import os
import statistics
import sys
import threading
import time
import traceback
from pathlib import Path

_HERE = os.path.dirname(os.path.abspath(__file__))
CW1_PATH = os.path.join(_HERE, "res", "multi", "cw1.txt")
TARGET_PEASANTS = 10
WARMUP_TICKS = 120
SELECT_REPEATS = 40
GAME_SPEED = 1000
TICK_BUDGET_MS = 300.0  # VIRTUAL_TIME_INTERVAL at 1.0x

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

logging.getLogger().setLevel(logging.CRITICAL)
logging.warning = lambda *a, **k: None
logging.info = lambda *a, **k: None

from soundrts import config

config.debug_mode = 0
config.mods = ""
config.layered_hotkeys = 0  # 经典热键: Ctrl+D = select_units worker

from soundrts.lib import log as _log

_log.warning = lambda *a, **k: None
_log.info = lambda *a, **k: None
_log.debug = lambda *a, **k: None

from soundrts.lib import sound
from soundrts.lib import chronometer as chrono
from soundrts.mapfile import Map
from soundrts import clientgame
from soundrts.clientgameorder import update_orders_list
from soundrts.clientgame import game_unit_control as guc
from soundrts.clientmedia import voice
from soundrts.game import TrainingGame, World
from soundrts.clientgame.interface_modes import init_interface_modes

sound.main_volume = 0.0
voice.muted = True
voice.info = lambda *a, **k: None
voice.confirmation = lambda *a, **k: None


def _stats_ms(samples_s):
    if not samples_s:
        return {}
    ms = sorted(x * 1000.0 for x in samples_s)
    n = len(ms)
    return {
        "count": n,
        "min": ms[0],
        "avg": sum(ms) / n,
        "p50": ms[n // 2],
        "p95": ms[min(n - 1, int(n * 0.95))],
        "max": ms[-1],
    }


def wait_voila(iface, timeout=30.0):
    deadline = time.perf_counter() + timeout
    while iface.waiting_for_world_update:
        iface._process_srv_events()
        if time.perf_counter() > deadline:
            raise TimeoutError("waiting for voila timed out")
        time.sleep(0.001)


def pump_ticks(iface, n):
    iface.next_update = 0
    update_samples = []
    for _ in range(n):
        iface._ask_for_update()
        wait_voila(iface)
        update_samples.append(chrono.value("update"))
        iface._record_update_time()
    return update_samples


def peasant_count(player):
    return sum(
        1
        for u in player.units
        if getattr(u, "type_name", None) == "peasant" and getattr(u, "presence", True)
    )


def ensure_peasants(player, target=TARGET_PEASANTS):
    have = peasant_count(player)
    if have < target:
        player.lang_add_units(["peasant", str(target - have)])


def build_scenario(nb_ai: int):
    """nb_ai 个初级电脑 + 1 人类 (cw1 最多 14 AI)."""
    n = 1 + nb_ai
    players = [config.login] + ["easy"] * nb_ai
    factions = ["random_faction"] * n
    if n == 2:
        alliances = ["1", "2"]
    else:
        alliances = ["1"] + ["1"] * (n // 2) + ["2"] * (n - 1 - n // 2)
    return players, factions, alliances


def setup_game(nb_ai: int):
    players, factions, alliances = build_scenario(nb_ai)
    game = TrainingGame(Map(CW1_PATH), players, factions, alliances)
    game.record_replay = False
    game.seed = 42
    game.world = World(game.default_triggers, game.seed)
    game.world.load_and_build_map(game.map)
    game.world.populate_map(game.players, equivalents=game.must_apply_equivalent_type)
    game.interface = clientgame.GameInterface(game.local_client, speed=GAME_SPEED)
    game.interface.next_update = 0
    game.interface.end_loop = False
    init_interface_modes(game.interface)
    update_orders_list()
    threading.Thread(target=game.world.loop, daemon=True).start()
    return game


def bench_select(iface, repeats=SELECT_REPEATS):
    samples = []
    for _ in range(repeats):
        iface.group = []
        t0 = time.perf_counter()
        guc.cmd_select_units(iface, "worker")
        samples.append(time.perf_counter() - t0)
    return samples


def simulate_speed_after_select(iface):
    """模拟主循环一帧: 正常 tick + Ctrl+D, 返回等效相对速度."""
    iface.next_update = 0
    loop_start = time.perf_counter()
    iface._ask_for_update()
    wait_voila(iface)
    iface._process_srv_events()
    guc.cmd_select_units(iface, "worker")
    elapsed = time.perf_counter() - loop_start
    iface._record_update_time()
    budget = TICK_BUDGET_MS / 1000.0
    return min(1.0, budget / elapsed) if elapsed > 0 else 1.0


def run_case(nb_ai: int) -> dict:
    print(f"[bench] 场景: 1 人类 + {nb_ai} 初级电脑 ...", flush=True)
    game = setup_game(nb_ai)
    iface = game.interface
    human = game.local_client.player

    update_samples = pump_ticks(iface, WARMUP_TICKS)
    ensure_peasants(human, TARGET_PEASANTS)
    pump_ticks(iface, 10)

    peasants = peasant_count(human)
    allied_units = len(list(human.allied_control_units))
    print(
        f"  peasants={peasants} allied_control_units={allied_units} "
        f"world.time={game.world.time}ms",
        flush=True,
    )

    voice.muted = True
    select_samples = bench_select(iface)
    select_samples_cached = bench_select(iface)

    voice.muted = False
    select_voice = bench_select(iface, repeats=10)
    select_voice_cached = bench_select(iface, repeats=10)
    voice.muted = True

    rel_speed = simulate_speed_after_select(iface)
    selected = len(iface.group)

    game.world.stop()
    time.sleep(0.05)

    upd = _stats_ms(update_samples)
    sel = _stats_ms(select_samples)
    return {
        "nb_ai": nb_ai,
        "peasants": peasants,
        "allied_units": allied_units,
        "selected_workers": selected,
        "warmup_ticks": WARMUP_TICKS,
        "world_update_ms": upd,
        "select_ms": sel,
        "select_cached_ms": _stats_ms(select_samples_cached),
        "select_voice_ms": _stats_ms(select_voice),
        "select_voice_cached_ms": _stats_ms(select_voice_cached),
        "simulated_relative_speed_after_ctrl_d": rel_speed,
    }


def format_report(results):
    lines = []
    lines.append("=" * 72)
    lines.append("bench_ctrl_d_cw1 - 经典 Ctrl+D 全图选农民")
    lines.append("=" * 72)
    lines.append("")
    lines.append(f"配置: cw1, 目标 {TARGET_PEASANTS} peasant, speed={GAME_SPEED}, 经典热键")
    lines.append(f"暖机: {WARMUP_TICKS} tick, 选农民重复: {SELECT_REPEATS} 次")
    lines.append(f"单帧预算 (1.0x): {TICK_BUDGET_MS:.0f} ms")
    lines.append("")
    for r in results:
        lines.append("-" * 72)
        lines.append(f"场景: 1 人类 + {r['nb_ai']} 初级电脑 (easy)")
        lines.append(f"  人类 peasant 数:        {r['peasants']}")
        lines.append(f"  allied_control_units:   {r['allied_units']}")
        lines.append(f"  Ctrl+D 选中农民数:      {r['selected_workers']}")
        wu = r["world_update_ms"]
        if wu:
            lines.append(
                f"  世界 update (暖机):     avg={wu['avg']:.1f}ms  p95={wu['p95']:.1f}ms  max={wu['max']:.1f}ms"
            )
        sm = r["select_ms"]
        lines.append(
            f"  cmd_select_units (静音): avg={sm['avg']:.2f}ms  p95={sm['p95']:.2f}ms  "
            f"cached_avg={r['select_cached_ms'].get('avg', 0):.2f}ms"
        )
        sv = r["select_voice_ms"]
        svc = r["select_voice_cached_ms"]
        lines.append(
            f"  cmd_select_units (语音开): avg={sv.get('avg', 0):.2f}ms  p95={sv.get('p95', 0):.2f}ms  "
            f"cached_avg={svc.get('avg', 0):.2f}ms"
        )
        lines.append(
            f"  模拟按 Ctrl+D 后速度:   x{r['simulated_relative_speed_after_ctrl_d']:.2f}"
        )
        if sm.get("avg", 0) > 0:
            est = min(1.0, TICK_BUDGET_MS / (wu.get("avg", 0) + sm["avg"]))
            lines.append(f"  估算稳态+按键有效速度:  x{est:.2f}")
        lines.append("")
    return "\n".join(lines)


def main() -> int:
    from soundrts import clientmain

    clientmain.init_media()
    results = []
    for nb_ai in (14, 1):
        try:
            results.append(run_case(nb_ai))
        except Exception:
            traceback.print_exc()
            return 1
    report = format_report(results)
    out_path = Path(_HERE) / "bench_ctrl_d_cw1_report.txt"
    out_path.write_text(report, encoding="utf-8")
    print(report)
    print(f"[bench] 报告已写入 {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
