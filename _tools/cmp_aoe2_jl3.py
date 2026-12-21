"""Compare jl3 AoE2 behaviour: HEAD worldplayercomputer vs working copy.

Runs the same probe in a scratch worktree (HEAD) and in the working copy.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys

REPO = r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main"
WT = os.path.join(os.environ["TEMP"], "wt_aoe2_cmp")
PROBE = "_tools/probe_aoe2_jl3_food.py"


def run(cmd, cwd=REPO):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True)
    return (
        r.returncode,
        r.stdout.decode("utf-8", errors="replace"),
        r.stderr.decode("utf-8", errors="replace"),
    )


def fresh_worktree():
    run(["git", "worktree", "remove", "--force", WT])
    shutil.rmtree(WT, ignore_errors=True)
    rc, out, err = run(["git", "worktree", "add", "--detach", WT, "HEAD"])
    if rc != 0:
        print(out, err)
        sys.exit(1)


def probe(cwd, label):
    r = subprocess.run(
        [sys.executable, PROBE, "jl3.txt"],
        cwd=cwd,
        capture_output=True,
    )
    out = r.stdout.decode("utf-8", errors="replace")
    print(f"===== {label} =====")
    print(out[-6000:])
    print(f"----- stderr {label} -----")
    print(r.stderr.decode("utf-8", errors="replace")[-2000:])


try:
    fresh_worktree()
    os.makedirs(os.path.join(WT, "_tools"), exist_ok=True)
    shutil.copyfile(os.path.join(REPO, PROBE), os.path.join(WT, PROBE))
    probe(WT, "HEAD wpc")
    probe(REPO, "working copy wpc")
finally:
    run(["git", "worktree", "remove", "--force", WT])
    print("worktree removed")
