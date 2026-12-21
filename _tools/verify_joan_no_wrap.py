"""Verify no toroidal wrap exists in any Joan of Arc chapter map.

We load each map via the engine (just like test_ms_maps_no_wrap.py) and
walk every boundary square's exits, asserting none of them jumps to the
opposite edge.
"""
from __future__ import annotations

import os
import sys
import warnings
from pathlib import Path

# Make sure the project root is importable.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")


def _audit_one(name: str) -> int:
    """Return number of toroidal wraps found in this map file."""
    path = PROJECT_ROOT / "mods" / "aoe2" / "single" / "Joan of Arc" / name
    if not path.exists():
        return 0
    text = path.read_text(encoding="utf-8")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        # Res must be reset between maps; use a fresh World each time but
        # only need to load rules once.
        from soundrts.lib.resource import res
        res.load_rules_and_ai()
        from soundrts.world import World

        w = World([], 42)
        w._parse_map(text)
        w.square_width = int(w.square_width * 1000)
        w._build_map()

    n_cols = w.nb_columns
    n_rows = w.nb_lines
    wraps = []
    for x in range(n_cols):
        for y in range(n_rows):
            on_left = x == 0
            on_right = x == n_cols - 1
            on_top = y == 0
            on_bottom = y == n_rows - 1
            if not (on_left or on_right or on_top or on_bottom):
                continue
            sq = w.grid.get(f"{x},{y}")
            if sq is None:
                continue
            for exit_ in sq.exits:
                other = exit_.other_side.place
                bad = False
                if on_right and other.col == 0 and other.row == y:
                    bad = True
                if on_left and other.col == n_cols - 1 and other.row == y:
                    bad = True
                if on_bottom and other.row == 0 and other.col == x:
                    bad = True
                if on_top and other.row == n_rows - 1 and other.col == x:
                    bad = True
                if bad:
                    wraps.append((x, y, other.col, other.row))
    return len(wraps)


def main() -> None:
    failures = []
    for n in ("1.txt", "2.txt", "3.txt", "4.txt", "5.txt", "6.txt"):
        try:
            count = _audit_one(n)
        except Exception as exc:
            print(f"{n}: ERROR {exc!r}")
            failures.append((n, str(exc)))
            continue
        print(f"{n}: {count} wrap(s)")
        if count:
            failures.append((n, count))
    if failures:
        print("FAIL:", failures)
        raise SystemExit(1)
    print("All Joan maps: no toroidal wrap.")


if __name__ == "__main__":
    main()
