"""Find the second, independent cause of the jl1 headless regression.

Strategy: start from MINE minus ``_wood_gather_worker_cap`` (the jl1 test still
fails there).  Then revert one additional function at a time and see which
reversal makes the jl1 headless test pass.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys

REPO = r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main"
WT = os.path.join(os.environ["TEMP"], "wt_iso2_soundrts")
TARGET_REL = "soundrts/worldplayercomputer.py"
JL1_TEST = (
    "soundrts/tests/test_ai_aoe2_dark_age_eco.py::"
    "test_jl1_intermediate_builds_mill_and_clicks_feudal"
)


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

changed = [
    n
    for n, (s, e) in m_map.items()
    if n in h_map and h_lines[h_map[n][0]:h_map[n][1]] != m_lines[s:e]
]
print(f"{len(changed)} changed functions")

target = os.path.join(WT, TARGET_REL)


def build(revert_names):
    out = list(m_lines)
    for name in revert_names:
        ms, me = m_map[name]
        hs, he = h_map[name]
        out[ms:me] = h_lines[hs:he]
    return out


def jl1_ok(lines):
    with open(target, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))
    r = subprocess.run(
        [sys.executable, "-m", "pytest", JL1_TEST, "-q", "--no-header",
         "-p", "no:cacheprovider"],
        cwd=WT, capture_output=True,
    )
    return r.returncode == 0


try:
    base = build(["_wood_gather_worker_cap"])
    print("base (MINE minus cap):", "PASS" if jl1_ok(base) else "FAIL", flush=True)
    hits = []
    for name in changed:
        if name == "_wood_gather_worker_cap":
            continue
        ok = jl1_ok(build(["_wood_gather_worker_cap", name]))
        print(f"  revert cap+{name}: {'PASS' if ok else 'FAIL'}", flush=True)
        if ok:
            hits.append(name)
    print(f"\nSECOND CULPRIT(S): {hits}")
finally:
    run(["git", "worktree", "remove", "--force", WT])
    print("worktree removed")
