from pathlib import Path
zh = Path('mods/aoe2/single/Joan of Arc/ui-zh/tts.txt')
raw = zh.read_bytes()
lines = raw.split(b'\n')
for i, line in enumerate(lines):
    if 10 <= i <= 14:
        print(f'Line {i} hex: {line[:120].hex()}')
        for enc in ['utf-8', 'gbk', 'gb2312', 'latin1']:
            try:
                decoded = line.decode(enc)
                print(f'  {enc}: {decoded[:100]}')
            except Exception as e:
                print(f'  {enc}: ERROR {e}')
