from pathlib import Path

base = Path(r"D:\Documents\Downloads\Compressed\soundrts-ultimate-version-main\mods\aoe2\single\Saladin\ui")
en = (base / "tts.txt").read_text(encoding="utf-8")
for loc in sorted(base.parent.glob("ui*")):
    if loc == base:
        continue
    target = loc / "tts.txt"
    target.write_text(en, encoding="utf-8")
    print(loc.name)
