# -*- coding: utf-8 -*-
"""检查新路径对按 v 播报长度的影响，以及性能开销。"""
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from soundrts.lib.resource import res

res.set_mods("aoe2")

from soundrts.definitions import rules, style
from soundrts.worldupgrade.effect_bonus_parse import researched_techs_for_unit


class FakePlayer:
    def __init__(self, upgrades):
        self.upgrades = list(upgrades)
        self.units = []
        self.faction = "britons"

    def level(self, name):
        return 1 if name in self.upgrades else 0


def make(type_name, player):
    cls = rules.unit_class(type_name)
    u = cls.__new__(cls)
    u.player = player
    return u


ALL = [
    "horse_collar", "heavy_plow", "crop_rotation", "wheelbarrow", "hand_cart",
    "loom", "sappers", "paper_money", "druzina", "inquisition", "treadmill_crane",
    "masonry", "architecture", "town_watch", "town_patrol", "fletching",
    "padded_archer_armor", "leather_archer_armor", "ring_archer_armor",
    "conscription", "iron_casting", "forging", "chain_mail_armor",
    "plate_mail_armor", "scale_mail_armor", "chain_barding_armor",
    "plate_barding_armor", "scale_barding_armor", "silk_armor", "husbandry",
    "stirrups", "squires", "tracking", "garland_wars", "heavily_armored",
    "bloodlines", "theocracy", "sanctity", "illumination", "fervor",
    "chemistry", "ballistics", "gunpowder", "heating",
]
p = FakePlayer(ALL)

print("=== 各单位按 v 会播报的科技 ===")
for tn in ("farm", "peasant", "archer", "knight", "aoe_knight", "town_center",
           "scorpion", "monk", "battering_ram", "ship"):
    if rules.unit_class(tn) is None:
        print(f"{tn}: (规则里没有)")
        continue
    u = make(tn, p)
    ups = u.upgrades
    titles = []
    for x in ups:
        titles += style.get(x, "title")
    print(f"{tn}: {len(ups)} 个科技 -> {ups}")
    print(f"    TTS: {titles}")

print("\n=== 性能 ===")
farm = make("farm", p)
t0 = time.perf_counter()
N = 2000
for _ in range(N):
    farm.upgrades
dt = (time.perf_counter() - t0) / N
print(f"farm.upgrades 单次耗时 {dt*1e6:.1f} us  ({len(p.upgrades)} 个已研究科技)")

t0 = time.perf_counter()
for _ in range(N):
    researched_techs_for_unit(farm, p.upgrades)
dt2 = (time.perf_counter() - t0) / N
print(f"researched_techs_for_unit 单次耗时 {dt2*1e6:.1f} us")
