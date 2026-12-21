# -*- coding: utf-8 -*-
"""Apply worldplayercomputer.py hunks cumulatively; probe farm count + test flake."""
import difflib
import os
import re
import subprocess
import sys

ROOT = r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main"
WT = os.path.join(os.environ["TEMP"], "sr_head_check")
REL = "soundrts/worldplayercomputer.py"
TEST = "soundrts/tests/test_ai_aoe2_dark_age_eco.py::test_jl1_intermediate_builds_mill_and_clicks_feudal"
PROBE = os.path.join(WT, "_tools", "probe_jl1_gates2.py")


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


def hunks_of(old, new):
    old_lines = old.splitlines(keepends=True)
    new_lines = new.splitlines(keepends=True)
    sm = difflib.SequenceMatcher(None, old_lines, new_lines, autojunk=False)
    out = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        out.append(("".join(old_lines[i1:i2]), "".join(new_lines[j1:j2])))
    return out


def test(n=3):
    res = []
    for _ in range(n):
        r = sh([sys.executable, "-m", "pytest", TEST, "-q", "--no-header"])
        res.append("P" if r.returncode == 0 else "F")
    return "".join(res)


def probe():
    r = sh([sys.executable, PROBE])
    out = r.stdout + r.stderr
    # last reported farm count per ai
    farms = {}
    for line in out.splitlines():
        m = re.search(r"t=\s*([\d.]+)s ai(\d+).*farms=(\d+)", line)
        if m:
            t = float(m.group(1))
            farms.setdefault(m.group(2), []).append((t, int(m.group(3))))
    summary = []
    for ai, seq in sorted(farms.items()):
        last = seq[-1] if seq else (0, 0)
        peak = max((f for _t, f in seq), default=0)
        summary.append(f"ai{ai}:peak={peak},last={last[1]}@{last[0]}s")
    return " ".join(summary)


def main():
    old = head_text()
    new = cur_text()
    hs = hunks_of(old, new)
    print(f"{len(hs)} hunks", flush=True)

    cur = old
    print("baseline:", test(3), probe(), flush=True)
    for idx, (oh, nh) in enumerate(hs):
        assert oh in cur, f"hunk {idx} old text missing"
        cur = cur.replace(oh, nh, 1)
        write(cur)
        print(f"hunk {idx}:", test(3), probe(), flush=True)

    write(old)
    print("restored HEAD", flush=True)


if __name__ == "__main__":
    main()
