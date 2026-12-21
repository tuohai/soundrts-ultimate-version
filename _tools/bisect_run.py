"""Bisect driver: revert each diff hunk of worldplayercomputer.py one at a
time in the scratch worktree and measure the jl1 feudal-click times.

The scratch worktree must already contain the modified files.
"""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRATCH = Path(r"C:\Users\Administrator\AppData\Local\Temp\srts_clean_jl1")
TARGET_REL = "soundrts/worldplayercomputer.py"
TARGET = ROOT / TARGET_REL
SCRATCH_TARGET = SCRATCH / TARGET_REL

sys.path.insert(0, str(ROOT / "_tools"))
import bisect_hunks  # noqa: E402

BACKUP = SCRATCH_TARGET.with_suffix(".py.bak")


def run_probe():
    r = subprocess.run(
        ["python", "_tools/probe_jl1_click_time.py"],
        cwd=SCRATCH, capture_output=True,
    )
    out = r.stdout.decode("utf-8", errors="replace")
    clicks = []
    for line in out.splitlines():
        if "CLICK at" in line:
            clicks.append(line.strip())
    return clicks


def main():
    original = TARGET.read_text(encoding="utf-8")
    SCRATCH_TARGET.write_text(original, encoding="utf-8")
    BACKUP.write_text(original, encoding="utf-8")

    text = bisect_hunks.diff_text()
    hunks = bisect_hunks.split_hunks(text)
    print(f"{len(hunks)} hunks")

    results = []
    for idx in range(len(hunks)):
        lines = original.splitlines(keepends=True)
        try:
            new = bisect_hunks.revert_hunk(lines, hunks[idx])
        except SystemExit as e:
            print(f"[{idx}] SKIP {e}")
            continue
        SCRATCH_TARGET.write_text("".join(new), encoding="utf-8")
        clicks = run_probe()
        summary = " | ".join(c.split("### ")[-1] for c in clicks)
        print(f"[{idx:2d}] {bisect_hunks.hunk_header(hunks[idx])[:60]:60s} {summary}")
        results.append((idx, summary))
        SCRATCH_TARGET.write_text(original, encoding="utf-8")

    BACKUP.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
