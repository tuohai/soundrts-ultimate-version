# -*- coding: utf-8 -*-
"""Repair the 8567 block that move_14civ_intro_ids.py split.

The migration inserted the new 8570-8583 blocks right after the *head*
line of 8567, so 8567's continuation lines ended up appended to the end
of the 8583 block.  The original continuation lines are read from git
HEAD, removed from the tail of the 8583 block, and put back under 8567.

Idempotent: a file whose 8567 head is already followed by an indented
line is left alone.

    python _tools/repair_8567_block.py
"""
import io
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")

LOCALES = ["ui", "ui-zh", "ui-be", "ui-cs", "ui-de", "ui-es", "ui-fr",
           "ui-it", "ui-pl", "ui-pt-BR", "ui-ru", "ui-sk", "ui-vi"]


def _is_cont(line):
    return line[:1] in " \t" and line.strip()


def _write(path, src):
    import time
    for attempt in range(5):
        try:
            io.open(path, "w", encoding="utf-8", newline="\n").write(src)
            return
        except OSError:
            if attempt == 4:
                raise
            time.sleep(0.5)


def original_8567_cont(path):
    """The continuation lines of 8567 as committed in HEAD."""
    src = subprocess.run(
        ["git", "show", "HEAD:" + path],
        capture_output=True, check=True,
    ).stdout.decode("utf-8")
    lines = src.split("\n")
    for i, l in enumerate(lines):
        if l.startswith("8567 "):
            cont = []
            j = i + 1
            while j < len(lines) and _is_cont(lines[j]):
                cont.append(lines[j])
                j += 1
            return cont
    return []


def repair(path):
    cont = original_8567_cont(path)
    if not cont:
        return 0
    lines = io.open(path, encoding="utf-8").read().split("\n")
    head = next(i for i, l in enumerate(lines) if l.startswith("8567 "))
    if head + 1 < len(lines) and _is_cont(lines[head + 1]):
        return 0  # already intact

    # Drop the orphaned run from the tail of the 8583 block: those exact
    # lines appear once, in order, after the 8583 head.
    base = next(i for i, l in enumerate(lines) if l.startswith("8583 "))
    tail = lines[base:]
    idx = 0
    removed = 0
    out = []
    k = 0
    while k < len(tail):
        if idx < len(cont) and tail[k] == cont[idx]:
            idx += 1
            removed += 1
        else:
            out.append(tail[k])
        k += 1
    if removed != len(cont):
        raise SystemExit("%s: only %d/%d orphan lines found" % (path, removed, len(cont)))
    lines[base:] = out
    lines[head + 1:head + 1] = cont
    _write(path, "\n".join(lines))
    return removed


def main():
    for loc in LOCALES:
        n = repair("mods/aoe2/%s/tts.txt" % loc)
        print("%-10s %d lines restored" % (loc, n))


if __name__ == "__main__":
    main()
