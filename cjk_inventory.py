#!/usr/bin/env python3
"""Extract all distinct CJK 'words' from comment lines in rules.txt for analysis.
Output: every unique CJK substring seen at the start of a comment (after the leading ';' and whitespace)."""
import re
import collections

with open('mods/aoe2/rules.txt', 'r', encoding='utf-8') as f:
    text = f.read()
lines = text.splitlines()

# Each comment line that starts with ;  (after possible whitespace) and then CJK
# Extract the CJK run that comes right after the ';' and one optional ASCII letter
# then a space, ending at a CJK-to-ASCII boundary
# Pattern: ';' (optional ws) <CJK run> <space/punct> <English identifier>
prefixes = collections.Counter()
full_lines = []
for ln in lines:
    s = ln.strip()
    if not s.startswith(';'):
        continue
    # Find first CJK char after ;
    after_semi = s[1:].lstrip()
    # find boundary: first non-CJK after first CJK
    i = 0
    while i < len(after_semi) and not (0x3000 <= ord(after_semi[i]) <= 0x9FFF):
        i += 1
    if i == len(after_semi):
        continue
    cjk_start = i
    # extend CJK run
    j = cjk_start
    while j < len(after_semi) and (0x3000 <= ord(after_semi[j]) <= 0x9FFF or after_semi[j] in '\u2014\u2013\u2018\u2019\u201c\u201d\u00b7\u00d7\u00b0\u00b1\u00b5\u00ae\u00a0'):
        j += 1
    # The CJK run may end at first non-CJK (e.g. space, dash, English letter)
    cjk_run = after_semi[cjk_start:j]
    prefixes[cjk_run] += 1
    full_lines.append((ln, cjk_run, after_semi))

print('Distinct CJK prefixes:', len(prefixes))
for p, c in prefixes.most_common():
    print(f'{c:3d} {p!r}')
