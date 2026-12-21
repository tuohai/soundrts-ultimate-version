"""Is the crazyMod z5 match deterministic across processes?

Runs the same seed in N separate subprocesses and reports the distinct
kill times.  ``PYTHONHASHSEED`` is pinned so string hashing is stable;
anything that still varies comes from object addresses (``id()``), which
differ between processes because of ASLR.

Usage::

    python _tools/probe_crazy_stability.py [minutes] [seed] [runs] [mode]
    mode: base | fallback | backfill | both
"""
from __future__ import annotations

import os
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROBE = ROOT / "_tools" / "probe_crazy_notower_ab.py"

PATCH = """
import soundrts.worldplayercomputer as _w
if not {fb}:
    _w.Computer._fallback_train_army_when_plan_stalled = lambda self: False
if not {bf}:
    _w.Computer._ensure_missing_requirement_buildings = lambda self: False
"""


def main():
    minutes = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 42
    runs = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    mode = sys.argv[4] if len(sys.argv) > 4 else "both"

    fb = mode in ("fallback", "both")
    bf = mode in ("backfill", "both")
    env = dict(os.environ)
    env["PYTHONHASHSEED"] = "0"
    env["PROBE_AI_PATCH"] = PATCH.format(fb=fb, bf=bf)

    times = []
    armies = []
    for i in range(runs):
        r = subprocess.run(
            [sys.executable, str(PROBE), str(minutes), str(seed)],
            capture_output=True, text=True, env=env, cwd=str(ROOT),
        )
        line = next(
            (ln for ln in r.stdout.splitlines() if ln.startswith("seed=")), ""
        )
        if not line:
            print(f"run {i}: ERROR rc={r.returncode}")
            print(r.stderr[-1200:])
            continue
        print(f"run {i}: {line.strip()}")
        for tok in line.split():
            if tok.startswith("killed_s="):
                v = tok.split("=", 1)[1]
                if v != "None":
                    times.append(float(v))
            if tok.startswith("peak_army="):
                armies.append(tok.split("=", 1)[1])

    print(f"\nkill times: {Counter(times)}")
    print(f"peak army : {Counter(armies)}")
    print("DETERMINISTIC" if len(set(times)) <= 1 else "NON-DETERMINISTIC")


if __name__ == "__main__":
    main()
