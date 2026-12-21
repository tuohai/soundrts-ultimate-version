"""Get actual mojibake chars in file with codepoints - output to UTF-8 file."""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

path = r"d:\Documents\Downloads\Compressed\soundrts-ultimate-version-main\mods\aoe2\rules.txt"
with open(path, encoding="utf-8") as f:
    text = f.read()

import collections
counts = collections.Counter()
for c in text:
    counts[c] += 1

# The 4 main mojibake chars (these are NOT the console artifacts)
# 鈥 = U+9225 (this is what GBK shows; but the real char in the file might be U+FF0D or similar)
# Let me check what U+9225 actually IS:
print("Char analysis:")
print(f"U+9225 codepoint: {chr(0x9225)!r}")
print(f"U+922B codepoint: {chr(0x922B)!r}")
print(f"U+922E codepoint: {chr(0x922E)!r}")
print(f"U+922D codepoint: {chr(0x922D)!r}")

# Wait - these ARE in the file! Because the file is UTF-8, and 0x9225 is a valid CJK Extension A char
# Let me see context
idx = text.find(chr(0x9225))
print(f"\nFirst U+9225 context:")
print(f"  ...{text[max(0,idx-30):idx+30]!r}")

# Check if it's actually 鈥
print(f"\nIs U+9225 == '鈥'? {chr(0x9225) == '鈥'}")
