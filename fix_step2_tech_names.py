#!/usr/bin/env python3
"""Step 2: Fix garbled CJK prefixes keyed by English identifier.

Strategy: For each known AoE2 tech/unit/upgrade, look up the correct Chinese name.
"""
import re

path = r'd:\Documents\Downloads\Compressed\soundrts-ultimate-version-main\mods\aoe2\rules.txt'
with open(path, 'r', encoding='utf-8') as f:
    text = f.read()

# Build mapping: English identifier -> correct Chinese name
# (These match the user's preferred Chinese terminology - check the diff for clues)

# Based on the lines I see, the user prefers:
# - 纵火 for Arson (already done in L617)
# - 石匠 for Masonry
# - 建筑学 for Architecture
# - 近射孔 for Murder Holes
# - 预热射击 for Heated Shot
# - 脚踏起重机 for Treadmill Crane
# - 征召 for Conscription
# - 围城木栅 for Hoardings (or 围栅)
# - 工兵 for Sappers
# - 间谍 for Spies
# - 救赎 for Redemption
# - 赎罪 for Atonement
# - 草药学 for Herbal Medicine
# - 异教 for Heresy
# - 虔诚 for Sanctity
# - 热诚 for Fervor
# - 信念 for Faith
# - 启发 for Illumination
# - 雕版印刷 for Block Printing
# - 神权 for Theocracy
# - 英皇侍卫 for Yeomen
# - 战狼 for Warwolf
# - 骑士精神 for Chivalry
# - 战斧 for Bearded Axe
# - 长城 for Great Wall
# - 火箭术 for Rocketry
# - 游牧 for Nomads
# - 操练 for Drill
# - 希腊之火 for Greek Fire
# - 后勤学 for Logistica
# - 射箭孔 for Yasama
# - 弹射器 for Kataparuto
# - 重甲 for Ironclad
# - 酋长 for Chieftains
# - 弓矛 for Bogsveigar
# - 宝伞 for Chatras
# - 纸币 for Paper Money
# - 环球航行 for Circumnavigation
# - 火枪 for Arquebus
# - 标枪 for Atlatl
# - 花环战争 for Garland Wars
# - 法里巴 for Farimba

# Read the file and find each garbled line, extract English identifier, apply mapping
# But we need to first identify the "garbled prefix" and replace it with the clean Chinese

# Approach: For each known garbled pattern (e.g., 鐭冲尃), replace with the correct Chinese.
# We can find these by looking for the English identifier in the line and replacing the CJK
# before it with the correct name.

# Build a list of (old_garbled_prefix, new_chinese_name) pairs based on what we see in the file
# We'll key by line context (English identifier after the CJK)

# Pattern: `; <garbled CJK> <English> ...`
# We'll find the English word, look it up, and replace just the garbled CJK

