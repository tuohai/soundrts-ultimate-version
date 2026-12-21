# -*- coding: utf-8 -*-
"""Set worktree to HEAD + only the explorer hunk, then probe jl1."""
import difflib
import os
import subprocess
import sys

ROOT = r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main"
WT = os.path.join(os.environ["TEMP"], "sr_head_check")
REL = "soundrts/worldplayercomputer.py"


def sh(args, cwd=WT):
    return subprocess.run(
        args, capture_output=True, encoding="utf-8", errors="replace", cwd=cwd
    )


old = sh(["git", "show", "HEAD:" + REL]).stdout
new = open(os.path.join(ROOT, REL), encoding="utf-8").read()

old_lines = old.splitlines(keepends=True)
new_lines = new.splitlines(keepends=True)
sm = difflib.SequenceMatcher(None, old_lines, new_lines, autojunk=False)
ops = [op for op in sm.get_opcodes() if op[0] != "equal"]
oh = "".join(old_lines[ops[0][1]:ops[0][2]])
nh = "".join(new_lines[ops[0][3]:ops[0][4]])
print("HUNK0 OLD:", repr(oh))
print("HUNK0 NEW:", repr(nh))

text = old.replace(oh, nh, 1)
open(os.path.join(WT, REL), "w", encoding="utf-8", newline="").write(text)

# copy probes
os.makedirs(os.path.join(WT, "_tools"), exist_ok=True)
for name in ("probe_jl1_gates2.py", "probe_jl1_explorer.py"):
    src = os.path.join(ROOT, "_tools", name)
    if os.path.isfile(src):
        open(os.path.join(WT, "_tools", name), "w", encoding="utf-8").write(
            open(src, encoding="utf-8").read()
        )

r = sh([sys.executable, os.path.join(WT, "_tools", "probe_jl1_explorer.py")])
out = [l for l in (r.stdout + r.stderr).splitlines() if "DEBUG" not in l and "INFO" not in l]
print("--- explorer probe (HEAD + hunk0) ---")
print("\n".join(out[-30:]))
