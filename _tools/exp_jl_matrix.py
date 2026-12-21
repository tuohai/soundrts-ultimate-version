# -*- coding: utf-8 -*-
"""Run a matrix of HEAD-revert combinations and report jl1 + jl3 results."""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "soundrts" / "worldplayercomputer.py"
HEAD_COPY = Path(r"C:\Users\Administrator\AppData\Local\Temp\wpc_head.py")
BACKUP = Path(r"C:\Users\Administrator\AppData\Local\Temp\wpc_worktree_backup.py")


def blocks(src):
    ms = list(re.finditer(r"\n    def ([A-Za-z_0-9]+)\(", src))
    res = {}
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(src)
        res[m.group(1)] = src[m.start():end]
    return res


def run(script, args=()):
    e = dict(os.environ)
    e["PYTHONIOENCODING"] = "utf-8"
    p = subprocess.run(
        [sys.executable, str(ROOT / "_tools" / script), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        cwd=str(ROOT),
        env=e,
    )
    return p.stdout + p.stderr


def measure():
    out = run("probe_jl1_testlogic.py")
    m = re.search(r"feudal_at=(\S+)", out)
    jl1 = m.group(1) if m else "ERR"
    out = run("probe_map.py", ("jl3", "32"))
    mil = re.findall(
        r"^\s*(\w+)\s+mil_building=(\S+).*?army4=(\S+).*?attack4=(\S+).*?max_army=(\S+).*?final_up=(\S+)",
        out,
        re.M,
    )
    jl3 = " | ".join(
        f"{k}: mil={m} army4={a} atk4={t} max={mx} up={u}" for k, m, a, t, mx, u in mil
    )
    return jl1, jl3


def main():
    combos = []
    cur_combo = []
    for a in sys.argv[1:]:
        if a == "--":
            combos.append(cur_combo)
            cur_combo = []
        else:
            cur_combo.append(a)
    if cur_combo:
        combos.append(cur_combo)

    shutil.copyfile(TARGET, BACKUP)
    head = HEAD_COPY.read_text(encoding="utf-8")
    base = TARGET.read_text(encoding="utf-8")
    hb, cb = blocks(head), blocks(base)
    try:
        for combo in combos:
            out = base
            for n in combo:
                if n not in hb or n not in cb:
                    print(f"!! {n} missing", flush=True)
                    continue
                out = out.replace(cb[n], hb[n])
            TARGET.write_text(out, encoding="utf-8", newline="")
            jl1, jl3 = measure()
            print(f"{'+'.join(combo) or '(baseline)'}\n    jl1 feudal={jl1}\n    jl3 {jl3}", flush=True)
            shutil.copyfile(BACKUP, TARGET)
    finally:
        shutil.copyfile(BACKUP, TARGET)
        print("(restored)", flush=True)


if __name__ == "__main__":
    main()
