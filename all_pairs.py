"""Find all unique (CJK_prefix, English_word) pairs in comment lines.

Output: CJK_prefix  English  line_count  sample_line
"""
import re
import collections
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

out_path = r'd:\Documents\Downloads\Compressed\soundrts-ultimate-version-main\all_pairs.txt'
out = open(out_path, 'w', encoding='utf-8', newline='')

path = r"d:\Documents\Downloads\Compressed\soundrts-ultimate-version-main\mods\aoe2\rules.txt"
with open(path, encoding="utf-8") as f:
    text = f.read()
lines = text.split("\n")

# Pattern: after stripping "; ", find first CJK run, then English identifier
# Use a more flexible regex
# CJK includes 4E00-9FFF, 3400-4DBF, F900-FAFF
CJK = r'[\u4e00-\u9fff\u3400-\u4dbf\uf900-\ufaff]'
ENG = r'[A-Za-z][A-Za-z0-9 \-_/]*'

pairs = collections.defaultdict(list)  # (cjk, eng) -> [line numbers]
for i, line in enumerate(lines, 1):
    if not line.lstrip().startswith(";"):
        continue
    body = line.lstrip(';').lstrip()
    # find CJK run
    m = re.match(rf'^({CJK}+)\s*[鈥—\->~]*\s*({ENG})', body)
    if m:
        cjk = m.group(1)
        eng = m.group(2).strip().split()[0] if m.group(2).strip() else ''
        if not eng:
            continue
        # only the first English word
        eng = re.split(r'[\s,()\->]+', eng)[0]
        # filter out CJK that look like normal Chinese (only CJK Unified 4E00-9FFF common)
        # we want to see ALL pairs
        pairs[(cjk, eng)].append(i)

# Output
out.write(f"Total unique (cjk, eng) pairs: {len(pairs)}\n\n")
sorted_pairs = sorted(pairs.items(), key=lambda x: -len(x[1]))
for (cjk, eng), ls in sorted_pairs:
    out.write(f"  {cjk!r:30s} | {eng:30s} | x{len(ls)} | L{ls[:3]}\n")
out.close()
print(f"Written to {out_path}")
