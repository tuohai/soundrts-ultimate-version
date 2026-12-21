# -*- coding: utf-8 -*-
"""Bisect: which of my worldplayercomputer.py hunks breaks the res beginner AI?

Applies the working-tree hunks one at a time onto HEAD and runs the failing
test after each one.  The last hunk that keeps the test green is safe; the
first hunk that turns it red is the culprit.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile

REPO = r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main"
TARGET = os.path.join(REPO, "soundrts", "worldplayercomputer.py")
TEST = "soundrts/tests/test_ai_res_jl1_barracks.py::test_res_jl1_beginner_reaches_feudal_or_barracks"

head_src = subprocess.run(
    ["git", "show", "HEAD:soundrts/worldplayercomputer.py"],
    cwd=REPO,
    capture_output=True,
).stdout.decode("utf-8")
mine_src = open(TARGET, encoding="utf-8").read()


def norm(s):
    return s.replace("\r\n", "\n")


head_src = norm(head_src)
mine_src = norm(mine_src)


def split_functions(src):
    """Return [(name, start_line_index)] for top-level-ish defs (4-space indent)."""
    lines = src.split("\n")
    marks = []
    for i, line in enumerate(lines):
        m = re.match(r"^    def (\w+)", line)
        if m:
            marks.append((m.group(1), i))
    return lines, marks


def function_text(lines, marks, name):
    for idx, (n, start) in enumerate(marks):
        if n != name:
            continue
        end = marks[idx + 1][1] if idx + 1 < len(marks) else len(lines)
        return "\n".join(lines[start:end])
    return None


h_lines, h_marks = split_functions(head_src)
m_lines, m_marks = split_functions(mine_src)

h_names = {n for n, _ in h_marks}
m_names = {n for n, _ in m_marks}

changed = []
for name in sorted(m_names & h_names):
    ht = function_text(h_lines, h_marks, name)
    mt = function_text(m_lines, m_marks, name)
    if ht != mt:
        changed.append(name)

new_funcs = sorted(m_names - h_names)
print(f"changed functions ({len(changed)}): {changed}")
print(f"new functions ({len(new_funcs)}): {new_funcs}")
