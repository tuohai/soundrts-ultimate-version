"""Run the AoE2 jl3 milestones probe inside a scratch worktree at HEAD.

Usage: python _tools/head_milestones.py [minutes] [seed]
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys

REPO = r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main"
WT = os.path.join(os.environ["TEMP"], "wt_head_milestones")


def run(cmd, cwd=REPO):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True)
    return (
        r.returncode,
        r.stdout.decode("utf-8", errors="replace"),
        r.stderr.decode("utf-8", errors="replace"),
    )


def main():
    minutes = sys.argv[1] if len(sys.argv) > 1 else "30"
    seed = sys.argv[2] if len(sys.argv) > 2 else "42"
    run(["git", "worktree", "remove", "--force", WT])
    shutil.rmtree(WT, ignore_errors=True)
    rc, out, err = run(["git", "worktree", "add", "--detach", WT, "HEAD"])
    if rc != 0:
        print(out, err)
        return 1
    try:
        os.makedirs(os.path.join(WT, "_tools"), exist_ok=True)
        shutil.copyfile(
            os.path.join(REPO, "_tools", "probe_aoe2_milestones.py"),
            os.path.join(WT, "_tools", "probe_aoe2_milestones.py"),
        )
        r = subprocess.run(
            [sys.executable, os.path.join(WT, "_tools", "probe_aoe2_milestones.py"),
             "jl3.txt", minutes, seed],
            cwd=WT,
            capture_output=True,
        )
        print(r.stdout.decode("utf-8", errors="replace"))
        print(r.stderr.decode("utf-8", errors="replace")[-2000:])
    finally:
        run(["git", "worktree", "remove", "--force", WT])


main()
