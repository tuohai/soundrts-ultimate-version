"""Get actual mojibake chars in file with codepoints."""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

path = r"d:\Documents\Downloads\Compressed\soundrts-ultimate-version-main\mods\aoe2\rules.txt"
with open(path, encoding="utf-8") as f:
    text = f.read()

import collections
counts = collections.Counter()
for c in text:
    counts[c] += 1

# Find chars in specific set
mojibake_specific = "鈥鈫鈮鈭脳閿愮偖鏆閿"
print("Specific mojibake chars:")
for c in mojibake_specific:
    print(f"  {c!r} U+{ord(c):04X}: {counts[c]}")

# Find any non-ASCII, non-CJK chars
print("\nNon-ASCII, non-CJK, non-Latin-ext chars:")
typical = set(" \t\n\r()[]{}<>.,;:/\\-+=*&^%$#@!?~`'\"_|")
mojibake_chars_found = set()
for c in text:
    if ord(c) > 0x7f and c not in typical:
        if not (0x4e00 <= ord(c) <= 0x9fff):  # not basic CJK
            if not (0x3000 <= ord(c) <= 0x303f):  # not CJK punct
                if not (0xff00 <= ord(c) <= 0xffef):  # not fullwidth
                    if not (0x00c0 <= ord(c) <= 0x024f):  # not Latin ext
                        mojibake_chars_found.add(c)

for c in sorted(mojibake_chars_found, key=ord):
    print(f"  {c!r} U+{ord(c):04X}: {counts[c]}")
