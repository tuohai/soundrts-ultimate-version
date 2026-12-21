"""Parallel prefix probe: test many hunk prefixes of the worldplayercomputer diff.

Each prefix gets its own scratch worktree; results are printed as a table.
Usage: python _tools/prefix_matrix.py 0 5 10 15 20 25 30 35 37
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

REPO = r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main"
WPC = "soundrts/worldplayercomputer.py"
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


DIFF = run(["git", "diff", "--", WPC])[1].replace("\r\n", "\n")
HEADER, HUNKS = split_hunks(DIFF)


def check(n):
    wt = os.path.join(os.environ["TEMP"], f"wt_pm_{n}")
    run(["git", "worktree", "remove", "--force", wt])
    shutil.rmtree(wt, ignore_errors=True)
    rc, out, err = run(["git", "worktree", "add", "--detach", wt, "HEAD"])
    if rc != 0:
        return n, None
    try:
        patch = HEADER + "".join("".join(h) for h in HUNKS[:n])
        pfile = os.path.join(wt, "_p.patch")
        with open(pfile, "w", encoding="utf-8", newline="") as f:
            f.write(patch)
        if n:
            rc, out, err = run(["git", "apply", "--recount", "-v", pfile], cwd=wt)
            if rc != 0:
                return n, "APPLY-FAIL"
        for t in TESTS:
            shutil.copyfile(os.path.join(REPO, t), os.path.join(wt, t))
        r = subprocess.run(
            [sys.executable, "-m", "pytest", *TESTS, "-q", "--no-header",
             "-p", "no:cacheprovider"],
            cwd=wt,
            capture_output=True,
        )
        sout = r.stdout.decode("utf-8", errors="replace")
        failed = {
            ln.split("::")[-1].split()[0]
            for ln in sout.splitlines()
            if ln.startswith("FAILED")
        }
        return n, failed
    finally:
        run(["git", "worktree", "remove", "--force", wt])


def main():
    ns = [int(x) for x in sys.argv[1:]] or [0, 37]
    results = {}
    with ThreadPoolExecutor(max_workers=3) as ex:
        for n, failed in ex.map(check, ns):
            results[n] = failed
    print()
    hdr = "prefix  " + "  ".join(t[:26].rjust(26) for t in TRACKED)
    print(hdr)
    for n in ns:
        failed = results[n]
        if failed is None or failed == "APPLY-FAIL":
            print(f"{n:6d}  ERROR {failed}")
            continue
        row = "  ".join(("FAIL" if t in failed else "ok").rjust(26) for t in TRACKED)
        print(f"{n:6d}  {row}")


main()
