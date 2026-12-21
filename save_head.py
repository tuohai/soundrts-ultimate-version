import subprocess
r = subprocess.run(['git', 'show', 'HEAD:mods/aoe2/rules.txt'], capture_output=True, text=True, encoding='utf-8', cwd=r'D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main')
with open(r'D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main\head_rules.txt', 'w', encoding='utf-8') as f:
    f.write(r.stdout)
print('wrote', len(r.stdout), 'chars; err:', r.stderr[:200])
