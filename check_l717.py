"""Check exact bytes in L717"""
import sys
path = r"d:\Documents\Downloads\Compressed\soundrts-ultimate-version-main\mods\aoe2\rules.txt"
with open(path, encoding="utf-8") as f:
    lines = f.readlines()
line = lines[716]

# Show all chars and codepoints
for i, c in enumerate(line):
    if ord(c) > 0x7e or c == '?':
        sys.stdout.write(f"  pos{i}: U+{ord(c):04X} {c!r}\n")
sys.stdout.write(f"\nFull line: {line!r}\n")
sys.stdout.flush()
