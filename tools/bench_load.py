"""Profile ms500 load_and_build_map to find the slow steps."""

import cProfile
import os, sys, time, pstats
from io import StringIO
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

from soundrts.lib.resource import res
from soundrts.mapfile import Map
from soundrts.world import World
from soundrts.worldclient import DirectClient


def main():
    paths = [
        "res/multi/ms200.txt",
        "res/multi/ms500.txt",
    ]
    for p in paths:
        res.load_rules_and_ai()
        raw = (REPO / p).read_bytes()
        m = Map.loads(raw, Path(p).name)
        print(f"\n=== {p} ===")

        t0 = time.perf_counter()
        w = World(seed=42)
        t_w = time.perf_counter() - t0
        t0 = time.perf_counter()
        w._parse_map(m.definition)
        t_parse = time.perf_counter() - t0
        print(f"_parse_map: {t_parse:.2f}s")

        t0 = time.perf_counter()
        w._build_map()
        t_build = time.perf_counter() - t0
        print(f"_build_map: {t_build:.2f}s")

        # Sub-profile of _build_map
        pr = cProfile.Profile()
        pr.enable()
        w2 = World(seed=42)
        w2._parse_map(m.definition)
        w2._build_map()
        pr.disable()
        s = StringIO()
        pstats.Stats(pr, stream=s).strip_dirs().sort_stats("cumulative").print_stats(20)
        print(s.getvalue())


if __name__ == "__main__":
    main()
