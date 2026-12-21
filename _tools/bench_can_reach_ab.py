#!/usr/bin/env python3
"""Deterministic A/B probe for the ``can_reach`` optimisation.

The full 40-minute headless benchmark cannot be used for an A/B
comparison: the engine is *inherently* nondeterministic (two identical
runs diverge at tick 42 because some code iterates over ``id()``-keyed
dictionaries, so ASLR changes the order).  The two arms therefore end up
playing different games and their wall-clock numbers are not comparable.

This probe sidesteps that by measuring the *algorithmic* cost directly:

* run a fixed number of ticks with the legacy path enabled,
* run the same number of ticks with ``can_reach`` enabled,
* count how many A* expansions each arm performs and how much CPU the
  reachability helpers consume.

Usage::

    python _tools/bench_can_reach_ab.py [game-minutes]
"""
from __future__ import annotations

import collections
import os
import sys
import time
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
os.chdir(_ROOT)
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(_ROOT))

import warnings

warnings.simplefilter("ignore")

GAME_MINUTES = float(sys.argv[1]) if len(sys.argv) > 1 else 20.0


def _silence_logs():
    import logging

    logging.disable(logging.CRITICAL)


def instrument():
    """Count A* expansions and reachability work."""
    from soundrts import worldroom

    stats = collections.Counter()

    orig_can_reach = worldroom.Square.can_reach
    orig_shortest = worldroom.Square._shortest_path_to

    def can_reach(self, dest, player=None, plane="ground", avoid=False):
        stats["can_reach_calls"] += 1
        t0 = time.perf_counter()
        try:
            return orig_can_reach(self, dest, player, plane=plane, avoid=avoid)
        finally:
            stats["can_reach_time"] += time.perf_counter() - t0

    def shortest(self, dest, player, plane, places=False, avoid=False):
        stats["shortest_calls"] += 1
        t0 = time.perf_counter()
        try:
            return orig_shortest(self, dest, player, plane, places, avoid)
        finally:
            stats["shortest_time"] += time.perf_counter() - t0

    worldroom.Square.can_reach = can_reach
    worldroom.Square._shortest_path_to = shortest
    return stats


def run(legacy: bool):
    if legacy:
        os.environ["SOUNDRTS_LEGACY_CAN_REACH"] = "1"
    else:
        os.environ.pop("SOUNDRTS_LEGACY_CAN_REACH", None)
    for mod in list(sys.modules):
        if mod.startswith("soundrts"):
            del sys.modules[mod]
    from bench_headless import _build_world

    _silence_logs()
    world = _build_world(
        _ROOT / "res" / "multi" / "cw1.txt", 15, "beginner", 42, all_ai=True, mods=""
    )
    stats = instrument()
    limit = GAME_MINUTES * 60 * 1000
    t = 0
    t0 = time.perf_counter()
    while world.time < limit:
        world.update()
        t += 1
    elapsed = time.perf_counter() - t0
    units = sum(len(p.units) for p in world.players)
    return stats, elapsed, t, units


def main() -> int:
    print("=" * 70)
    print("can_reach A/B (deterministic algorithmic cost probe)")
    print("=" * 70)
    print(f"game minutes: {GAME_MINUTES}")

    results = {}
    for label, legacy in (("legacy", True), ("can_reach", False)):
        stats, elapsed, ticks, units = run(legacy)
        results[label] = (stats, elapsed, ticks, units)
        print()
        print(f"--- {label} ---")
        print(f"  ticks              : {ticks}")
        print(f"  wall seconds       : {elapsed:.1f}")
        print(f"  units              : {units}")
        print(f"  can_reach calls    : {stats['can_reach_calls']}")
        print(f"  can_reach cpu sec  : {stats['can_reach_time']:.1f}")
        print(f"  shortest_path calls: {stats['shortest_calls']}")
        print(f"  shortest_path cpu  : {stats['shortest_time']:.1f}")
        total = stats["can_reach_time"] + stats["shortest_time"]
        print(f"  pathfinding cpu    : {total:.1f}  ({100.0 * total / elapsed:.1f}% of wall)")

    leg = results["legacy"][0]
    new = results["can_reach"][0]
    print()
    print("=" * 70)
    print("summary")
    print("=" * 70)
    l_calls = leg["shortest_calls"] + leg["can_reach_calls"]
    n_calls = new["shortest_calls"] + new["can_reach_calls"]
    l_cpu = leg["shortest_time"] + leg["can_reach_time"]
    n_cpu = new["shortest_time"] + new["can_reach_time"]
    print(f"  pathfinding calls  : legacy={l_calls}  can_reach={n_calls}")
    print(f"  pathfinding cpu    : legacy={l_cpu:.1f}s  can_reach={n_cpu:.1f}s")
    if l_cpu:
        print(f"  cpu delta          : {100.0 * (n_cpu - l_cpu) / l_cpu:+.1f}%")
    print(
        "  NOTE: unit counts may differ between arms because the engine is "
        "inherently"
    )
    print(
        "        nondeterministic (id()-ordered iteration); the wall-clock "
        "numbers are"
    )
    print("        therefore only loosely comparable.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
