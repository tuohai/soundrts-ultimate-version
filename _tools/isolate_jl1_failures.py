"""Per-test isolation of the jl1 dark-age regressions.

For each variant of worldplayercomputer.py, run the three failing tests
*individually* and report PASS/FAIL per test.  This distinguishes "the wood
cap change broke the two unit tests" from "something else broke the jl1
headless test".
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys

REPO = r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main"
WT = os.path.join(os.environ["TEMP"], "wt_iso_soundrts")
TARGET_REL = "soundrts/worldplayercomputer.py"

TESTS = [
    "soundrts/tests/test_ai_aoe2_dark_age_eco.py::test_hold_villagers_while_saving_food_for_first_age",
    "soundrts/tests/test_ai_aoe2_dark_age_eco.py::test_jl1_intermediate_builds_mill_and_clicks_feudal",
    "soundrts/tests/test_ai_aoe2_dark_age_eco.py::test_dark_age_keeps_lumberjacks_while_feudal_food_missing",
]


def run(cmd, cwd=REPO):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True)
    return r.returncode, r.stdout.decode("utf-8", errors="replace"), r.stderr.decode(
        "utf-8", errors="replace"
    )


def norm(s):
    return s.replace("\r\n", "\n")


def split_defs(lines):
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
h_map = {n: (s, e) for n, s, e in split_defs(h_lines)}
m_map = {n: (s, e) for n, s, e in split_defs(m_lines)}

target = os.path.join(WT, TARGET_REL)


def build(revert_names):
    out = list(m_lines)
    for name in revert_names:
        ms, me = m_map[name]
        hs, he = h_map[name]
        out[ms:me] = h_lines[hs:he]
    return out


def run_tests(lines, label):
    with open(target, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))
    print(f"\n{label}")
    for t in TESTS:
        r = subprocess.run(
            [sys.executable, "-m", "pytest", t, "-q", "--no-header",
             "-p", "no:cacheprovider"],
            cwd=WT, capture_output=True,
        )
        short = t.split("::")[-1]
        print(f"   {'PASS' if r.returncode == 0 else 'FAIL'}  {short}", flush=True)


try:
    run_tests(h_lines, "VARIANT: HEAD")
    run_tests(m_lines, "VARIANT: MINE (working copy)")
    run_tests(
        build(["_wood_gather_worker_cap"]),
        "VARIANT: MINE minus _wood_gather_worker_cap",
    )
    run_tests(
        build(["_wood_gather_worker_cap", "_send_workers_toward_resources"]),
        "VARIANT: MINE minus cap + send_workers",
    )
finally:
    run(["git", "worktree", "remove", "--force", WT])
    print("\nworktree removed")
