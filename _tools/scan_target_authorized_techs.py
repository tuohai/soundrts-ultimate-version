# -*- coding: utf-8 -*-
"""扫描：哪些科技会因为“目标即授权”路径出现在按 v 的播报里。

关注两类风险：
1. 只有排除项的目标列表（``effect_bonus_targets -building``）—— 它匹配所有
   非建筑单位，会让几乎每个单位都多播报一个科技；
2. 目标列表里的类型名拼写与实际 type_name 不一致（永远匹配不上）。
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from soundrts.lib.resource import res

res.set_mods("aoe2")

from soundrts.definitions import rules
from soundrts.worldupgrade.effect_bonus_parse import tech_target_rows

techs = []
for name in rules.classnames():
    cls = rules.unit_class(name)
    if cls is None:
        continue
    rows = list(tech_target_rows(cls))
    if not rows:
        continue
    techs.append((name, rows))

print(f"带目标列表的科技共 {len(techs)} 个\n")

only_excludes = []
for name, rows in techs:
    for bonus, targets in rows:
        if all(str(t).startswith("-") for t in targets):
            only_excludes.append((name, list(targets)))
            break

print("=== 目标列表只有排除项的科技（匹配面极广） ===")
for name, targets in only_excludes:
    print(f"  {name}: {targets}")

# 目标名是否是真实存在的 type_name
all_names = set(rules.classnames())
unknown = []
for name, rows in techs:
    for bonus, targets in rows:
        for t in targets:
            t = str(t)
            if t.startswith("-"):
                continue
            if t not in all_names:
                unknown.append((name, t))

print("\n=== 目标名在规则里不存在的科技 ===")
for name, t in unknown:
    print(f"  {name}: {t}")
if not unknown:
    print("  (无)")

# 统计每个科技会被多少种单位类型命中（粗略：直接按 type_name 与 is_a 链）
print("\n=== 各科技目标列表 ===")
for name, rows in sorted(techs):
    tl = [list(t) for _b, t in rows]
    print(f"  {name}: {tl}")
