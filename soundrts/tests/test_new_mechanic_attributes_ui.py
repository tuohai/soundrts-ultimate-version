# -*- coding: utf-8 -*-
"""五模组新增机制参数必须出现在属性界面里。

覆盖：WC3 金矿三参数（gather_slots / gather_max_workers /
gather_trip_interval_ms）、萃取建筑与耗尽产量、建筑燃烧、
英雄三维/复活/经验、击晕/顺劈/吸血、光环、变形/合并、打包架设、
真视/无敌/缠绕等状态开关，以及全部新标签的 13 语言 TTS 覆盖。
"""
import re
import sys
import warnings
from pathlib import Path
from types import SimpleNamespace

warnings.filterwarnings("ignore", category=DeprecationWarning)
sys.argv = ["pytest"]

import pytest

from soundrts import msgparts as mp
from soundrts.attributes.display_interface import DisplayInterface
from soundrts.attributes.equipment_abilities import EquipmentAbilities
from soundrts.lib.nofloat import PRECISION

ROOT = Path(__file__).resolve().parents[2]
LOCALES = ("ui", "ui-be", "ui-cs", "ui-de", "ui-es", "ui-fr", "ui-it",
           "ui-pl", "ui-pt-BR", "ui-ru", "ui-sk", "ui-vi", "ui-zh")

NEW_CONSTANTS = (
    "GATHER_SLOTS", "GATHER_MAX_WORKERS", "GATHER_TRIP_INTERVAL",
    "IS_AN_EXTRACTOR", "DEPLETED_PRODUCTION_QTY", "DEPOSIT_VOLUME",
    "UPKEEP_TIERS", "UPKEEP_RESOURCES", "IS_REVIVABLE", "REVIVAL_COST",
    "XP_THRESHOLDS", "HERO_ATTRIBUTE", "ATTR_BONUS", "HEAL_MANA_COST",
    "MANA_START", "SHIELD_START", "BURN_DAMAGE", "BURN_INTERVAL",
    "BURN_HP_THRESHOLD_PCT", "BASH_CHANCE_PERCENT", "BASH_DAMAGE_BONUS",
    "BASH_STUN_DURATION", "BASH_STUN_BUFF", "CLEAVE_PERCENT",
    "CLEAVE_RADIUS", "LIFESTEAL_PERCENT", "REFLECT_PERCENT",
    "MISS_CHANCE_PERCENT", "SPELL_VULN_PERCENT", "DAMAGE_TAKEN_PERCENT",
    "ATTACK_SLOW_PERCENT", "SPEED_SLOW_PERCENT", "BLOCK_RANGED",
    "BLOCK_REGEN", "STOP_ACTIONS", "INVULNERABLE", "ROOTED", "TRUE_SIGHT",
    "EXPLODE_HARM", "EXPLODE_RADIUS", "AURA_RADIUS", "AURA_BUFFS",
    "AURA_ENEMY", "AURA_INCLUDE_SELF", "DEBUFFS", "DEBUFF_RADIUS",
    "CAN_CHANGE_TO", "CAN_MERGE_INTO", "MERGE_TIME", "MORPH_AS_TRAIN",
    "PACKABLE", "SPAWN_PACKED", "UNPACK_TIME", "PACK_TIME", "PACKED_MDF",
    "PACKED_RDF", "TRANSPORT_PASSENGER_TYPES", "BUILDING_LAND_TYPE",
    "HP_REGEN_OUT_OF_COMBAT_DELAY", "MANA_REGEN_OUT_OF_COMBAT_DELAY",
    "INVISIBLE_EFFECT", "GATHER_WORKERS_NOW",
)


def _read_tts(path):
    table = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split(";", 1)[0].strip()
        head = re.match(r"^(\d+)\s+(.*)$", line)
        if head:
            table[int(head.group(1))] = head.group(2).strip()
    return table


def test_new_msgpart_ids_are_unique():
    ids = [getattr(mp, name)[0] for name in NEW_CONSTANTS]
    assert len(set(ids)) == len(ids)


@pytest.mark.parametrize("locale", LOCALES)
def test_every_locale_translates_new_labels(locale):
    table = _read_tts(ROOT / "res" / locale / "tts.txt")
    for name in NEW_CONSTANTS:
        tid = getattr(mp, name)[0]
        assert tid in table and table[tid], "%s missing %d (%s)" % (locale, tid, name)


class _ExtractorModel:
    is_a_building = True
    resource_type = "resource1"
    extraction_time = 1000
    extraction_qty = 8
    gather_slots = 3
    gather_max_workers = 0
    gather_trip_interval_ms = 0
    is_an_extractor = 1
    depleted_production_qty = 2
    deposit_volume = 1500
    burn_damage = 3 * PRECISION
    burn_interval = 1000
    burn_hp_threshold_pct = 33


class _ExtractorUnit:
    is_a_building = True
    model = _ExtractorModel()
    resource_qty = 1500


def _stub_interface():
    return SimpleNamespace(
        _get_resource_type_name=lambda t: t,
        _add_dynamic_gather_attributes=lambda *a: None,
        _calculate_modified_production_time=lambda u: None,
        _calculate_modified_production_qty=lambda u: 0,
    )


