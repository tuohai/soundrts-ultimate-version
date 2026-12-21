"""Which robotique unit types carry is_a_detector 1 in crazyMod?"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
lines = (ROOT / "mods" / "crazyMod9beta10" / "rules.txt").read_text(
    encoding="utf-8"
).splitlines()

cur = None
det = {}
for l in lines:
    s = l.strip()
    if s.startswith("def "):
        cur = s[4:].strip()
        det.setdefault(cur, False)
    elif cur and s.startswith("is_a_detector"):
        det[cur] = True

ROBOT = [
    "capteur_mobile", "drone", "tireur_magnetique", "canon_magnetique",
    "canon_plasma", "vaisseau_laser", "geek", "tour_magnetique", "tour_laser",
    "tour_radar", "usine_robotique", "modulateur_de_signal",
    "extracteur_de_magnesite", "tireur_laser", "couveuse", "pouponniere",
]
for u in ROBOT:
    print(f"{u:26} is_a_detector={det.get(u, 'MISSING')}")
