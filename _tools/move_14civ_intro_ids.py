# -*- coding: utf-8 -*-
"""Move the 14 DLC civ intro blocks from 8600-8613 to 8570-8583.

The 8600+ range belongs to the William Wallace campaign, so while that
campaign was active the civ intro overrode its title.  This rewrites the
head line id of every intro block in every locale's tts.txt; the indented
continuation lines are kept verbatim.

Idempotent: re-running finds nothing left at the old ids.

    python _tools/move_14civ_intro_ids.py
"""
import io
import sys

sys.stdout.reconfigure(encoding="utf-8")

OLD_TO_NEW = {8600 + i: 8570 + i for i in range(14)}
LOCALES = ["ui", "ui-zh", "ui-be", "ui-cs", "ui-de", "ui-es", "ui-fr",
           "ui-it", "ui-pl", "ui-pt-BR", "ui-ru", "ui-sk", "ui-vi"]


def rewrite(path):
    lines = io.open(path, encoding="utf-8").read().split("\n")
    # collect each old block: head line + following indented lines
    blocks = []
    i = 0
    while i < len(lines):
        parts = lines[i].split(" ", 1)
        if parts[0].isdigit() and int(parts[0]) in OLD_TO_NEW:
            head = int(parts[0])
            rest = parts[1] if len(parts) > 1 else ""
            cont = []
            j = i + 1
            while j < len(lines) and lines[j][:1] in " \t" and lines[j].strip():
                cont.append(lines[j])
                j += 1
            blocks.append((head, rest, cont, i, j))
            i = j
        else:
            i += 1
    if not blocks:
        return 0
    # remove old blocks (from the bottom so indices stay valid)
    for head, rest, cont, start, end in reversed(blocks):
        del lines[start:end]
    # insert new blocks after the last existing intro block (highest id
    # among the 8520..8567 family), keeping numeric order
    insert_at = None
    for idx, raw in enumerate(lines):
        head = raw.split(" ", 1)[0]
        if head.isdigit() and 8520 <= int(head) <= 8567:
            insert_at = idx + 1
    if insert_at is None:
        raise SystemExit("%s: no 8520-8567 intro block to anchor on" % path)
    new_lines = []
    for head, rest, cont, _s, _e in sorted(blocks):
        new_lines.append("%d %s" % (OLD_TO_NEW[head], rest))
        new_lines.extend(cont)
    lines[insert_at:insert_at] = new_lines
    _write(path, "\n".join(lines))
    return len(blocks)


def _write(path, src):
    """Write with a short retry: on Windows a TTS/indexer can hold the file."""
    import time
    for attempt in range(5):
        try:
            io.open(path, "w", encoding="utf-8", newline="\n").write(src)
            return
        except OSError:
            if attempt == 4:
                raise
            time.sleep(0.5)


def main():
    total = 0
    for loc in LOCALES:
        path = "mods/aoe2/%s/tts.txt" % loc
        n = rewrite(path)
        total += n
        print("%-10s %d blocks moved" % (loc, n))
    print("total:", total)


if __name__ == "__main__":
    main()
