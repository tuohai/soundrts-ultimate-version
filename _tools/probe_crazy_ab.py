"""crazyMod z5 A/B with a FIXED PYTHONHASHSEED.

Compares three configurations, each seed in its own process and with
``PYTHONHASHSEED`` pinned, so the numbers are reproducible:

  BASE    -- both new mechanisms disabled (the pre-change behaviour)
  FALLBACK-- only the fallback production enabled
  BACKFILL-- only the requirement-building backfill enabled
  BOTH    -- both enabled

Usage::

    python _tools/probe_crazy_ab.py [minutes] [seed ...]
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROBE = ROOT / "_tools" / "probe_crazy_notower_ab.py"

MINUTES = int(os.environ.get("CRAZY_MINUTES", "30"))
SEEDS = [int(x) for x in os.environ.get(
    "CRAZY_SEEDS", "1 2 3 5 7 11 42 77 99 1234"
).split()]

MODES = ["BASE", "FALLBACK", "BACKFILL", "BOTH"]

PATCH = """
import soundrts.worldplayercomputer as _wpc
_fb = _wpc.Computer._fallback_train_army_when_plan_stalled
_bf = _wpc.Computer._ensure_missing_requirement_buildings
if not {fb}:
    _wpc.Computer._fallback_train_army_when_plan_stalled = lambda self: False
if not {bf}:
    _wpc.Computer._ensure_missing_requirement_buildings = lambda self: False
"""


def run(mode):
    fb = mode in ("FALLBACK", "BOTH")
    bf = mode in ("BACKFILL", "BOTH")
    env = dict(os.environ)
    env["PYTHONHASHSEED"] = env.get("CRAZY_HASHSEED", "0")
    env["PROBE_AI_PATCH"] = PATCH.format(fb=fb, bf=bf)
    ok = 0
    times = []
    rows = []
    for seed in SEEDS:
        r = subprocess.run(
            [sys.executable, str(PROBE), str(MINUTES), str(seed)],
            capture_output=True, text=True, env=env, cwd=str(ROOT),
            encoding="utf-8", errors="replace",
        )
        line = ""
        for ln in r.stdout.splitlines():
            if ln.startswith("seed="):
                line = ln.strip()
        if not line:
            print(f"  seed={seed:>6} ERROR rc={r.returncode}")
            print(r.stdout[-1500:])
            print(r.stderr[-1500:])
            continue
        rows.append(line)
        if "PASS" in line:
            ok += 1
            for tok in line.split():
                if tok.startswith("killed_s="):
                    v = tok.split("=", 1)[1]
                    if v != "None":
                        times.append(float(v))
    print(f"--- {mode}: {ok}/{len(SEEDS)} PASS ---")
    for line in rows:
        print("   ", line)
    if times:
        print(f"    mean={sum(times)/len(times):.0f}s  max={max(times):.0f}s  "
              f"min={min(times):.0f}s")
    return ok, times


def main():
    results = {}
    for mode in MODES:
        print(f"\n=== {mode} ===", flush=True)
        results[mode] = run(mode)
    print("\n=== summary ===")
    for mode in MODES:
        ok, times = results[mode]
        if times:
            print(f"{mode:<9} {ok}/{len(SEEDS)} PASS  mean={sum(times)/len(times):.0f}s"
                  f"  max={max(times):.0f}s")
        else:
            print(f"{mode:<9} {ok}/{len(SEEDS)} PASS  (no times)")


if __name__ == "__main__":
    main()
