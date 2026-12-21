"""Fix ZH ch1 translations: clean up bad terms."""
from pathlib import Path

zh = Path('mods/aoe2/single/Joan of Arc/ui-zh/tts.txt')
text = zh.read_text(encoding='utf-8')

# 8810: clean translation
old_8810 = "8810 在沃华森（a1）拾起地上的圣女致信，然后走到沃华森伊休·德·布迪尔负特处（b2）说服他派兵护送这位拨论师公主。把圣女致信送到希农王太子法庭（b4）。贞德必须存活。"
new_8810 = "8810 在沃华森（a1）拾起地上的圣女致信，然后走到博德里古伯爵处（b2）说服他给你护送。把圣女致信送到希农王太子的法庭（b4）。贞德必须存活。"

if old_8810 in text:
    text = text.replace(old_8810, new_8810, 1)
    print('ZH 8810 fixed')
else:
    print('ZH 8810 NOT FOUND')

# 8826: clean translation (Baudricourt grants letter)
old_8826 = "8826 沃华森伊休仔细端详眼前这位少女，递给她一封封好的信：「把这封送到希农王太子处。愿主指引你的脚步，贞德。」"
new_8826 = "8826 博德里古伯爵端详眼前的少女，随后递给她一封封好的信：「把这封信送到希农王太子处。愿主指引你的脚步，贞德。」"

if old_8826 in text:
    text = text.replace(old_8826, new_8826, 1)
    print('ZH 8826 fixed')
else:
    print('ZH 8826 NOT FOUND')

# 8830: clean translation (Dauphin reads letter)
# current is OK
old_8830 = "8830 王太子读完信后跪倒在地。「法兰西必将复兴。」这场为国而战的战争，真正开始了。"
new_8830 = "8830 王太子读完信后跪倒在地：「法兰西必将复兴。」这场为国的圣战，真正开始了。"

if old_8830 in text:
    text = text.replace(old_8830, new_8830, 1)
    print('ZH 8830 fixed')
else:
    print('ZH 8830 NOT FOUND')

zh.write_text(text, encoding='utf-8')
print('Done')
