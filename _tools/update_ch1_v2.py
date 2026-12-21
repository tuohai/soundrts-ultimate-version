"""Update ch1 tts (EN+ZH) for new design: Baudricourt at b4, letter granted there."""
from pathlib import Path

# EN
en = Path('mods/aoe2/single/Joan of Arc/ui/tts.txt')
text = en.read_text(encoding='utf-8')

# 8810
old_8810 = "8810 Pick up the holy letter at Vaucouleurs (a1), then walk to Robert de Baudricourt (b2) to convince him to grant you an escort. Carry the holy letter to the Dauphin's court at Chinon (b4). Joan must survive."
new_8810 = "8810 March Joan east from Vaucouleurs (a1) past the English patrols to Robert de Baudricourt at b4, who will grant her a holy letter and a small escort. Then carry the letter to the Dauphin's court at Chinon (f4). Joan must survive."

if old_8810 in text:
    text = text.replace(old_8810, new_8810, 1)
    print('EN 8810 updated')
else:
    print('EN 8810 NOT FOUND')

# 8826
old_8826 = "8826 Baudricourt studies the girl before him, then hands her a sealed letter: Take this to the Dauphin at Chinon. May God guide your steps, Joan of Arc."
new_8826 = "8826 Baudricourt studies the girl before him, then hands her a sealed letter and motions to the garrison: Take this letter to the Dauphin at Chinon. These men will ride with you. May God guide your steps, Joan of Arc."

if old_8826 in text:
    text = text.replace(old_8826, new_8826, 1)
    print('EN 8826 updated')
else:
    print('EN 8826 NOT FOUND')

# 8830
old_8830 = "8830 The Dauphin reads the letter and falls to his knees. France shall rise again. The war for the realm has truly begun."
new_8830 = "8830 The Dauphin reads the letter and falls to his knees. France shall rise again. The war for the realm has truly begun, and Joan rides at its head."

if old_8830 in text:
    text = text.replace(old_8830, new_8830, 1)
    print('EN 8830 updated')
else:
    print('EN 8830 NOT FOUND')

en.write_text(text, encoding='utf-8')
print('EN done')

# ZH
zh = Path('mods/aoe2/single/Joan of Arc/ui-zh/tts.txt')
text = zh.read_text(encoding='utf-8')

# 8810
old_8810_zh = "8810 在沃华森（a1）拾起地上的圣女致信，然后走到博德里古伯爵处（b2）说服他给你护送。把圣女致信送到希农王太子的法庭（b4）。贞德必须存活。"
new_8810_zh = "8810 把贞德从沃华森（a1）向东调遣，越过英军巡逻兵，到 b4 找博德里古伯爵，他会赐给她一封圣女致信和一支小护送队。然后把这封信送到希农王太子的法庭（f4）。贞德必须存活。"

if old_8810_zh in text:
    text = text.replace(old_8810_zh, new_8810_zh, 1)
    print('ZH 8810 updated')
else:
    print('ZH 8810 NOT FOUND')

# 8826
old_8826_zh = "8826 博德里古伯爵端详眼前的少女，随后递给她一封封好的信：「把这封信送到希农王太子处。愿主指引你的脚步，贞德。」"
new_8826_zh = "8826 博德里古伯爵端详眼前的少女，递给她一封封好的信，并向守备队打了个手势：「把这封信送到希农王太子处。这些人会随你一同前往。愿主指引你的脚步，贞德。」"

if old_8826_zh in text:
    text = text.replace(old_8826_zh, new_8826_zh, 1)
    print('ZH 8826 updated')
else:
    print('ZH 8826 NOT FOUND')

# 8830
old_8830_zh = "8830 王太子读完信后跪倒在地：「法兰西必将复兴。」这场为国的圣战，真正开始了。"
new_8830_zh = "8830 王太子读完信后跪倒在地：「法兰西必将复兴。」这场为国的圣战真正开始，而贞德将身先士卒，冲在最前。"

if old_8830_zh in text:
    text = text.replace(old_8830_zh, new_8830_zh, 1)
    print('ZH 8830 updated')
else:
    print('ZH 8830 NOT FOUND')

zh.write_text(text, encoding='utf-8')
print('ZH done')
