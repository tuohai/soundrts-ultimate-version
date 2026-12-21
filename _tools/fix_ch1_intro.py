"""Fix ch1 intro 8810: change b4->a1, e4->f4 in both EN and ZH."""
from pathlib import Path

# EN
en = Path('mods/aoe2/single/Joan of Arc/ui/tts.txt')
text = en.read_text(encoding='utf-8')
old = "8810 Travel from Domremy to Vaucouleurs. Convince Robert de Baudricourt (b4) to grant you an escort, then carry the holy letter to the Dauphin's court at Chinon (e4). Joan must survive."
new = "8810 Travel from Domremy to Vaucouleurs (a1) and convince Robert de Baudricourt to grant you an escort, then carry the holy letter east across English-held country to the Dauphin's court at Chinon (f4). Joan must survive."
if old in text:
    text = text.replace(old, new, 1)
    en.write_text(text, encoding='utf-8')
    print('EN 8810 fixed')
else:
    print('EN 8810 OLD not found!')
    # debug
    for line in text.splitlines():
        if line.startswith('8810'):
            print('current EN 8810 line:', repr(line))

# ZH
zh = Path('mods/aoe2/single/Joan of Arc/ui-zh/tts.txt')
text = zh.read_text(encoding='utf-8')
old_zh = "8810 从多姆雷米前往沃华森，说服沃华森伯爵（b4）赐你护送，然后把圣女致信送到希农王太子处（e4）。贞德必须存活。"
new_zh = "8810 从多姆雷米前往沃华森（a1），说服沃华森伯爵赐你护送，然后带着圣女致信向东穿越英军控制区，送到希农王太子处（f4）。贞德必须存活。"
if old_zh in text:
    text = text.replace(old_zh, new_zh, 1)
    zh.write_text(text, encoding='utf-8')
    print('ZH 8810 fixed')
else:
    print('ZH 8810 OLD not found!')
    for line in text.splitlines():
        if line.startswith('8810'):
            print('current ZH 8810 line:', repr(line))