# Step 2: comprehensive mapping from English to clean Chinese
english_to_chinese = {
    # Techs (line by line)
    'Parthian Tactics': '帕提亚战术',
    'Murder Holes': '近射孔',
    'Masonry': '石匠',
    'Architecture': '建筑学',
    'Heated Shot': '预热射击',
    'Sappers': '工兵',
    'Heresy': '异教',
    'Illumination': '启发',
    'Warwolf': '战狼',
    'Chivalry': '骑士精神',
    'Rocketry': '火箭术',
    'Nomads': '游牧',
    'Logistica': '后勤学',
    'Yasama': '射箭孔',
    'Kataparuto': '弹射器',
    'Chieftains': '酋长',
    'Bogsveigar': '弓矛',
    'Circumnavigation': '环球航行',
    'Arquebus': '火枪术',
    'Garland Wars': '花环战争',
    'Farimba': '法里巴',
    'Anarchy': '无政府',
    'Perfusion': '灌注',
    'Huskarl Loot': '哥特掠夺',
    'Druzhina': '德里齐纳',
    'Orthodoxy': '东正教',
    'Careening': '倾斜船体',
    'Dry Dock': '干船坞',
    'Shipwright': '造船匠',
    'Magyar Raid': '马扎尔突袭',
    'Treadmill Crane': '脚踏起重机',
    'Hoardings': '围城木栅',
    'Conscription': '征召',
    'Herbal Medicine': '草药学',
    'Sanctity': '虔诚',
    'Fervor': '热诚',
    'Faith': '信念',
    'Block Printing': '雕版印刷',
    'Theocracy': '神权',
    'Redemption': '救赎',
    'Atonement': '赎罪',
    'Arson': '纵火',
    'Gambesons': '厚布甲',
    'Supplies': '供给',
    'Yeomen': '英皇侍卫',
    'Bearded Axe': '战斧',
    'Great Wall': '长城',
    'Drill': '操练',
    'Greek Fire': '希腊之火',
    'Ironclad': '铁甲',
    'Chatras': '宝伞',
    'Paper Money': '纸币',
    'Atlatl': '标枪',
    'Spies': '间谍',
    'Boyar': '贵族骑兵',
    'Huskarl': '哥特卫队',
    'Magyar Huszar': '马扎尔骠骑',
    'Berserk': '狂战士',
    'Cataphract': '甲胄骑兵',
    'Chu Ko Nu': '连弩兵',
    'Rattan Archer': '藤甲弓兵',
    'Organ Gun': '管风琴炮',
    'Dromon': '希腊火船',
    'Caravan': '商队',
    'Feitoria': '商馆',
    'Trade Cog': '贸易柯克船',
    'Bombard Cannon': '攻城火炮',
    'Bombard Tower': '火炮塔',
    'Hand Cannoneer': '手铳兵',
    'Battle Elephant': '战象',
    'Steppe Lancer': '草原骑兵',
    'Elephant Archer': '象弓兵',
    'War Elephant': '战象',
    'Galley': '加列战船',
    'War Galley': '大战船',
    'Galleon': '巨型战船',
    'Camel': '骆驼',
    'Demolition Ship': '爆破船',
    'Fire Ship': '火船',
    'Fast Fire Ship': '快速火船',
    'Heavy Demolition Ship': '重型爆破船',
    'Elite Cannon Galleon': '精锐炮舰',
    'Cannon Galleon': '炮舰',
    'Galley-line': '加列战船线',
    'Petard': '炸药包',
    'Trebuchet': '投石机',
    'Mangonel': '弩炮',
    'Scorpion': '蝎子弩',
    'Battering Ram': '攻城冲车',
    'Capped Ram': '重型冲车',
    'Siege Ram': '火焰冲车',
    'Onager': '弩炮',
    'Siege Onager': '重型弩炮',
    'Heavy Scorpion': '重型蝎子弩',
}

# Apply: find each comment line that has the format `; <CJK...> <English> ...`
# and replace the CJK run with the correct Chinese

lines = text.split('\n')
out = []
fixed_count = 0
for line in lines:
    if not line.lstrip().startswith(';'):
        out.append(line)
        continue
    # Strip leading '; ' or ';' + spaces
    # Match: ^;(<CJK run>)\s*(<English identifier>)
    m = re.match(r'^(;\s*)([\u4e00-\u9fff\u3400-\u4dbf\uf900-\ufaff]+)\s*([A-Za-z][A-Za-z0-9 \-_/]*?)(?=\s|$|鈥|—|\(|\.|,)', line)
    if m:
        prefix, garbled, eng = m.group(1), m.group(2), m.group(3).strip()
        if eng in english_to_chinese:
            new_cjk = english_to_chinese[eng]
            # Replace the garbled CJK
            new_line = line.replace(garbled, new_cjk, 1)
            out.append(new_line)
            fixed_count += 1
            continue
    out.append(line)

print(f'Fixed: {fixed_count}')

with open(path, 'w', encoding='utf-8', newline='') as f:
    f.write('\n'.join(out))
print('wrote')
