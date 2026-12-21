# -*- coding: utf-8 -*-
"""Experiment: apply a set of HEAD reverts, then measure jl1 + jl3.

The worktree file is backed up to TEMP before any modification and restored
on exit. Nothing in the repo is lost.
"""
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


def revert(names):
    head = HEAD_COPY.read_text(encoding="utf-8")
    cur = TARGET.read_text(encoding="utf-8")
    hb, cb = blocks(head), blocks(cur)
    out = cur
    for n in names:
        if n not in hb:
            print(f"  !! {n} not in HEAD")
            continue
        if n not in cb:
            print(f"  !! {n} not in worktree")
            continue
        out = out.replace(cb[n], hb[n])
    TARGET.write_text(out, encoding="utf-8", newline="")
    return out != cur


def run(script, pattern):
    e = dict(os.environ)
    e["PYTHONIOENCODING"] = "utf-8"
    p = subprocess.run(
        [sys.executable, str(ROOT / "_tools" / script)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        cwd=str(ROOT),
        env=e,
    )
    out = p.stdout + p.stderr
    hits = [ln for ln in out.splitlines() if re.search(pattern, ln)]
    return hits


def main():
    names = sys.argv[1:]
    shutil.copyfile(TARGET, BACKUP)
    try:
        changed = revert(names)
        print("reverted:", names, "changed =", changed)
        print()
        print("--- jl1 ---")
        for ln in run("probe_jl1_testlogic.py", r"feudal_at|mill_at"):
            print(ln)
        print()
        print("--- jl3 ---")
        for ln in run("probe_jl3_attack.py", r"^###|^britons:|^franks:|^mongols:"):
            print(ln)
    finally:
        shutil.copyfile(BACKUP, TARGET)
        print("\n(restored worktree file)")


if __name__ == "__main__":
    main()
