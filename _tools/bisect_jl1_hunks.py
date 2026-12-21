# -*- coding: utf-8 -*-
"""Bisect which hunk of worldplayercomputer.py makes the jl1 test flaky."""
import os
import shutil
import subprocess
import sys

ROOT = r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main"
WT = os.path.join(os.environ["TEMP"], "sr_head_check")
REL = "soundrts/worldplayercomputer.py"
TEST = "soundrts/tests/test_ai_aoe2_dark_age_eco.py::test_jl1_intermediate_builds_mill_and_clicks_feudal"


def sh(args, cwd=WT):
    return subprocess.run(
        args, capture_output=True, encoding="utf-8", errors="replace", cwd=cwd
    )


def head_text():
    return sh(["git", "show", "HEAD:" + REL]).stdout


def cur_text():
    return open(os.path.join(ROOT, REL), encoding="utf-8").read()


def write(text):
    open(os.path.join(WT, REL), "w", encoding="utf-8", newline="").write(text)


def test(n=4):
    res = []
    for _ in range(n):
        r = sh([sys.executable, "-m", "pytest", TEST, "-q", "--no-header"])
        res.append("P" if r.returncode == 0 else "F")
    return "".join(res)


def split_hunks(old, new):
    """Return list of (old_text, new_text) applying hunks one at a time."""
    import difflib

    old_lines = old.splitlines(keepends=True)
    new_lines = new.splitlines(keepends=True)
    sm = difflib.SequenceMatcher(None, old_lines, new_lines, autojunk=False)
    ops = [op for op in sm.get_opcodes() if op[0] != "equal"]
    hunks = []
    for tag, i1, i2, j1, j2 in ops:
        hunks.append(
            ("".join(old_lines[i1:i2]), "".join(new_lines[j1:j2]), i1, i2, j1, j2)
        )
    return old_lines, new_lines, hunks


def main():
    old = head_text()
    new = cur_text()
    old_lines, new_lines, hunks = split_hunks(old, new)
    print(f"{len(hunks)} hunks", flush=True)

    # Apply hunks cumulatively; find the first that makes the test fail.
    base_lines = list(old_lines)
    for idx, (old_h, new_h, i1, i2, j1, j2) in enumerate(hunks):
        # Apply this hunk to the current text (positions may have shifted).
        cur = "".join(base_lines)
        assert old_h in cur, f"hunk {idx} old text not found"
        cur = cur.replace(old_h, new_h, 1)
        write(cur)
        base_lines = cur.splitlines(keepends=True)
        outcome = test(4)
        print(f"hunk {idx}: {outcome}", flush=True)
        if "F" in outcome:
            print("FIRST BAD HUNK:", flush=True)
            print(old_h[:2000], flush=True)
            print("--- becomes ---", flush=True)
            print(new_h[:2000], flush=True)
            # keep the file in the failing state for further inspection
            break

    # restore HEAD state in the worktree
    write(old)


if __name__ == "__main__":
    main()
