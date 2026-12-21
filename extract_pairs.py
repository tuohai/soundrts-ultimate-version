"""Build a map from garbled CJK prefix to correct Chinese by looking at lines with known English identifier."""
import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

import re
out_path = r'd:\Documents\Downloads\Compressed\soundrts-ultimate-version-main\pairs.txt'
out = open(out_path, 'w', encoding='utf-8', newline='')

path = r"d:\Documents\Downloads\Compressed\soundrts-ultimate-version-main\mods\aoe2\rules.txt"
with open(path, encoding="utf-8") as f:
    text = f.read()
lines = text.split("\n")

# For each comment line, find pattern: `; <CJK> [<CJK punct or spaces>] <English_word>`
# Many have a `鈥? or `—` between CJK and English

out.write("=== Garbled CJK + English identifier pairs ===\n")
seen = set()
for i, line in enumerate(lines, 1):
    if not line.lstrip().startswith(";"):
        continue
    body = line.lstrip(';').lstrip()
    # Try various patterns
    # Pattern 1: CJK + space + English
    m = re.match(r'^([\u4e00-\u9fff\u3400-\u4dbf\uf900-\ufaff]+)\s+([A-Za-z][A-Za-z0-9 \-_/]*)', body)
    # Pattern 2: CJK + '鈥? or em-dash + English (CJK is on the LEFT of em-dash)
    if not m:
        m = re.match(r'^([\u4e00-\u9fff\u3400-\u4dbf\uf900-\ufaff]+)\s*[鈥—\->]+\s*([A-Za-z][A-Za-z0-9 \-_/]*)', body)
    if m:
        cjk = m.group(1)
        eng = m.group(2).strip()
        # Heuristic: garbled CJK has rare CJK Extension A chars or specific patterns
        has_suspect = (any(0x3400 <= ord(c) <= 0x4DBF for c in cjk)
                       or any(c in cjk for c in "杩甯鐏鎴栬鐭閰閿欓奔"))
        if has_suspect:
            key = (cjk, eng)
            if key not in seen:
                seen.add(key)
                out.write(f"  L{i}: {cjk!r:30s} | {eng}\n")
out.close()
print(f"Written to {out_path}")


