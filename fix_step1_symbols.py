#!/usr/bin/env python3
"""Step 1: Replace ALL symbol mojibake in mods/aoe2/rules.txt.

Mojibake source: GBK-encoded chars were re-decoded as Latin-1 then stored as
UTF-8, producing characters in CJK Extension A (U+9225 etc.) and CJK Unified
(U+8133 etc.) that LOOK like CJK but are actually em-dash, arrows, etc.

Replacements:
  U+9225 鈥 -> — (em-dash, 156 occurrences)
  U+922B 鈫 -> → (right arrow, 62 occurrences)
  U+922E 鈮 -> ≈ (approx, 24 occurrences)
  U+922D 鈭 -> → (right arrow, 4 occurrences)
  U+8133 脳 -> × (multiply, 27 occurrences)
  U+95BF 閿 -> (remove; only 1)
  U+612E 忮 -> (remove; 1)
  U+5056 侖 -> (remove; 4)
  U+93C6 錆 -> (remove; 6)
  U+612E 忮 -> (remove; 1)
"""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

path = 'mods/aoe2/rules.txt'
with open(path, 'r', encoding='utf-8') as f:
    text = f.read()

# Each fix: (old, new) — apply in order
fixes = [
    # Symbol mojibake
    ('鈥', '—'),     # 156 em-dash
    ('鈫', '→'),     # 62 right arrow
    ('鈮', '≈'),     # 24 approx
    ('鈭', '→'),     # 4 right arrow (alt)
    ('脳', '×'),     # 27 multiply
    # Rare mojibake to remove
    ('閿', ''),      # 1
    ('忮', ''),      # 1
    ('侖', ''),      # 4
    ('錆', ''),      # 6
]

# Apply
total = 0
for old, new in fixes:
    count = text.count(old)
    if count:
        text = text.replace(old, new)
        print(f'{count:4d}  U+{ord(old):04X} -> {new!r}')
        total += count
print(f'Total: {total}')

with open(path, 'w', encoding='utf-8', newline='') as f:
    f.write(text)
print('wrote')
