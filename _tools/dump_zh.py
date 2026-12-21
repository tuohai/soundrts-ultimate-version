from pathlib import Path
zh = Path('mods/aoe2/single/Joan of Arc/ui-zh/tts.txt')
text = zh.read_text(encoding='utf-8')
# Print with line numbers
for i, line in enumerate(text.splitlines()):
    if line.startswith(('8810', '8826', '8830')):
        print(f'L{i}: {line!r}')
