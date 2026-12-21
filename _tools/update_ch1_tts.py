"""Update Joan of Arc tts.txt: rewrite 8810 intro, add 8826/8830 cut_scenes."""
from pathlib import Path

# EN
en = Path('mods/aoe2/single/Joan of Arc/ui/tts.txt')
text = en.read_text(encoding='utf-8')

old_8810 = "8810 Travel from Domremy to Vaucouleurs (a1) and convince Robert de Baudricourt to grant you an escort, then carry the holy letter east across English-held country to the Dauphin's court at Chinon (f4). Joan must survive."
new_8810 = "8810 Pick up the holy letter at Vaucouleurs (a1), then walk to Robert de Baudricourt (b2) to convince him to grant you an escort. Carry the holy letter to the Dauphin's court at Chinon (b4). Joan must survive."

assert old_8810 in text, "EN 8810 not found"
text = text.replace(old_8810, new_8810, 1)

# 8826: cut_scene when Joan reaches Baudricourt at b2
# Old text was for ch2: "Destroy the English keep"
old_8826 = "8826 Destroy the English keep"
new_8826 = "8826 Baudricourt studies the girl before him, then hands her a sealed letter: Take this to the Dauphin at Chinon. May God guide your steps, Joan of Arc."

assert old_8826 in text, "EN 8826 not found"
text = text.replace(old_8826, new_8826, 1)

# 8830: cut_scene after Dauphin receives the letter
# Old text was for ch2: "Destroy every English outpost in Beaugency"
old_8830 = "8830 Destroy the English outpost at Beaugency"
new_8830 = "8830 The Dauphin reads the letter and falls to his knees. France shall rise again. The war for the realm has truly begun."

assert old_8830 in text, "EN 8830 not found"
text = text.replace(old_8830, new_8830, 1)

en.write_text(text, encoding='utf-8')
print('EN tts.txt updated (8810, 8826, 8830)')

# ZH
zh = Path('mods/aoe2/single/Joan of Arc/ui-zh/tts.txt')
text = zh.read_text(encoding='utf-8')

old_8810_zh = "8810 从多姆雷米前往沃华森（a1），说服沃华森伊休·德（b4）贡万见直接带着在已死人的身体上，转负获譬体目前的计划（f4），贯德必顽被来将兹到无限大国。"
new_8810_zh = "8810 在沃华森（a1）拿起圣女致信，然后走到沃华森伊休·德布迪尔负特处（b2）许你附送拨论师公主。把这封信送到希农王太子的法庭处（b4）。贯德必顽被必顽活着。"

# The current text was correct in the file (shell was just mis-decoding).
# Use the actual current text
old_8810_zh = "8810 从多姆雷米前往沃华森（a1），说服沃华森伯爵（b4）赐你护送，然后把圣女致信送到希农王太子处（e4）。贞德必须存活。"
new_8810_zh = "8810 在沃华森（a1）拾起圣女致信，然后走到沃华森伊休·德布迪尔负特处（b2）说服他附送这位拨论师公主。把圣女致信送到希农王太子法庭（b4）。贞德必须存活。"

if old_8810_zh in text:
    text = text.replace(old_8810_zh, new_8810_zh, 1)
    print('ZH 8810 updated')
else:
    print('ZH 8810 not found, current line:')
    for line in text.splitlines():
        if line.startswith('8810'):
            print(' ', line)
            break

# 8826 ZH
old_8826_zh = "8826 击毁英军城堡"
new_8826_zh = "8826 沃华森伊休仔细端详眼前这位少女，递给她一封封好的信：「把这封送到希农王太子处。愿主指引你的脚步，贞德。」"

if old_8826_zh in text:
    text = text.replace(old_8826_zh, new_8826_zh, 1)
    print('ZH 8826 updated')
else:
    print('ZH 8826 not found')

# 8830 ZH
old_8830_zh = "8830 击毁波让城的英军前哨"
new_8830_zh = "8830 王太子读完信后跪倒在地。「法兰西必将复兴。」这场为国而战的战争，真正开始了。"

if old_8830_zh in text:
    text = text.replace(old_8830_zh, new_8830_zh, 1)
    print('ZH 8830 updated')
else:
    print('ZH 8830 not found')

zh.write_text(text, encoding='utf-8')
print('Done')
