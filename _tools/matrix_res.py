"""Matrix test: which combination of (worldplayercomputer diff, res/ai.txt fix)
passes the res jl1 tests?

HEAD alone passes.  The working copy's worldplayercomputer.py diff is 891
lines; a scratch worktree from an earlier session had a smaller (307-line)
version of the same diff *plus* the res/ai.txt fix and passed.  So the two
changes interact — this matrix isolates them.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys

REPO = r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main"
SCRATCH = r"C:\Users\Administrator\AppData\Local\Temp\srts_clean_jl1"
WT = os.path.join(os.environ["TEMP"], "wt_matrix_res")
TEST = "soundrts/tests/test_ai_res_jl1_attack_timing.py"


def run(cmd, cwd=REPO):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True)
    return (
        r.returncode,
        r.stdout.decode("utf-8", errors="replace"),
        r.stderr.decode("utf-8", errors="replace"),
    )


def fresh_worktree():
    if os.path.isdir(WT):
        run(["git", "worktree", "remove", "--force", WT])
    shutil.rmtree(WT, ignore_errors=True)
    rc, out, err = run(["git", "worktree", "add", "--detach", WT, "HEAD"])
    if rc != 0:
        print(out, err)
        sys.exit(1)


def apply_file(rel, src_path):
    dst = os.path.join(WT, rel)
    shutil.copyfile(src_path, dst)


def do_test():
    r = subprocess.run(
        [
            sys.executable, "-m", "pytest", TEST, "-q", "--no-header",
            "-p", "no:cacheprovider",
        ],
        cwd=WT,
        capture_output=True,
    )
    sout = r.stdout.decode("utf-8", errors="replace")
    fails = [
        ln.strip()
        for ln in sout.splitlines()
        if ln.startswith("FAILED")
    ]
    tail = sout.strip().splitlines()[-1] if sout.strip() else "?"
    return ("PASS" if r.returncode == 0 else "FAIL"), fails, tail


WPC = "soundrts/worldplayercomputer.py"
AITXT = "res/ai.txt"

# res/ai.txt variants
AITXT_FIXED = os.path.join(os.environ["TEMP"], "_res_ai_fixed.txt")
AITXT_HEAD = os.path.join(os.environ["TEMP"], "_res_ai_head.txt")

# Save the working copy's ai.txt, then restore HEAD's version for the matrix.
run(["git", "show", f"HEAD:{AITXT}"], cwd=REPO)
fresh_worktree()
head_txt = run(["git", "show", f"HEAD:{AITXT}"])[1]
AITXT_HEAD = os.path.join(os.environ["TEMP"], "_res_ai_head.txt")
with open(AITXT_HEAD, "w", encoding="utf-8", newline="") as f:
    f.write(head_txt)
AITXT_FIXED = os.path.join(os.environ["TEMP"], "_res_ai_fixed.txt")
shutil.copyfile(os.path.join(REPO, AITXT), AITXT_FIXED)

# worldplayercomputer.py variants
run(["git", "diff", "--", WPC])
patch_main = os.path.join(os.environ["TEMP"], "wpc_main.patch")
with open(patch_main, "w", encoding="utf-8", newline="") as f:
    f.write(run(["git", "diff", "--", WPC])[1].replace("\r\n", "\n"))

patch_scratch = os.path.join(os.environ["TEMP"], "wpc_scratch.patch")
scratch_diff = run(["git", "diff", "--", WPC], cwd=SCRATCH)[1]
with open(patch_scratch, "w", encoding="utf-8", newline="") as f:
    f.write(scratch_diff.replace("\r\n", "\n"))

try:
    cases = [
        ("HEAD code + HEAD ai.txt", None, AITXT_HEAD),
        ("HEAD code + fixed ai.txt", None, AITXT_FIXED),
        ("scratch wpc + fixed ai.txt", patch_scratch, AITXT_FIXED),
        ("main wpc + HEAD ai.txt", patch_main, AITXT_HEAD),
        ("main wpc + fixed ai.txt", patch_main, AITXT_FIXED),
    ]
    for label, patch, ai in cases:
        fresh_worktree()
        apply_file(
            "soundrts/tests/test_ai_res_jl1_attack_timing.py",
            os.path.join(REPO, "soundrts", "tests",
                         "test_ai_res_jl1_attack_timing.py"),
        )
        apply_file(AITXT, ai)
        if patch:
            pfile = os.path.join(WT, "_p.patch")
            shutil.copyfile(patch, pfile)
            rc, out, err = run(["git", "apply", "--recount", "-v", pfile], cwd=WT)
            if rc != 0:
                print(f"{label}: PATCH FAILED\n{out}\n{err}")
                continue
        status, fails, tail = do_test()
        print(f"{label:32} -> {status}  | {tail}")
        for f in fails:
            print(f"      {f}")
finally:
    run(["git", "worktree", "remove", "--force", WT])
    print("worktree removed")