def test_extractor_building_shows_gather_and_burn_params():
    attrs = []
    EquipmentAbilities(_stub_interface()).add_building_resource_attributes(
        _ExtractorUnit(), attrs)
    labels = [a[1] for a in attrs]
    assert mp.GATHER_SLOTS in labels
    assert mp.IS_AN_EXTRACTOR in labels
    assert mp.DEPLETED_PRODUCTION_QTY in labels
    assert mp.DEPOSIT_VOLUME in labels
    assert mp.BURN_DAMAGE in labels
    assert mp.BURN_INTERVAL in labels
    assert mp.BURN_HP_THRESHOLD_PCT in labels
    # 无上限的采集参数不应出现
    assert mp.GATHER_MAX_WORKERS not in labels
    assert mp.GATHER_TRIP_INTERVAL not in labels


class _HeroModel:
    type_name = "paladin"
    is_a = ()
    hero_attributes = [["strength", "22", "2.5"], ["agility", "13", "1.5"]]
    attr_bonus = [["strength", "hp_max", "25", "mdg", "1"], ["agility", "mdf", "1"]]
    is_revivable = 1
    revival_time = 40 * PRECISION
    xp_thresholds = [200, 500, 900]
    revival_cost = [100 * PRECISION, 0]
    bash_chance_percent = 20
    bash_damage_bonus = 80
    bash_stun_ms = 1000
    bash_stun_buff = "wc3_bash_stun"
    cleave_percent = 35
    cleave_radius = 2
    lifesteal_percent = 30
    reflect_percent = 20
    aura_radius = 6
    aura_buffs = ["wc3_devotion"]
    can_change_to = ["bear"]
    cooldown = 8 * PRECISION


class _HeroUnit:
    model = _HeroModel()
    hero_attr_values = {"strength": 27.0, "agility": 13.0}


def test_hero_new_mechanics_show():
    di = DisplayInterface.__new__(DisplayInterface)
    attrs = []
    di._add_new_mechanic_attributes(_HeroUnit(), attrs)
    labels = [a[1] for a in attrs]
    assert mp.HERO_ATTRIBUTE + [" ", "strength"] in labels
    assert mp.ATTR_BONUS + [" ", "strength"] in labels
    assert mp.IS_REVIVABLE in labels
    assert mp.REVIVAL_TIME in labels
    assert mp.XP_THRESHOLDS in labels
    assert mp.REVIVAL_COST in labels
    assert mp.BASH_CHANCE_PERCENT in labels
    assert mp.BASH_DAMAGE_BONUS in labels
    assert mp.BASH_STUN_DURATION in labels
    assert mp.BASH_STUN_BUFF in labels
    assert mp.CLEAVE_PERCENT in labels
    assert mp.CLEAVE_RADIUS in labels
    assert mp.LIFESTEAL_PERCENT in labels
    assert mp.REFLECT_PERCENT in labels
    assert mp.AURA_RADIUS in labels
    assert mp.AURA_BUFFS in labels
    assert mp.CAN_CHANGE_TO in labels
    assert mp.COOLDOWN in labels


def test_plain_unit_shows_no_new_mechanic_rows():
    di = DisplayInterface.__new__(DisplayInterface)
    unit = SimpleNamespace(model=SimpleNamespace(type_name="footman", is_a=()))
    attrs = []
    di._add_new_mechanic_attributes(unit, attrs)
    labels = [a[1] for a in attrs]
    for const in (mp.HERO_ATTRIBUTE, mp.IS_REVIVABLE, mp.BASH_CHANCE_PERCENT,
                  mp.CLEAVE_PERCENT, mp.AURA_RADIUS, mp.CAN_CHANGE_TO):
        assert all(const not in (lbl if isinstance(lbl, list) else [lbl])
                   for lbl in labels)


def test_wc3_gold_mine_rules_carry_gather_params():
    import os

    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    from soundrts.lib import resource

    res = resource.res
    old = res.mods
    try:
        res.set_mods("warcraft3")
        from soundrts import definitions

        mine = definitions.rules.unit_class("gold_mine")
        assert mine is not None
        assert int(getattr(mine, "gather_slots", 0) or 0) == 1
        assert int(getattr(mine, "gather_max_workers", 0) or 0) == 5
        assert int(getattr(mine, "gather_trip_interval_ms", 0) or 0) == 1000

        # 矿床实例属性界面应播报这三行
        from soundrts.worldresource import Deposit

        probe = object.__new__(Deposit)
        probe.resource_type = "resource1"
        probe.type_name = "gold_mine"
        probe.qty = 10000
        probe.qty_max = 10000
        probe.extraction_time = 1000
        probe.extraction_qty = 10
        probe.gather_slots = 1
        probe.gather_max_workers = 5
        probe.gather_trip_interval_ms = 1000
        probe.resource_volume_max = 0
        probe.resource_volume_start = 0
        # count_workers... 在假实例上应安全地返回 0（无 world 引用时）
        attrs = []
        from soundrts.attributes.resource_display import ResourceDisplay

        parent = SimpleNamespace(
            _attributes_screen_attrs=attrs,
            _current_attribute_index=0,
            _current_sub_item_index=0,
            _bindings={},
            _in_attributes_screen=False,
            _original_bindings={},
            _get_resource_type_name=lambda t: t,
            main_display=SimpleNamespace(_display_current_attribute=lambda: None),
            key_bindings=SimpleNamespace(_setup_attributes_screen_bindings=lambda: None),
        )
        try:
            ResourceDisplay(parent)._show_resource_attributes(probe)
        except Exception:
            pass
        labels = [a[1] for a in parent._attributes_screen_attrs]
        assert mp.GATHER_SLOTS in labels
        assert mp.GATHER_MAX_WORKERS in labels
        assert mp.GATHER_TRIP_INTERVAL in labels
    finally:
        res.set_mods(old)
