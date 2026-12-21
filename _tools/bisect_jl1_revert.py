# -*- coding: utf-8 -*-
"""Bisect which changed function causes the jl1 feudal regression.

For each changed function, temporarily replace the worktree version with the
HEAD version, run the jl1 probe, then restore the worktree version.
The worktree file is backed up to TEMP before ANY modification.
"""
from __future__ import annotations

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


def module_level(src):
    """Everything before the first indented def (imports + helpers)."""
    m = re.search(r"\n    def ", src)
    return src[: m.start()] if m else src


def changed_functions(head, cur):
    hb, cb = blocks(head), blocks(cur)
    return [
        k
        for k in sorted(set(hb) | set(cb))
        if hb.get(k) != cb.get(k) and k in hb
    ]


def restore():
    if BACKUP.exists():
        shutil.copyfile(BACKUP, TARGET)


def run_probe():
    env = {"PYTHONIOENCODING": "utf-8"}
    import os

    e = dict(os.environ)
    e.update(env)
    p = subprocess.run(
        [sys.executable, str(ROOT / "_tools" / "probe_jl1_testlogic.py")],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        cwd=str(ROOT),
        env=e,
    )
    out = p.stdout + p.stderr
    m = re.search(r"feudal_at=(\S+)", out)
    return m.group(1) if m else "ERR"


def main():
    head = HEAD_COPY.read_text(encoding="utf-8")
    cur = TARGET.read_text(encoding="utf-8")
    shutil.copyfile(TARGET, BACKUP)
    hb, cb = blocks(head), blocks(cur)
    todo = changed_functions(head, cur)
    print("candidate functions:", todo, flush=True)
    results = {}
    try:
        for name in todo:
            # Revert this one function to HEAD.
            new = cur.replace(cb[name], hb[name])
            assert new != cur, name
            TARGET.write_text(new, encoding="utf-8", newline="")
            res = run_probe()
            results[name] = res
            print(f"revert {name}: feudal_at={res}", flush=True)
            restore()
    finally:
        restore()
    print()
    print("=== SUMMARY ===")
    for k, v in results.items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()
