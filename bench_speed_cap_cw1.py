"""bench_speed_cap_cw1.py - 测 cw1 满员时 speed=1111 的实际速度上限与瓶颈分解。

用法: python bench_speed_cap_cw1.py
"""

from __future__ import annotations

import logging
import os
import statistics
import sys
import threading
import time
from pathlib import Path

_HERE = os.path.dirname(os.path.abspath(__file__))
CW1_PATH = os.path.join(_HERE, "res", "multi", "cw1.txt")
WARMUP_TICKS = 60
MEASURE_TICKS = 200
TARGET_SPEED = 1111.0

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

logging.getLogger().setLevel(logging.CRITICAL)
logging.warning = lambda *a, **k: None
logging.info = lambda *a, **k: None

from soundrts import config

config.debug_mode = 0
config.mods = ""

from soundrts.lib import log as _log

_log.warning = lambda *a, **k: None
_log.info = lambda *a, **k: None
_log.debug = lambda *a, **k: None

from soundrts.lib import sound
from soundrts.lib import chronometer as chrono
from soundrts.mapfile import Map
from soundrts import clientgame
from soundrts.clientgameorder import update_orders_list
from soundrts.clientmedia import voice
from soundrts.game import TrainingGame, World
from soundrts.clientgame.interface_modes import init_interface_modes
from soundrts.definitions import VIRTUAL_TIME_INTERVAL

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


def wait_voila(iface, timeout=60.0):
    deadline = time.perf_counter() + timeout
    while iface.waiting_for_world_update:
        iface._process_srv_events()
        if time.perf_counter() > deadline:
            raise TimeoutError("voila timeout")
        time.sleep(0.0001)


def build_scenario(nb_ai: int):
    players = [config.login] + ["easy"] * nb_ai
    factions = ["random_faction"] * (1 + nb_ai)
    n = 1 + nb_ai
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
    game.interface = clientgame.GameInterface(game.local_client, speed=TARGET_SPEED)
    game.interface.next_update = 0
    game.interface.end_loop = False
    init_interface_modes(game.interface)
    update_orders_list()
    threading.Thread(target=game.world.loop, daemon=True).start()
    return game


def pump_one_tick(iface):
    iface._ask_for_update()
    wait_voila(iface)
    iface._process_srv_events()


def run_case(nb_ai: int) -> dict:
    print(f"[bench] 1 人类 + {nb_ai} easy, speed={TARGET_SPEED:g} ...", flush=True)
    game = setup_game(nb_ai)
    iface = game.interface
    iface.speed = TARGET_SPEED
    iface.next_update = 0
    iface._previous_update_time = None
    iface._average_turn_duration = 0

    for _ in range(WARMUP_TICKS):
        pump_one_tick(iface)

    world_ms = []
    display_ms = []
    rel_speeds = []
    turn_durations = []

    for _ in range(MEASURE_TICKS):
        t0 = time.perf_counter()
        pump_one_tick(iface)
        turn_durations.append(time.perf_counter() - t0)
        world_ms.append(chrono.value("update") * 1000.0)
        display_ms.append(chrono.value("display") * 1000.0)
        rel_speeds.append(iface._get_relative_speed())

    n_units = sum(len(p.units) for p in game.world.players)
    n_players = len(game.world.players)
    game.world.stop()
    time.sleep(0.05)

    budget_ms = VIRTUAL_TIME_INTERVAL
    avg_turn = statistics.mean(turn_durations) * 1000.0 if turn_durations else 0
    est_cap = budget_ms / avg_turn if avg_turn > 0 else 0

    return {
        "nb_ai": nb_ai,
        "n_players": n_players,
        "n_units": n_units,
        "target_speed": TARGET_SPEED,
        "world_ms": _stats_ms([x / 1000.0 for x in world_ms]),
        "display_ms": _stats_ms([x / 1000.0 for x in display_ms]),
        "turn_ms": _stats_ms(turn_durations),
        "rel_speed": _stats_ms(rel_speeds),
        "est_cap_from_turn": est_cap,
        "rel_speed_first10_avg": statistics.mean(rel_speeds[:10]) if rel_speeds else 0,
        "rel_speed_last10_avg": statistics.mean(rel_speeds[-10:]) if rel_speeds else 0,
    }


def format_report(results):
    lines = []
    lines.append("=" * 72)
    lines.append(f"bench_speed_cap_cw1 - speed={TARGET_SPEED:g} 实际速度上限")
    lines.append("=" * 72)
    lines.append(f"单帧游戏时间预算 (1.0x): {VIRTUAL_TIME_INTERVAL} ms")
    lines.append(f"暖机 {WARMUP_TICKS} tick, 测量 {MEASURE_TICKS} tick")
    lines.append("")
    for r in results:
        lines.append("-" * 72)
        lines.append(f"场景: 1 人类 + {r['nb_ai']} easy")
        lines.append(f"  玩家数: {r['n_players']}  单位总数: {r['n_units']}")
        wu, du, tu = r["world_ms"], r["display_ms"], r["turn_ms"]
        rs = r["rel_speed"]
        lines.append(
            f"  世界 update:   avg={wu['avg']:.1f}ms  p95={wu['p95']:.1f}ms  max={wu['max']:.1f}ms"
        )
        lines.append(
            f"  客户端 display: avg={du['avg']:.2f}ms  p95={du['p95']:.2f}ms"
        )
        lines.append(
            f"  整帧墙钟:      avg={tu['avg']:.1f}ms  p95={tu['p95']:.1f}ms  max={tu['max']:.1f}ms"
        )
        lines.append(
            f"  显示速度 x:    avg={rs['avg']:.2f}  p50={rs['p50']:.2f}  max={rs['max']:.2f}"
        )
        lines.append(f"  前10帧均速:    x{r['rel_speed_first10_avg']:.2f}")
        lines.append(f"  后10帧均速:    x{r['rel_speed_last10_avg']:.2f}")
        lines.append(f"  理论上限(300/整帧): x{r['est_cap_from_turn']:.2f}")
        lines.append("")
    return "\n".join(lines)


def main() -> int:
    from soundrts import clientmain

    clientmain.init_media()
    results = []
    for nb_ai in (14, 1):
        results.append(run_case(nb_ai))
    report = format_report(results)
    out = Path(_HERE) / "bench_speed_cap_cw1_report.txt"
    out.write_text(report, encoding="utf-8")
    print(report)
    print(f"[bench] 报告 -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
