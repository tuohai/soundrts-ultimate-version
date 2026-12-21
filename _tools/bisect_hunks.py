"""Bisect helper: revert individual diff hunks of worldplayercomputer.py.

Usage:
    python _tools/bisect_hunks.py list
    python _tools/bisect_hunks.py revert <index> <outfile>

Reverting means: take the current (modified) file and replace the hunk's
"+" lines with the corresponding "-" lines from the unified diff.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "soundrts" / "worldplayercomputer.py"


def diff_text():
    r = subprocess.run(
        ["git", "diff", "-U3", "--", str(TARGET)],
        cwd=ROOT, capture_output=True, check=True,
    )
    return r.stdout.decode("utf-8", errors="replace")


def split_hunks(text):
    lines = text.splitlines(keepends=True)
    hunks = []
    cur = None
    for ln in lines:
        if ln.startswith("@@"):
            if cur is not None:
                hunks.append(cur)
            cur = [ln]
        elif cur is not None:
            cur.append(ln)
    if cur is not None:
        hunks.append(cur)
    return hunks


def hunk_header(h):
    return h[0].strip()


def revert_hunk(lines, h):
    """Return new file lines with hunk h reverted to its '-' side."""
    old_count, new_start = parse_header(h[0])
    # Locate hunk body in file by matching context lines.
    body = h[1:]
    # Find the position: use the '-'/' ' lines as the "before" content.
    before = [ln[1:] for ln in body if ln[:1] in (" ", "-")]
    after = [ln[1:] for ln in body if ln[:1] in (" ", "+")]

    # CRLF normalisation: git emits LF, the worktree file may use CRLF.
    def norm(seq):
        return [x.replace("\r\n", "\n") for x in seq]

    nlines = norm(lines)
    before_n = norm(before)
    after_n = norm(after)

    # Find `before` sequence in lines (search from a hint).
    hint = new_start - 1
    for pos in range(max(0, hint - 200), min(len(nlines), hint + 200)):
        if nlines[pos:pos + len(before_n)] == before_n:
            return lines[:pos] + after + lines[pos + len(before):]
    # Fallback: global search.
    for pos in range(len(nlines)):
        if nlines[pos:pos + len(before_n)] == before_n:
            return lines[:pos] + after + lines[pos + len(before):]
    raise SystemExit("hunk not found in file")


def parse_header(header):
    m = re.match(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", header)
    old_start = int(m.group(1))
    old_count = int(m.group(2)) if m.group(2) else 1
    new_start = int(m.group(3))
    return old_count, new_start


def main():
    cmd = sys.argv[1]
    text = diff_text()
    hunks = split_hunks(text)
    if cmd == "list":
        for i, h in enumerate(hunks):
            adds = sum(1 for x in h[1:] if x.startswith("+"))
            dels = sum(1 for x in h[1:] if x.startswith("-"))
            print(f"[{i:2d}] +{adds}/-{dels}  {hunk_header(h)}")
        return
    idx = int(sys.argv[2])
    out = Path(sys.argv[3])
    lines = TARGET.read_text(encoding="utf-8").splitlines(keepends=True)
    new = revert_hunk(lines, hunks[idx])
    out.write_text("".join(new), encoding="utf-8")
    print(f"reverted hunk {idx}: {hunk_header(hunks[idx])}")


if __name__ == "__main__":
    main()
