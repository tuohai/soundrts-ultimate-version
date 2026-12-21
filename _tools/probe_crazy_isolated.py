"""Run the crazyMod z5 seed batch with each seed in its OWN process.

Why: running several seeds in one process leaks state between runs (the
same seed gives different results depending on what ran before it), so
batch numbers are not comparable.  This wrapper forks one subprocess per
seed so every measurement is isolated.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROBE = ROOT / "_tools" / "probe_crazy_notower_ab.py"

MINUTES = int(os.environ.get("CRAZY_MINUTES", "30"))
SEEDS = [int(x) for x in os.environ.get("CRAZY_SEEDS", "1 2 3 5 7 11 42 77 99 1234").split()]


def main():
    env = dict(os.environ)
    # 固定 PYTHONHASHSEED：不固定的话，set/dict 的迭代顺序会随进程随机化，
    # 同一 seed 的战斗结果会在 600 s ~ 1600 s 之间乱跳（实测 seed 42 出现过
    # 601.8 / 1035.0 / 1612.5 三种结果）。基准数字必须是可复现的。
    env["PYTHONHASHSEED"] = env.get("CRAZY_HASHSEED", "0")
    label = env.get("PROBE_NO_TOWERS")
    mode = "NOTOWER" if label == "1" else "NORMAL"
    print(f"=== mode={mode} (one process per seed) "
          f"PYTHONHASHSEED={env['PYTHONHASHSEED']} ===", flush=True)
    ok = 0
    times = []
    for seed in SEEDS:
        r = subprocess.run(
            [sys.executable, str(PROBE), str(MINUTES), str(seed)],
            capture_output=True, text=True, env=env, cwd=str(ROOT),
        )
        line = ""
        for ln in r.stdout.splitlines():
            if ln.startswith("seed="):
                line = ln.strip()
        if not line:
            print(f"seed={seed:>6} ERROR rc={r.returncode}")
            print(r.stdout[-2000:])
            print(r.stderr[-2000:])
            continue
        print(line, flush=True)
        if "PASS" in line:
            ok += 1
            for tok in line.split():
                if tok.startswith("killed_s="):
                    v = tok.split("=", 1)[1]
                    if v != "None":
                        times.append(float(v))
    print(f"\n=== {mode}: {ok}/{len(SEEDS)} PASS ===")
    if times:
        print(f"mean kill time: {sum(times)/len(times):.0f}s  max: {max(times):.0f}s")


if __name__ == "__main__":
    main()
