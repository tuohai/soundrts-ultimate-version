#!/usr/bin/env python3
"""无头性能压测：不打开游戏窗口，直接跑 World.update 紧循环并生成报告。

和 bench_cw1.py 的区别
---------------------
* bench_cw1：走 TrainingGame / clientmain，仍可能初始化媒体与界面线程，
  默认跑满「游戏内 N 分钟」——卡到 0.5x 时墙钟约等于 2N 分钟。
* 本脚本：SDL dummy + 纯世界循环，**不按实时倍速 sleep**，能跑多快跑多快；
  可用「墙钟上限 / tick 上限」做短测，不必苦等整局。

局限（请先读）
--------------
要模拟「游戏内 20 分钟」的真实负载，CPU 仍须执行约 20min/0.3s ≈ 4000 个 tick。
若单 tick 平均 200ms，墙钟仍约 800s——这是仿真成本，不是「进游戏」造成的。
短测（--wall-seconds / --ticks）适合回归与对比；长测才代表后期大兵团负载。

用法示例
--------
  # 默认：cw1 + 14 AI，游戏内 60s 或墙钟 90s 先到先停，写报告
  python bench_headless.py

  # 只要约 30 秒墙钟的快照（适合改完代码立刻对比）
  python bench_headless.py --wall-seconds 30 --game-minutes 999

  # 固定 500 tick（约 150s 游戏内），带暖机
  python bench_headless.py --warmup-ticks 100 --ticks 500

  # 接近「完整 5 分钟游戏内」但无头、无实时等待
  python bench_headless.py --game-minutes 5 --wall-seconds 0

  # 只要统计、不要 cProfile（更快一点）
  python bench_headless.py --wall-seconds 20 --no-profile

  # 打开 Ctrl+F2 俯视图（dummy SDL 无真窗口，仍走 grid_view.display）
  python bench_headless.py --display --game-minutes 30 --wall-seconds 0 --all-ai --nb-ai 15 --ai beginner
"""

from __future__ import annotations

import argparse
import cProfile
import logging
import os
import pstats
import sys
import time
import warnings
from io import StringIO
from pathlib import Path

_HERE = Path(__file__).resolve().parent
DEFAULT_MAP = _HERE / "res" / "multi" / "cw1.txt"
REPORT_PATH = _HERE / "bench_headless_report.txt"
PROFILE_TMP = _HERE / "world_profile_headless.tmp"
PROFILE_TXT = _HERE / "world_profile_headless.txt"


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Headless World.update bench (no game window)."
    )
    p.add_argument(
        "--map",
        type=Path,
        default=DEFAULT_MAP,
        help=f"map path (default: {DEFAULT_MAP.name})",
    )
    p.add_argument(
        "--game-minutes",
        type=float,
        default=1.0,
        help="stop when world.time reaches this many minutes (default: 1)",
    )
    p.add_argument(
        "--ticks",
        type=int,
        default=0,
        help="stop after this many measured ticks (0 = ignore)",
    )
    p.add_argument(
        "--wall-seconds",
        type=float,
        default=90.0,
        help="stop when wall clock exceeds this (0 = no wall limit; default: 90)",
    )
    p.add_argument(
        "--warmup-ticks",
        type=int,
        default=50,
        help="ticks before profiling/measurement (default: 50)",
    )
    p.add_argument(
        "--nb-ai",
        type=int,
        default=14,
        help="number of computer AIs (default: 14)",
    )
    p.add_argument(
        "--all-ai",
        action="store_true",
        help="do not add an idle human; all slots are computers (for maps with a tight player cap)",
    )
    p.add_argument(
        "--ai",
        default="easy",
        help="AI type for all computers (default: easy)",
    )
    p.add_argument(
        "--mods",
        default="",
        help="comma-separated mods to load before rules/ai (e.g. aoe2)",
    )
    p.add_argument(
        "--seed",
        type=int,
        default=42,
        help="world RNG seed",
    )
    p.add_argument(
        "--no-profile",
        action="store_true",
        help="skip cProfile (faster wall clock, no call graph)",
    )
    p.add_argument(
        "--display",
        action="store_true",
        help="enable Ctrl+F2 top-down view (grid_view.display) each world tick",
    )
    p.add_argument(
        "--report",
        type=Path,
        default=REPORT_PATH,
        help="report output path",
    )
    return p.parse_args(argv)


