"""Incremental hunk bisect with `git apply` (robust to hunk overlap).

For k = 0..N: take HEAD's worldplayercomputer.py, apply hunks[0:k] of my
working-copy diff onto it, run the failing test, report PASS/FAIL.  The first
FAIL identifies the culprit hunk.

Uses a scratch worktree at HEAD so the real working copy is never touched.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys

REPO = r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main"
WT = os.path.join(os.environ["TEMP"], "wt_bisect_soundrts")
TARGET_REL = "soundrts/worldplayercomputer.py"
TEST = "soundrts/tests/test_ai_aoe2_dark_age_eco.py"


def run(cmd, cwd=REPO):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True)
    return r.returncode, r.stdout.decode("utf-8", errors="replace"), r.stderr.decode(
        "utf-8", errors="replace"
    )


def norm(s):
    return s.replace("\r\n", "\n")


# --- fresh worktree at HEAD -------------------------------------------------
if os.path.isdir(WT):
    run(["git", "worktree", "remove", "--force", WT])
shutil.rmtree(WT, ignore_errors=True)
rc, out, err = run(["git", "worktree", "add", "--detach", WT, "HEAD"])
if rc != 0:
    print(out, err)
    sys.exit(1)
# copy the new (untracked) test files into the worktree
for f in (
    "test_ai_aoe2_dark_age_eco.py",
    "test_ai_res_jl1_attack_timing.py",
    "test_ai_aoe2_jl3_no_wood_food_pingpong.py",
):
    src = os.path.join(REPO, "soundrts", "tests", f)
    dst = os.path.join(WT, "soundrts", "tests", f)
    if os.path.isfile(src):
        shutil.copyfile(src, dst)

rc, diff, _ = run(["git", "diff", "-U3", "--", TARGET_REL])
diff = norm(diff)

# --- split into hunks -------------------------------------------------------
lines = diff.split("\n")
hunks = []
cur = None
for ln in lines:
    if ln.startswith("@@"):
        if cur is not None:
            hunks.append(cur)
        cur = [ln]
    elif cur is not None:
        hunks.append(cur)
if cur is not None:
    hunks.append(cur)

# the file header (everything before the first @@)
header_end = next(i for i, ln in enumerate(lines) if ln.startswith("@@"))
header = lines[:header_end]

print(f"{len(hunks)} hunks")


def build_patch(k):
    body = []
    for h in hunks[:k]:
        body.extend(h)
    return "\n".join(header + body) + "\n"


target_abs = os.path.join(WT, TARGET_REL)
try:
    for k in range(0, len(hunks) + 1):
        # restore HEAD version of the target file
        rc, head_src, _ = run(["git", "show", f"HEAD:{TARGET_REL}"])
        with open(target_abs, "w", encoding="utf-8", newline="") as f:
            f.write(head_src)
        patch = build_patch(k)
        if k > 0:
            pfile = os.path.join(WT, "_bisect.patch")
            with open(pfile, "w", encoding="utf-8", newline="") as f:
                f.write(patch)
            rc, out, err = run(["git", "apply", "--recount", "-v", pfile], cwd=WT)
            if rc != 0:
                print(f"hunks 0..{k-1:2d} -> PATCH FAILED\n{out}\n{err}")
                sys.exit(1)
        r = subprocess.run(
            [sys.executable, "-m", "pytest", TEST, "-q", "-x", "--no-header",
             "-p", "no:cacheprovider"],
            cwd=WT, capture_output=True,
        )
        sout = r.stdout.decode("utf-8", errors="replace")
        tail = sout.strip().splitlines()[-1] if sout.strip() else "?"
        status = "PASS" if r.returncode == 0 else "FAIL"
        print(f"hunks 0..{k-1:2d} -> {status}  | {tail}", flush=True)
        if status == "FAIL":
            print(f"\nCULPRIT HUNK index {k - 1}:")
            for ln in hunks[k - 1]:
                print(ln)
            break
finally:
    run(["git", "worktree", "remove", "--force", WT])
    print("worktree removed")
