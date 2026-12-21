# -*- coding: utf-8 -*-
"""端到端验证：磨坊研究马轭后，农田按 v 会播报马轭。

流程：
1. 载入 aoe2 规则；
2. 造一个真实的 farm（Building 实例），挂到一个玩家；
3. 玩家 upgrades 里加上 horse_collar（模拟磨坊研究完成）；
4. 走 clientgameentity.properties 的 upgrades_status / description，
   看是否含 8255（马轭的 TTS id）。
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from soundrts.lib.resource import res

res.set_mods("aoe2")
res.load_rules_and_ai()

from soundrts.definitions import rules, style


class FakePlayer:
    def __init__(self, upgrades):
        self.upgrades = list(upgrades)
        self.units = []
        self.faction = "britons"

    def level(self, name):
        return 1 if name in self.upgrades else 0


def make_farm(player):
    cls = rules.unit_class("farm")
    b = cls.__new__(cls)
    b.player = player
    return b


# --- 1. 规则层面：马轭的目标列表确实是 farm -------------------------------
from soundrts.worldupgrade.effect_bonus_parse import (
    tech_target_rows,
    unit_matches_tech_targets,
)

hc = rules.unit_class("horse_collar")
rows = list(tech_target_rows(hc))
print("horse_collar rows:", rows)
assert ["farm"] in [list(t) for _b, t in rows]

farm_cls = rules.unit_class("farm")
print("farm.can_use      =", list(getattr(farm_cls, "can_use", ()) or ()))
print("farm.can_use_tech =", list(getattr(farm_cls, "can_use_tech", ()) or ()))
assert "horse_collar" not in list(getattr(farm_cls, "can_use_tech", ()) or ())

# --- 2. 未研究前不应列出 ---------------------------------------------------
p0 = FakePlayer([])
farm0 = make_farm(p0)
print("before research, farm.upgrades =", farm0.upgrades)
assert "horse_collar" not in farm0.upgrades

# --- 3. 研究后必须列出 -----------------------------------------------------
p1 = FakePlayer(["horse_collar", "masonry", "heavy_plow", "crop_rotation"])
farm1 = make_farm(p1)
ups = farm1.upgrades
print("after research, farm.upgrades =", ups)
assert "horse_collar" in ups
assert "heavy_plow" in ups
assert "crop_rotation" in ups
assert "masonry" in ups
assert ups.count("horse_collar") == 1

# --- 4. 播报文本 -----------------------------------------------------------
from soundrts.clientgameentity import properties as properties_module

print("style horse_collar title =", style.get("horse_collar", "title"))


class _View:
    def __init__(self, model):
        self.model = model

    def __getattr__(self, name):
        if name == "model":
            raise AttributeError(name)
        return getattr(self.model, name)


status = properties_module.EntityViewProperties.upgrades_status.fget(_View(farm1))
print("upgrades_status =", status)
assert "8255" in status, status

tts = (ROOT / "mods" / "aoe2" / "ui-zh" / "tts.txt").read_text(encoding="utf-8")
assert "8255 马轭" in tts

# --- 5. 非目标单位不能被这条路径授权 ---------------------------------------
peasant = rules.unit_class("peasant")
pv = peasant.__new__(peasant)
pv.player = p1
from soundrts.worldupgrade.effect_bonus_parse import researched_techs_for_unit

print("peasant target techs =", researched_techs_for_unit(pv, p1.upgrades))
print("peasant.upgrades =", pv.upgrades)

archer = rules.unit_class("archer")
av = archer.__new__(archer)
av.player = p1
assert "horse_collar" not in researched_techs_for_unit(av, p1.upgrades)

print("\nALL OK: 农田按 v 会列出马轭（8255）。")
