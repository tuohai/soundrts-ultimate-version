"""
显示接口模块
处理主要的显示逻辑和接口方法
"""

from .. import msgparts as mp
from ..lib.nofloat import PRECISION
from ..lib.msgs import format_signed_number, nb2msg, nb2msg_float
from ..clientmedia import voice
from ..definitions import style
from ..level_up_stats import LEVEL_UP_INT_STAT_ATTRS, LEVEL_UP_STAT_ATTRS
from .utils import (
    NAVIGABLE_ITEM_TYPES,
    get_stat_tts_name,
    normalize_nav_item,
    restore_sub_item_index,
)


class DisplayInterface:
    def __init__(self, main_interface, basic_attributes, build_rules_attributes,
                 equipment_abilities, combat_attributes):
        self.main_interface = main_interface
        self.basic_attributes = basic_attributes
        self.build_rules_attributes = build_rules_attributes
        self.equipment_abilities = equipment_abilities
        self.combat_attributes = combat_attributes
    
    def cmd_unit_attributes_screen(self):
        """打开单位或建筑的属性界面，显示单位的全部信息
        
        玩家可以通过按首字母直接跳转到对应属性：
        h - HP (生命值)
        m - MDG (近战伤害)
        r - RDG (远程伤害)
        d - MDF/RDF (防御值)
        s - 速度
        a - 攻击间隔/冷却
        """
        if not self.main_interface.group:
            voice.item(mp.NO_UNIT_CONTROLLED)
            return
        
        if len(self.main_interface.group) == 1:
            u = self.main_interface.dobjets[self.main_interface.group[0]]
            # 保存当前单位以供界面使用
            self.main_interface._attributes_screen_unit = u
            
            
            from ..worldresource import Deposit
            if isinstance(u, Deposit):
                self.main_interface._show_resource_attributes(u)
                return
            
            # 构建属性列表
            attrs = []
            self.populate_unit_attributes(u, attrs)
            
            # 保存属性列表以供界面使用
            self.main_interface._attributes_screen_attrs = attrs
            from .terrain_effective import current_terrain_type
            self.main_interface._attrs_terrain_type = current_terrain_type(u)
            
            # 显示标题和提示
            voice.item(u.title + mp.ATTRIBUTES + mp.PRESS_LETTER_FOR_INFO + mp.COMMA + mp.PRESS_ESC_TO_EXIT)
            
            # 检查是否有属性
            if not attrs:
                voice.item(mp.NO_ATTRIBUTES)
                return
            
            # 显示第一个属性开始
            self.main_interface._current_attribute_index = 0
            self.main_interface._current_sub_item_index = 0
            self._display_current_attribute()
            
            # 进入属性界面模式
            self.main_interface._in_attributes_screen = True
            
            # 保存原始按键绑定
            self.main_interface._original_bindings = self.main_interface._bindings
            
            # 创建新的按键绑定用于属性界面
            self.main_interface.key_bindings._setup_attributes_screen_bindings()
        else:
            # 如果选择了多个单位，显示数量
            voice.item(str(len(self.main_interface.group)) + mp.UNITS_SELECTED)
    
    def _add_remaining_attributes(self, u, attrs):
        """添加剩余的特殊属性"""
        # 最小伤害属性
        if hasattr(u.model, "mdg_minimal_damage") and u.model.mdg_minimal_damage > 0:
            mdg_minimal_damage_text = nb2msg_float(u.model.mdg_minimal_damage / PRECISION)
            if hasattr(mp, 'MDG_MINIMAL_DAMAGE'):
                attrs.append(("", mp.MDG_MINIMAL_DAMAGE, mdg_minimal_damage_text))
            else:
                attrs.append(("", ["近战最小伤害"], mdg_minimal_damage_text))
        
        if hasattr(u.model, "rdg_minimal_damage") and u.model.rdg_minimal_damage > 0:
            rdg_minimal_damage_text = nb2msg_float(u.model.rdg_minimal_damage / PRECISION)
            if hasattr(mp, 'RDG_MINIMAL_DAMAGE'):
                attrs.append(("", mp.RDG_MINIMAL_DAMAGE, rdg_minimal_damage_text))
            else:
                attrs.append(("", ["远程最小伤害"], rdg_minimal_damage_text))
        
        # 投射物属性（只在有投射物时显示）
        if hasattr(u.model, "mdg_projectile") and u.model.mdg_projectile:
            if hasattr(mp, 'MDG_PROJECTILE'):
                attrs.append(("", mp.MDG_PROJECTILE, mp.YES))
            else:
                attrs.append(("", ["近战投射物"], mp.YES))
            mdg_ps = int(getattr(u.model, "mdg_projectile_speed", 0) or 0)
            if not mdg_ps:
                mdg_ps = int(getattr(u.model, "projectile_speed", 0) or 0)
            if mdg_ps > 0:
                mdg_ps_text = nb2msg_float(mdg_ps / PRECISION)
                if hasattr(mp, "MDG_PROJECTILE_SPEED"):
                    attrs.append(("", mp.MDG_PROJECTILE_SPEED, mdg_ps_text))
                else:
                    attrs.append(("", ["近战投射物飞行速度"], mdg_ps_text))
        
        if hasattr(u.model, "rdg_projectile") and u.model.rdg_projectile:
            if hasattr(mp, 'RDG_PROJECTILE'):
                attrs.append(("", mp.RDG_PROJECTILE, mp.YES))
            else:
                attrs.append(("", ["远程投射物"], mp.YES))
            rdg_ps = int(getattr(u.model, "rdg_projectile_speed", 0) or 0)
            if not rdg_ps:
                rdg_ps = int(getattr(u.model, "projectile_speed", 0) or 0)
            if rdg_ps > 0:
                rdg_ps_text = nb2msg_float(rdg_ps / PRECISION)
                if hasattr(mp, "RDG_PROJECTILE_SPEED"):
                    attrs.append(("", mp.RDG_PROJECTILE_SPEED, rdg_ps_text))
                else:
                    attrs.append(("", ["远程投射物飞行速度"], rdg_ps_text))
        
        # 等级相关属性 - 每级增长（所有战斗属性均支持 <stat>_per_level）
        for stat in LEVEL_UP_STAT_ATTRS:
            per_level = getattr(u.model, f"{stat}_per_level", 0)
            if not per_level:
                continue
            if stat in LEVEL_UP_INT_STAT_ATTRS:
                per_level_text = nb2msg_float(per_level)
            else:
                per_level_text = nb2msg_float(per_level / PRECISION)
            stat_name = get_stat_tts_name(stat)
            per_level_label = mp.PER_LEVEL + stat_name + mp.GROWTH
            attrs.append(("", per_level_label, per_level_text))
        
        # 移除可传送属性显示（通常无需显示）
        # if hasattr(u.model, "is_teleportable") and u.model.is_teleportable:
        #     if hasattr(mp, 'IS_TELEPORTABLE'):
        #         attrs.append(("", mp.IS_TELEPORTABLE, mp.YES))
        #     else:
        #         attrs.append(("", ["可传送"], mp.YES))
        
        # 占地体积（格子容量 = 地图 square_width）
        if hasattr(u.model, "space") and u.model.space > 0:
            space_text = nb2msg_float(u.model.space / PRECISION)
            if hasattr(mp, "SPACE"):
                attrs.append(("", mp.SPACE, space_text))
            else:
                attrs.append(("", ["占地体积"], space_text))

        # 体积属性
        if hasattr(u.model, "transport_volume") and u.model.transport_volume > 0:
            transport_volume_text = nb2msg(u.model.transport_volume)
            if hasattr(mp, 'TRANSPORT_VOLUME'):
                attrs.append(("", mp.TRANSPORT_VOLUME, transport_volume_text))
            else:
                attrs.append(("", ["运输体积"], transport_volume_text))
        
        # 运输容量
        if hasattr(u.model, "transport_capacity") and u.model.transport_capacity > 0:
            transport_capacity_text = nb2msg(u.model.transport_capacity)
            attrs.append(("", mp.TRANSPORT_CAPACITY, transport_capacity_text))

        self._add_transport_container_attributes(u, attrs)
        self._add_new_mechanic_attributes(u, attrs)
        
        # 人口成本（只在大于1时显示）
        if hasattr(u.model, "population_cost") and u.model.population_cost > 1:
            pop_cost_text = nb2msg(u.model.population_cost)
            attrs.append(("", mp.POPULATION_COST_NAME, pop_cost_text))
        
        # 处理是否属于亡灵单位 - 只有在原始定义中明确设置时才显示
        if (hasattr(u.model, "__dict__") and "is_undead" in u.model.__dict__):
            is_undead_value = getattr(u.model, "is_undead", False)
            if is_undead_value:  # 只在为True时显示
                attrs.append(("", mp.IS_UNDEAD, mp.YES))
        
        # 只在True时显示的布尔属性
        if hasattr(u.model, "can_repair_ships") and u.model.can_repair_ships:
            attrs.append(("", mp.CAN_REPAIR_SHIPS, mp.YES))
        
        # 只对非建筑单位显示是否可修理（建筑默认都可修理，无需显示）
        if hasattr(u.model, "is_repairable") and u.model.is_repairable and not getattr(u.model, "is_a_building", False):
            attrs.append(("", mp.IS_REPAIRABLE, mp.YES))
        
        # 提供生存能力 (暂时跳过，msgparts中没有这个常量)
        # if hasattr(u.model, "provides_survival") and u.model.provides_survival:
        #     attrs.append(("", ["提供生存能力"], mp.YES))
        
        if hasattr(u.model, "can_repair") and u.model.can_repair:
            attrs.append(("", mp.CAN_REPAIR, mp.YES))



    # -- 五模组新增机制（WC1/2/3、星际1/2）的单位/建筑专属参数 --------------
    @staticmethod
    def _scalar_first(value, default=0):
        if isinstance(value, (list, tuple)):
            return value[0] if value else default
        return value if value is not None else default

    def _type_list_text(self, value):
        if not value:
            return None
        if isinstance(value, str):
            value = (value,)
        text = []
        for name in value:
            if not isinstance(name, str):
                name = str(name)
            if name.startswith("-"):
                name = name[1:]
            title = style.get(name, "title", warn_if_not_found=False)
            if title:
                if isinstance(title, list):
                    text.extend(title)
                else:
                    text.append(str(title))
            else:
                text.append(name)
            text.extend(mp.COMMA)
        if text and text[-1] in mp.COMMA:
            text = text[:-len(mp.COMMA)]
        return text or None

    def _add_new_mechanic_attributes(self, u, attrs):
        """英雄三维/复活、维护税、光环、击晕/顺劈/吸血、变形/合并、

        打包架设、真视/无敌/缠绕等新机制参数。数值语义按
        ``definitions.py`` 的属性集划分（PRECISION 尺度 / 原始整数 / 百分比）。
        """
        model = getattr(u, "model", u)

        def _num(name, default=0):
            v = self._scalar_first(getattr(model, name, None), default)
            try:
                return float(v)
            except (TypeError, ValueError):
                return default

        def _int(name, default=0):
            return int(_num(name, default))

        def _pct(name):
            v = _num(name, 0)
            if v:
                attrs.append(("", getattr(mp, name.upper(), [name]),
                              format_signed_number(int(v)) + mp.PERCENT))

        # 英雄主属性三行（attribute <name> <base> <每级>）：当前值取实例
        # hero_attr_values，缺省用 base（详情界面的类型代理也如此）。
        specs = {}
        for row in (getattr(model, "hero_attributes", None)
                    or getattr(model, "attribute", None) or ()):
            if isinstance(row, (list, tuple)) and len(row) >= 3:
                try:
                    specs[str(row[0])] = (float(row[1]), float(row[2]))
                except (TypeError, ValueError):
                    continue
        if specs:
            values = getattr(u, "hero_attr_values", None) or {}
            for name in sorted(specs):
                base, per_level = specs[name]
                current = values.get(name, base)
                try:
                    current = float(current)
                except (TypeError, ValueError):
                    current = base
                if current == int(current):
                    current_text = nb2msg(int(current))
                else:
                    current_text = nb2msg_float(current)
                grown = list(current_text) + [" "] + mp.PER_LEVEL + \
                    nb2msg_float(per_level) + mp.GROWTH
                attrs.append(("", mp.HERO_ATTRIBUTE + [" "] + [name], grown))

        # 每点主属性加成（attr_bonus <主属性> <stat> <amount> ...）
        bonuses = {}
        for row in (getattr(model, "hero_attribute_bonuses", None)
                    or getattr(model, "attr_bonus", None) or ()):
            if not isinstance(row, (list, tuple)) or len(row) < 3:
                continue
            owner = str(row[0])
            for stat, amount in zip(row[1::2], row[2::2]):
                try:
                    amount = float(amount)
                except (TypeError, ValueError):
                    continue
                bonuses.setdefault(owner, []).append((str(stat), amount))
        for owner in sorted(bonuses):
            parts = []
            for stat, amount in bonuses[owner]:
                label = get_stat_tts_name(stat)
                parts.extend(label if isinstance(label, list) else [str(label)])
                parts.extend(nb2msg_float(amount))
                parts.extend(mp.COMMA)
            if parts:
                attrs.append(("", mp.ATTR_BONUS + [" "] + [owner],
                              parts[:-len(mp.COMMA)]))

        # 复活/经验（WC3 英雄）
        if _int("is_revivable"):
            attrs.append(("", mp.IS_REVIVABLE, mp.YES))
        revival_time = _num("revival_time", 0)
        if revival_time > 0:
            attrs.append(("", mp.REVIVAL_TIME,
                          nb2msg_float(revival_time / PRECISION) + mp.SECONDS))
        xp_thresholds = getattr(model, "xp_thresholds", None) or ()
        if isinstance(xp_thresholds, (list, tuple)) and xp_thresholds:
            xp_text = []
            for value in xp_thresholds:
                try:
                    xp_text.extend(nb2msg(int(float(value))))
                except (TypeError, ValueError):
                    continue
                xp_text.extend(mp.COMMA)
            if xp_text:
                attrs.append(("", mp.XP_THRESHOLDS, xp_text[:-len(mp.COMMA)]))
        revival_cost = getattr(model, "revival_cost", None) or ()
        if isinstance(revival_cost, (list, tuple)) and revival_cost:
            cost_text = []
            for i, amount in enumerate(revival_cost):
                try:
                    amount = float(amount)
                except (TypeError, ValueError):
                    continue
                if amount <= 0:
                    continue
                cost_text.extend(nb2msg(int(amount / PRECISION)))
                rtitle = style.get("resource%d" % (i + 1), "title")
                if rtitle:
                    cost_text.extend(rtitle if isinstance(rtitle, list)
                                       else [str(rtitle)])
                cost_text.extend(mp.COMMA)
            if cost_text:
                attrs.append(("", mp.REVIVAL_COST, cost_text[:-len(mp.COMMA)]))

        # 人口维护税（WC3 parameters；全局经济参数，只在建筑上显示，避免每个单位重复播报）
        class _SkipUpkeep(Exception):
            pass

        try:
            if not getattr(model, "is_a_building", False):
                raise _SkipUpkeep
            from ..definitions import rules as _rules
            from ..world_upkeep import _pairs as _upkeep_pairs

            tiers = _upkeep_pairs(_rules.get("parameters", "upkeep_tiers"))
            if tiers:
                tier_text = []
                for threshold, tax in tiers:
                    tier_text.extend(nb2msg(int(threshold)))
                    tier_text.extend(mp.PERCENT)
                    tier_text.extend(nb2msg(int(tax)))
                    tier_text.extend(mp.PERCENT)
                    tier_text.extend(mp.COMMA)
                attrs.append(("", mp.UPKEEP_TIERS, tier_text[:-len(mp.COMMA)]))
            upkeep_res = _rules.get("parameters", "upkeep_resources") or ()
            res_text = self._type_list_text(
                (upkeep_res,) if isinstance(upkeep_res, str) else upkeep_res)
            if res_text:
                attrs.append(("", mp.UPKEEP_RESOURCES, res_text))
        except Exception:
            pass

        # 战斗机制百分比/数值
        _pct("bash_chance_percent")
        bash_bonus = _num("bash_damage_bonus", 0)
        if bash_bonus:
            attrs.append(("", mp.BASH_DAMAGE_BONUS,
                          nb2msg(int(bash_bonus))))
        bash_stun_ms = _num("bash_stun_ms", 0)
        if bash_stun_ms > 0:
            attrs.append(("", mp.BASH_STUN_DURATION,
                          nb2msg_float(round(bash_stun_ms / 1000.0, 1)) + mp.SECONDS))
        bash_buff = self._type_list_text(getattr(model, "bash_stun_buff", None))
        if bash_buff:
            attrs.append(("", mp.BASH_STUN_BUFF, bash_buff))
        _pct("cleave_percent")
        cleave_radius = _num("cleave_radius", 0)
        if cleave_radius:
            attrs.append(("", mp.CLEAVE_RADIUS, nb2msg(int(cleave_radius))))
        _pct("lifesteal_percent")
        _pct("reflect_percent")
        _pct("miss_chance_percent")
        _pct("spell_vuln_percent")
        _pct("damage_taken_percent")
        _pct("attack_slow_percent")
        _pct("speed_slow_percent")

        # 状态开关
        for flag, const in (
            ("block_ranged", mp.BLOCK_RANGED),
            ("block_regen", mp.BLOCK_REGEN),
            ("stop_actions", mp.STOP_ACTIONS),
            ("invulnerable", mp.INVULNERABLE),
            ("rooted", mp.ROOTED),
            ("true_sight", mp.TRUE_SIGHT),
            ("aura_enemy", mp.AURA_ENEMY),
            ("aura_include_self", mp.AURA_INCLUDE_SELF),
        ):
            if _int(flag):
                attrs.append(("", const, mp.YES))

        # 光环（WC3 光环 / 星际2 光环）
        aura_radius = _num("aura_radius", 0)
        if aura_radius:
            attrs.append(("", mp.AURA_RADIUS, nb2msg(int(aura_radius))))
        for field in ("aura_buffs", "aura_buff"):
            buff_text = self._type_list_text(getattr(model, field, None))
            if buff_text:
                attrs.append(("", mp.AURA_BUFFS, buff_text))
                break

        # 技能/效果附加减益与范围（风暴之锤等 debuffs/debuff_radius；
        # buffs 与 buff_radius 已有标签，数值在 _add_remaining_attributes 之外补这里）
        debuff_text = self._type_list_text(getattr(model, "debuffs", None))
        if debuff_text:
            attrs.append(("", mp.DEBUFFS, debuff_text))
        debuff_radius = _num("debuff_radius", 0)
        if debuff_radius:
            radius_tiles = debuff_radius / PRECISION if debuff_radius >= 100 else debuff_radius
            attrs.append(("", mp.DEBUFF_RADIUS,
                          nb2msg_float(radius_tiles)))
        buff_text = self._type_list_text(getattr(model, "buffs", None))
        if buff_text:
            attrs.append(("", mp.BUFFS, buff_text))
        buff_radius = _num("buff_radius", 0)
        if buff_radius:
            radius_tiles = buff_radius / PRECISION if buff_radius >= 100 else buff_radius
            attrs.append(("", mp.BUFF_RADIUS, nb2msg_float(radius_tiles)))

        # 变形 / 合成（德鲁伊变熊、双圣堂合成执政官）
        change_text = self._type_list_text(getattr(model, "can_change_to", None))
        if change_text:
            attrs.append(("", mp.CAN_CHANGE_TO, change_text))
        merge_text = self._type_list_text(getattr(model, "can_merge_into", None))
        if merge_text:
            attrs.append(("", mp.CAN_MERGE_INTO, merge_text))
        merge_time = _num("merge_time", 0)
        if merge_time > 0:
            attrs.append(("", mp.MERGE_TIME,
                          nb2msg_float(merge_time / PRECISION) + mp.SECONDS))
        if _int("morph_as_train"):
            attrs.append(("", mp.MORPH_AS_TRAIN, mp.YES))

        # 打包/架设（星际1 攻城坦克、AoE2 投石机）
        if _int("packable"):
            attrs.append(("", mp.PACKABLE, mp.YES))
        if _int("spawn_packed"):
            attrs.append(("", mp.SPAWN_PACKED, mp.YES))
        unpack_time = _num("unpack_time", 0)
        if unpack_time > 0:
            attrs.append(("", mp.UNPACK_TIME,
                          nb2msg_float(unpack_time / PRECISION) + mp.SECONDS))
        pack_time = _num("pack_time", 0)
        if pack_time > 0:
            attrs.append(("", mp.PACK_TIME,
                          nb2msg_float(pack_time / PRECISION) + mp.SECONDS))
        packed_mdf = _num("packed_mdf", 0)
        if packed_mdf:
            attrs.append(("", mp.PACKED_MDF,
                          nb2msg_float(packed_mdf / PRECISION)))
        packed_rdf = _num("packed_rdf", 0)
        if packed_rdf:
            attrs.append(("", mp.PACKED_RDF,
                          nb2msg_float(packed_rdf / PRECISION)))

        # 容器载客类型限制（星际2 运输机仅 ground 等）
        passenger_text = self._type_list_text(
            getattr(model, "transport_passenger_types", None))
        if passenger_text:
            attrs.append(("", mp.TRANSPORT_PASSENGER_TYPES, passenger_text))

        # 技能冷却（cooldown PRECISION 毫秒；已有 COOLDOWN 标签）
        cooldown = _num("cooldown", 0)
        if cooldown > 0:
            attrs.append(("", mp.COOLDOWN,
                          nb2msg_float(cooldown / PRECISION) + mp.SECONDS))

    def _normalize_transport_bonus(self, bonus):
        """将 load_bonus / passenger_bonus 规范为 {stat: value}（rules 中常为列表）。"""
        if isinstance(bonus, dict):
            return {str(k): v for k, v in bonus.items()}
        if isinstance(bonus, list):
            result = {}
            i = 0
            while i < len(bonus):
                if i + 1 < len(bonus):
                    try:
                        result[str(bonus[i])] = float(bonus[i + 1])
                    except (TypeError, ValueError):
                        pass
                i += 2
            return result
        return {}

    def _format_transport_bonus_value_parts(self, value):
        """格式化单个加成数值，避免小整数被 tts.txt 误解析为语音 ID。"""
        try:
            coerced = float(value)
        except (TypeError, ValueError):
            return [str(value)]
        if coerced == 0:
            return []
        if coerced == int(coerced):
            value_text = format_signed_number(int(coerced))
        else:
            value_text = format_signed_number(coerced, as_float=True)
        if coerced > 0:
            return ["+"] + value_text
        return value_text

    def _format_transport_bonus_dict(self, bonus):
        """格式化 load_bonus / passenger_bonus 为属性界面文本。"""
        bonus_text = []
        normalized = self._normalize_transport_bonus(bonus)
        for attr_name, value in normalized.items():
            attr_display_name = get_stat_tts_name(attr_name)
            if isinstance(attr_display_name, list):
                bonus_text.extend(attr_display_name)
            else:
                bonus_text.append(str(attr_display_name))
            bonus_text.extend(self._format_transport_bonus_value_parts(value))
            bonus_text.extend(mp.COMMA)
        if bonus_text and bonus_text[-1] in mp.COMMA:
            bonus_text = bonus_text[:-1]
        elif not normalized and bonus:
            bonus_text.append(str(bonus))
        return bonus_text

    def _format_passenger_attack_types(self, attack_types):
        """格式化 passenger_attack_types 为属性界面文本。"""
        attack_text = []
        if isinstance(attack_types, list):
            for unit_type in attack_types:
                unit_title = style.get(unit_type, "title")
                if unit_title:
                    if isinstance(unit_title, list):
                        attack_text.extend(unit_title)
                    else:
                        attack_text.append(str(unit_title))
                else:
                    attack_text.append(str(unit_type))
                attack_text.extend(mp.COMMA)
            if attack_text and attack_text[-1] in mp.COMMA:
                attack_text = attack_text[:-1]
        elif attack_types:
            unit_title = style.get(attack_types, "title")
            if unit_title:
                if isinstance(unit_title, list):
                    attack_text.extend(unit_title)
                else:
                    attack_text.append(str(unit_title))
            else:
                attack_text.append(str(attack_types))
        return attack_text

    def _add_transport_container_attributes(self, u, attrs):
        """运输容器：容器内可攻击单位、装载加成、乘客加成。

        仅对 transport_capacity > 0 的单位（真正的运输容器）显示这些属性。
        非运输建筑不应显示，即使其 class 在属性解析中错误地继承了
        passenger_attack_types（见 Building 的 class-attribute 污染问题）。
        """
        model = u.model

        transport_capacity = getattr(model, "transport_capacity", 0) or 0
        if transport_capacity <= 0:
            return

        passenger_attack_types = getattr(model, "passenger_attack_types", None)
        if passenger_attack_types:
            attack_text = self._format_passenger_attack_types(passenger_attack_types)
            if attack_text:
                attrs.append(("", mp.PASSENGER_ATTACK_TYPES, attack_text))

        load_bonus = getattr(model, "load_bonus", None)
        if load_bonus:
            load_bonus_text = self._format_transport_bonus_dict(load_bonus)
            if load_bonus_text:
                attrs.append(("", mp.LOAD_BONUS, load_bonus_text))

        passenger_bonus = getattr(model, "passenger_bonus", None)
        if passenger_bonus:
            passenger_bonus_text = self._format_transport_bonus_dict(passenger_bonus)
            if passenger_bonus_text:
                attrs.append(("", mp.PASSENGER_BONUS, passenger_bonus_text))

        attack_inside_chance = getattr(model, "attack_inside_chance", 0)
        if attack_inside_chance:
            attrs.append(
                ("", mp.ATTACK_INSIDE_CHANCE, nb2msg(attack_inside_chance) + mp.PERCENT)
            )

    def populate_tech_attributes(self, u, attrs, effect_formatter):
        """构建科技/技能/时代的完整属性列表。"""
        model = u.model

        if hasattr(model, "cost") and model.cost:
            cost_text = []
            for i, cost_value in enumerate(model.cost):
                if cost_value > 0:
                    cost_text.extend(nb2msg(int(cost_value / PRECISION)))
                    resource_title = style.get(f"resource{i + 1}", "title")
                    if resource_title:
                        if isinstance(resource_title, list):
                            cost_text.extend(resource_title)
                        else:
                            cost_text.append(str(resource_title))
                    cost_text.extend(mp.COMMA)
            if cost_text:
                attrs.append(("c", mp.COST, cost_text[:-len(mp.COMMA)]))

        if hasattr(model, "time_cost") and model.time_cost > 0:
            time_text = nb2msg_float(model.time_cost / 1000) + mp.SECONDS
            attrs.append(("t", mp.TIME, time_text))

        if hasattr(model, "population_cost") and model.population_cost > 0:
            pop_text = nb2msg(model.population_cost)
            attrs.append(("p", mp.POPULATION, pop_text))

        try:
            from ..worldrequirements import format_belonging_phase_titles

            phase_text = format_belonging_phase_titles(model)
            if phase_text:
                attrs.append(("", mp.BELONGS_TO_AGE, phase_text))
        except Exception:
            pass

        effect_rows = []
        if hasattr(model, "effect") and model.effect:
            effects = model.effect
            if isinstance(effects, list):
                if effects and isinstance(effects[0], list):
                    for effect_def in effects:
                        if effect_def:
                            effect_rows.extend(
                                effect_formatter._format_effect_attribute_rows(effect_def)
                            )
                else:
                    effect_rows.extend(
                        effect_formatter._format_effect_attribute_rows(effects)
                    )
        if hasattr(model, "phase_bonus") and model.phase_bonus:
            effect_rows.extend(
                effect_formatter._format_phase_bonus_attribute_rows(model.phase_bonus)
            )
        if effect_rows:
            effect_items = effect_formatter.effect_attribute_rows_to_items(effect_rows)
            if effect_items:
                attrs.append(("e", mp.EFFECT, ("EFFECT_ITEMS", effect_items)))

        if hasattr(model, "requirements") and model.requirements:
            from ..worldrequirements import format_clause_titles, parse_requirement_clauses

            req_text = []
            for clause in parse_requirement_clauses(model.requirements):
                clause_title = format_clause_titles(clause)
                if clause_title:
                    req_text.extend(clause_title)
                    req_text.extend(mp.COMMA)
            if req_text:
                attrs.append(("r", mp.REQUIREMENTS, req_text[:-len(mp.COMMA)]))

        phase_targets = effect_formatter._format_phase_targets_text(
            getattr(model, "phase_bonus_targets", None)
            or getattr(model, "phase_targets", None)
        )
        if phase_targets:
            attrs.append(("", mp.PHASE_TARGETS, phase_targets))

        if int(getattr(model, "units_auto_upgrade", 0) or 0):
            attrs.append(("", mp.UNITS_AUTO_UPGRADE, mp.YES))

        if hasattr(model, "can_upgrade_to") and model.can_upgrade_to:
            upgrade_text = []
            upgrades = model.can_upgrade_to
            if isinstance(upgrades, str):
                upgrades = [upgrades]
            for upgrade_type in upgrades:
                upgrade_title = style.get(upgrade_type, "title")
                if upgrade_title:
                    if isinstance(upgrade_title, list):
                        upgrade_text.extend(upgrade_title)
                    else:
                        upgrade_text.append(str(upgrade_title))
                else:
                    upgrade_text.append(str(upgrade_type))
                upgrade_text.extend(mp.COMMA)
            if upgrade_text:
                attrs.append(("", mp.CAN_UPGRADE_TO, upgrade_text[:-len(mp.COMMA)]))

    def populate_unit_attributes(self, u, attrs):
        """构建单位/建筑的完整属性列表（主界面与详情界面共用）。"""
        steps = [
            self.basic_attributes.add_basic_info_attributes,
            self.basic_attributes.add_healing_attributes,
            self.basic_attributes.add_regeneration_attributes,
            self.basic_attributes.add_harm_attributes,
            self.basic_attributes.add_movement_attributes,
            self.basic_attributes.add_basic_combat_attributes,
            self.basic_attributes.add_sight_attributes,
            self.basic_attributes.add_stealth_attributes,
            self.combat_attributes.add_attack_defense_attributes,
            self.combat_attributes.add_charge_attributes,
            self.equipment_abilities.add_weapon_attributes,
            self.equipment_abilities.add_formation_attributes,
            self.equipment_abilities.add_armor_attributes,
            self.equipment_abilities.add_inventory_attributes,
            self.equipment_abilities.add_status_attributes,
            self.equipment_abilities.add_unit_type_attributes,
            self.equipment_abilities.add_class_attributes,
            self.equipment_abilities.add_training_attributes,
            self.equipment_abilities.add_building_attributes,
            self.build_rules_attributes.add_build_rules_attributes,
            self.equipment_abilities.add_upgrade_attributes,
            self.equipment_abilities.add_research_attributes,
            self.equipment_abilities.add_advance_attributes,
            self.equipment_abilities.add_tech_skill_attributes,
            self.equipment_abilities.add_gather_attributes,
            self.equipment_abilities.add_building_resource_attributes,
            self.equipment_abilities.add_spawn_claim_attributes,
            self.equipment_abilities.add_production_attributes,
            self.combat_attributes.add_explode_attributes,
            self.combat_attributes.add_explode_vs_attributes,
            self.combat_attributes.add_target_attributes,
            self.combat_attributes.add_minimal_range_attributes,
            self.combat_attributes.add_ready_attributes,
            self.combat_attributes.add_damage_seq_attributes,
            self.combat_attributes.add_splash_decay_attributes,
            self.combat_attributes.add_splash_decay_vs_attributes,
            self.combat_attributes.add_pierce_line_attributes,
            self.combat_attributes.add_bounce_attributes,
            self.combat_attributes.add_terrain_modifier_attributes,
            self._add_remaining_attributes,
        ]
        for step in steps:
            try:
                step(u, attrs)
            except Exception:
                pass

    def refresh_attributes_for_terrain_if_needed(self):
        """单位换地形后重建属性列表，使 mdg 等显示即时修正。"""
        mi = self.main_interface
        if not getattr(mi, "_in_attributes_screen", False):
            return False
        if getattr(mi, "_in_detail_attributes_screen", False):
            return False
        u = getattr(mi, "_attributes_screen_unit", None)
        if u is None:
            return False
        from .terrain_effective import current_terrain_type

        terrain = current_terrain_type(u)
        if terrain == getattr(mi, "_attrs_terrain_type", object()):
            return False

        prev_name = None
        idx = getattr(mi, "_current_attribute_index", 0)
        attrs_old = getattr(mi, "_attributes_screen_attrs", None) or []
        if 0 <= idx < len(attrs_old):
            prev_name = attrs_old[idx][1]
        # Remember focused sub-item so rebuilding the list does not jump
        # back to the first item of a horizontally navigable row.
        prev_sub_index = getattr(mi, "_current_sub_item_index", 0)
        prev_sub_items = getattr(mi, "_current_attribute_sub_items", None) or []
        prev_sub_item = None
        try:
            if 0 <= int(prev_sub_index) < len(prev_sub_items):
                prev_sub_item = normalize_nav_item(prev_sub_items[int(prev_sub_index)])
        except Exception:
            prev_sub_item = None

        attrs = []
        self.populate_unit_attributes(u, attrs)
        mi._attributes_screen_attrs = attrs
        mi._attrs_terrain_type = terrain

        if prev_name is not None:
            for i, (_, name, _) in enumerate(attrs):
                if name == prev_name:
                    mi._current_attribute_index = i
                    break
            else:
                mi._current_attribute_index = min(idx, max(0, len(attrs) - 1))
        else:
            mi._current_attribute_index = min(idx, max(0, len(attrs) - 1))
        # Restore the same sub-item when the row is still navigable.
        new_items = []
        ci = mi._current_attribute_index
        if 0 <= ci < len(attrs):
            value = attrs[ci][2]
            if isinstance(value, tuple) and len(value) == 2 and value[0] in NAVIGABLE_ITEM_TYPES:
                new_items = value[1]
        if new_items:
            mi._current_sub_item_index = restore_sub_item_index(
                new_items, prev_sub_index, prev_sub_item)
            mi._current_attribute_sub_items = new_items
        else:
            mi._current_sub_item_index = 0
        return True

    def _display_current_attribute(self, show_attribute_name=True):
        """显示当前选中的属性
        
        Args:
            show_attribute_name: 是否显示属性名称，False时只显示值（用于子项导航）
        """
        self.refresh_attributes_for_terrain_if_needed()
        if self.main_interface._current_attribute_index < 0 or self.main_interface._current_attribute_index >= len(self.main_interface._attributes_screen_attrs):
            return
            
        _, name, value = self.main_interface._attributes_screen_attrs[self.main_interface._current_attribute_index]
        
        # 检查是否是特殊的可导航项目列表
        if isinstance(value, tuple) and len(value) == 2 and value[0] in NAVIGABLE_ITEM_TYPES:
            items = value[1]
            self.main_interface._current_attribute_sub_items = items
            
            if len(items) > 0:
                # 确保子项索引在有效范围内
                if self.main_interface._current_sub_item_index >= len(items):
                    self.main_interface._current_sub_item_index = 0
                elif self.main_interface._current_sub_item_index < 0:
                    self.main_interface._current_sub_item_index = len(items) - 1
                    
                current_item = normalize_nav_item(items[self.main_interface._current_sub_item_index])
                counter = [f" ({self.main_interface._current_sub_item_index + 1}/{len(items)})"]
                
                # 根据是否显示属性名称来构建输出
                if show_attribute_name:
                    # 显示："属性名: 当前项 , (x/总数)"
                    output = name + mp.COLON + current_item + mp.COMMA + counter
                else:
                    # 只显示当前项 , 编号
                    output = current_item + mp.COMMA + counter
                
                voice.item(output)
            else:
                # 空列表的情况
                if show_attribute_name:
                    voice.item(name + mp.COLON + mp.NO_SUCH_ATTRIBUTE)
                else:
                    voice.item(mp.NO_SUCH_ATTRIBUTE)
        else:
            # 普通属性
            self.main_interface._current_attribute_sub_items = []
            if show_attribute_name:
                voice.item(name + mp.COLON + value)
            else:
                voice.item(value)
    
    def _build_unit_attributes(self, u, attrs=None, is_detail_view=False):
        """构建单位属性列表 - 用于详情视图等特殊场合"""
        if attrs is None:
            attrs = []
        
        # 基础信息
        if hasattr(u, "hp") and hasattr(u, "hp_max"):
            attrs.append(("h", mp.HP, u.hp_status))
            
        # 简介
        unit_type_name = getattr(u, 'type_name', None) or getattr(u.model, 'type_name', None)
        if unit_type_name:
            intro = style.get(unit_type_name, "intro")
            if intro:
                if isinstance(intro, list):
                    attrs.append(("?", mp.INTRO, intro))
                else:
                    attrs.append(("?", mp.INTRO, [str(intro)]))
        
        # 速度
        if hasattr(u.model, "speed") and u.model.speed > 0:
            speed_text = nb2msg_float(u.model.speed / PRECISION)
            attrs.append(("s", mp.SPEED, speed_text))
        
        # 视野范围
        if hasattr(u.model, "sight_range") and u.model.sight_range > 0:
            sight_range_text = nb2msg_float(u.model.sight_range / 1000)
            attrs.append(("v", mp.SIGHT_RANGE, sight_range_text))
        
        # 基础战斗属性
        self.main_interface._add_bonus_attribute(attrs, u, "mdg", "m", mp.MELEE_DAMAGE, True)
        self.main_interface._add_bonus_attribute(attrs, u, "rdg", "r", mp.RANGE_DAMAGE, True)
        self.main_interface._add_bonus_attribute(attrs, u, "mdf", "d", mp.MELEE_DEFENSE, True)
        self.main_interface._add_bonus_attribute(attrs, u, "rdf", "", mp.RANGE_DEFENSE, True)

        from .basic_attributes import BasicAttributes

        src = BasicAttributes._attribute_source(u)
        menace_val = BasicAttributes._effective_menace(src)
        if menace_val > 0:
            attrs.append(("", mp.MENACE, nb2msg_float(menace_val / PRECISION)))
        
        # vs属性
        if hasattr(u.model, "mdg_vs") and u.model.mdg_vs:
            self.main_interface._add_vs_attribute(attrs, u.model.mdg_vs, "mdg", True)
        if hasattr(u.model, "rdg_vs") and u.model.rdg_vs:
            self.main_interface._add_vs_attribute(attrs, u.model.rdg_vs, "rdg", True)
        
        # 防御vs属性
        if hasattr(u.model, "mdf_vs") and u.model.mdf_vs:
            self.main_interface._add_vs_attribute(attrs, u.model.mdf_vs, "mdf", True)
        if hasattr(u.model, "rdf_vs") and u.model.rdf_vs:
            self.main_interface._add_vs_attribute(attrs, u.model.rdf_vs, "rdf", True)
        
        # 速度地形修正
        if hasattr(u.model, "speed_on_terrain") and u.model.speed_on_terrain:
            terrain_dict = u.model.speed_on_terrain
            if terrain_dict:
                terrain_text = []
                for terrain_type, speed_value in terrain_dict.items():
                    terrain_title = style.get(terrain_type, "title")
                    if terrain_title:
                        if isinstance(terrain_title, list):
                            terrain_text.extend(terrain_title)
                        else:
                            terrain_text.append(str(terrain_title))
                    else:
                        terrain_text.append(str(terrain_type))
                    
                    terrain_text.extend(mp.COLON)
                    terrain_text.extend(nb2msg_float(speed_value))
                    terrain_text.extend(mp.COMMA)
                
                if terrain_text:
                    # 移除最后一个逗号
                    terrain_text = terrain_text[:-1]
                    attrs.append(("", mp.SPEED_ON_TERRAIN, terrain_text))
        
        # 攻击间隔
        self.main_interface._add_bonus_attribute(attrs, u, "mdg_cd", "a", mp.MDG_CD, True)
        self.main_interface._add_bonus_attribute(attrs, u, "rdg_cd", "a", mp.RDG_CD, True)
        
        # 攻击射程
        self.main_interface._add_bonus_attribute(attrs, u, "mdg_range", "", mp.MDG_RANGE, True, divide_by_1000=True)
        self.main_interface._add_bonus_attribute(attrs, u, "rdg_range", "", mp.RDG_RANGE, True, divide_by_1000=True)
        
        # 更多战斗属性...
        self.main_interface._add_bonus_attribute(attrs, u, "mdg_crit", "", mp.MDG_CRIT, True)
        self.main_interface._add_bonus_attribute(attrs, u, "rdg_crit", "", mp.RDG_CRIT, True)
        self.main_interface._add_bonus_attribute(attrs, u, "mdg_crit_rate", "", mp.MDG_CRIT_RATE, False)
        self.main_interface._add_bonus_attribute(attrs, u, "rdg_crit_rate", "", mp.RDG_CRIT_RATE, False)
        
        # 穿透
        self.main_interface._add_bonus_attribute(attrs, u, "mdg_piercing", "", mp.MDG_PIERCING, True)
        self.main_interface._add_bonus_attribute(attrs, u, "rdg_piercing", "", mp.RDG_PIERCING, True)
        self.main_interface._add_bonus_attribute(attrs, u, "mdg_piercing_rate", "", mp.MDG_PIERCING_RATE, False)
        self.main_interface._add_bonus_attribute(attrs, u, "rdg_piercing_rate", "", mp.RDG_PIERCING_RATE, False)
        
        # 防御暴击
        self.main_interface._add_bonus_attribute(attrs, u, "mdf_crit_rate", "d", mp.MDF_CRIT_RATE, False)
        self.main_interface._add_bonus_attribute(attrs, u, "rdf_crit_rate", "", mp.RDF_CRIT_RATE, False)
        
        # 溅射
        self.main_interface._add_bonus_attribute(attrs, u, "mdg_splash", "", mp.MDG_SPLASH, True)
        self.main_interface._add_bonus_attribute(attrs, u, "rdg_splash", "", mp.RDG_SPLASH, True)
        self.main_interface._add_bonus_attribute(attrs, u, "mdg_radius", "", mp.MDG_RADIUS, True, divide_by_1000=True)
        self.main_interface._add_bonus_attribute(attrs, u, "rdg_radius", "", mp.RDG_RADIUS, True, divide_by_1000=True)

        try:
            self.build_rules_attributes.add_build_rules_attributes(u, attrs)
        except Exception:
            pass
        
        return attrs