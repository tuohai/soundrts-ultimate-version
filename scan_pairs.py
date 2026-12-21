#!/usr/bin/env python3
"""Scan comment lines and extract (mojibake_CJK_prefix, English_id) pairs.
English id is the first ASCII word that looks like a tech/unit name (not 'the', 'a' etc.)
"""
import re
with open('mods/aoe2/rules.txt', 'r', encoding='utf-8') as f:
    text = f.read()
lines = text.splitlines()

# A line is "; ..." (comment)
# Find the first CJK run, then the first English word after that.
# English id is a sequence of [A-Za-z_]+ that follows a space/punct after the CJK run.
pairs = []
for i, ln in enumerate(lines, 1):
    s = ln.strip()
    if not s.startswith(';'):
        continue
    after_semi = s[1:].lstrip()
    # find first CJK
    j = 0
    while j < len(after_semi) and not (0x3000 <= ord(after_semi[j]) <= 0x9FFF):
        j += 1
    if j == len(after_semi):
        continue
    cjk_start = j
    # extend CJK run (and certain symbols like '·' '—' '×' '—' '→' '≈' '-')
    while j < len(after_semi) and (
        0x3000 <= ord(after_semi[j]) <= 0x9FFF
        or after_semi[j] in '\u2014\u2013\u00b7\u00d7\u00b0\u00ae\u00a0\u2192'
        or (0x2000 <= ord(after_semi[j]) <= 0x206F)
    ):
        j += 1
    cjk_run = after_semi[cjk_start:j]
    # now find the next English word after cjk_run, but skip things like '<' '<' '
    rest = after_semi[j:].lstrip(' \t-—–')
    m = re.match(r'[A-Za-z_]+', rest)
    if not m:
        # no English id found, but try earlier
        pairs.append((i, cjk_run, '(none)', ln))
        continue
    eng = m.group(0)
    pairs.append((i, cjk_run, eng, ln))

print('Total:', len(pairs))
# print only those where cjk_run is non-empty and contains CJK
with_cjk = [p for p in pairs if any(0x3000 <= ord(c) <= 0x9FFF for c in p[1])]
print('With CJK in prefix:', len(with_cjk))
# group by English id
import collections
by_eng = collections.defaultdict(list)
for p in with_cjk:
    by_eng[p[2]].append(p)
# show distinct english ids and what CJK precedes each
print('Distinct English ids:', len(by_eng))
for eng in sorted(by_eng):
    cjk_set = collections.Counter()
    for p in by_eng[eng]:
        cjk_set[p[1]] += 1
    for cjk, cnt in cjk_set.most_common():
        print(f'{eng!r:30s} {cnt:3d} {cjk!r}')