def _silence_logs() -> None:
    logging.getLogger().setLevel(logging.CRITICAL)
    logging.warning = lambda *a, **k: None
    logging.info = lambda *a, **k: None
    try:
        from soundrts.lib import log as _log

        _log.warning = lambda *a, **k: None
        _log.info = lambda *a, **k: None
        _log.debug = lambda *a, **k: None
    except Exception:
        pass


def _stats_ms(samples_s: list[float]) -> dict:
    if not samples_s:
        return {"count": 0}
    ms = sorted(s * 1000.0 for s in samples_s)
    n = len(ms)
    return {
        "count": n,
        "min": ms[0],
        "avg": sum(ms) / n,
        "p50": ms[n // 2],
        "p95": ms[min(n - 1, int(n * 0.95))],
        "p99": ms[min(n - 1, int(n * 0.99))],
        "max": ms[-1],
    }


def _build_world(
    map_path: Path,
    nb_ai: int,
    ai_type: str,
    seed: int,
    all_ai: bool = False,
    mods: str = "",
):
    from soundrts.definitions import rules
    from soundrts.lib.nofloat import PRECISION
    from soundrts.lib.resource import res
    from soundrts.world import World
    from soundrts.worldclient import DirectClient, DummyClient

    if mods:
        res.set_mods(mods)
    res.load_rules_and_ai()
    text = map_path.read_text(encoding="utf-8")
    world = World([], seed)
    world._parse_map(text)
    world.square_width = int(world.square_width * PRECISION)
    world._build_map()

    clients = []
    if not all_ai:
        human = DirectClient("bench_human", None)
        human.faction = rules.factions[0]
        human.alliance = "1"
        clients.append(human)
    for i in range(nb_ai):
        c = DummyClient(ai_type)
        c.faction = rules.factions[0]
        # split alliances roughly in half
        c.alliance = "1" if i < nb_ai // 2 else "2"
        clients.append(c)
    world.populate_map(clients, random_starts=False)
    return world


def _setup_display(world):
    """Ctrl+F2 path: dummy SDL + GameInterface + grid_view.display each tick.

    Attaches the viewer to the first computer so fog/perception follow an
    active expanding AI (an idle human would barely stress the map view).
    """
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    os.environ["SDL_AUDIODRIVER"] = "dummy"

    import pygame

    from soundrts.lib.resource import res

    try:
        res.load_style()
    except Exception:
        pass

    import soundrts.clientmedia as cm

    os.environ["SDL_VIDEODRIVER"] = "dummy"
    os.environ["SDL_AUDIODRIVER"] = "dummy"
    cm.minimal_init()
    cm.fullscreen = True
    try:
        from soundrts.lib import sound as snd

        snd.main_volume = 0.0
    except Exception:
        pass
    try:
        from soundrts.lib.voice import voice

        voice.muted = True
        voice.speech_enabled = False
    except Exception:
        pass

    from soundrts.lib.screen import get_screen, set_screen

    try:
        set_screen(True)
    except Exception:
        set_screen(False)
    cm.fullscreen = True
    if get_screen() is None:
        from soundrts.lib import screen as screen_mod

        screen_mod._screen = pygame.display.set_mode((1920, 1080))

    from soundrts import clientgame

    player = world.players[0]
    client = player.client
    iface = clientgame.GameInterface(client, speed=100)
    client.push = lambda *a: iface.queue_srv_event(*a)
    iface.memory = set()
    iface.perception = set()
    iface.scouted_squares = ()
    iface.scouted_before_squares = ()
    iface.collision_debug = None
    iface.auto = []
    iface.target = None
    units = list(getattr(player, "units", ()) or ())
    if units:
        iface.place = getattr(units[0], "place", None)
    try:
        from soundrts.clientgame.interface_modes import init_interface_modes

        init_interface_modes(iface)
    except Exception:
        pass
    screen = get_screen()
    print(
        f"[bench_headless] display on: fullscreen={cm.get_fullscreen()} "
        f"screen={None if screen is None else screen.get_size()} "
        f"viewer={getattr(player, 'login', player)}",
        flush=True,
    )
    return iface


def _drain_display(iface) -> None:
    """Process every queued srv event (including voila → fog + display).

    The live client budgets 8ms/frame and may skip voila; the bench must
    render once per world tick or the display cost is under-counted.
    """
    q = iface._srv_queue
    while not q.empty():
        iface._process_srv_event(*q.get())
    try:
        from soundrts.clientgame.game_display import _animate_objects

        _animate_objects(iface)
    except Exception:
        pass


def _run_loop(world, args: argparse.Namespace, iface=None) -> dict:
    from soundrts.definitions import VIRTUAL_TIME_INTERVAL
    from soundrts.lib import chronometer as chrono

    game_limit_ms = int(args.game_minutes * 60 * 1000)
    samples: list[float] = []
    display_samples: list[float] = []
    stop_reason = "unknown"
    wall0 = time.perf_counter()

    # warmup (not profiled, not sampled into report averages by default)
    for _ in range(max(0, args.warmup_ticks)):
        world.update()
        if iface is not None:
            _drain_display(iface)
        if world.time >= game_limit_ms:
            stop_reason = "game-minutes-during-warmup"
            break

    def _one_tick():
        t0 = time.perf_counter()
        world.update()
        # prefer game chronometer if set; else wall for this tick
        try:
            dt = chrono.value("update")
            if not dt or dt <= 0:
                dt = time.perf_counter() - t0
        except Exception:
            dt = time.perf_counter() - t0
        samples.append(dt)
        if iface is not None:
            d0 = time.perf_counter()
            _drain_display(iface)
            try:
                ddt = chrono.value("display")
                if not ddt or ddt <= 0:
                    ddt = time.perf_counter() - d0
            except Exception:
                ddt = time.perf_counter() - d0
            display_samples.append(ddt)

    def _should_stop() -> str | None:
        if args.ticks > 0 and len(samples) >= args.ticks:
            return "ticks"
        if world.time >= game_limit_ms:
            return "game-minutes"
        if args.wall_seconds > 0 and (time.perf_counter() - wall0) >= args.wall_seconds:
            return "wall-seconds"
        return None

    if args.no_profile:
        while True:
            reason = _should_stop()
            if reason:
                stop_reason = reason
                break
            _one_tick()
        profile_txt = None
    else:
        pr = cProfile.Profile()
        pr.enable()
        try:
            while True:
                reason = _should_stop()
                if reason:
                    stop_reason = reason
                    break
                _one_tick()
        finally:
            pr.disable()
        pr.dump_stats(str(PROFILE_TMP))
        buf = StringIO()
        stats = pstats.Stats(pr, stream=buf)
        stats.strip_dirs()
        stats.sort_stats("time", "cumulative")
        stats.print_stats(40)
        stats.sort_stats("cumulative")
        stats.print_stats(40)
        profile_txt = buf.getvalue()
        PROFILE_TXT.write_text(profile_txt, encoding="utf-8")

    wall1 = time.perf_counter()
    st = _stats_ms(samples)
    game_s = world.time / 1000.0
    wall_s = wall1 - wall0
    speed = (game_s / wall_s) if wall_s > 0 else 0.0
    return {
        "stop_reason": stop_reason,
        "ticks": st.get("count", 0),
        "warmup_ticks": args.warmup_ticks,
        "game_ms": world.time,
        "game_s": game_s,
        "wall_s": wall_s,
        "speed": speed,
        "virtual_ms": VIRTUAL_TIME_INTERVAL,
        "tick_stats": st,
        "display_stats": _stats_ms(display_samples),
        "profile_txt": profile_txt,
        "n_units": sum(len(p.units) for p in world.players),
        "n_players": len(world.players),
        "n_dobjets": 0 if iface is None else len(getattr(iface, "dobjets", {}) or {}),
    }


def _write_report(args: argparse.Namespace, result: dict) -> None:
    st = result["tick_stats"]
    lines = [
        "=" * 78,
        "bench_headless - 无头 World.update 紧循环报告",
        "=" * 78,
        "",
        "说明: 不打开游戏窗口；不按实时倍速等待。墙钟 ≈ CPU 仿真成本。",
        "",
        "配置:",
        f"  地图:           {args.map}",
        f"  mods:           {args.mods or '(none)'}",
        f"  AI:             {args.nb_ai} x {args.ai}"
        + (" (all-ai, no idle human)" if args.all_ai else ""),
        f"  seed:           {args.seed}",
        f"  game-minutes:   {args.game_minutes}",
        f"  ticks limit:    {args.ticks or '(none)'}",
        f"  wall-seconds:   {args.wall_seconds or '(none)'}",
        f"  warmup-ticks:   {args.warmup_ticks}",
        f"  profile:        {not args.no_profile}",
        f"  display:        {bool(args.display)}  (Ctrl+F2 grid_view)",
        "",
        "实测:",
        f"  停止原因:       {result['stop_reason']}",
        f"  测量 tick:      {result['ticks']}",
        f"  游戏时间:       {result['game_s']:.1f} s ({result['game_ms']} ms)",
        f"  实时耗时:       {result['wall_s']:.1f} s",
        f"  实测倍速:       {result['speed']:.2f}x  (游戏时间/墙钟)",
        f"  玩家/单位:      {result['n_players']} / {result['n_units']}",
        f"  每 tick 游戏时: {result['virtual_ms']} ms",
        f"  客户端视图对象: {result.get('n_dobjets', 0)}",
        "",
        "-" * 78,
        "单 tick 墙钟时长 (ms) — World.update",
        "-" * 78,
    ]
    if st.get("count", 0):
        lines.append(
            f"  count={st['count']}  min={st['min']:.3f}  avg={st['avg']:.3f}"
        )
        lines.append(
            f"  p50={st['p50']:.3f}  p95={st['p95']:.3f}  "
            f"p99={st['p99']:.3f}  max={st['max']:.3f}"
        )
    else:
        lines.append("  (无样本)")
    lines.append("")

    dst = result.get("display_stats") or {}
    if dst.get("count", 0):
        lines.append("-" * 78)
        lines.append("单 tick 墙钟时长 (ms) — Ctrl+F2 display + voila drain")
        lines.append("-" * 78)
        lines.append(
            f"  count={dst['count']}  min={dst['min']:.3f}  avg={dst['avg']:.3f}"
        )
        lines.append(
            f"  p50={dst['p50']:.3f}  p95={dst['p95']:.3f}  "
            f"p99={dst['p99']:.3f}  max={dst['max']:.3f}"
        )
        lines.append("")

    if result["profile_txt"]:
        lines.append("-" * 78)
        lines.append(f"cProfile 摘要 (全文另见 {PROFILE_TXT.name})")
        lines.append("-" * 78)
        # keep report readable: first 80 lines of profile
        plines = result["profile_txt"].splitlines()
        lines.extend(plines[:80])
        if len(plines) > 80:
            lines.append(f"  ... ({len(plines) - 80} more lines in {PROFILE_TXT.name})")
    else:
        lines.append("(未采集 cProfile)")

    lines.append("")
    lines.append("如何缩短等待:")
    lines.append("  --wall-seconds 30     最多跑 30 秒墙钟就出报告")
    lines.append("  --ticks 300           只测固定 tick 数")
    lines.append("  --game-minutes 0.5    游戏内 30 秒就停")
    lines.append("  --no-profile          关掉 cProfile 略快")
    lines.append("  完整 20 分钟游戏内负载仍需执行约 4000 tick，无法「凭空缩短」。")

    text = "\n".join(lines) + "\n"
    args.report.write_text(text, encoding="utf-8")
    print(text)
    print(f"[bench_headless] 报告已写入 {args.report}", flush=True)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    os.chdir(_HERE)

    # Avoid pygame/argv noise
    saved = sys.argv[:]
    sys.argv = [sys.argv[0]]
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            _silence_logs()
            from soundrts import config

            config.debug_mode = 0
            config.mods = args.mods or ""

            if not args.map.is_file():
                print(f"[bench_headless] map not found: {args.map}", file=sys.stderr)
                return 2

            print(
                f"[bench_headless] building world map={args.map.name} "
                f"mods={args.mods or '-'} ai={args.nb_ai}x{args.ai} ...",
                flush=True,
            )
            world = _build_world(
                args.map,
                args.nb_ai,
                args.ai,
                args.seed,
                all_ai=args.all_ai,
                mods=args.mods or "",
            )
            print(
                f"[bench_headless] players={len(world.players)} "
                f"units={sum(len(p.units) for p in world.players)} "
                f"limits: game={args.game_minutes}min "
                f"ticks={args.ticks or '-'} wall={args.wall_seconds or '-'}s "
                f"display={'on' if args.display else 'off'}",
                flush=True,
            )
            iface = None
            if args.display:
                iface = _setup_display(world)
            result = _run_loop(world, args, iface=iface)
            _write_report(args, result)
            return 0
    finally:
        sys.argv = saved


if __name__ == "__main__":
    raise SystemExit(main())
