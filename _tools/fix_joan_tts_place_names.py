"""Add 8870-8886 place names to Joan of Arc tts.txt (EN + ZH)."""
from pathlib import Path
import re

base = Path('mods/aoe2/single/Joan of Arc')

# English
en_tts = base / 'ui/tts.txt'
text = en_tts.read_text(encoding='utf-8')

en_section = '''; Place names (new — used as map square_name labels)
8870 Vaucouleurs
8871 French base
8872 Chinon
8873 La Hire's camp
8874 Fort St. Loup
8875 Les Tourelles
8876 English siege ring
8877 Compeigne south
8878 Compeigne citadel
8879 Burgundian ambush
8880 French forward outpost
8881 Beaugency
8882 Jallains
8883 Lower Loire
8884 Meung-sur-Loire
8885 French garrison
8886 English keep

'''

m = re.search(r'^; Items\n', text, re.MULTILINE)
if m:
    pos = m.start()
    text = text[:pos] + en_section + text[pos:]
    en_tts.write_text(text, encoding='utf-8')
    print('EN tts.txt: inserted 8870-8886 before ; Items')
else:
    print('EN: ; Items marker not found, appending')
    en_tts.write_text(text + '\n' + en_section, encoding='utf-8')

# Chinese
zh_tts = base / 'ui-zh' / 'tts.txt'
text = zh_tts.read_text(encoding='utf-8')

zh_section = '''; 方格名（地图 square_name 标签）
8870 沃华森
8871 法军基地
8872 希农
8873 拉·伊尔营
8874 圣卢普堡
8875 图雷尔
8876 英军围城圈
8877 贡比涅南岸
8878 贡比涅要塞
8879 勃艮第埋伏
8880 法军前哨
8881 博让西
8882 雅兰
8883 卢瓦尔下游
8884 默恩
8885 法军驻军
8886 英军城堡

'''

# Chinese may use "物品" instead of "Items"
m = re.search(r'^; 物品\n', text, re.MULTILINE)
if not m:
    m = re.search(r'^; Items\n', text, re.MULTILINE)
if m:
    pos = m.start()
    text = text[:pos] + zh_section + text[pos:]
    zh_tts.write_text(text, encoding='utf-8')
    print('ZH tts.txt: inserted 8870-8886 before ; 物品')
else:
    print('ZH: 物品 marker not found, appending')
    zh_tts.write_text(text + '\n' + zh_section, encoding='utf-8')

print('Done.')
