#!/usr/bin/env python3
"""Exhaustive differential test: Square.can_reach vs shortest_path_to(places=True).

Instead of only the pairs the AI happens to ask about, this walks a grid of
SQUARE PAIRS on the live world and compares the two answers.  Any mismatch
is printed with enough context to reproduce it.
"""
from __future__ import annotations

import os
import sys
from collections import Counter
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
os.chdir(_ROOT)
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(_ROOT))

import warnings

warnings.simplefilter("ignore")

from bench_headless import _build_world, _silence_logs

_silence_logs()

GAME_MINUTES = float(sys.argv[1]) if len(sys.argv) > 1 else 4.0
STEP = int(sys.argv[2]) if len(sys.argv) > 2 else 7


def main() -> int:
    world = _build_world(
        _ROOT / "res" / "multi" / "cw1.txt", 15, "beginner", 42, all_ai=True, mods=""
    )
    limit = int(GAME_MINUTES * 60 * 1000)
    while world.time < limit:
        world.update()

    squares = [s for s in world.squares if not getattr(s, "is_water", False)]
    print("=" * 70)
    print(f"exhaustive can_reach differential: {len(squares)} land squares")
    print("=" * 70)

    stats = Counter()
    mismatches = []
    # Use each player as the 'player' argument (blocked checks depend on it).
    players = list(world.players)

    for pi, player in enumerate(players[:3]):
        for i, origin in enumerate(squares):
            for j, dest in enumerate(squares):
                if (i + j) % STEP:
                    continue
                try:
                    old = bool(
                        origin.shortest_path_to(
                            dest, player, plane="ground", places=True
                        )
                    )
                except Exception as exc:
                    stats["old_error"] += 1
                    continue
                try:
                    new = bool(origin.can_reach(dest, player, plane="ground"))
                except Exception as exc:
                    stats["new_error"] += 1
                    if len(mismatches) < 10:
                        mismatches.append(
                            (origin.name, dest.name, f"new raised {exc!r}")
                        )
                    continue
                stats["compared"] += 1
                if old != new:
                    stats["MISMATCH"] += 1
                    if len(mismatches) < 20:
                        mismatches.append(
                            (
                                origin.name,
                                dest.name,
                                f"old={old} new={new}",
                                player.number if hasattr(player, "number") else "?",
                            )
                        )

    print(f"compared  : {stats['compared']}")
    print(f"agree     : {stats['compared'] - stats['MISMATCH']}")
    print(f"MISMATCH  : {stats['MISMATCH']}")
    print(f"old_error : {stats['old_error']}")
    print(f"new_error : {stats['new_error']}")
    for m in mismatches[:20]:
        print("  ", m)
    return 1 if stats["MISMATCH"] or stats["new_error"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
