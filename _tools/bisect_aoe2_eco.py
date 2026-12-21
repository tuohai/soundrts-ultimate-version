"""Bisect: which modified file breaks the AoE2 dark-age eco tests?

Builds a scratch worktree at HEAD, then overlays the working copy's modified
files one group at a time and runs the AoE2 eco tests.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys

REPO = r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main"
WT = os.path.join(os.environ["TEMP"], "wt_aoe2_bisect")
TEST = "soundrts/tests/test_ai_aoe2_dark_age_eco.py"
TEST2 = "soundrts/tests/test_ai_aoe2_jl3_no_wood_food_pingpong.py"

GROUPS = {
    "wpc": ["soundrts/worldplayercomputer.py"],
    "creature": ["soundrts/worldunit/worldcreature.py"],
    "attrs": ["soundrts/worldunit/world_attributes.py"],
    "effect": ["soundrts/worldupgrade/effect_bonus_parse.py"],
}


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


def overlay(files):
    for rel in files:
        shutil.copyfile(os.path.join(REPO, rel), os.path.join(WT, rel))


def do_test():
    r = subprocess.run(
        [
            sys.executable, "-m", "pytest", TEST, TEST2, "-q", "--no-header",
            "-p", "no:cacheprovider",
        ],
        cwd=WT,
        capture_output=True,
    )
    sout = r.stdout.decode("utf-8", errors="replace")
    fails = [ln.strip() for ln in sout.splitlines() if ln.startswith("FAILED")]
    return ("PASS" if r.returncode == 0 else "FAIL"), fails


try:
    cases = [
        ("HEAD only", []),
        ("HEAD + creature", ["creature"]),
        ("HEAD + attrs", ["attrs"]),
        ("HEAD + effect", ["effect"]),
        ("HEAD + wpc", ["wpc"]),
    ]
    for label, groups in cases:
        fresh_worktree()
        files = []
        for g in groups:
            files.extend(GROUPS[g])
        overlay(files)
        # The new regression tests are untracked: they are not in HEAD.
        for t in (TEST, TEST2):
            shutil.copyfile(os.path.join(REPO, t), os.path.join(WT, t))
        status, fails = do_test()
        print(f"{label:20} -> {status} ({len(fails)} failed)")
        for f in fails:
            print(f"      {f}")
finally:
    run(["git", "worktree", "remove", "--force", WT])
    print("worktree removed")
