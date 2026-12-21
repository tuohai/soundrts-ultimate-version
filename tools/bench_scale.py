"""Re-bench after perf patches."""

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


def measure(path, ticks=20):
    res.load_rules_and_ai()
    raw = (REPO / path).read_bytes()
    m = Map.loads(raw, Path(path).name)
    w = World(seed=42)
    w.load_and_build_map(m)
    c = DirectClient("p1", None)
    w.populate_map([c], random_starts=False)
    w.update()  # warm
    t0 = time.perf_counter()
    for _ in range(ticks):
        w.update()
    avg = (time.perf_counter() - t0) / ticks * 1000
    return avg, len(w.squares), w


def main():
    targets = [
        "res/multi/m1.txt",
        "res/multi/cw1.txt",
        "res/multi/cw1-mm.txt",
        "res/multi/ms200.txt",
        "res/multi/ms500.txt",
    ]
    print(f"{'map':30s} {'squares':>9s}  {'avg tick (ms)':>15s}")
    for path in targets:
        try:
            avg, n, _ = measure(path)
            print(f"{path:30s} {n:>9,}  {avg:>15.2f}")
        except Exception as e:
            print(f"{path:30s}  ERROR: {e}")

    # Profile a representative ms500 tick
    print()
    print("=== profile: 1 warm world.update() on ms500 ===")
    avg, n, w = measure("res/multi/ms500.txt", ticks=1)
    pr = cProfile.Profile()
    pr.enable()
    w.update()
    pr.disable()
    s = StringIO()
    pstats.Stats(pr, stream=s).strip_dirs().sort_stats("cumulative").print_stats(15)
    print(s.getvalue())

    # Force a full sweep (simulate what _update_terrain *used* to do every 2s)
    print("=== profile: ms500 full sweep (legacy behavior) ===")
    pr = cProfile.Profile()
    pr.enable()
    for s in w.squares:
        if not getattr(s, "fixed_terrain", False):
            s.update_terrain()
    pr.disable()
    s = StringIO()
    pstats.Stats(pr, stream=s).strip_dirs().sort_stats("cumulative").print_stats(15)
    print(s.getvalue())


if __name__ == "__main__":
    main()
