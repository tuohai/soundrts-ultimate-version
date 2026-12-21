"""Print the actual codepoint of the chars at specific positions in comment lines."""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

path = r"d:\Documents\Downloads\Compressed\soundrts-ultimate-version-main\mods\aoe2\rules.txt"
with open(path, encoding="utf-8") as f:
    lines = f.readlines()

# Look at L25 to see what `?rede` actually contains
print("L25 chars:")
for c in lines[24]:
    if ord(c) > 0x7f:
        print(f"  {c!r} U+{ord(c):04X}")

# Look at L617 (Arson)
print("\nL617 chars:")
for c in lines[616]:
    if ord(c) > 0x7f:
        print(f"  {c!r} U+{ord(c):04X}")

# Look at L635 (Supplies)
print("\nL635 chars:")
for c in lines[634]:
    if ord(c) > 0x7f:
        print(f"  {c!r} U+{ord(c):04X}")

# Look at L717 (Murder Holes)
print("\nL717 chars:")
for c in lines[716]:
    if ord(c) > 0x7f:
        print(f"  {c!r} U+{ord(c):04X}")

# Look at L1040 (huge UNIQUE TECHS comment)
print("\nL1040 chars (count):")
chars = [c for c in lines[1039] if ord(c) > 0x7f]
import collections
ctr = collections.Counter(chars)
for c, n in ctr.most_common(30):
    print(f"  {c!r} U+{ord(c):04X}: {n}")
