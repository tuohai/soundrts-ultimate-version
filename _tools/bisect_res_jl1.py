"""Bisect the uncommitted worldplayercomputer.py diff for the res jl1 failures.

HEAD passes all 5 res jl1 tests; the working copy fails 2.  Apply hunks
[0:k] of the working-copy diff onto HEAD in a scratch worktree and run the
res test file.  The first FAIL identifies the culprit hunk.

The scratch worktree is created fresh (a dedicated git worktree) so the real
working copy is never touched.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys

REPO = r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main"
WT = os.path.join(os.environ["TEMP"], "wt_bisect_res")
TARGET_REL = "soundrts/worldplayercomputer.py"
TEST = "soundrts/tests/test_ai_res_jl1_attack_timing.py"


def run(cmd, cwd=REPO):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True)
    return (
        r.returncode,
        r.stdout.decode("utf-8", errors="replace"),
        r.stderr.decode("utf-8", errors="replace"),
    )


def norm(s):
    return s.replace("\r\n", "\n")


if os.path.isdir(WT):
    run(["git", "worktree", "remove", "--force", WT])
shutil.rmtree(WT, ignore_errors=True)
rc, out, err = run(["git", "worktree", "add", "--detach", WT, "HEAD"])
if rc != 0:
    print(out, err)
    sys.exit(1)

for f in ("test_ai_res_jl1_attack_timing.py",):
    src = os.path.join(REPO, "soundrts", "tests", f)
    dst = os.path.join(WT, "soundrts", "tests", f)
    if os.path.isfile(src):
        shutil.copyfile(src, dst)

# The res/ai.txt fix (feudal-only first wave) is part of the fix set and
# lives in the working copy; copy it so the bisect isolates the *code* hunks.
shutil.copyfile(
    os.path.join(REPO, "res", "ai.txt"),
    os.path.join(WT, "res", "ai.txt"),
)

rc, diff, _ = run(["git", "diff", "-U3", "--", TARGET_REL])
diff = norm(diff)

lines = diff.split("\n")
hunks = []
cur = None
for ln in lines:
    if ln.startswith("@@"):
        if cur is not None:
            hunks.append(cur)
        cur = [ln]
    elif cur is not None:
        cur.append(ln)
if cur is not None:
    hunks.append(cur)

header_end = next(i for i, ln in enumerate(lines) if ln.startswith("@@"))
header = lines[:header_end]
print(f"{len(hunks)} hunks", flush=True)


def build_patch(k):
    body = []
    for h in hunks[:k]:
        body.extend(h)
    return "\n".join(header + body) + "\n"


target_abs = os.path.join(WT, TARGET_REL)
try:
    for k in range(0, len(hunks) + 1):
        rc, head_src, _ = run(["git", "show", f"HEAD:{TARGET_REL}"])
        with open(target_abs, "w", encoding="utf-8", newline="") as f:
            f.write(head_src)
        if k > 0:
            pfile = os.path.join(WT, "_bisect.patch")
            with open(pfile, "w", encoding="utf-8", newline="") as f:
                f.write(build_patch(k))
            rc, out, err = run(
                ["git", "apply", "--recount", "-v", pfile], cwd=WT
            )
            if rc != 0:
                print(f"hunks 0..{k - 1:2d} -> PATCH FAILED\n{out}\n{err}")
                sys.exit(1)
        r = subprocess.run(
            [
                sys.executable, "-m", "pytest", TEST, "-q", "-x",
                "--no-header", "-p", "no:cacheprovider",
            ],
            cwd=WT,
            capture_output=True,
        )
        sout = r.stdout.decode("utf-8", errors="replace")
        tail = sout.strip().splitlines()[-1] if sout.strip() else "?"
        status = "PASS" if r.returncode == 0 else "FAIL"
        print(f"hunks 0..{k - 1:2d} -> {status}  | {tail}", flush=True)
        if status == "FAIL":
            print(f"\nCULPRIT HUNK index {k - 1}:")
            for ln in hunks[k - 1]:
                print(ln)
            break
finally:
    run(["git", "worktree", "remove", "--force", WT])
    print("worktree removed")
