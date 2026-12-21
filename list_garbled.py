"""Print the full set of 38 remaining garbled CJK lines so I can build a fix table."""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

import re
path = r"d:\Documents\Downloads\Compressed\soundrts-ultimate-version-main\mods\aoe2\rules.txt"
with open(path, encoding="utf-8") as f:
    text = f.read()
lines = text.split("\n")

# Find comment lines that contain CJK plus a 'suspect' pattern
# Suspect: any non-standard CJK punctuation in CJK run
# Or specific known corrupt prefixes

# I'll just print all comment lines with CJK that have any CJK Extension A char (0x3400-0x4DBF)
# OR common mojibake patterns like '锛? or '鎴' or '杩' or '甯' or '閰' or '鐏' or '甯' etc.

# Heuristic: print CJK comment lines that contain ANY char from a curated 'suspect' set
suspect_chars = set("鎴樼嫾鐏灏勭瀛斅峰脊鐭寮宸ョ瓚楂橀亾閰嬮閿愮鏃ユ湰閿ラ棿娓旇杩愯緭鑸绠船埞掓垬鑸澶у瀷鎴樿埌鐖嗙牬绛忊啋鐖嗙牬鑸戦澶х櫨鐐舰埌鍚庡嫟鐏灏惧畤鑸冩垚閿欏お楠戝師绛夐瓟鐐灏炬棆绛夐鍩")

comment_lines_with_cjk = []
for i, line in enumerate(lines, 1):
    if not line.lstrip().startswith(";"):
        continue
    if not any(0x4e00 <= ord(c) <= 0x9fff for c in line):
        continue
    # Check if any suspect char present
    if any(c in suspect_chars for c in line):
        comment_lines_with_cjk.append((i, line.rstrip()))

# Also: any CJK Extension A (4E00-9FFF subset that includes 'suspect' ranges)
# Easier: just print all CJK comment lines and I'll filter
print(f"Total: {len(comment_lines_with_cjk)}")

# Just print
for i, l in comment_lines_with_cjk:
    print(f"L{i}: {l}")
