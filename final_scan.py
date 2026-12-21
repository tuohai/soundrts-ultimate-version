"""Final character analysis - what's actually in the file."""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

path = r"d:\Documents\Downloads\Compressed\soundrts-ultimate-version-main\mods\aoe2\rules.txt"
with open(path, encoding="utf-8") as f:
    text = f.read()

import collections
counts = collections.Counter()
for c in text:
    counts[c] += 1

# These are the actual mojibake CJK chars
mojibake_chars = "鈥鈫鈮鈭脳閿愮偖鏆閿"
print("Actual mojibake CJK chars in file:")
for c in mojibake_chars:
    print(f"  U+{ord(c):04X} {c}: {counts[c]}")

# Plus small mojibake (less common)
# Look for chars in U+8000-U+9FFF range that appear in comments but don't make sense as Chinese
# We want to find: chars that are from GBK encoding of bytes that don't decode to real CJK
# But all chars in that range are valid CJK characters...

# So the actual strategy: I need to identify COMMENT LINES that contain mojibake patterns
# and rewrite them with clean Chinese

# Let's look for the BIG comment line L1040 and decode it
lines = text.split("\n")
print(f"\nTotal lines: {len(lines)}")
print(f"L1040: {lines[1039]!r}"[:500])
print(f"...")
