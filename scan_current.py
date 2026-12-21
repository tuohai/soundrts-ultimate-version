"""Quick scan: how many comment lines still contain mojibake?"""
import re

path = r"d:\Documents\Downloads\Compressed\soundrts-ultimate-version-main\mods\aoe2\rules.txt"
with open(path, encoding="utf-8") as f:
    lines = f.readlines()

# mojibake chars we've seen
mojibake_chars = set("鈥鈫鈮鈭脳閿愮偖鏆閿")
mojibake_re = re.compile("[鈥鈫鈮鈭脳閿愮偖鏆閿]")

# high-codepoint CJK that looks like a typical 3-byte GBK->UTF8 artifact
suspect_high = re.compile("[\u4e00-\u9fff][\u2e80-\u303f]")  # CJK + rare punct

comment_with_garbled = []
for i, line in enumerate(lines, 1):
    if not line.lstrip().startswith(";"):
        continue
    if mojibake_re.search(line):
        comment_with_garbled.append((i, line.rstrip()))

print(f"Total comment lines with classic mojibake chars: {len(comment_with_garbled)}")
for i, (n, txt) in enumerate(comment_with_garbled[:20], 1):
    print(f"  L{n}: {txt[:100]}")

# Also count how many comment lines still have suspect CJK (any CJK in comments)
all_cjk_comments = 0
broken_cjk = 0
cjk_re = re.compile("[\u4e00-\u9fff]")
for i, line in enumerate(lines, 1):
    if not line.lstrip().startswith(";"):
        continue
    if cjk_re.search(line):
        all_cjk_comments += 1
        # heuristic: if any CJK char in the line has codepoint that's unusual
        # (e.g. character set encoding artifacts usually have certain patterns)
        # Look for uncommon CJK Extension B+ chars
        if any("\u3400" <= c <= "\u4dbf" or "\u20000" <= c <= "\u2a6df" for c in line if ord(c) > 0x80):
            broken_cjk += 1

print(f"\nTotal comment lines with any CJK: {all_cjk_comments}")
print(f"Total comment lines with rare CJK (likely encoding artifacts): {broken_cjk}")
