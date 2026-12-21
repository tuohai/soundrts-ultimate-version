"""Function-level bisect of my worldplayercomputer.py change.

Starts from HEAD + my full working copy (which fails the target test) and
replaces individual *functions* with their HEAD versions, one at a time,
until the test passes.  The function whose restoration fixes the test is the
culprit.

Runs entirely in a scratch worktree; the real working copy is never touched.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys

REPO = r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main"
WT = os.path.join(os.environ["TEMP"], "wt_funcbisect_soundrts")
TARGET_REL = "soundrts/worldplayercomputer.py"
TEST = "soundrts/tests/test_ai_aoe2_dark_age_eco.py"


def run(cmd, cwd=REPO):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True)
    return r.returncode, r.stdout.decode("utf-8", errors="replace"), r.stderr.decode(
        "utf-8", errors="replace"
    )


def norm(s):
    return s.replace("\r\n", "\n")


def split_defs(lines):
    """Return list of (name, start, end) for 4-space indented defs."""
    marks = []
    for i, line in enumerate(lines):
        m = re.match(r"^    def (\w+)", line)
        if m:
            marks.append((m.group(1), i))
    out = []
    for idx, (name, start) in enumerate(marks):
        end = marks[idx + 1][1] if idx + 1 < len(marks) else len(lines)
        out.append((name, start, end))
    return out


def func_text(lines, defs, name):
    for n, s, e in defs:
        if n == name:
            return lines[s:e]
    return None


# --- worktree ---------------------------------------------------------------
if os.path.isdir(WT):
    run(["git", "worktree", "remove", "--force", WT])
shutil.rmtree(WT, ignore_errors=True)
rc, out, err = run(["git", "worktree", "add", "--detach", WT, "HEAD"])
if rc != 0:
    print(out, err)
    sys.exit(1)
for f in (
    "test_ai_aoe2_dark_age_eco.py",
    "test_ai_res_jl1_attack_timing.py",
    "test_ai_aoe2_jl3_no_wood_food_pingpong.py",
):
    src = os.path.join(REPO, "soundrts", "tests", f)
    dst = os.path.join(WT, "soundrts", "tests", f)
    if os.path.isfile(src):
        shutil.copyfile(src, dst)

rc, head_src, _ = run(["git", "show", f"HEAD:{TARGET_REL}"])
head_src = norm(head_src)
mine_src = norm(open(os.path.join(REPO, TARGET_REL), encoding="utf-8").read())

h_lines = head_src.split("\n")
m_lines = mine_src.split("\n")
h_defs = split_defs(h_lines)
m_defs = split_defs(m_lines)
h_map = {n: (s, e) for n, s, e in h_defs}
m_map = {n: (s, e) for n, s, e in m_defs}

changed = []
for name in m_map:
    if name not in h_map:
        changed.append((name, "NEW"))
        continue
    hs, he = h_map[name]
    ms, me = m_map[name]
    if h_lines[hs:he] != m_lines[ms:me]:
        changed.append((name, "CHANGED"))
print(f"{len(changed)} changed/new functions")
for n, k in changed:
    print(f"  {k:8s} {n}")

# functions that exist in mine but changed -> candidates to revert
revertible = [n for n, k in changed if k == "CHANGED" and n in h_map]


def build(lines, revert_names):
    out = list(lines)
    for name in revert_names:
        ms, me = m_map[name]
        hs, he = h_map[name]
        out[ms:me] = h_lines[hs:he]
    return out


def test(lines, label):
    p = os.path.join(WT, TARGET_REL)
    with open(p, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))
    r = subprocess.run(
        [sys.executable, "-m", "pytest", TEST, "-q", "-x", "--no-header",
         "-p", "no:cacheprovider"],
        cwd=WT, capture_output=True,
    )
    sout = r.stdout.decode("utf-8", errors="replace")
    tail = sout.strip().splitlines()[-1] if sout.strip() else "?"
    ok = r.returncode == 0
    print(f"  {label}: {'PASS' if ok else 'FAIL'} | {tail}", flush=True)
    return ok


try:
    print("\nsanity: HEAD version ->")
    test(h_lines, "HEAD")
    print("sanity: mine ->")
    base_ok = test(m_lines, "MINE")
    if base_ok:
        print("\nThe working copy passes; nothing to bisect.")
        sys.exit(0)

    # greedy: revert each changed function alone; report which flips to PASS
    print("\nreverting one function at a time:")
    culprits = []
    for name in revertible:
        if test(build(m_lines, [name]), f"revert {name}"):
            culprits.append(name)
    print(f"\nCULPRIT(S): {culprits}")
finally:
    run(["git", "worktree", "remove", "--force", WT])
    print("worktree removed")
