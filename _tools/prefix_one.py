"""Run one pytest test inside a scratch worktree at a given hunk prefix.

Usage: python _tools/prefix_one.py <prefix> <test-id> [-s]
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys

REPO = r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main"
WPC = "soundrts/worldplayercomputer.py"
TESTS = [
    "soundrts/tests/test_ai_aoe2_dark_age_eco.py",
    "soundrts/tests/test_ai_aoe2_jl3_no_wood_food_pingpong.py",
]


def run(cmd, cwd=REPO):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True)
    return (
        r.returncode,
        r.stdout.decode("utf-8", errors="replace"),
        r.stderr.decode("utf-8", errors="replace"),
    )


def split_hunks(diff_text):
    header = []
    hunks = []
    cur = None
    for ln in diff_text.splitlines(keepends=True):
        if ln.startswith("@@"):
            cur = [ln]
            hunks.append(cur)
        elif cur is None:
            header.append(ln)
        else:
            cur.append(ln)
    return "".join(header), hunks


def main():
    n = int(sys.argv[1])
    test = sys.argv[2]
    wt = os.path.join(os.environ["TEMP"], f"wt_po_{n}")
    run(["git", "worktree", "remove", "--force", wt])
    shutil.rmtree(wt, ignore_errors=True)
    rc, out, err = run(["git", "worktree", "add", "--detach", wt, "HEAD"])
    if rc != 0:
        print(out, err)
        return 1
    try:
        diff = run(["git", "diff", "--", WPC])[1].replace("\r\n", "\n")
        header, hunks = split_hunks(diff)
        patch = header + "".join("".join(h) for h in hunks[:n])
        pfile = os.path.join(wt, "_p.patch")
        with open(pfile, "w", encoding="utf-8", newline="") as f:
            f.write(patch)
        if n:
            rc, out, err = run(["git", "apply", "--recount", "-v", pfile], cwd=wt)
            if rc != 0:
                print("apply failed", out[-2000:], err[-2000:])
                return 1
        for t in TESTS:
            shutil.copyfile(os.path.join(REPO, t), os.path.join(wt, t))
        cmd = [sys.executable, "-m", "pytest", test, "-q", "--no-header",
               "-p", "no:cacheprovider"]
        r = subprocess.run(cmd, cwd=wt, capture_output=True)
        print(r.stdout.decode("utf-8", errors="replace")[-6000:])
    finally:
        run(["git", "worktree", "remove", "--force", wt])


main()
