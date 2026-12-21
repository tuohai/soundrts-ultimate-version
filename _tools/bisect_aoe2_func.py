"""Per-function revert bisect of worldplayercomputer.py against AoE2 tests.

For each changed function, replace the working-copy version with the HEAD
version (in a scratch worktree) and run the AoE2 tests.  The first revert
that makes a failing test pass identifies the culprit.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys

REPO = r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main"
WT = os.path.join(os.environ["TEMP"], "wt_aoe2_fn")
WPC = "soundrts/worldplayercomputer.py"
TESTS = [
    "soundrts/tests/test_ai_aoe2_jl3_no_wood_food_pingpong.py::test_jl3_intermediate_reaches_feudal_without_ping_pong",
    "soundrts/tests/test_ai_aoe2_dark_age_eco.py::test_jl1_intermediate_builds_mill_and_clicks_feudal",
]


def run(cmd, cwd=REPO):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True)
    return (
        r.returncode,
        r.stdout.decode("utf-8", errors="replace"),
        r.stderr.decode("utf-8", errors="replace"),
    )


def fns(path):
    src = open(path, encoding="utf-8-sig").read()
    d = {}
    cur = None
    buf = []
    for ln in src.splitlines(keepends=True):
        m = re.match(r"    def (\w+)", ln)
        if m:
            if cur:
                d[cur] = "".join(buf)
            cur = m.group(1)
            buf = [ln]
        elif cur is not None:
            buf.append(ln)
    if cur:
        d[cur] = "".join(buf)
    return d


def fresh_worktree():
    run(["git", "worktree", "remove", "--force", WT])
    shutil.rmtree(WT, ignore_errors=True)
    rc, out, err = run(["git", "worktree", "add", "--detach", WT, "HEAD"])
    if rc != 0:
        print(out, err)
        sys.exit(1)


def do_test():
    for t in TESTS:
        shutil.copyfile(os.path.join(REPO, t.split("::")[0]), os.path.join(WT, t.split("::")[0]))
    r = subprocess.run(
        [sys.executable, "-m", "pytest", *TESTS, "-q", "--no-header", "-p", "no:cacheprovider"],
        cwd=WT,
        capture_output=True,
    )
    out = r.stdout.decode("utf-8", errors="replace")
    fails = [ln.strip() for ln in out.splitlines() if ln.startswith("FAILED")]
    return fails


def main():
    head = os.path.join(os.environ["TEMP"], "wpc_head_fn.py")
    with open(head, "w", encoding="utf-8") as f:
        rc, out, err = run(["git", "show", "HEAD:" + WPC])
        f.write(out)
    h = fns(head)
    w = fns(os.path.join(REPO, WPC))
    changed = [k for k in h if k in w and h[k].strip() != w[k].strip()]
    print("changed functions:", changed)

    try:
        fresh_worktree()
        shutil.copyfile(os.path.join(REPO, WPC), os.path.join(WT, WPC))
        base = do_test()
        print("baseline (all working-copy changes) failures:", len(base))
        for f in base:
            print("   ", f)
        for name in changed:
            fresh_worktree()
            shutil.copyfile(os.path.join(REPO, WPC), os.path.join(WT, WPC))
            path = os.path.join(WT, WPC)
            src = open(path, encoding="utf-8").read()
            old = w[name]
            new = h[name]
            if old not in src:
                print(f"{name}: working-copy body not found verbatim, skip")
                continue
            src = src.replace(old, new, 1)
            open(path, "w", encoding="utf-8").write(src)
            fails = do_test()
            status = "SAME" if len(fails) == len(base) else "CHANGED"
            print(f"revert {name}: {len(fails)} failures {status}")
            for f in fails:
                print("   ", f)
    finally:
        run(["git", "worktree", "remove", "--force", WT])
        print("worktree removed")


main()
