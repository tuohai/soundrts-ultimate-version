# -*- coding: utf-8 -*-
"""Run the jl1 gates probe with an optional set of HEAD reverts applied."""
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


def main():
    names = [a for a in sys.argv[1:] if not a.startswith("--")]
    scripts = [a[2:] for a in sys.argv[1:] if a.startswith("--")]
    shutil.copyfile(TARGET, BACKUP)
    try:
        if names:
            head = HEAD_COPY.read_text(encoding="utf-8")
            cur = TARGET.read_text(encoding="utf-8")
            hb, cb = blocks(head), blocks(cur)
            out = cur
            for n in names:
                if n not in hb or n not in cb:
                    print(f"!! {n} missing", flush=True)
                    continue
                out = out.replace(cb[n], hb[n])
            TARGET.write_text(out, encoding="utf-8", newline="")
            print("reverted:", names, flush=True)
        for s in scripts or ["probe_jl1_gates.py"]:
            print(f"--- {s} ---", flush=True)
            e = dict(os.environ)
            e["PYTHONIOENCODING"] = "utf-8"
            script_args = []
            if s == "probe_map.py":
                script_args = ["jl3", "20"]
            p = subprocess.run(
                [sys.executable, str(ROOT / "_tools" / s), *script_args],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                cwd=str(ROOT),
                env=e,
            )
            for ln in (p.stdout + p.stderr).splitlines():
                if re.match(r"^\s*\w+ +mil_building|^feudal_at|^mill_at", ln):
                    print(ln, flush=True)
    finally:
        shutil.copyfile(BACKUP, TARGET)
        print("(restored)", flush=True)


if __name__ == "__main__":
    main()
