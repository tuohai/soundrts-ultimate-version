# -*- coding: utf-8 -*-
"""Analyse every replay file in the tree, with the *correct* header length.

The header length depends on the game type:

* ``multiplayer`` / ``training``: 10 header lines
* ``mission``: 12 header lines (campaign name + chapter number)

The seed line is the last header line, and it is the one that carries the
enemy difficulty percentages in the coop campaigns.  Getting this wrong
makes the seed line look like a replay record, which is exactly the kind
of false positive that hides the real problem.
"""
from __future__ import annotations

import os
import re
import sys
from collections import Counter

ROOT = "user/replays"
RECORD_RE = re.compile(r"^(\d+)\s+(\d+)\s+(.*)$")
ORDER_KEYWORDS = (
    "control",
    "order",
    "quit",
    "say",
    "flare",
    "speed",
    "set_formation",
    "stop",
)


def header_length(lines):
    """How many lines the header occupies."""
    if not lines:
        return 0
    kind = lines[0].strip()
    if kind == "mission":
        return 12
    return 10


def analyse(path):
    with open(path, "rb") as f:
        raw = f.read()
    text = raw.decode("utf-8", "replace")
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    n = header_length(lines)
    header = lines[:n]
    body = lines[n:]
    records = []
    continuation = 0
    for line in body:
        m = RECORD_RE.match(line)
        if m:
            records.append((int(m.group(1)), int(m.group(2)), m.group(3)))
        elif line.strip():
            continuation += 1
    times = [r[0] for r in records]
    mono = all(times[i] <= times[i + 1] for i in range(len(times) - 1))
    mult300 = all(t % 300 == 0 for t in times)
    return {
        "kind": header[0].strip() if header else "",
        "records": len(records),
        "continuation": continuation,
        "monotonic": mono,
        "mult300": mult300,
        "times": times,
    }


def main():
    stats = Counter()
    bad = []
    total = 0
    for dirpath, _dirs, files in os.walk(ROOT):
        for name in sorted(files):
            if not name.endswith(".txt"):
                continue
            path = os.path.join(dirpath, name)
            try:
                info = analyse(path)
            except Exception as exc:
                print("ERROR %s: %s" % (path, exc))
                continue
            total += 1
            stats["files"] += 1
            if info["records"] == 0:
                stats["no_records"] += 1
                continue
            stats["with_records"] += 1
            if not info["monotonic"]:
                stats["not_monotonic"] += 1
                bad.append((path, "not_monotonic", info))
            if not info["mult300"]:
                stats["not_mult300"] += 1
                bad.append((path, "not_mult300", info))
            if info["continuation"]:
                stats["has_continuation"] += 1
                bad.append((path, "has_continuation", info))

    print("replay files scanned: %d" % total)
    for k, v in stats.most_common():
        print("  %-20s %d" % (k, v))
    print()
    for path, why, info in bad:
        print("  %-58s %-18s records=%d cont=%d mono=%s m300=%s"
              % (path, why, info["records"], info["continuation"],
                 info["monotonic"], info["mult300"]))
        print("      times: %s" % info["times"][:12])


if __name__ == "__main__":
    main()
