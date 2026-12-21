"""Binary-search the worldplayercomputer.py diff for the hunk that breaks AoE2.

Applies hunks[0:k] for increasing k in a scratch worktree and runs the
AoE2 dark-age eco tests, so the offending hunk can be identified exactly.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys

REPO = r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main"
WT = os.path.join(os.environ["TEMP"], "wt_aoe2_bisect2")
WPC = "soundrts/worldplayercomputer.py"
TESTS = [
    "soundrts/tests/test_ai_aoe2_dark_age_eco.py",
    "soundrts/tests/test_ai_aoe2_jl3_no_wood_food_pingpong.py",
]
# The tests that must stay green:
GREEN = [
    "soundrts/tests/test_ai_aoe2_dark_age_eco.py::test_jl1_intermediate_builds_mill_and_clicks_feudal",
    "soundrts/tests/test_ai_aoe2_dark_age_eco.py::test_jl1_intermediate_builds_feudal_military_buildings",
    "soundrts/tests/test_ai_aoe2_dark_age_eco.py::test_jl3_intermediate_builds_feudal_military_buildings",
    "soundrts/tests/test_ai_aoe2_dark_age_eco.py::test_dark_age_does_not_recultivate_past_barracks_wood",
]
RED = [
    "soundrts/tests/test_ai_aoe2_jl3_no_wood_food_pingpong.py::test_dark_age_food_request_keeps_lumberjack_cap_respected",
    "soundrts/tests/test_ai_aoe2_jl3_no_wood_food_pingpong.py::test_dark_age_wood_and_food_requests_do_not_ping_pong",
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
    header, hs = split_hunks(HEADER + "".join("".join(h) for h in hunks))
    patch = header + "".join("".join(h) for h in hs[:k])
    pfile = os.path.join(WT, "_p.patch")
    with open(pfile, "w", encoding="utf-8", newline="") as f:
        f.write(patch)
    rc, out, err = run(["git", "apply", "--recount", "-v", pfile], cwd=WT)
    return rc, out, err


def do_test():
    for t in TESTS:
        shutil.copyfile(os.path.join(REPO, t), os.path.join(WT, t))
    r = subprocess.run(
        [sys.executable, "-m", "pytest", *GREEN, *RED, "-q", "--no-header",
         "-p", "no:cacheprovider"],
        cwd=WT,
        capture_output=True,
    )
    sout = r.stdout.decode("utf-8", errors="replace")
    fails = {ln.split("::")[-1].split()[0] for ln in sout.splitlines() if ln.startswith("FAILED")}
    return fails


diff = run(["git", "diff", "--", WPC])[1].replace("\r\n", "\n")
HEADER, hunks = split_hunks(diff)
N = len(hunks)
print(f"hunks: {N}")


def check(k):
    fresh_worktree()
    rc, out, err = apply_prefix(k)
    if rc != 0:
        print(f"apply({k}) failed:", out[-400:], err[-400:])
        return None
    fails = do_test()
    broken = [t for t in GREEN if t.split("::")[-1] in fails]
    fixed = [t for t in RED if t.split("::")[-1] in fails]
    print(f"prefix({k}): broken={len(broken)} still_red={len(fixed)}")
    return broken, fixed


try:
    base = check(0)
    full = check(N)
    if full is None:
        sys.exit("could not apply the full diff")
    if not full[0]:
        print("the full diff does not break the green tests")
        sys.exit(0)
    lo, hi = 0, N
    while hi - lo > 1:
        mid = (lo + hi) // 2
        r = check(mid)
        if r is None:
            break
        broken, _ = r
        if broken:
            hi = mid
        else:
            lo = mid
    print(f"\n>>> first breaking hunk index: {hi} (1-based {hi})")
    print("".join(hunks[hi - 1]))
    print("\n>>> previous hunk:")
    print("".join(hunks[hi - 2]) if hi >= 2 else "")
finally:
    run(["git", "worktree", "remove", "--force", WT])
    print("worktree removed")
