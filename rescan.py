"""Re-scan: how many comment lines still have CJK issues?"""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

import re
path = r"d:\Documents\Downloads\Compressed\soundrts-ultimate-version-main\mods\aoe2\rules.txt"
with open(path, encoding="utf-8") as f:
    text = f.read()
lines = text.split("\n")

# mojibake chars no longer in file (already fixed)
# Now check for remaining: '钧' patterns from earlier encoding, plus 3-byte GBK artifacts
# Look for 钧 (U+9255) and other artifacts

# Pattern: any sequence of 2+ rare CJK (codepoint 4E00-9FFF but not in standard CJK common set)
# Actually let me just count COMMENT LINES that contain 钧 or similar
mojibake_re = re.compile("[鈥鈫鈮鈭脳閿愮偖鏆閿]")

# Also rare: 锛 (U+951B), 宸 (U+5BB0), 灏 (U+706B)
# Standard rare 3-byte artifacts: 涔嬬伀, 鐭冲尃, 鏃ユ湰, etc.

# Let me just count comment lines with CJK and print those that look like they have junk
comment_with_cjk = []
for i, line in enumerate(lines, 1):
    if not line.lstrip().startswith(";"):
        continue
    if not any(0x4e00 <= ord(c) <= 0x9fff for c in line):
        continue
    comment_with_cjk.append((i, line))

# Among these, find those that contain CJK AFTER an English word but where the CJK is rare/garbled
# Heuristic: the CJK is garbled if any of these "rare" chars appears
rare_garbled = set("钧閿愮偖鏆閿宸涔鐭冲尃鏃ユ湰閰嬮暱楂橀亾澶╄祴鐏閿ラ棿")
# Also test: any char in CJK Extension A range U+3400-U+4DBF appearing in CJK context is suspect

import collections
# Count comment lines that have rare chars
def is_garbled(line):
    for c in line:
        if c in rare_garbled:
            return True
        # CJK Extension A in middle of CJK run is suspicious
        if 0x3400 <= ord(c) <= 0x4DBF:
            # only flag if it appears in a comment that should be standard Chinese
            return True
    return False

garbled = [(i, l) for i, l in comment_with_cjk if is_garbled(l)]
clean = [(i, l) for i, l in comment_with_cjk if not is_garbled(l)]
print(f"Total CJK comment lines: {len(comment_with_cjk)}")
print(f"Garbled: {len(garbled)}")
print(f"Clean: {len(clean)}")

# Show first 50 garbled
print("\n=== Garbled (first 50) ===")
for i, l in garbled[:50]:
    print(f"L{i}: {l[:200]!r}")
