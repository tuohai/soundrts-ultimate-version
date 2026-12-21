"""Generate starter HUD icons (ui/icons/) and map sprites (ui/map/).

Original geometric silhouettes (not copied from any commercial game).
Run: python tools/gen_hud_icons.py

- Order keywords (train, attack, …) → ui/icons/ only
- Unit / building / resource types → both ui/icons/ and ui/map/
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "res" / "ui" / "icons"
OUT_MAP = ROOT / "res" / "ui" / "map"
SIZE = 96  # scaled down by HUD to 48/32

BG = (22, 26, 36, 255)
RIM = (196, 168, 84, 255)
RIM_INNER = (60, 68, 88, 255)

# Types that also appear as static map sprites (not order keywords).
MAP_TYPES = {
    "peasant",
    "footman",
    "archer",
    "knight",
    "catapult",
    "mage",
    "priest",
    "dragon",
    "flyingmachine",
    "boat",
    "destroyer",
    "battleship",
    "townhall",
    "keep",
    "castle",
    "farm",
    "barracks",
    "lumbermill",
    "blacksmith",
    "stables",
    "workshop",
    "scouttower",
    "guardtower",
    "cannontower",
    "magestower",
    "temple",
    "dragonslair",
    "shipyard",
    "goldmine",
}


def new_canvas():
    im = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # rounded panel
    d.rounded_rectangle((2, 2, SIZE - 3, SIZE - 3), radius=10, fill=BG)
    d.rounded_rectangle((2, 2, SIZE - 3, SIZE - 3), radius=10, outline=RIM, width=3)
    d.rounded_rectangle((6, 6, SIZE - 7, SIZE - 7), radius=8, outline=RIM_INNER, width=1)
    return im, d


def save(name: str, im: Image.Image):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{name}.png"
    im.save(path)
    print("wrote", path.relative_to(ROOT))
    if name in MAP_TYPES:
        OUT_MAP.mkdir(parents=True, exist_ok=True)
        map_path = OUT_MAP / f"{name}.png"
        im.save(map_path)
        print("wrote", map_path.relative_to(ROOT))


def icon_peasant():
    im, d = new_canvas()
    # head
    d.ellipse((38, 18, 58, 38), fill=(220, 180, 140))
    # body tunic
    d.polygon([(30, 40), (66, 40), (72, 78), (24, 78)], fill=(120, 78, 42))
    # pickaxe
    d.line([(58, 48), (78, 28)], fill=(160, 160, 170), width=4)
    d.rectangle((72, 20, 84, 30), fill=(140, 140, 150))
    save("peasant", im)


def icon_footman():
    im, d = new_canvas()
    d.ellipse((38, 16, 58, 36), fill=(210, 175, 140))
    d.rectangle((34, 36, 62, 72), fill=(70, 90, 130))  # armor
    d.ellipse((18, 40, 42, 70), fill=(90, 110, 150))  # shield
    d.line([(62, 42), (78, 28)], fill=(200, 200, 210), width=4)  # sword
    d.polygon([(76, 22), (84, 28), (76, 34)], fill=(200, 200, 210))
    save("footman", im)


def icon_archer():
    im, d = new_canvas()
    d.ellipse((40, 16, 58, 34), fill=(210, 175, 140))
    d.polygon([(36, 34), (62, 34), (66, 74), (32, 74)], fill=(40, 90, 50))
    # bow
    d.arc((18, 28, 48, 78), start=270, end=90, fill=(160, 120, 70), width=4)
    d.line([(33, 30), (33, 76)], fill=(200, 190, 160), width=2)
    save("archer", im)


def icon_knight():
    im, d = new_canvas()
    # horse body
    d.ellipse((18, 48, 70, 78), fill=(90, 70, 50))
    d.rectangle((62, 40, 78, 60), fill=(90, 70, 50))  # neck
    d.ellipse((72, 32, 88, 48), fill=(90, 70, 50))  # head
    # rider
    d.rectangle((36, 28, 54, 54), fill=(160, 160, 175))
    d.ellipse((38, 16, 52, 30), fill=(160, 160, 175))
    d.line([(54, 34), (78, 18)], fill=(200, 200, 210), width=3)
    save("knight", im)


def icon_catapult():
    im, d = new_canvas()
    d.rectangle((20, 58, 76, 72), fill=(120, 90, 50))
    d.ellipse((22, 68, 40, 84), fill=(60, 50, 40))
    d.ellipse((56, 68, 74, 84), fill=(60, 50, 40))
    d.line([(30, 58), (70, 28)], fill=(140, 110, 70), width=5)
    d.ellipse((64, 18, 82, 36), fill=(90, 90, 100))
    save("catapult", im)


def icon_dragon():
    im, d = new_canvas()
    d.polygon([(48, 22), (78, 48), (48, 58), (18, 48)], fill=(180, 50, 40))  # wings
    d.ellipse((34, 40, 62, 72), fill=(200, 70, 50))  # body
    d.polygon([(58, 44), (82, 36), (62, 54)], fill=(200, 70, 50))  # head
    d.ellipse((74, 34, 80, 40), fill=(255, 220, 80))  # eye
    save("dragon", im)


def icon_mage():
    im, d = new_canvas()
    d.polygon([(48, 12), (62, 36), (34, 36)], fill=(90, 60, 140))  # hat
    d.ellipse((38, 32, 58, 50), fill=(210, 175, 140))
    d.polygon([(30, 50), (66, 50), (70, 82), (26, 82)], fill=(70, 50, 120))
    d.line([(66, 58), (80, 24)], fill=(180, 160, 90), width=4)  # staff
    d.ellipse((74, 16, 88, 30), fill=(120, 200, 255))
    save("mage", im)


def icon_priest():
    im, d = new_canvas()
    d.ellipse((38, 18, 58, 38), fill=(210, 175, 140))
    d.polygon([(28, 40), (68, 40), (74, 82), (22, 82)], fill=(230, 230, 235))
    d.rectangle((44, 48, 52, 72), fill=(200, 170, 60))  # sash cross stem
    d.rectangle((36, 54, 60, 62), fill=(200, 170, 60))
    save("priest", im)


def icon_townhall():
    im, d = new_canvas()
    d.rectangle((22, 40, 74, 78), fill=(140, 110, 70))
    d.polygon([(18, 42), (48, 18), (78, 42)], fill=(160, 60, 50))  # roof
    d.rectangle((40, 52, 56, 78), fill=(60, 45, 30))  # door
    d.rectangle((28, 48, 36, 58), fill=(180, 200, 220))
    d.rectangle((60, 48, 68, 58), fill=(180, 200, 220))
    save("townhall", im)


def icon_keep():
    im, d = new_canvas()
    d.rectangle((28, 30, 68, 78), fill=(120, 120, 130))
    for x in (28, 40, 52, 64):
        d.rectangle((x, 22, x + 8, 32), fill=(120, 120, 130))
    d.rectangle((40, 50, 56, 78), fill=(50, 45, 40))
    save("keep", im)


def icon_castle():
    im, d = new_canvas()
    d.rectangle((18, 40, 78, 78), fill=(110, 110, 120))
    d.rectangle((18, 18, 34, 78), fill=(100, 100, 110))
    d.rectangle((62, 18, 78, 78), fill=(100, 100, 110))
    for x in (18, 26, 62, 70):
        d.rectangle((x, 12, x + 6, 20), fill=(100, 100, 110))
    d.rectangle((38, 52, 58, 78), fill=(50, 40, 35))
    save("castle", im)


def icon_farm():
    im, d = new_canvas()
    d.polygon([(16, 50), (48, 22), (80, 50)], fill=(160, 70, 50))
    d.rectangle((24, 50, 72, 78), fill=(180, 150, 90))
    d.rectangle((42, 56, 54, 78), fill=(90, 60, 40))
    # field stripes
    d.line([(20, 82), (40, 70)], fill=(70, 130, 50), width=3)
    d.line([(36, 84), (56, 72)], fill=(70, 130, 50), width=3)
    save("farm", im)


def icon_barracks():
    im, d = new_canvas()
    d.rectangle((18, 36, 78, 78), fill=(100, 80, 55))
    d.rectangle((18, 28, 78, 40), fill=(80, 70, 50))
    d.rectangle((40, 50, 56, 78), fill=(50, 40, 30))
    # banner
    d.line([(30, 20), (30, 36)], fill=(180, 180, 180), width=2)
    d.polygon([(30, 20), (48, 26), (30, 32)], fill=(160, 40, 40))
    save("barracks", im)


def icon_lumbermill():
    im, d = new_canvas()
    d.rectangle((20, 44, 70, 76), fill=(130, 100, 60))
    d.polygon([(16, 46), (46, 24), (74, 46)], fill=(90, 70, 40))
    # logs
    d.ellipse((22, 70, 48, 86), fill=(100, 70, 40))
    d.ellipse((40, 70, 66, 86), fill=(110, 80, 45))
    # saw blade hint
    d.ellipse((58, 36, 82, 60), fill=(160, 160, 170))
    save("lumbermill", im)


def icon_blacksmith():
    im, d = new_canvas()
    d.rectangle((24, 48, 72, 78), fill=(90, 70, 50))
    d.polygon([(20, 50), (48, 28), (76, 50)], fill=(70, 60, 50))
    # anvil
    d.rectangle((32, 58, 64, 70), fill=(70, 70, 80))
    d.rectangle((40, 50, 56, 58), fill=(70, 70, 80))
    # spark
    d.ellipse((58, 40, 68, 50), fill=(255, 180, 60))
    save("blacksmith", im)


def icon_stables():
    im, d = new_canvas()
    d.rectangle((18, 44, 78, 78), fill=(120, 95, 60))
    d.polygon([(14, 46), (48, 22), (82, 46)], fill=(100, 75, 45))
    d.ellipse((30, 52, 66, 74), fill=(90, 70, 50))  # horse head hint
    d.ellipse((58, 48, 72, 62), fill=(90, 70, 50))
    save("stables", im)


def icon_workshop():
    im, d = new_canvas()
    d.rectangle((20, 40, 76, 78), fill=(110, 100, 70))
    d.rectangle((20, 32, 76, 44), fill=(80, 80, 70))
    # gear
    d.ellipse((36, 48, 60, 72), fill=(160, 160, 100))
    d.ellipse((42, 54, 54, 66), fill=(110, 100, 70))
    save("workshop", im)


def icon_scouttower():
    im, d = new_canvas()
    d.polygon([(30, 78), (48, 18), (66, 78)], fill=(120, 110, 90))
    d.rectangle((40, 34, 56, 50), fill=(160, 200, 220))
    d.rectangle((36, 18, 60, 28), fill=(140, 60, 50))
    save("scouttower", im)


def icon_guardtower():
    im, d = new_canvas()
    d.rectangle((32, 28, 64, 78), fill=(100, 100, 110))
    d.rectangle((28, 20, 68, 32), fill=(90, 90, 100))
    d.rectangle((38, 36, 58, 52), fill=(50, 50, 55))
    d.rectangle((42, 60, 54, 78), fill=(50, 40, 35))
    save("guardtower", im)


def icon_cannontower():
    im, d = new_canvas()
    d.rectangle((30, 36, 66, 78), fill=(90, 90, 95))
    d.rectangle((26, 28, 70, 40), fill=(80, 80, 85))
    d.rectangle((48, 34, 82, 46), fill=(50, 50, 55))  # barrel
    d.ellipse((40, 48, 56, 64), fill=(40, 40, 45))
    save("cannontower", im)


def icon_magestower():
    im, d = new_canvas()
    d.rectangle((34, 40, 62, 78), fill=(70, 55, 110))
    d.polygon([(28, 42), (48, 14), (68, 42)], fill=(100, 70, 160))
    d.ellipse((42, 48, 54, 60), fill=(120, 200, 255))
    save("magestower", im)


def icon_temple():
    im, d = new_canvas()
    d.rectangle((24, 48, 72, 78), fill=(220, 220, 225))
    d.polygon([(20, 50), (48, 22), (76, 50)], fill=(200, 180, 80))
    d.rectangle((44, 28, 52, 42), fill=(200, 180, 80))
    d.rectangle((40, 56, 56, 78), fill=(120, 100, 60))
    save("temple", im)


def icon_dragonslair():
    im, d = new_canvas()
    d.ellipse((18, 40, 78, 82), fill=(100, 50, 40))
    d.polygon([(30, 48), (48, 20), (66, 48)], fill=(140, 60, 45))
    d.ellipse((40, 52, 56, 68), fill=(30, 20, 20))  # cave mouth
    save("dragonslair", im)


def icon_shipyard():
    im, d = new_canvas()
    d.polygon([(18, 58), (48, 40), (78, 58), (70, 78), (26, 78)], fill=(100, 80, 55))
    d.rectangle((40, 28, 56, 58), fill=(140, 120, 80))
    d.polygon([(20, 70), (76, 70), (70, 84), (26, 84)], fill=(40, 90, 150))
    save("shipyard", im)


def icon_goldmine():
    im, d = new_canvas()
    d.polygon([(16, 70), (30, 30), (48, 44), (66, 26), (80, 70)], fill=(90, 90, 95))
    d.ellipse((34, 48, 62, 76), fill=(30, 28, 28))
    d.ellipse((44, 40, 56, 52), fill=(220, 180, 40))
    save("goldmine", im)


def icon_flyingmachine():
    im, d = new_canvas()
    d.ellipse((22, 40, 74, 68), fill=(150, 150, 160))
    d.rectangle((40, 28, 56, 44), fill=(120, 120, 130))
    d.line([(20, 36), (76, 36)], fill=(180, 180, 190), width=3)
    d.ellipse((42, 48, 54, 60), fill=(80, 160, 200))
    save("flyingmachine", im)


def icon_boat():
    im, d = new_canvas()
    d.polygon([(20, 58), (76, 58), (68, 76), (28, 76)], fill=(110, 80, 50))
    d.line([(48, 58), (48, 24)], fill=(160, 140, 90), width=3)
    d.polygon([(48, 24), (70, 48), (48, 52)], fill=(220, 220, 230))
    save("boat", im)


def icon_destroyer():
    im, d = new_canvas()
    d.polygon([(14, 54), (82, 54), (72, 74), (24, 74)], fill=(70, 80, 95))
    d.rectangle((30, 40, 70, 54), fill=(90, 100, 115))
    d.rectangle((58, 34, 78, 44), fill=(50, 55, 65))
    save("destroyer", im)


def icon_battleship():
    im, d = new_canvas()
    d.polygon([(10, 56), (86, 56), (76, 78), (20, 78)], fill=(60, 70, 85))
    d.rectangle((28, 36, 68, 56), fill=(80, 90, 105))
    d.rectangle((36, 24, 44, 36), fill=(50, 55, 65))
    d.rectangle((52, 24, 60, 36), fill=(50, 55, 65))
    save("battleship", im)


# --- order keywords ---


def icon_train():
    im, d = new_canvas()
    d.ellipse((30, 20, 66, 56), fill=(70, 140, 80))  # helmet
    d.rectangle((36, 48, 60, 78), fill=(60, 100, 70))
    d.polygon([(28, 28), (48, 14), (68, 28)], fill=(90, 160, 100))
    save("train", im)


def icon_build():
    im, d = new_canvas()
    d.rectangle((28, 40, 68, 72), fill=(80, 110, 160))
    d.polygon([(24, 42), (48, 22), (72, 42)], fill=(100, 130, 180))
    d.line([(58, 58), (78, 30)], fill=(180, 160, 90), width=5)
    d.rectangle((74, 24, 84, 34), fill=(160, 140, 80))
    save("build", im)


def icon_research():
    im, d = new_canvas()
    d.rectangle((28, 22, 68, 78), fill=(200, 190, 150))
    d.rectangle((32, 28, 64, 34), fill=(120, 90, 160))
    d.rectangle((32, 42, 64, 46), fill=(90, 90, 100))
    d.rectangle((32, 54, 56, 58), fill=(90, 90, 100))
    save("research", im)


def icon_attack():
    im, d = new_canvas()
    d.line([(24, 70), (72, 22)], fill=(200, 200, 210), width=6)
    d.line([(28, 24), (72, 68)], fill=(180, 60, 50), width=6)
    d.ellipse((40, 40, 56, 56), fill=(120, 50, 45))
    save("attack", im)


def icon_stop():
    im, d = new_canvas()
    d.ellipse((22, 22, 74, 74), fill=(150, 55, 55))
    d.rectangle((34, 42, 62, 54), fill=(230, 220, 220))
    save("stop", im)


def icon_patrol():
    im, d = new_canvas()
    d.line([(22, 70), (40, 40), (56, 58), (74, 26)], fill=(100, 160, 90), width=5)
    for cx, cy in ((40, 40), (56, 58), (74, 26)):
        d.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=(220, 220, 100))
    save("patrol", im)


def icon_repair():
    im, d = new_canvas()
    d.rectangle((42, 24, 54, 70), fill=(160, 160, 170))
    d.polygon([(30, 24), (66, 24), (54, 40), (42, 40)], fill=(140, 140, 150))
    d.ellipse((34, 62, 62, 82), fill=(70, 150, 140))
    save("repair", im)


def icon_gather():
    im, d = new_canvas()
    d.ellipse((28, 40, 68, 78), fill=(140, 110, 50))
    d.polygon([(28, 48), (48, 28), (68, 48)], fill=(120, 95, 45))
    d.ellipse((40, 50, 56, 66), fill=(220, 180, 40))
    save("gather", im)


def icon_rallying_point():
    im, d = new_canvas()
    d.line([(34, 78), (34, 22)], fill=(180, 180, 190), width=4)
    d.polygon([(34, 22), (70, 34), (34, 46)], fill=(60, 140, 180))
    save("rallying_point", im)


def icon_cancel():
    im, d = new_canvas()
    d.ellipse((22, 22, 74, 74), fill=(140, 50, 50))
    d.line([(34, 34), (62, 62)], fill=(230, 220, 220), width=6)
    d.line([(62, 34), (34, 62)], fill=(230, 220, 220), width=6)
    save("cancel_training", im)
    save("cancel_upgrading", im)
    save("cancel_changing", im)
    save("cancel_building", im)


def icon_advance():
    im, d = new_canvas()
    d.polygon([(48, 18), (72, 48), (56, 48), (56, 78), (40, 78), (40, 48), (24, 48)], fill=(180, 130, 50))
    save("advance", im)


def icon_upgrade_to():
    im, d = new_canvas()
    d.polygon([(48, 20), (70, 52), (54, 52), (54, 76), (42, 76), (42, 52), (26, 52)], fill=(160, 130, 60))
    d.rectangle((30, 70, 66, 80), fill=(100, 90, 50))
    save("upgrade_to", im)


def main():
    gens = [
        icon_peasant,
        icon_footman,
        icon_archer,
        icon_knight,
        icon_catapult,
        icon_dragon,
        icon_mage,
        icon_priest,
        icon_townhall,
        icon_keep,
        icon_castle,
        icon_farm,
        icon_barracks,
        icon_lumbermill,
        icon_blacksmith,
        icon_stables,
        icon_workshop,
        icon_scouttower,
        icon_guardtower,
        icon_cannontower,
        icon_magestower,
        icon_temple,
        icon_dragonslair,
        icon_shipyard,
        icon_goldmine,
        icon_flyingmachine,
        icon_boat,
        icon_destroyer,
        icon_battleship,
        icon_train,
        icon_build,
        icon_research,
        icon_attack,
        icon_stop,
        icon_patrol,
        icon_repair,
        icon_gather,
        icon_rallying_point,
        icon_cancel,
        icon_advance,
        icon_upgrade_to,
    ]
    for fn in gens:
        fn()
    print(f"done: {len(list(OUT.glob('*.png')))} png in {OUT}")
    print(f"done: {len(list(OUT_MAP.glob('*.png')))} png in {OUT_MAP}")


if __name__ == "__main__":
    main()
