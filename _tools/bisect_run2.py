"""Bisect driver v2: revert each diff hunk of worldplayercomputer.py one at a
time in the scratch worktree using `git apply -R`, then measure jl1 click times.

The scratch worktree must already contain the modified files.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRATCH = Path(r"C:\Users\Administrator\AppData\Local\Temp\srts_clean_jl1")
TARGET_REL = "soundrts/worldplayercomputer.py"
TARGET = ROOT / TARGET_REL
SCRATCH_TARGET = SCRATCH / TARGET_REL
PATCH_DIR = SCRATCH / "_bisect_patches"


def diff_bytes():
    r = subprocess.run(
        ["git", "diff", "-U3", "--", TARGET_REL],
        cwd=ROOT, capture_output=True, check=True,
    )
    return r.stdout


def split_hunks(data: bytes):
    lines = data.splitlines(keepends=True)
    header = []
    hunks = []
    cur = None
    for ln in lines:
        if ln.startswith(b"@@"):
            if cur is not None:
                hunks.append(cur)
            cur = [ln]
        elif cur is not None:
            cur.append(ln)
        else:
            header.append(ln)
    if cur is not None:
        hunks.append(cur)
    return header, hunks


def run_probe():
    r = subprocess.run(
        ["python", "_tools/probe_jl1_click_time.py"],
        cwd=SCRATCH, capture_output=True,
    )
    out = r.stdout.decode("utf-8", errors="replace")
    clicks = []
    for line in out.splitlines():
        if "CLICK at" in line:
            clicks.append(line.split("### ")[-1].strip())
    return " | ".join(clicks)


def main():
    original = TARGET.read_bytes()
    header, hunks = split_hunks(diff_bytes())
    PATCH_DIR.mkdir(exist_ok=True)
    print(f"{len(hunks)} hunks")

    for idx, h in enumerate(hunks):
        # Build a patch that contains only this hunk (with the file header).
        patch = b"".join(header) + b"".join(h)
        pfile = PATCH_DIR / f"h{idx}.patch"
        pfile.write_bytes(patch)
        # Reset scratch file to the modified version.
        SCRATCH_TARGET.write_bytes(original)
        r = subprocess.run(
            ["git", "apply", "-R", "--whitespace=nowarn", str(pfile)],
            cwd=SCRATCH, capture_output=True,
        )
        if r.returncode != 0:
            print(f"[{idx:2d}] PATCH-FAIL {h[0].decode('utf-8','replace').strip()[:55]}")
            print("      " + r.stderr.decode("utf-8", "replace").strip()[:200])
            continue
        clicks = run_probe()
        print(f"[{idx:2d}] {h[0].decode('utf-8','replace').strip()[:55]:55s} {clicks}")
        SCRATCH_TARGET.write_bytes(original)

    SCRATCH_TARGET.write_bytes(original)


if __name__ == "__main__":
    main()
