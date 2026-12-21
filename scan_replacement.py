"""List every distinct mojibake pattern remaining in comments."""
import re
import collections

path = r"d:\Documents\Downloads\Compressed\soundrts-ultimate-version-main\mods\aoe2\rules.txt"
with open(path, encoding="utf-8") as f:
    lines = f.readlines()

# Get all comment lines
comment_lines = [(i, l) for i, l in enumerate(lines, 1) if l.lstrip().startswith(";")]

# Look for lines with `?` (replacement char or em-dash variant)
print("=== Lines with '?' (replacement char) ===")
for i, l in comment_lines:
    if "�" in l:
        print(f"L{i}: {l.rstrip()[:200]}")
