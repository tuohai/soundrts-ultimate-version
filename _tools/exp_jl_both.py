# -*- coding: utf-8 -*-
"""jl1+jl3 combined measurement harness (used with exp_jl_gates.py)."""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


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


def main():
    print("### jl1")
    out = run("probe_jl1_testlogic.py")
    for ln in out.splitlines():
        if re.match(r"^feudal_at|^mill_at", ln):
            print("  " + ln)
    print("### jl3")
    out = run("probe_map.py", ("jl3", "20"))
    for ln in out.splitlines():
        if re.match(r"^\w+ +mil_building", ln):
            print("  " + ln)


if __name__ == "__main__":
    main()
