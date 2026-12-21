"""Run the AoE2 eco tests against a given hunk prefix of the worldplayercomputer diff.

Usage: python _tools/prefix_probe.py 4
Prints which of the tracked tests fail for hunks[:N].
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys

REPO = r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main"
WPC = "soundrts/worldplayercomputer.py"
WT = os.path.join(os.environ["TEMP"], "wt_aoe2_prefix_probe")
TESTS = [
    "soundrts/tests/test_ai_aoe2_dark_age_eco.py",
    "soundrts/tests/test_ai_aoe2_jl3_no_wood_food_pingpong.py",
]
TRACKED = [
    "test_jl1_intermediate_builds_mill_and_clicks_feudal",
    "test_jl1_intermediate_builds_feudal_military_buildings",
    "test_jl3_intermediate_builds_feudal_military_buildings",
    "test_dark_age_does_not_recultivate_past_barracks_wood",
    "test_jl3_intermediate_reaches_feudal_without_ping_pong",
]


def run(cmd, cwd=REPO):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True)
    return (
        r.returncode,
        r.stdout.decode("utf-8", errors="replace"),
        r.stderr.decode("utf-8", errors="replace"),
    )


def split_hunks(diff_text):
    header = []
    hunks = []
    cur = None
    for ln in diff_text.splitlines(keepends=True):
        if ln.startswith("@@"):
            cur = [ln]
            hunks.append(cur)
        elif cur is None:
            header.append(ln)
        else:
            cur.append(ln)
    return "".join(header), hunks


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    run(["git", "worktree", "remove", "--force", WT])
    shutil.rmtree(WT, ignore_errors=True)
    rc, out, err = run(["git", "worktree", "add", "--detach", WT, "HEAD"])
    if rc != 0:
        print(out, err)
        return 1
    try:
        diff = run(["git", "diff", "--", WPC])[1].replace("\r\n", "\n")
        header, hunks = split_hunks(diff)
        patch = header + "".join("".join(h) for h in hunks[:n])
        pfile = os.path.join(WT, "_p.patch")
        with open(pfile, "w", encoding="utf-8", newline="") as f:
            f.write(patch)
        if n:
            rc, out, err = run(
                ["git", "apply", "--recount", "-v", pfile], cwd=WT
            )
            if rc != 0:
                print("apply failed:", out[-2000:], err[-2000:])
                return 1
        for t in TESTS:
            shutil.copyfile(os.path.join(REPO, t), os.path.join(WT, t))
        r = subprocess.run(
            [sys.executable, "-m", "pytest", *TESTS, "-q", "--no-header",
             "-p", "no:cacheprovider"],
            cwd=WT,
            capture_output=True,
        )
        sout = r.stdout.decode("utf-8", errors="replace")
        failed = [
            ln.split("::")[-1].split()[0]
            for ln in sout.splitlines()
            if ln.startswith("FAILED")
        ]
        print(f"prefix({n}):")
        for t in TRACKED:
            print(f"  {'FAIL' if t in failed else 'ok  '} {t}")
    finally:
        run(["git", "worktree", "remove", "--force", WT])
    return 0


sys.exit(main())
