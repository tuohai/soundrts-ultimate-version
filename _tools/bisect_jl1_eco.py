"""Incremental hunk bisect: apply my worldplayercomputer.py hunks onto HEAD
one at a time and run the failing test after each step.

The first hunk that turns the test red is the culprit.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys

REPO = r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main"
TARGET_REL = "soundrts/worldplayercomputer.py"
TEST = "soundrts/tests/test_ai_aoe2_dark_age_eco.py"


def norm(s):
    return s.replace("\r\n", "\n")


def run(cmd, cwd=REPO):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True)
    return r.returncode, r.stdout.decode("utf-8", errors="replace"), r.stderr.decode(
        "utf-8", errors="replace"
    )


head_src = norm(run(["git", "show", f"HEAD:{TARGET_REL}"])[1])
mine_src = norm(open(os.path.join(REPO, TARGET_REL), encoding="utf-8").read())

diff = norm(
    run(["git", "diff", "-U3", "--", TARGET_REL])[1]
)


def split_hunks(text):
    lines = text.split("\n")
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
    return hunks


def apply_hunks(base_lines, hunks, upto):
    """Apply hunks[0:upto] onto base_lines (list of lines, no newline sep)."""
    out = list(base_lines)
    offset = 0
    for h in hunks[:upto]:
        body = h[1:]
        before = [ln[1:] for ln in body if ln[:1] in (" ", "-")]
        after = [ln[1:] for ln in body if ln[:1] in (" ", "+")]
        pos = None
        for p in range(max(0, offset - 400), min(len(out), offset + 400)):
            if out[p:p + len(before)] == before:
                pos = p
                break
        if pos is None:
            for p in range(len(out)):
                if out[p:p + len(before)] == before:
                    pos = p
                    break
        if pos is None:
            raise SystemExit("hunk not found")
        out[pos:pos + len(before)] = after
        offset = pos + len(after)
    return out


hunks = split_hunks(diff)
base_lines = head_src.split("\n")

# sanity: applying all hunks must reproduce mine_src
full = apply_hunks(base_lines, hunks, len(hunks))
if "\n".join(full) != mine_src:
    print("WARNING: full application != working copy")
    # find first difference
    a = "\n".join(full).split("\n")
    b = mine_src.split("\n")
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            print(f"  first diff at line {i+1}:")
            print(f"    reconstructed: {x!r}")
            print(f"    working copy : {y!r}")
            break
    sys.exit(1)
print(f"OK: {len(hunks)} hunks reproduce the working copy exactly")

target_file = os.path.join(REPO, TARGET_REL)
backup = target_file + ".bisectbak"
shutil.copyfile(target_file, backup)

try:
    for k in range(0, len(hunks) + 1):
        lines = apply_hunks(base_lines, hunks, k)
        with open(target_file, "w", encoding="utf-8", newline="") as f:
            f.write("\n".join(lines))
        r = run([sys.executable, "-m", "pytest", TEST, "-q", "-x", "--no-header", "-p", "no:cacheprovider"])
        tail = r[1].strip().splitlines()[-1] if r[1].strip() else "?"
        status = "PASS" if r[0] == 0 else "FAIL"
        print(f"hunks 0..{k-1:2d} -> {status}  | {tail}")
        if status == "FAIL":
            print(f"\nCULPRIT HUNK: {k - 1}")
            print(hunks[k - 1][0])
            for ln in hunks[k - 1][1:]:
                print(ln)
            break
finally:
    shutil.move(backup, target_file)
    print("restored working copy")
