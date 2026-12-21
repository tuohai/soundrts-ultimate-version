"""Move ZH place names section to the right position (after 8852, before 8860)."""
from pathlib import Path

zh_tts = Path('mods/aoe2/single/Joan of Arc/ui-zh/tts.txt')
text = zh_tts.read_text(encoding='utf-8')

# 找到要提取的块（从 "; 方格名" 到 "8886 英军城堡\n\n"）
import re

# 块标记
start_marker = '; 方格名'
end_marker = '8886 英军城堡\n\n'

start = text.find(start_marker)
end = text.find(end_marker)
if start == -1 or end == -1:
    print(f'ERROR: markers not found (start={start}, end={end})')
    raise SystemExit(1)

end += len(end_marker)  # 包含末尾空行
block = text[start:end]
remainder = text[:start] + text[end:]

# 清理 remainder 末尾的多余空行
remainder = remainder.rstrip() + '\n'

# 找到 "8852 英军围城营地" 后的位置
target_anchor = '8852 英军围城营地\n'
anchor_pos = remainder.find(target_anchor)
if anchor_pos == -1:
    print('ERROR: anchor 8852 not found')
    raise SystemExit(1)

insert_pos = anchor_pos + len(target_anchor)
new_text = remainder[:insert_pos] + '\n' + block + remainder[insert_pos:]

zh_tts.write_text(new_text, encoding='utf-8')
print('ZH tts.txt: place names moved to correct position')
