import sys
with open(r'D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main\head_rules.txt', 'r', encoding='utf-8') as f:
    text = f.read()
lines = text.splitlines()
results = []
for i, l in enumerate(lines, 1):
    if l.lstrip().startswith(';'):
        cjk = sum(1 for c in l if 0x3000 <= ord(c) <= 0x9FFF)
        if cjk > 0:
            results.append((i, cjk, l))
print('Total CJK comment lines in HEAD:', len(results))
for r in results:
    print(r[0], '|', r[2])
