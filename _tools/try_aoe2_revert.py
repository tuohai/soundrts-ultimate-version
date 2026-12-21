"""Try the working copy with selected functions reverted to HEAD."""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys

REPO = r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main"
WT = os.path.join(os.environ["TEMP"], "wt_aoe2_try")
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


def build(revert_names):
    fresh_worktree()
    shutil.copyfile(os.path.join(REPO, WPC), os.path.join(WT, WPC))
    head = os.path.join(os.environ["TEMP"], "wpc_head_try.py")
    rc, out, err = run(["git", "show", "HEAD:" + WPC])
    open(head, "w", encoding="utf-8").write(out)
    h = fns(head)
    w = fns(os.path.join(REPO, WPC))
    path = os.path.join(WT, WPC)
    src = open(path, encoding="utf-8").read()
    for name in revert_names:
        assert w[name] in src, name
        src = src.replace(w[name], h[name], 1)
    open(path, "w", encoding="utf-8").write(src)
    for t in TESTS:
        shutil.copyfile(os.path.join(REPO, t), os.path.join(WT, t))


def do_test():
    r = subprocess.run(
        [sys.executable, "-m", "pytest", *TESTS, "-q", "--no-header", "-p", "no:cacheprovider"],
        cwd=WT,
        capture_output=True,
    )
    out = r.stdout.decode("utf-8", errors="replace")
    fails = [ln.strip() for ln in out.splitlines() if ln.startswith("FAILED")]
    print(out.splitlines()[-1] if out.splitlines() else "")
    for f in fails:
        print("   ", f)
    return fails


try:
    build(["_would_spend_past_plan_building"])
    print("=== working copy with _would_spend_past_plan_building reverted to HEAD ===")
    do_test()
finally:
    run(["git", "worktree", "remove", "--force", WT])
    print("worktree removed")
