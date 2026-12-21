"""Replace square_name IDs in Joan of Arc maps with 8870+ place name IDs.

Old -> New mapping:
  ch1:  8830 -> 8871  (French base = starting village)
        8831 -> 8889  (Chinon = Dauphin's court area)
        8832 -> 8889  (same area, sub-square)
  ch2:  8833 -> 8873  (La Hire's camp at b2)
        8831 -> 8886  (French garrison at d4/orleans)
        8832 -> 8886  (same, sub)
  ch3:  8834 -> 8874  (Fort St. Loup at a1)   [was undefined, now 8874 Fort St. Loup]
        8835 -> 8875  (Les Tourelles at f5)    [was undefined, now 8875 Les Tourelles]
        8831 -> 8886  (Orleans at d4)
  ch4:  8837 -> 8877  (Compeigne south at a1)
        8838 -> 8878  (Compeigne citadel at d4)
        8839 -> 8879  (Burgundian ambush at c5)
  ch5:  8840 -> 8884  (Meung-sur-Loire at a1)
        8841 -> 8882  (Jallains at f5)
        8842 -> 8881  (Beaugency at d3)
  ch6:  8851 -> 8877  (Compeigne south/bridge at a1)
        8852 -> 8876  (English siege ring at d4)
"""
from pathlib import Path
import re

base = Path('mods/aoe2/single/Joan of Arc')

# For each chapter, a dict of old_id -> new_id
ch1_map = {'8830': '8871', '8831': '8889', '8832': '8889'}
ch2_map = {'8833': '8873', '8831': '8886', '8832': '8886'}
ch3_map = {'8834': '8874', '8835': '8875', '8831': '8886'}
ch4_map = {'8837': '8877', '8838': '8878', '8839': '8879'}
ch5_map = {'8840': '8884', '8841': '8882', '8842': '8881'}
ch6_map = {'8851': '8877', '8852': '8876'}

chapter_maps = {
    '1.txt': ch1_map,
    '2.txt': ch2_map,
    '3.txt': ch3_map,
    '4.txt': ch4_map,
    '5.txt': ch5_map,
    '6.txt': ch6_map,
}

for filename, mapping in chapter_maps.items():
    fpath = base / filename
    text = fpath.read_text(encoding='utf-8')
    original = text
    # Sort by length descending to avoid prefix collisions
    for old in sorted(mapping.keys(), key=lambda k: -len(k)):
        new = mapping[old]
        # Replace whole word (digit surrounded by non-digits)
        text = re.sub(rf'(?<!\d){old}(?!\d)', new, text)
    if text != original:
        fpath.write_text(text, encoding='utf-8')
        print(f'Updated {filename}: {mapping}')
    else:
        print(f'No changes: {filename}')

print('Done.')
