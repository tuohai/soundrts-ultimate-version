"""Prefix-scan the worldplayercomputer.py diff for the first hunk that breaks AoE2.

The working-copy diff has ~52 hunk groups.  Apply hunks[0:k] for increasing k
(binary search) and find the smallest k whose AoE2 eco tests fail.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys

REPO = r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main"
WT = os.path.join(os.environ["TEMP"], "wt_aoe2_prefix")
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


def fresh_worktree():
    run(["git", "worktree", "remove", "--force", WT])
    shutil.rmtree(WT, ignore_errors=True)
    rc, out, err = run(["git", "worktree", "add", "--detach", WT, "HEAD"])
    if rc != 0:
        print(out, err)
        sys.exit(1)


def split_hunks(diff_text):
    """Split a unified diff into per-hunk patch texts."""
    lines = diff_text.splitlines(keepends=True)
    header = []
    hunks = []
    cur = None
    for ln in lines:
        if ln.startswith("@@"):
            cur = [ln]
            hunks.append(cur)
        elif cur is None:
            header.append(ln)
        else:
            cur.append(ln)
    return "".join(header), hunks


def apply_prefix(k):
    """Write a patch with the first k hunks and apply it to the worktree."""
    header, hunks = split_hunks(HEADER + "".join("".join(h) for h in HUNKS))
    patch = header + "".join("".join(h) for h in hunks[:k])
    pfile = os.path.join(WT, "_p.patch")
    with open(pfile, "w", encoding="utf-8", newline="") as f:
        f.write(patch)
    rc, out, err = run(["git", "apply", "--recount", "-v", pfile], cwd=WT)
    return rc, out, err


def do_test():
    for t in TESTS:
        shutil.copyfile(os.path.join(REPO, t), os.path.join(WT, t))
    r = subprocess.run(
        [sys.executable, "-m", "pytest", *TESTS, "-q", "--no-header",
         "-p", "no:cacheprovider"],
        cwd=WT,
        capture_output=True,
    )
    sout = r.stdout.decode("utf-8", errors="replace")
    fails = [ln.strip() for ln in sout.splitlines() if ln.startswith("FAILED")]
    return fails


diff = run(["git", "diff", "--", WPC])[1].replace("\r\n", "\n")
HEADER, HUNKS = split_hunks(diff)
print(f"hunks: {len(HUNKS)}")

try:
    # Linear scan over the small prefix range that matters.
    for k in range(1, len(HUNKS) + 1):
        fresh_worktree()
        rc, out, err = apply_prefix(k)
        if rc != 0:
            print(f"apply({k}) failed:", out[-300:], err[-300:])
            continue
        fails = do_test()
        print(f"prefix({k}) -> {len(fails)} failed")
        if fails and k <= 6:
            for f in fails:
                print(f"      {f}")
    print("\n>>> hunks:")
    for i, h in enumerate(HUNKS):
        first = h[0].strip()
        body = "".join(h[1:])[:200]
        print(f"--- hunk {i}: {first}")
        print(body)
finally:
    run(["git", "worktree", "remove", "--force", WT])
    print("worktree removed")
