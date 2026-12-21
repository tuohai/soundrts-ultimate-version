# -*- coding: utf-8 -*-
"""检查实际对局的单位类型（aoe_archer 等）在按 v 时会播报什么。"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from soundrts.lib.resource import res

res.set_mods("aoe2")

from soundrts.definitions import rules, style


class FakePlayer:
    def __init__(self, upgrades):
        self.upgrades = list(upgrades)
        self.units = []
        self.faction = "britons"

    def level(self, name):
        return 1 if name in self.upgrades else 0


def make(type_name, player):
    cls = rules.unit_class(type_name)
    if cls is None:
        return None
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
    "stirrups", "squires", "tracking", "garland_wars", "bloodlines",
    "theocracy", "sanctity", "illumination", "fervor",
    "chemistry", "ballistics", "gunpowder", "heating",
]
p = FakePlayer(ALL)

for tn in ("aoe_archer", "aoe_knight", "mangonel", "monk", "battering_ram",
           "scorpion", "barracks", "archery_range", "blacksmith", "stables",
           "mill", "monastery", "market", "castle", "scouttower"):
    u = make(tn, p)
    if u is None:
        print(f"{tn}: (规则里没有)")
        continue
    ups = u.upgrades
    print(f"{tn}: {ups}")

print()
print("aoe_archer expanded_is_a =", list(rules.unit_class("aoe_archer").expanded_is_a))
print("archer     expanded_is_a =", list(rules.unit_class("archer").expanded_is_a))
print("aoe_knight expanded_is_a =", list(rules.unit_class("aoe_knight").expanded_is_a))
print("knight     expanded_is_a =", list(rules.unit_class("knight").expanded_is_a))
