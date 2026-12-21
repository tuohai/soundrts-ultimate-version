import math
import os
from . import msgparts as mp
from .lib.bindings import Bindings
from .lib.nofloat import PRECISION
from .clientmedia import voice
from . import parameters
from .lib.msgs import nb2msg, nb2msg_float
from .definitions import style
from .attributes.utils import get_stat_tts_name


class AttributesInterface:
    def __init__(self, interface):
        self.interface = interface
        # 属性界面相关变量初始化
        self._in_attributes_screen = False
        self._attributes_screen_unit = None
        self._attributes_screen_attrs = []
        self._current_attribute_index = -1
        self._original_bindings = None
        # 子项导航相关变量（用于可训练单位等复杂属性）
        self._current_sub_item_index = 0
        self._current_attribute_sub_items = []
        # 用于支持详细属性界面的返回功能
        self._in_detail_attributes_screen = False
        self._saved_attributes_state = None

    def _should_show_bonus(self, u, bonus_attr):
        """
        检查是否应该显示某个bonus属性
        
        显示条件：
        1. 必须定义了有effect apply_bonus的科技
        2. 研究科技之前（一旦科技研究完成就不会显示）
        
        参数:
        - u: 单位对象
        - bonus_attr: bonus属性名（如"mdg_bonus", "rdg_bonus"等）
        
        返回:
        - True: 应该显示bonus
        - False: 不应该显示bonus
        """
        # 如果单位没有玩家，不显示bonus
        if not hasattr(u, 'player') or not u.player:
            return False
        
        # 获取基础属性名（去掉_bonus后缀）
        base_attr = bonus_attr.replace("_bonus", "")
        
        try:
            from .definitions import rules
            
            # 遍历所有科技定义
            for tech_name in rules.classnames():
                tech_class = rules.unit_class(tech_name)
                if not tech_class:
                    continue
                
                # 检查科技是否有effect属性
                if not hasattr(tech_class, 'effect'):
                    continue
                
                effect = tech_class.effect
                if not effect:
                    continue
                
                # 处理多个effects的情况
                effects_to_check = []
                if isinstance(effect, list) and effect and isinstance(effect[0], list):
                    effects_to_check = effect
                else:
                    effects_to_check = [effect]
                
                # 检查每个effect
                for current_effect in effects_to_check:
                    if isinstance(current_effect, str):
                        effect_parts = current_effect.split()
                    else:
                        effect_parts = list(current_effect)
                    
                    # 检查是否为apply_bonus效果，并且影响到当前属性
                    if (len(effect_parts) >= 2 and 
                        effect_parts[0] == "apply_bonus" and 
                        base_attr in effect_parts[1:]):
                        
                        # 检查玩家是否已经研究了该科技
                        if tech_name in u.player.upgrades:
                            # 科技已研究，不显示bonus
                            return False
                        else:
                            # 科技未研究，但有相关的apply_bonus效果，显示bonus
                            return True
            
            # 没有找到相关的apply_bonus科技，不显示bonus
            return False
            
        except Exception as e:
            # 如果出现错误，默认不显示bonus
            print(f"检查bonus显示条件时出错: {e}")
            return False

    def _add_bonus_attribute(self, attrs, u, base_attr, display_key, display_msg, precision_divide=False, divide_by_1000=False):
        """
        抽象的bonus属性处理函数
        
        参数:
        - attrs: 属性列表
        - u: 单位对象
        - base_attr: 基础属性名 (如 "mdg", "mdf")
        - display_key: 显示按键 (如 "m", "d")
        - display_msg: 显示消息常量 (如 mp.MELEE_DAMAGE)
        - precision_divide: 是否需要除以PRECISION进行精度转换
        - divide_by_1000: 是否需要除以1000（如暴击倍率）
        """
        # 处理基础属性
        if hasattr(u.model, base_attr):
            base_value = getattr(u.model, base_attr, 0)
            if base_value > 0:
                if precision_divide:
                    text = nb2msg_float(base_value / PRECISION)
                elif divide_by_1000:
                    text = nb2msg_float(base_value / 1000)
                else:
                    text = nb2msg_float(base_value)
                attrs.append((display_key, display_msg, text))
        
        # 处理bonus属性
        bonus_attr = base_attr + "_bonus"
        if hasattr(u.model, bonus_attr):
            bonus_value = getattr(u.model, bonus_attr, 0)
            if bonus_value > 0:
                # 检查是否应该显示bonus
                if self._should_show_bonus(u, bonus_attr):
                    if precision_divide:
                        bonus_text = nb2msg_float(bonus_value / PRECISION)
                    elif divide_by_1000:
                        bonus_text = nb2msg_float(bonus_value / 1000)
                    else:
                        bonus_text = nb2msg_float(bonus_value)
                    
                    # 创建bonus显示消息
                    bonus_display_msg = display_msg + [" "] + mp.BONUS
                    attrs.append(("", bonus_display_msg, bonus_text))
        
        # 处理vs属性（对特定单位类型的加成）
        vs_attr = base_attr + "_vs"
        if hasattr(u.model, vs_attr):
            vs_dict = getattr(u.model, vs_attr, {})
            if vs_dict:
                self._add_vs_attribute(attrs, vs_dict, base_attr, precision_divide, divide_by_1000)
        
        # 处理bonus vs属性（bonus对特定单位类型的加成）
        bonus_vs_attr = base_attr + "_bonus_vs"
        if hasattr(u.model, bonus_vs_attr):
            bonus_vs_dict = getattr(u.model, bonus_vs_attr, {})
            if bonus_vs_dict:
                # 检查是否应该显示bonus vs属性
                if self._should_show_bonus(u, bonus_attr):
                    self._add_vs_attribute(attrs, bonus_vs_dict, base_attr + "_bonus", precision_divide, divide_by_1000)

    def _add_vs_attribute(self, attrs, vs_dict, attr_name, precision_divide=False, divide_by_1000=False):
        """处理vs属性的显示"""
        vs_text = []
        grouped_targets = {}
        
        for target_type, value in vs_dict.items():
            if precision_divide:
                value_float = value / PRECISION
            elif divide_by_1000:
                value_float = value / 1000
            else:
                value_float = value
                
            if value_float > 0:
                if value_float not in grouped_targets:
                    grouped_targets[value_float] = []
                grouped_targets[value_float].append(target_type)
        
        for value_float, target_types in grouped_targets.items():
            combined_text = []
            for target_type in target_types:
                target_title = style.get(target_type, "title")
                if target_title:
                    if isinstance(target_title, list):
                        combined_text.extend(target_title)
                    else:
                        combined_text.append(str(target_title))
                    combined_text.extend(mp.COMMA)
            
            if combined_text:
                combined_text = combined_text[:-1]  # 移除最后一个逗号
                combined_text.extend(nb2msg_float(value_float))
                combined_text.extend(mp.COMMA)
            vs_text.extend(mp.VERSUS)
            vs_text.extend(combined_text)
        
        if vs_text:
            vs_text = vs_text[:-1]  # 移除最后一个逗号
            # 根据属性名称选择合适的VS消息
            if "mdg" in attr_name:
                vs_msg = mp.MDG_VS
            elif "rdg" in attr_name:
                vs_msg = mp.RDG_VS
            elif "mdf" in attr_name:
                vs_msg = mp.MDF_VS
            elif "rdf" in attr_name:
                vs_msg = mp.RDF_VS
            else:
                vs_msg = mp.VERSUS
                
            if "bonus" in attr_name:
                vs_msg = vs_msg + [" "] + mp.BONUS
                
            attrs.append(("", vs_msg, vs_text))

    def _add_dynamic_gather_attributes(self, attrs, u, attr_prefix):
        """检测和添加动态采集属性（如gather_time_goldmine, gather_qty_woodcutter等）"""
        try:
            # 遍历单位模型的所有属性
            for attr_name in dir(u.model):
                # 跳过私有属性和方法
                if attr_name.startswith('_') or callable(getattr(u.model, attr_name, None)):
                    continue
                
                # 检查是否匹配目标前缀模式
                if attr_name.startswith(attr_prefix + "_"):
                    attr_value = getattr(u.model, attr_name, 0)
                    
                    # 只处理大于0的数值属性
                    if isinstance(attr_value, (int, float)) and attr_value > 0:
                        # 提取资源类型名称（去掉前缀部分）
                        resource_type = attr_name[len(attr_prefix) + 1:]  # +1 是为了去掉下划线
                        
                        # 获取资源类型的友好名称
                        resource_name = self._get_resource_type_name(resource_type)
                        
                        # 根据属性前缀选择合适的消息和格式
                        if attr_prefix == "gather_time":
                            # 采集时间：智能转换为秒并显示
                            # 如果值很大（>1000），可能是毫秒，需要除以1000
                            # 如果值较小（<=100），可能已经是秒
                            if attr_value > 1000:
                                time_seconds = round(attr_value / 1000.0, 1)
                            else:
                                time_seconds = round(attr_value, 1)
                            time_text = nb2msg_float(time_seconds) + mp.SECONDS
                            gather_msg = mp.GATHER_TIME + ["_"] + [resource_name]
                            attrs.append(("", gather_msg, time_text))
                            
                        elif attr_prefix == "gather_qty":
                            # 采集数量：直接显示数值
                            qty_text = nb2msg(attr_value)
                            gather_msg = mp.GATHER_QTY + ["_"] + [resource_name]
                            attrs.append(("", gather_msg, qty_text))
                            
        except Exception as e:
            # 如果遍历过程中出现错误，打印调试信息但不中断程序
            print(f"检测动态采集属性时出错: {e}")

    def _check_dynamic_gather_attribute(self, unit, attr_name, display_name):
        """检查并处理动态采集属性的用户查询"""
        try:
            # 检查是否是gather_time_xxx格式
            if attr_name.startswith("gather_time_"):
                resource_type = attr_name[12:]  # 去掉"gather_time_"前缀
                if hasattr(unit.model, attr_name):
                    attr_value = getattr(unit.model, attr_name, 0)
                    if attr_value > 0:
                        # 智能转换时间单位
                        if attr_value > 1000:
                            time_seconds = round(attr_value / 1000.0, 1)
                        else:
                            time_seconds = round(attr_value, 1)
                        resource_name = self._get_resource_type_name(resource_type)
                        gather_time_msg = mp.GATHER_TIME + ["_"] + [resource_name]
                        voice.item(gather_time_msg + mp.COLON + [str(time_seconds), "秒"])
                        return True
                    else:
                        resource_name = self._get_resource_type_name(resource_type)
                        gather_time_msg = mp.GATHER_TIME + ["_"] + [resource_name]
                        voice.item(gather_time_msg + mp.COLON + mp.NO_SUCH_ATTRIBUTE)
                        return True
            
            # 检查是否是gather_qty_xxx格式
            elif attr_name.startswith("gather_qty_"):
                resource_type = attr_name[11:]  # 去掉"gather_qty_"前缀
                if hasattr(unit.model, attr_name):
                    attr_value = getattr(unit.model, attr_name, 0)
                    if attr_value > 0:
                        resource_name = self._get_resource_type_name(resource_type)
                        gather_qty_msg = mp.GATHER_QTY + ["_"] + [resource_name]
                        voice.item(gather_qty_msg + mp.COLON + [str(attr_value)])
                        return True
                    else:
                        resource_name = self._get_resource_type_name(resource_type)
                        gather_qty_msg = mp.GATHER_QTY + ["_"] + [resource_name]
                        voice.item(gather_qty_msg + mp.COLON + mp.NO_SUCH_ATTRIBUTE)
                        return True
                        
            # 如果属性名看起来像资源类型，尝试查找对应的gather属性
            resource_name = self._get_resource_type_name(attr_name)
            if resource_name != attr_name:  # 说明找到了资源类型映射
                # 尝试查找gather_time_xxx属性
                gather_time_attr = f"gather_time_{attr_name}"
                if hasattr(unit.model, gather_time_attr):
                    time_value = getattr(unit.model, gather_time_attr, 0)
                    if time_value > 0:
                        # 智能转换时间单位
                        if time_value > 1000:
                            time_seconds = round(time_value / 1000.0, 1)
                        else:
                            time_seconds = round(time_value, 1)
                        gather_time_msg = mp.GATHER_TIME + ["_"] + [resource_name]
                        voice.item(gather_time_msg + mp.COLON + [str(time_seconds), "秒"])
                        return True
                
                # 尝试查找gather_qty_xxx属性
                gather_qty_attr = f"gather_qty_{attr_name}"
                if hasattr(unit.model, gather_qty_attr):
                    qty_value = getattr(unit.model, gather_qty_attr, 0)
                    if qty_value > 0:
                        gather_qty_msg = mp.GATHER_QTY + ["_"] + [resource_name]
                        voice.item(gather_qty_msg + mp.COLON + [str(qty_value)])
                        return True
                        
            return False
            
        except Exception as e:
            print(f"检查动态采集属性时出错: {e}")
            return False

    def _get_resource_type_name(self, resource_type):
        """动态获取资源类型的本地化名称（从rules和style中获取）"""
        try:
            # 首先尝试从style定义中获取资源类型的名称
            if hasattr(self, 'interface') and hasattr(self.interface, 'world'):
                # 如果world有resource_types_map，优先使用
                world = self.interface.world
                if hasattr(world, 'resource_types_map') and resource_type in world.resource_types_map:
                    return world.resource_types_map[resource_type].get("name", resource_type)
            
            # 尝试从style定义中获取title
            resource_title = style.get(resource_type, "title")
            if resource_title:
                if isinstance(resource_title, list):
                    return " ".join(str(x) for x in resource_title)
                else:
                    return str(resource_title)
            
            # 尝试从rules中获取类型定义
            try:
                from .definitions import rules
                # 尝试获取单位类定义
                unit_class = rules.unit_class(resource_type)
                if unit_class:
                    # 从style中获取该类型的title
                    type_title = style.get(resource_type, "title")
                    if type_title:
                        if isinstance(type_title, list):
                            return " ".join(str(x) for x in type_title)
                        else:
                            return str(type_title)
            except Exception:
                pass
            
            # 如果是标准的resource1, resource2格式，尝试从style获取对应的resource定义
            if resource_type.startswith("resource"):
                try:
                    resource_title = style.get(resource_type, "title")
                    if resource_title:
                        if isinstance(resource_title, list):
                            return " ".join(str(x) for x in resource_title)
                        else:
                            return str(resource_title)
                    
                    # 如果没有找到，尝试获取资源编号并生成默认名称
                    resource_num = int(resource_type.replace("resource", ""))
                    return f"资源{resource_num}"
                except ValueError:
                    pass
            
            # 如果是deposit类型，尝试从style获取对应的deposit定义
            if resource_type.startswith("deposit"):
                try:
                    deposit_title = style.get(resource_type, "title")
                    if deposit_title:
                        if isinstance(deposit_title, list):
                            return " ".join(str(x) for x in deposit_title)
                        else:
                            return str(deposit_title)
                    
                    # 如果没有找到，尝试获取矿床编号并生成默认名称
                    deposit_num = int(resource_type.replace("deposit", ""))
                    return f"矿床{deposit_num}"
                except ValueError:
                    pass
            
            # 尝试处理复合类型（如wood_deposit, gold_mine等）
            # 首先检查是否有下划线分隔的复合类型
            if "_" in resource_type:
                parts = resource_type.split("_")
                if len(parts) == 2:
                    base_type, suffix = parts
                    
                    # 尝试从style获取基础类型的名称
                    base_title = style.get(base_type, "title")
                    if base_title:
                        if isinstance(base_title, list):
                            base_name = " ".join(str(x) for x in base_title)
                        else:
                            base_name = str(base_title)
                        
                        # 根据后缀添加适当的描述
                        if suffix in ["deposit", "mine"]:
                            return base_name + "矿床"
                        elif suffix == "well":
                            return base_name + "井"
                        elif suffix == "mill":
                            return base_name + "厂"
                        elif suffix == "farm":
                            return base_name + "农场"
                        else:
                            return base_name + "_" + suffix
            
            # 尝试处理以特定后缀结尾的类型
            if resource_type.endswith("mine"):
                base_type = resource_type[:-4]  # 去掉"mine"
                base_title = style.get(base_type, "title")
                if base_title:
                    if isinstance(base_title, list):
                        base_name = " ".join(str(x) for x in base_title)
                    else:
                        base_name = str(base_title)
                    return base_name + "矿"
                else:
                    return resource_type + "矿"
            
            if resource_type.endswith("well"):
                base_type = resource_type[:-4]  # 去掉"well"
                base_title = style.get(base_type, "title")
                if base_title:
                    if isinstance(base_title, list):
                        base_name = " ".join(str(x) for x in base_title)
                    else:
                        base_name = str(base_title)
                    return base_name + "井"
                else:
                    return resource_type + "井"
            
            if resource_type.endswith("mill"):
                base_type = resource_type[:-4]  # 去掉"mill"
                base_title = style.get(base_type, "title")
                if base_title:
                    if isinstance(base_title, list):
                        base_name = " ".join(str(x) for x in base_title)
                    else:
                        base_name = str(base_title)
                    return base_name + "厂"
                else:
                    return resource_type + "厂"
            
            # 如果都没有找到，返回原始类型名称
            return resource_type
            
        except Exception:
            # 如果出现任何错误，返回原始资源类型名称
            return resource_type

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
        if not self.group:
            voice.item(mp.NO_UNIT_CONTROLLED)
            return
        
        if len(self.group) == 1:
            u = self.dobjets[self.group[0]]
            # 保存当前单位以供界面使用
            self._attributes_screen_unit = u
            
            # 检查是否是资源类型（Deposit 或 Resource）
            from .worldresource import Deposit, Resource
            if isinstance(u, (Deposit, Resource)):
                self._show_resource_attributes(u)
                return
            
            # 构建属性列表
            attrs = []
            
            # 基本信息
            if hasattr(u, "hp") and hasattr(u, "hp_max"):
                attrs.append(("h", mp.HP, u.hp_status))
                
                # 魔法值/能量
                if hasattr(u, "mana") and hasattr(u, "mana_max") and u.mana_max > 0:
                    attrs.append(("n", mp.MANA, u.mana_status))
            
            # 单位简介
            from .definitions import style
            unit_type_name = getattr(u, 'type_name', None) or getattr(u.model, 'type_name', None)
            if unit_type_name:
                intro = style.get(unit_type_name, "intro")
                if intro:
                    if isinstance(intro, list):
                        attrs.append(("i", mp.INTRO, intro))
                    else:
                        attrs.append(("i", mp.INTRO, [str(intro)]))
                
            # 提供人口
            if hasattr(u.model, "population_provided") and u.model.population_provided > 0:
                pop_provided_text = nb2msg(u.model.population_provided)
                attrs.append(("", mp.POPULATION_PROVIDED, pop_provided_text))
            
            # 治疗能力
            if hasattr(u.model, "heal_level") and u.model.heal_level > 0:
                heal_level_text = nb2msg_float(u.model.heal_level / PRECISION)
                attrs.append(("", mp.HEAL_LEVEL, heal_level_text))
            
            # 船只修理能力
            if hasattr(u.model, "can_repair_ships") and u.model.can_repair_ships > 0:
                can_repair_ships_text = mp.YES if u.model.can_repair_ships else mp.NO
                attrs.append(("", mp.CAN_REPAIR_SHIPS, can_repair_ships_text))
            
            # 使用抽象函数处理各种伤害和防御属性
            self._add_bonus_attribute(attrs, u, "mdg", "m", mp.MELEE_DAMAGE, True)
            self._add_bonus_attribute(attrs, u, "rdg", "r", mp.RANGE_DAMAGE, True)
            self._add_bonus_attribute(attrs, u, "mdf", "d", mp.MELEE_DEFENSE, True)
            self._add_bonus_attribute(attrs, u, "rdf", "f", mp.RANGE_DEFENSE, True)
            
            # 处理暴击相关属性
            self._add_bonus_attribute(attrs, u, "mdg_crit", "m", mp.MDG_CRIT, False, True)
            self._add_bonus_attribute(attrs, u, "rdg_crit", "", mp.RDG_CRIT, False, True)
            self._add_bonus_attribute(attrs, u, "mdg_crit_rate", "m", mp.MDG_CRIT_RATE, False)
            self._add_bonus_attribute(attrs, u, "rdg_crit_rate", "", mp.RDG_CRIT_RATE, False)
            
            # 处理穿甲相关属性
            self._add_bonus_attribute(attrs, u, "mdg_piercing", "", mp.MDG_PIERCING, False)
            self._add_bonus_attribute(attrs, u, "rdg_piercing", "", mp.RDG_PIERCING, False)
            self._add_bonus_attribute(attrs, u, "mdg_piercing_rate", "", mp.MDG_PIERCING_RATE, False)
            self._add_bonus_attribute(attrs, u, "rdg_piercing_rate", "", mp.RDG_PIERCING_RATE, False)
            
            # 处理防御相关的抗性属性
            self._add_bonus_attribute(attrs, u, "mdf_crit_rate", "d", mp.MDF_CRIT_RATE, False)
            self._add_bonus_attribute(attrs, u, "rdf_crit_rate", "", mp.RDF_CRIT_RATE, False)
            
            # 处理速度和其他精度属性
            self._add_bonus_attribute(attrs, u, "speed", "s", mp.SPEED, True)
            
            # 处理单位在各种地形上的移动速度
            if hasattr(u.model, "speed_on_terrain") and u.model.speed_on_terrain:
                speed_terrain_list = getattr(u.model, "speed_on_terrain", [])
                if speed_terrain_list:
                    from .definitions import style
                    terrain_text = []
                    # 处理地形速度列表，格式为[地形类型, 速度值, 地形类型, 速度值, ...]
                    for i in range(0, len(speed_terrain_list), 2):
                        if i + 1 < len(speed_terrain_list):
                            terrain_type = speed_terrain_list[i]
                            speed_value = speed_terrain_list[i + 1]
                            # 获取地形类型的标题
                            terrain_title = style.get(terrain_type, "title") or [terrain_type]
                            # 将速度值转换为合适的格式
                            try:
                                # 尝试将速度值转换为数字并乘以1000
                                if isinstance(speed_value, (int, float)):
                                    speed_text = nb2msg_float(speed_value)
                                else:
                                    # 如果是字符串，尝试转换为整数
                                    speed_text = nb2msg_float(int(speed_value))
                            except (ValueError, TypeError):
                                # 如果转换失败，直接显示原始值
                                speed_text = [str(speed_value)]
                            
                            terrain_text.extend(terrain_title)
                            terrain_text.extend(mp.COLON)
                            terrain_text.extend(speed_text)
                            terrain_text.extend(mp.COMMA)
                    
                    if terrain_text:
                        # 移除最后一个逗号
                        terrain_text = terrain_text[:-1]
                        attrs.append(("", mp.SPEED_ON_TERRAIN, terrain_text))

            # 处理是否属于亡灵单位 - 只有在原始定义中明确设置时才显示
            if (hasattr(u.model, "__dict__") and "is_undead" in u.model.__dict__):
                is_undead_value = getattr(u.model, "is_undead", False)
                is_undead_text = mp.YES if is_undead_value else mp.NO
                attrs.append(("", mp.IS_UNDEAD, is_undead_text))

            # 处理冷却时间属性
            self._add_bonus_attribute(attrs, u, "mdg_cd", "a", mp.MDG_CD, True)
            self._add_bonus_attribute(attrs, u, "rdg_cd", "a", mp.RDG_CD, True)
            
            # 处理攻击范围属性
            self._add_bonus_attribute(attrs, u, "mdg_range", "m", mp.MDG_RANGE, True)
            self._add_bonus_attribute(attrs, u, "rdg_range", "r", mp.RANGED_RANGE, True)
            
            # 处理覆盖和闪避属性
            self._add_bonus_attribute(attrs, u, "mdg_cover", "", mp.MDG_COVER, True)
            self._add_bonus_attribute(attrs, u, "rdg_cover", "", mp.RDG_COVER, True)
            self._add_bonus_attribute(attrs, u, "mdg_dodge", "", mp.MDG_DODGE, True)
            self._add_bonus_attribute(attrs, u, "rdg_dodge", "", mp.RDG_DODGE, True)
            
            # 处理溅射伤害属性
            self._add_bonus_attribute(attrs, u, "mdg_splash", "", mp.MDG_SPLASH, True)
            self._add_bonus_attribute(attrs, u, "rdg_splash", "", mp.RDG_SPLASH, True)
            self._add_bonus_attribute(attrs, u, "mdg_radius", "", mp.MDG_RADIUS, True)
            self._add_bonus_attribute(attrs, u, "rdg_radius", "", mp.RDG_RADIUS, True)
            
            # 处理冲锋相关属性
            self._add_bonus_attribute(attrs, u, "charge_mdg", "", mp.CHARGE_MDG, True)
            self._add_bonus_attribute(attrs, u, "charge_rdg", "", mp.CHARGE_RDG, True)
            self._add_bonus_attribute(attrs, u, "charge_mdg_cd", "", mp.CHARGE_MDG_CD, True)
            self._add_bonus_attribute(attrs, u, "charge_rdg_cd", "", mp.CHARGE_RDG_CD, True)
            
            # 处理冲锋距离属性
            if hasattr(u.model, "charge_mdg_dist") and u.model.charge_mdg_dist > 0:
                charge_mdg_dist_text = nb2msg_float(u.model.charge_mdg_dist/1000)  # 转换为格子单位
                attrs.append(("", mp.CHARGE_MDG_DIST, charge_mdg_dist_text))
            
            if hasattr(u.model, "charge_rdg_dist") and u.model.charge_rdg_dist > 0:
                charge_rdg_dist_text = nb2msg_float(u.model.charge_rdg_dist/1000)  # 转换为格子单位
                attrs.append(("", mp.CHARGE_RDG_DIST, charge_rdg_dist_text))

            if hasattr(u.model, "charge_mdg_min_dist") and u.model.charge_mdg_min_dist > 0:
                charge_mdg_min_dist_text = nb2msg_float(u.model.charge_mdg_min_dist/1000)
                attrs.append(("", mp.CHARGE_MDG_MIN_DIST, charge_mdg_min_dist_text))

            if hasattr(u.model, "charge_rdg_min_dist") and u.model.charge_rdg_min_dist > 0:
                charge_rdg_min_dist_text = nb2msg_float(u.model.charge_rdg_min_dist/1000)
                attrs.append(("", mp.CHARGE_RDG_MIN_DIST, charge_rdg_min_dist_text))
            
            # 处理冲锋溅射相关属性
            self._add_bonus_attribute(attrs, u, "charge_mdg_splash", "", mp.CHARGE_MDG_SPLASH, True)
            self._add_bonus_attribute(attrs, u, "charge_rdg_splash", "", mp.CHARGE_RDG_SPLASH, True)
            
            # 处理冲锋溅射半径属性
            if hasattr(u.model, "charge_mdg_radius") and u.model.charge_mdg_radius > 0:
                charge_mdg_radius_text = nb2msg_float(u.model.charge_mdg_radius/1000)  # 转换为格子单位
                attrs.append(("", mp.CHARGE_MDG_RADIUS, charge_mdg_radius_text))
            
            if hasattr(u.model, "charge_rdg_radius") and u.model.charge_rdg_radius > 0:
                charge_rdg_radius_text = nb2msg_float(u.model.charge_rdg_radius/1000)  # 转换为格子单位
                attrs.append(("", mp.CHARGE_RDG_RADIUS, charge_rdg_radius_text))
            
            # 处理冲锋溅射衰减最小值属性
            self._add_bonus_attribute(attrs, u, "charge_mdg_splash_decay_min", "", mp.CHARGE_MDG_SPLASH_DECAY_MIN, True)
            self._add_bonus_attribute(attrs, u, "charge_rdg_splash_decay_min", "", mp.CHARGE_RDG_SPLASH_DECAY_MIN, True)
            
            # 处理OP冲锋相关属性
            self._add_bonus_attribute(attrs, u, "op_charge_mdg", "", mp.OP_CHARGE_MDG, True)
            self._add_bonus_attribute(attrs, u, "op_charge_rdg", "", mp.OP_CHARGE_RDG, True)
            
            # 处理OP冲锋冷却时间属性
            if hasattr(u.model, "op_charge_mdg_cd") and u.model.op_charge_mdg_cd > 0:
                op_charge_mdg_cd_text = nb2msg_float(u.model.op_charge_mdg_cd/1000)  # 转换为秒
                attrs.append(("", mp.OP_CHARGE_MDG_CD, op_charge_mdg_cd_text))
            
            if hasattr(u.model, "op_charge_rdg_cd") and u.model.op_charge_rdg_cd > 0:
                op_charge_rdg_cd_text = nb2msg_float(u.model.op_charge_rdg_cd/1000)  # 转换为秒
                attrs.append(("", mp.OP_CHARGE_RDG_CD, op_charge_rdg_cd_text))
            
            # 处理OP冲锋距离属性
            if hasattr(u.model, "op_charge_mdg_dist") and u.model.op_charge_mdg_dist > 0:
                op_charge_mdg_dist_text = nb2msg_float(u.model.op_charge_mdg_dist/1000)  # 转换为格子单位
                attrs.append(("", mp.OP_CHARGE_MDG_DIST, op_charge_mdg_dist_text))
            
            if hasattr(u.model, "op_charge_rdg_dist") and u.model.op_charge_rdg_dist > 0:
                op_charge_rdg_dist_text = nb2msg_float(u.model.op_charge_rdg_dist/1000)  # 转换为格子单位
                attrs.append(("", mp.OP_CHARGE_RDG_DIST, op_charge_rdg_dist_text))
            
            # 处理视野和检测相关属性
            self._add_bonus_attribute(attrs, u, "sight_range", "", mp.SIGHT_RANGE, True)
            if hasattr(mp, 'DETECTION_RANGE'):
                self._add_bonus_attribute(attrs, u, "detection_range", "", mp.DETECTION_RANGE, True)
            
            # 修理能力
            if hasattr(u.model, "can_repair") and u.model.can_repair > 0:
                can_repair_text = mp.YES if u.model.can_repair else mp.NO
                attrs.append(("", mp.CAN_REPAIR, can_repair_text))
            
            # 采集能力
            if hasattr(u.model, "can_gather") and u.model.can_gather:
                # 显示基础采集能力
                if isinstance(u.model.can_gather, list):
                    gather_items = []
                    for resource_type in u.model.can_gather:
                        # 获取资源类型的本地化名称
                        resource_name = self._get_resource_type_name(resource_type)
                        gather_items.append([resource_name])
                    
                    if gather_items:
                        # 保存为特殊格式，用 "CAN_GATHER_ITEMS" 标记这是可导航的项目列表
                        attrs.append(("g", mp.CAN_GATHER, ("CAN_GATHER_ITEMS", gather_items)))
                
                # 显示采集时间
                if hasattr(u.model, "gather_time") and u.model.gather_time:
                    if isinstance(u.model.gather_time, dict):
                        # 按资源类型显示采集时间
                        for resource_type, time_value in u.model.gather_time.items():
                            if time_value > 0:
                                # 智能转换时间单位
                                if time_value > 1000:
                                    time_seconds = round(time_value / 1000.0, 1)
                                else:
                                    time_seconds = round(time_value, 1)
                                time_text = nb2msg_float(time_seconds) + mp.SECONDS
                                resource_name = self._get_resource_type_name(resource_type)
                                # 使用更明确的格式："采集时间_资源名"
                                gather_time_msg = mp.GATHER_TIME + ["_"] + [resource_name]
                                attrs.append(("", gather_time_msg, time_text))
                    elif isinstance(u.model.gather_time, (int, float)):
                        # 单一采集时间值，结合can_gather信息显示
                        # 智能转换时间单位
                        if u.model.gather_time > 1000:
                            time_seconds = round(u.model.gather_time / 1000.0, 1)
                        else:
                            time_seconds = round(u.model.gather_time, 1)
                        time_text = nb2msg_float(time_seconds) + mp.SECONDS
                        
                        # 检查can_gather来确定采集的资源类型
                        if hasattr(u.model, "can_gather") and u.model.can_gather:
                            if isinstance(u.model.can_gather, list) and len(u.model.can_gather) == 1:
                                # 只有一种采集类型，显示具体的采集时间
                                resource_type = u.model.can_gather[0]
                                resource_name = self._get_resource_type_name(resource_type)
                                gather_time_msg = mp.GATHER_TIME + ["_"] + [resource_name]
                                attrs.append(("", gather_time_msg, time_text))
                            elif isinstance(u.model.can_gather, list) and len(u.model.can_gather) > 1:
                                # 多种采集类型，但只有一个时间值，为每种类型显示相同时间
                                for resource_type in u.model.can_gather:
                                    resource_name = self._get_resource_type_name(resource_type)
                                    gather_time_msg = mp.GATHER_TIME + ["_"] + [resource_name]
                                    attrs.append(("", gather_time_msg, time_text))
                            else:
                                # can_gather不是列表格式，显示通用采集时间
                                attrs.append(("", mp.GATHER_TIME, time_text))
                        else:
                            # 没有can_gather信息，显示通用采集时间
                            attrs.append(("", mp.GATHER_TIME, time_text))
                
                # 显示采集数量
                if hasattr(u.model, "gather_qty") and u.model.gather_qty:
                    if isinstance(u.model.gather_qty, dict):
                        # 按资源类型显示采集数量
                        for resource_type, qty_value in u.model.gather_qty.items():
                            if qty_value > 0:
                                qty_text = nb2msg(qty_value)
                                resource_name = self._get_resource_type_name(resource_type)
                                # 使用更明确的格式："采集数量_资源名"
                                gather_qty_msg = mp.GATHER_QTY + ["_"] + [resource_name]
                                attrs.append(("", gather_qty_msg, qty_text))
                    elif isinstance(u.model.gather_qty, (int, float)):
                        # 单一采集数量值，结合can_gather信息显示
                        qty_text = nb2msg(u.model.gather_qty)
                        
                        # 检查can_gather来确定采集的资源类型
                        if hasattr(u.model, "can_gather") and u.model.can_gather:
                            if isinstance(u.model.can_gather, list) and len(u.model.can_gather) == 1:
                                # 只有一种采集类型，显示具体的采集数量
                                resource_type = u.model.can_gather[0]
                                resource_name = self._get_resource_type_name(resource_type)
                                gather_qty_msg = mp.GATHER_QTY + ["_"] + [resource_name]
                                attrs.append(("", gather_qty_msg, qty_text))
                            elif isinstance(u.model.can_gather, list) and len(u.model.can_gather) > 1:
                                # 多种采集类型，但只有一个数量值，为每种类型显示相同数量
                                for resource_type in u.model.can_gather:
                                    resource_name = self._get_resource_type_name(resource_type)
                                    gather_qty_msg = mp.GATHER_QTY + ["_"] + [resource_name]
                                    attrs.append(("", gather_qty_msg, qty_text))
                            else:
                                # can_gather不是列表格式，显示通用采集数量
                                attrs.append(("", mp.GATHER_QTY, qty_text))
                        else:
                            # 没有can_gather信息，显示通用采集数量
                            attrs.append(("", mp.GATHER_QTY, qty_text))
                
                # 显示deposit相关信息
                if hasattr(u.model, "can_gather_deposit") and u.model.can_gather_deposit:
                    # 显示能够采集的矿床类型
                    if isinstance(u.model.can_gather_deposit, list):
                        deposit_types_text = []
                        for deposit_type in u.model.can_gather_deposit:
                            deposit_name = self._get_resource_type_name(deposit_type)
                            deposit_types_text.append(deposit_name)
                            deposit_types_text.extend(mp.COMMA)
                        
                        if deposit_types_text:
                            deposit_types_text = deposit_types_text[:-1]  # 移除最后一个逗号
                            attrs.append(("", mp.CAN_GATHER + ["矿床"], deposit_types_text))
                    elif isinstance(u.model.can_gather_deposit, dict):
                        # 如果是字典格式，显示每种矿床类型
                        for deposit_type, can_gather in u.model.can_gather_deposit.items():
                            if can_gather:
                                deposit_name = self._get_resource_type_name(deposit_type)
                                attrs.append(("", mp.CAN_GATHER + ["矿床_"] + [deposit_name], mp.YES))
                
                # 显示deposit采集时间
                if hasattr(u.model, "gather_time_deposit") and u.model.gather_time_deposit:
                    if isinstance(u.model.gather_time_deposit, dict):
                        for deposit_type, time_value in u.model.gather_time_deposit.items():
                            if time_value > 0:
                                time_seconds = round(time_value / 1000.0, 1)
                                time_text = nb2msg_float(time_seconds) + mp.SECONDS
                                deposit_name = self._get_resource_type_name(deposit_type)
                                # 使用格式："采集时间_矿床名"
                                gather_time_deposit_msg = mp.GATHER_TIME + ["_矿床_"] + [deposit_name]
                                attrs.append(("", gather_time_deposit_msg, time_text))
                
                # 显示deposit采集数量
                if hasattr(u.model, "gather_qty_deposit") and u.model.gather_qty_deposit:
                    if isinstance(u.model.gather_qty_deposit, dict):
                        for deposit_type, qty_value in u.model.gather_qty_deposit.items():
                            if qty_value > 0:
                                qty_text = nb2msg(qty_value)
                                deposit_name = self._get_resource_type_name(deposit_type)
                                # 使用格式："采集数量_矿床名"
                                gather_qty_deposit_msg = mp.GATHER_QTY + ["_矿床_"] + [deposit_name]
                                attrs.append(("", gather_qty_deposit_msg, qty_text))
                
                # 检测动态属性：gather_time_xxx 格式
                self._add_dynamic_gather_attributes(attrs, u, "gather_time")
                
                # 检测动态属性：gather_qty_xxx 格式
                self._add_dynamic_gather_attributes(attrs, u, "gather_qty")
            
            # 处理建筑物的资源属性 - 只有建筑物才显示这些属性
            if hasattr(u, "is_a_building") and u.is_a_building:
                # 资源类型
                if hasattr(u.model, "resource_type") and u.model.resource_type:
                    resource_type_name = self._get_resource_type_name(u.model.resource_type)
                    attrs.append(("", mp.RESOURCE_TYPE, [resource_type_name]))
                
                # 开采时间
                if hasattr(u.model, "extraction_time") and u.model.extraction_time is not None:
                    extraction_time = u.model.extraction_time
                    if isinstance(extraction_time, list) and extraction_time:
                        extraction_time = extraction_time[0]
                    
                    if extraction_time > 0:
                        # 智能转换时间单位
                        if extraction_time > 1000:
                            time_seconds = round(extraction_time / 1000.0, 1)
                        else:
                            time_seconds = round(extraction_time, 1)
                        time_text = nb2msg_float(time_seconds) + mp.SECONDS
                        attrs.append(("", mp.EXTRACTION_TIME, time_text))
                
                # 开采数量
                if hasattr(u.model, "extraction_qty") and u.model.extraction_qty is not None:
                    extraction_qty = u.model.extraction_qty
                    if isinstance(extraction_qty, list) and extraction_qty:
                        extraction_qty = extraction_qty[0]
                    
                    if extraction_qty > 0:
                        qty_text = nb2msg(extraction_qty)
                        attrs.append(("", mp.EXTRACTION_QTY, qty_text))
                
                # 最大资源容量
                if hasattr(u.model, "resource_volume_max") and u.model.resource_volume_max is not None:
                    if u.model.resource_volume_max > 0:
                        volume_max_text = nb2msg(u.model.resource_volume_max)
                        attrs.append(("", mp.RESOURCE_VOLUME_MAX, volume_max_text))
                
                # 初始资源容量
                if hasattr(u.model, "resource_volume_start") and u.model.resource_volume_start is not None:
                    if u.model.resource_volume_start > 0:
                        volume_start_text = nb2msg(u.model.resource_volume_start)
                        attrs.append(("", mp.RESOURCE_VOLUME_START, volume_start_text))
                
                # 当前资源数量 (只有当玩家明确定义且大于0时才显示)
                if hasattr(u, "resource_qty") and u.resource_qty is not None and u.resource_qty > 0:
                    current_qty_text = nb2msg(u.resource_qty)
                    attrs.append(("", ["当前资源数量"], current_qty_text))
                
                # 资源再生时间
                if hasattr(u.model, "resource_regen") and u.model.resource_regen is not None:
                    if u.model.resource_regen > 0:
                        # 智能转换时间单位
                        if u.model.resource_regen > 1000:
                            regen_seconds = round(u.model.resource_regen / 1000.0, 1)
                        else:
                            regen_seconds = round(u.model.resource_regen, 1)
                        regen_text = nb2msg_float(regen_seconds) + mp.SECONDS
                        attrs.append(("", mp.RESOURCE_REGEN, regen_text))
            
            # 处理生产相关属性 - 只有具有生产能力的单位才显示
            # 首先检查单位是否真的有生产能力（需要同时有production_type和production_time）
            has_production_capability = (
                hasattr(u.model, "production_type") and u.model.production_type and
                hasattr(u.model, "production_time") and u.model.production_time is not None and
                u.model.production_time > 0
            )
            
            if has_production_capability:
                # 生产类型
                production_type_name = self._get_resource_type_name(u.model.production_type)
                attrs.append(("", mp.PRODUCTION_TYPE, [production_type_name]))
                
                # 生产时间 - 显示经过科技修正后的值
                modified_production_time = self._calculate_modified_production_time(u)
                if modified_production_time is not None and modified_production_time > 0:
                    # 智能转换时间单位
                    if modified_production_time > 1000:
                        time_seconds = round(modified_production_time / 1000.0, 1)
                    else:
                        time_seconds = round(modified_production_time, 1)
                    time_text = nb2msg_float(time_seconds) + mp.SECONDS
                    attrs.append(("", mp.PRODUCTION_TIME_NAME, time_text))
                
                # 生产数量 - 显示经过科技修正后的值
                modified_production_qty = self._calculate_modified_production_qty(u)
                if modified_production_qty is not None and modified_production_qty > 0:
                    qty_text = nb2msg(modified_production_qty)
                    attrs.append(("", mp.PRODUCTION_QUANTITY_NAME, qty_text))
            
            # 处理自爆相关属性
            # 近战自爆
            if hasattr(u.model, "mdg_explode") and u.model.mdg_explode:
                attrs.append(("", mp.MDG_EXPLODE, mp.YES))
            
            # 远程自爆
            if hasattr(u.model, "rdg_explode") and u.model.rdg_explode:
                attrs.append(("", mp.RDG_EXPLODE, mp.YES))
            
            # 自爆扣血百分比
            if hasattr(u.model, "exp_hp_cost") and u.model.exp_hp_cost > 0:
                exp_hp_cost_text = nb2msg_float(u.model.exp_hp_cost) + ["%"]
                attrs.append(("", mp.EXP_HP_COST, exp_hp_cost_text))
            
            # 爆炸伤害系数
            if hasattr(u.model, "exp_dgf") and u.model.exp_dgf > 0:
                exp_dgf_text = nb2msg_float(u.model.exp_dgf /1000)
                attrs.append(("", mp.EXP_DGF, exp_dgf_text))
            
            # 处理vs属性（对特定单位类型的加成）
            # 近战自爆vs属性
            if hasattr(u.model, "mdg_explode_vs") and u.model.mdg_explode_vs:
                vs_text = []
                for target_type in u.model.mdg_explode_vs:
                    if u.model.mdg_explode_vs[target_type]:  # 检查是否为True
                        from .definitions import style
                        target_title = style.get(target_type, "title")
                        if target_title:
                            vs_text.extend(target_title)
                            vs_text.extend(mp.COMMA)
                
                if vs_text:
                    vs_text = vs_text[:-1]  # 移除最后一个逗号
                    attrs.append(("", mp.MDG_EXPLODE + mp.VERSUS, vs_text))
            
            # 远程自爆vs属性
            if hasattr(u.model, "rdg_explode_vs") and u.model.rdg_explode_vs:
                vs_text = []
                for target_type in u.model.rdg_explode_vs:
                    if u.model.rdg_explode_vs[target_type]:  # 检查是否为True
                        from .definitions import style
                        target_title = style.get(target_type, "title")
                        if target_title:
                            vs_text.extend(target_title)
                            vs_text.extend(mp.COMMA)
                
                if vs_text:
                    vs_text = vs_text[:-1]  # 移除最后一个逗号
                    attrs.append(("", mp.RDG_EXPLODE + mp.VERSUS, vs_text))
            
            # 爆炸伤害系数vs属性
            if hasattr(u.model, "exp_dgf_vs") and u.model.exp_dgf_vs:
                vs_text = []
                grouped_targets = {}
                for target_type, value in u.model.exp_dgf_vs.items():
                    if value > 0:
                        if value not in grouped_targets:
                            grouped_targets[value] = []
                        grouped_targets[value].append(target_type)
                
                for value, target_types in grouped_targets.items():
                    combined_text = []
                    for target_type in target_types:
                        from .definitions import style
                        target_title = style.get(target_type, "title")
                        if target_title:
                            combined_text.extend(target_title)
                            combined_text.extend(mp.COMMA)
                    
                    if combined_text:
                        combined_text = combined_text[:-1]  # 移除最后一个逗号
                        combined_text.extend(nb2msg_float(value))
                        combined_text.extend(mp.COMMA)
                    vs_text.extend(mp.VERSUS)
                    vs_text.extend(combined_text)
                
                if vs_text:
                    vs_text = vs_text[:-1]  # 移除最后一个逗号
                    attrs.append(("", mp.EXP_DGF + mp.VERSUS, vs_text))
            
            # 处理攻击目标类型
            # 近战攻击目标（只有单位有近战攻击能力时才显示）
            if (hasattr(u.model, "mdg") and u.model.mdg > 0 and 
                hasattr(u.model, "mdg_targets") and u.model.mdg_targets):
                targets_text = []
                for target_type in u.model.mdg_targets:
                    if target_type == "ground":
                        targets_text.extend(mp.TARGET_GROUND)
                    elif target_type == "air":
                        targets_text.extend(mp.TARGET_AIR)
                    elif target_type == "building":
                        targets_text.extend(mp.TARGET_BUILDING)
                    elif target_type == "unit":
                        targets_text.extend(mp.TARGET_UNIT)
                    else:
                        # 如果是具体的单位类型名称，尝试获取其标题
                        from .definitions import style
                        type_title = style.get(target_type, "title")
                        if type_title:
                            targets_text.extend(type_title)
                        else:
                            targets_text.append(target_type)
                    targets_text.extend(mp.COMMA)
                
                if targets_text:
                    targets_text = targets_text[:-1]  # 移除最后一个逗号
                    attrs.append(("", mp.MDG_TARGETS, targets_text))
            
            # 远程攻击目标（只有单位有远程攻击能力时才显示）
            if (hasattr(u.model, "rdg") and u.model.rdg > 0 and 
                hasattr(u.model, "rdg_targets") and u.model.rdg_targets):
                targets_text = []
                for target_type in u.model.rdg_targets:
                    if target_type == "ground":
                        targets_text.extend(mp.TARGET_GROUND)
                    elif target_type == "air":
                        targets_text.extend(mp.TARGET_AIR)
                    elif target_type == "building":
                        targets_text.extend(mp.TARGET_BUILDING)
                    elif target_type == "unit":
                        targets_text.extend(mp.TARGET_UNIT)
                    else:
                        # 如果是具体的单位类型名称，尝试获取其标题
                        from .definitions import style
                        type_title = style.get(target_type, "title")
                        if type_title:
                            targets_text.extend(type_title)
                        else:
                            targets_text.append(target_type)
                    targets_text.extend(mp.COMMA)
                
                if targets_text:
                    targets_text = targets_text[:-1]  # 移除最后一个逗号
                    attrs.append(("", mp.RDG_TARGETS, targets_text))









            # 添加近战最小射程显示
            if hasattr(u.model, "mdg_minimal_range") and u.model.mdg_minimal_range > 0:
                mdg_minimal_range = round(u.model.mdg_minimal_range / 1000.0, 1) # 将射程除以1000，保留一位小数
                mdg_minimal_range_text = nb2msg_float(mdg_minimal_range)
                attrs.append(("", mp.MDG_MINIMAL_RANGE, mdg_minimal_range_text))

            # 添加近战最小射程vs显示
            mdg_minimal_range_vs = getattr(u.model, "mdg_minimal_range_vs", {})
            if mdg_minimal_range_vs:
                mdg_minimal_range_vs_text = []
                grouped_targets = {}
                for target_type, value in mdg_minimal_range_vs.items():
                    value_float = round(value / 1000.0, 1)
                    if value_float > 0:
                        if value_float not in grouped_targets:
                            grouped_targets[value_float] = []
                        grouped_targets[value_float].append(target_type)
                
                for value_float, target_types in grouped_targets.items():
                    combined_text = []
                    for target_type in target_types:
                        combined_text += style.get(target_type, "title") + mp.COMMA
                    
                    if combined_text:
                        combined_text = combined_text[:-1] + nb2msg_float(value_float) + mp.COMMA
                    mdg_minimal_range_vs_text += mp.VERSUS + combined_text
                
                if mdg_minimal_range_vs_text:
                    mdg_minimal_range_vs_text = mdg_minimal_range_vs_text[:-1]
                    attrs.append(("", mp.MDG_MINIMAL_RANGE_VS, mdg_minimal_range_vs_text))



            # 添加远程最小射程显示
            if hasattr(u.model, "rdg_minimal_range") and u.model.rdg_minimal_range > 0:
                rdg_minimal_range = round(u.model.rdg_minimal_range / 1000.0, 1) # 将射程除以1000，保留一位小数
                rdg_minimal_range_text = nb2msg_float(rdg_minimal_range)
                attrs.append(("", mp.RDG_MINIMAL_RANGE, rdg_minimal_range_text))

            # 添加远程最小射程射程vs显示
            rdg_minimal_range_vs = getattr(u.model, "rdg_minimal_range_vs", {})
            if rdg_minimal_range_vs:
                rdg_minimal_range_vs_text = []
                grouped_targets = {}
                for target_type, value in rdg_minimal_range_vs.items():
                    value_float = round(value / 1000.0, 1)
                    if value_float > 0:
                        if value_float not in grouped_targets:
                            grouped_targets[value_float] = []
                        grouped_targets[value_float].append(target_type)
                
                for value_float, target_types in grouped_targets.items():
                    combined_text = []
                    for target_type in target_types:
                        combined_text += style.get(target_type, "title") + mp.COMMA
                    
                    if combined_text:
                        combined_text = combined_text[:-1] + nb2msg_float(value_float) + mp.COMMA
                    rdg_minimal_range_vs_text += mp.VERSUS + combined_text
                
                if rdg_minimal_range_vs_text:
                    rdg_minimal_range_vs_text = rdg_minimal_range_vs_text[:-1]
                    attrs.append(("", mp.RDG_MINIMAL_RANGE_VS, rdg_minimal_range_vs_text))


            # 近战攻击前摇
            if hasattr(u.model, "mdg_ready") and u.model.mdg_ready > 0:
                ready = round(u.model.mdg_ready / 1000.0, 1) # 转换为秒，保留一位小数
                ready_text = nb2msg_float(ready) + mp.SECONDS
                attrs.append(("", mp.MDG_READY, ready_text))
            
            # 添加近战攻击前摇vs属性
            mdg_ready_vs = getattr(u.model, "mdg_ready_vs", {})
            if mdg_ready_vs:
                mdg_ready_vs_text = []
                # 创建一个字典，用于按值分组目标类型
                grouped_targets = {}
                for target_type, value in mdg_ready_vs.items():
                    value_float = round(value / 1000.0, 1) # 转换为秒，保留一位小数
                    if value_float > 0:
                        if value_float not in grouped_targets:
                            grouped_targets[value_float] = []
                        grouped_targets[value_float].append(target_type)
                
                # 处理分组后的目标类型
                for value_float, target_types in grouped_targets.items():
                    # 合并同一值的多个目标类型
                    combined_text = []
                    for target_type in target_types:
                        combined_text += style.get(target_type, "title") + mp.COMMA
                    
                    # 移除最后一个逗号并添加值
                    if combined_text:
                        combined_text = combined_text[:-1] + nb2msg_float(value_float) + mp.SECONDS + mp.COMMA
                    mdg_ready_vs_text += mp.VERSUS + combined_text
                
                if mdg_ready_vs_text:
                    # 移除最后一个逗号
                    mdg_ready_vs_text = mdg_ready_vs_text[:-1]
                    # 添加为独立元素
                    attrs.append(("", mp.MDG_READY_VS, mdg_ready_vs_text))

            # 远程攻击前摇
            if hasattr(u.model, "rdg_ready") and u.model.rdg_ready > 0:
                ready = round(u.model.rdg_ready / 1000.0, 1) # 转换为秒，保留一位小数
                ready_text = nb2msg_float(ready) + mp.SECONDS
                attrs.append(("", mp.RDG_READY, ready_text))
            
            # 添加远程攻击前摇vs属性
            rdg_ready_vs = getattr(u.model, "rdg_ready_vs", {})
            if rdg_ready_vs:
                rdg_ready_vs_text = []
                # 创建一个字典，用于按值分组目标类型
                grouped_targets = {}
                for target_type, value in rdg_ready_vs.items():
                    value_float = round(value / 1000.0, 1) # 转换为秒，保留一位小数
                    if value_float > 0:
                        if value_float not in grouped_targets:
                            grouped_targets[value_float] = []
                        grouped_targets[value_float].append(target_type)
                
                # 处理分组后的目标类型
                for value_float, target_types in grouped_targets.items():
                    # 合并同一值的多个目标类型
                    combined_text = []
                    for target_type in target_types:
                        combined_text += style.get(target_type, "title") + mp.COMMA
                    
                    # 移除最后一个逗号并添加值
                    if combined_text:
                        combined_text = combined_text[:-1] + nb2msg_float(value_float) + mp.SECONDS + mp.COMMA
                    rdg_ready_vs_text += mp.VERSUS + combined_text
                
                if rdg_ready_vs_text:
                    # 移除最后一个逗号
                    rdg_ready_vs_text = rdg_ready_vs_text[:-1]
                    # 添加为独立元素
                    attrs.append(("", mp.RDG_READY_VS, rdg_ready_vs_text))




            





            # 添加近战溅射衰减最小值
            if hasattr(u.model, "mdg_splash_decay_min"):
                mdg_splash_decay_min = getattr(u.model, "mdg_splash_decay_min", 0)
                # 检查是否为列表类型
                if isinstance(mdg_splash_decay_min, list) and len(mdg_splash_decay_min) > 0:
                    mdg_splash_decay_min = mdg_splash_decay_min[0]  # 获取列表中的第一个值
                
                # 确保我们有一个可比较的数值
                if isinstance(mdg_splash_decay_min, (int, float)) and mdg_splash_decay_min > 0:
                    mdg_splash_decay_min_text = nb2msg_float(mdg_splash_decay_min/PRECISION)
                    attrs.append(("", mp.MDG_SPLASH_DECAY_MIN, mdg_splash_decay_min_text))
            
            # 检查是否有对特定单位类型的溅射衰减最小值加成
            mdg_splash_decay_min_vs = getattr(u.model, "mdg_splash_decay_min_vs", {})
            if mdg_splash_decay_min_vs:
                mdg_splash_decay_min_vs_text = []
                # 创建一个字典，用于按值分组目标类型
                grouped_targets = {}
                for target_type, value in mdg_splash_decay_min_vs.items():
                    value_float = value/PRECISION
                    if value_float > 0:
                        if value_float not in grouped_targets:
                            grouped_targets[value_float] = []
                        grouped_targets[value_float].append(target_type)
                
                # 处理分组后的目标类型
                for value_float, target_types in grouped_targets.items():
                    # 合并同一值的多个目标类型
                    combined_text = []
                    for target_type in target_types:
                        combined_text += style.get(target_type, "title") + mp.COMMA
                    
                    # 移除最后一个逗号并添加值
                    if combined_text:
                        combined_text = combined_text[:-1] + nb2msg_float(value_float) + mp.COMMA
                    mdg_splash_decay_min_vs_text += mp.VERSUS + combined_text
                
                if mdg_splash_decay_min_vs_text:
                    # 移除最后一个逗号
                    mdg_splash_decay_min_vs_text = mdg_splash_decay_min_vs_text[:-1]
                    # 添加为独立元素
                    attrs.append(("", mp.MDG_SPLASH_DECAY_MIN_VS, mdg_splash_decay_min_vs_text))



            # 添加远程溅射衰减最小值
            if hasattr(u.model, "rdg_splash_decay_min"):
                rdg_splash_decay_min = getattr(u.model, "rdg_splash_decay_min", 0)
                # 检查是否为列表类型
                if isinstance(rdg_splash_decay_min, list) and len(rdg_splash_decay_min) > 0:
                    rdg_splash_decay_min = rdg_splash_decay_min[0]  # 获取列表中的第一个值
                
                # 确保我们有一个可比较的数值
                if isinstance(rdg_splash_decay_min, (int, float)) and rdg_splash_decay_min > 0:
                    rdg_splash_decay_min_text = nb2msg_float(rdg_splash_decay_min/PRECISION)
                    attrs.append(("", mp.RDG_SPLASH_DECAY_MIN, rdg_splash_decay_min_text))
            
            # 检查是否有对特定单位类型的溅射衰减最小值加成
            rdg_splash_decay_min_vs = getattr(u.model, "rdg_splash_decay_min_vs", {})
            if rdg_splash_decay_min_vs:
                rdg_splash_decay_min_vs_text = []
                # 创建一个字典，用于按值分组目标类型
                grouped_targets = {}
                for target_type, value in rdg_splash_decay_min_vs.items():
                    value_float = value/PRECISION
                    if value_float > 0:
                        if value_float not in grouped_targets:
                            grouped_targets[value_float] = []
                        grouped_targets[value_float].append(target_type)
                
                # 处理分组后的目标类型
                for value_float, target_types in grouped_targets.items():
                    # 合并同一值的多个目标类型
                    combined_text = []
                    for target_type in target_types:
                        combined_text += style.get(target_type, "title") + mp.COMMA
                    
                    # 移除最后一个逗号并添加值
                    if combined_text:
                        combined_text = combined_text[:-1] + nb2msg_float(value_float) + mp.COMMA
                    rdg_splash_decay_min_vs_text += mp.VERSUS + combined_text
                
                if rdg_splash_decay_min_vs_text:
                    # 移除最后一个逗号
                    rdg_splash_decay_min_vs_text = rdg_splash_decay_min_vs_text[:-1]
                    # 添加为独立元素
                    attrs.append(("", mp.RDG_SPLASH_DECAY_MIN_VS, rdg_splash_decay_min_vs_text))



            # 添加近战地形伤害修正
            if hasattr(u.model, "mdg_cover_on_terrain") and u.model.mdg_cover_on_terrain:
                mdg_terrain_list = getattr(u.model, "mdg_cover_on_terrain", [])
                if mdg_terrain_list:
                    from .definitions import style
                    terrain_text = []
                    # 处理地形修正列表，格式为[地形类型, 修正值, 地形类型, 修正值, ...]
                    for i in range(0, len(mdg_terrain_list), 2):
                        if i + 1 < len(mdg_terrain_list):
                            terrain_type = mdg_terrain_list[i]
                            modifier = mdg_terrain_list[i + 1]
                            # 获取地形类型的标题
                            terrain_title = style.get(terrain_type, "title") or [terrain_type]
                            # 添加修正值
                            terrain_text += terrain_title + ["+" + str(modifier) + "%"] + mp.COMMA
                    
                    if terrain_text:
                        # 移除最后一个逗号
                        terrain_text = terrain_text[:-1]
                        attrs.append(("", mp.MDG_COVER_ON_TERRAIN, terrain_text))

            # 添加远程地形伤害修正
            if hasattr(u.model, "rdg_cover_on_terrain") and u.model.rdg_cover_on_terrain:
                rdg_terrain_list = getattr(u.model, "rdg_cover_on_terrain", [])
                if rdg_terrain_list:
                    from .definitions import style
                    terrain_text = []
                    # 处理地形修正列表，格式为[地形类型, 修正值, 地形类型, 修正值, ...]
                    for i in range(0, len(rdg_terrain_list), 2):
                        if i + 1 < len(rdg_terrain_list):
                            terrain_type = rdg_terrain_list[i]
                            modifier = rdg_terrain_list[i + 1]
                            # 获取地形类型的标题
                            terrain_title = style.get(terrain_type, "title") or [terrain_type]
                            # 添加修正值
                            terrain_text += terrain_title + ["+" + str(modifier) + "%"] + mp.COMMA
                    
                    if terrain_text:
                        # 移除最后一个逗号
                        terrain_text = terrain_text[:-1]
                        attrs.append(("", mp.RDG_COVER_ON_TERRAIN, terrain_text))

            # 添加近战地形闪避修正
            if hasattr(u.model, "mdg_dodge_on_terrain") and u.model.mdg_dodge_on_terrain:
                mdg_dodge_terrain_list = getattr(u.model, "mdg_dodge_on_terrain", [])
                if mdg_dodge_terrain_list:
                    from .definitions import style
                    terrain_text = []
                    # 处理地形修正列表，格式为[地形类型, 修正值, 地形类型, 修正值, ...]
                    for i in range(0, len(mdg_dodge_terrain_list), 2):
                        if i + 1 < len(mdg_dodge_terrain_list):
                            terrain_type = mdg_dodge_terrain_list[i]
                            modifier = mdg_dodge_terrain_list[i + 1]
                            # 获取地形类型的标题
                            terrain_title = style.get(terrain_type, "title") or [terrain_type]
                            # 添加修正值
                            terrain_text += terrain_title + ["+" + str(modifier) + "%"] + mp.COMMA
                    
                    if terrain_text:
                        # 移除最后一个逗号
                        terrain_text = terrain_text[:-1]
                        attrs.append(("", mp.MDG_DODGE_ON_TERRAIN, terrain_text))

            # 添加远程地形闪避修正
            if hasattr(u.model, "rdg_dodge_on_terrain") and u.model.rdg_dodge_on_terrain:
                rdg_dodge_terrain_list = getattr(u.model, "rdg_dodge_on_terrain", [])
                if rdg_dodge_terrain_list:
                    from .definitions import style
                    terrain_text = []
                    # 处理地形修正列表，格式为[地形类型, 修正值, 地形类型, 修正值, ...]
                    for i in range(0, len(rdg_dodge_terrain_list), 2):
                        if i + 1 < len(rdg_dodge_terrain_list):
                            terrain_type = rdg_dodge_terrain_list[i]
                            modifier = rdg_dodge_terrain_list[i + 1]
                            # 获取地形类型的标题
                            terrain_title = style.get(terrain_type, "title") or [terrain_type]
                            # 添加修正值
                            terrain_text += terrain_title + ["+" + str(modifier) + "%"] + mp.COMMA
                    
                    if terrain_text:
                        # 移除最后一个逗号
                        terrain_text = terrain_text[:-1]
                        attrs.append(("", mp.RDG_DODGE_ON_TERRAIN, terrain_text))

            # 武器信息显示
            if hasattr(u, 'weapons') and u.weapons:
                weapon_info = []
                
                # 显示当前装备的武器
                # 尝试多种方式获取当前武器
                current_weapon = None
                if hasattr(u, 'current_weapon'):
                    current_weapon = u.current_weapon
                elif hasattr(u.model, 'current_weapon'):
                    current_weapon = u.model.current_weapon
                
                # 如果没有current_weapon或者为None，使用第一个武器
                if not current_weapon and u.weapons:
                    current_weapon = u.weapons[0]
                
                if current_weapon:
                    from .definitions import style
                    weapon_title = style.get(current_weapon, "title")
                    if weapon_title:
                        if isinstance(weapon_title, list):
                            weapon_info.extend(weapon_title)
                        else:
                            weapon_info.append(str(weapon_title))
                    else:
                        weapon_info.append(current_weapon)
                    
                    # 如果有多个武器，显示可切换提示
                    if len(u.weapons) > 1:
                        weapon_info.extend(mp.COMMA)
                        weapon_info.extend(mp.SWITCHABLE)
                
                if weapon_info:
                    attrs.append(("w", mp.CURRENT_WEAPON, weapon_info))
                
                # 如果有多个武器，显示所有可用武器，并支持导航
                if len(u.weapons) > 1:
                    weapon_items = []
                    for weapon_name in u.weapons:
                        from .definitions import style
                        weapon_title = style.get(weapon_name, "title")
                        if weapon_title:
                            if isinstance(weapon_title, list):
                                weapon_items.append(weapon_title)
                            else:
                                weapon_items.append([str(weapon_title)])
                        else:
                            weapon_items.append([weapon_name])
                    
                    if weapon_items:
                        # 保存为特殊格式，用 "AVAILABLE_WEAPONS_ITEMS" 标记这是可导航的项目列表
                        attrs.append(("", mp.AVAILABLE_WEAPONS, ("AVAILABLE_WEAPONS_ITEMS", weapon_items)))
            
            # 护甲信息显示
            if hasattr(u, 'armor') and u.armor:
                armor_info = []
                
                # 显示当前装备的护甲
                current_armor = u.armor
                if current_armor:
                    from .definitions import style
                    armor_title = style.get(current_armor, "title")
                    if armor_title:
                        if isinstance(armor_title, list):
                            armor_info.extend(armor_title)
                        else:
                            armor_info.append(str(armor_title))
                    else:
                        armor_info.append(current_armor)
                
                if armor_info:
                    attrs.append(("k", mp.CURRENT_ARMOR, armor_info))
            
            # 库存显示
            if hasattr(u, 'inventory') and u.inventory:
                inventory_items = []
                for item in u.inventory:
                    from .definitions import style
                    item_title = style.get(item.type_name, "title")
                    if item_title:
                        if isinstance(item_title, list):
                            inventory_items.append(item_title)
                        else:
                            inventory_items.append([str(item_title)])
                    else:
                        inventory_items.append([item.type_name])
                
                if inventory_items:
                    # 保存为特殊格式，用 "INVENTORY_ITEMS" 标记这是可导航的项目列表
                    attrs.append(("v", mp.INVENTORY, ("INVENTORY_ITEMS", inventory_items)))
                
            # 特殊状态
            status_text = []
            if getattr(u, "is_invisible", 0) or getattr(u, "is_cloaked", 0):
                status_text.extend(mp.INVISIBLE)
            if getattr(u, "is_a_detector", 0):
                status_text.extend(mp.DETECTOR)
            if getattr(u, "is_a_cloaker", 0):
                status_text.extend(mp.CLOAKER)
            
            if status_text:
                attrs.append(("t", mp.STATS, status_text))
            
            # 单位类型
            if hasattr(u.model, "is_a") and u.model.is_a:
                is_a_text = []
                if isinstance(u.model.is_a, list):
                    for unit_type in u.model.is_a:
                        from .definitions import style
                        type_title = style.get(unit_type, "title")
                        if type_title:
                            if isinstance(type_title, list):
                                is_a_text.extend(type_title)
                            else:
                                is_a_text.append(str(type_title))
                            is_a_text.extend(mp.COMMA)
                    # 移除最后一个逗号
                    if is_a_text and is_a_text[-1] in mp.COMMA:
                        is_a_text = is_a_text[:-1]
                else:
                    # 单个类型
                    from .definitions import style
                    type_title = style.get(u.model.is_a, "title")
                    if type_title:
                        if isinstance(type_title, list):
                            is_a_text.extend(type_title)
                        else:
                            is_a_text.append(str(type_title))
                    else:
                        is_a_text.append(str(u.model.is_a))
                
                if is_a_text:
                    attrs.append(("i", mp.IS_A, is_a_text))
            
            # 单位职业
            try:
                from .definitions import rules
                unit_type_name = getattr(u, 'type_name', None) or getattr(u.model, 'type_name', None)
                if unit_type_name:
                    unit_class_obj = rules.unit_class(unit_type_name)
                    if unit_class_obj and hasattr(unit_class_obj, "class"):
                        unit_classes = getattr(unit_class_obj, "class")
                        if unit_classes:
                            class_text = []
                            if isinstance(unit_classes, list):
                                for class_type in unit_classes:
                                    from .definitions import style
                                    class_title = style.get(class_type, "title")
                                    if class_title:
                                        if isinstance(class_title, list):
                                            class_text.extend(class_title)
                                        else:
                                            class_text.append(str(class_title))
                                    else:
                                        class_text.append(str(class_type))
                                    class_text.extend(mp.COMMA)
                                # 移除最后一个逗号
                                if class_text and class_text[-1] in mp.COMMA:
                                    class_text = class_text[:-1]
                            else:
                                # 单个职业
                                from .definitions import style
                                class_title = style.get(unit_classes, "title")
                                if class_title:
                                    if isinstance(class_title, list):
                                        class_text.extend(class_title)
                                    else:
                                        class_text.append(str(class_title))
                                else:
                                    class_text.append(str(unit_classes))
                            
                            if class_text:
                                attrs.append(("c", mp.CLASS, class_text))
            except Exception as e:
                pass
            
            # 可训练单位
            if hasattr(u, "can_train") and u.can_train:
                train_items = []
                if isinstance(u.can_train, dict):
                    # 新格式：字典形式，包含训练数量
                    for unit_type, count in u.can_train.items():
                        from .definitions import style
                        unit_title = style.get(unit_type, "title")
                        if count > 1:
                            # 如果数量大于1，显示数量
                            train_items.append(unit_title + ["×" + str(count)])
                        else:
                            # 数量为1时只显示单位名称
                            train_items.append(unit_title)
                else:
                    # 旧格式：元组形式，默认数量为1
                    for unit_type in u.can_train:
                        from .definitions import style
                        unit_title = style.get(unit_type, "title")
                        train_items.append(unit_title)
                
                if train_items:
                    # 保存为特殊格式，用 "CAN_TRAIN_ITEMS" 标记这是可导航的项目列表
                    attrs.append(("o", mp.CAN_TRAIN, ("CAN_TRAIN_ITEMS", train_items)))
            
            # 可建造建筑
            if hasattr(u, "can_build") and u.can_build:
                build_items = []
                if isinstance(u.can_build, dict):
                    # 新格式：字典形式，包含建造数量
                    for building_type, count in u.can_build.items():
                        from .definitions import style
                        building_title = style.get(building_type, "title")
                        if count > 1:
                            # 如果数量大于1，显示数量
                            build_items.append(building_title + ["×" + str(count)])
                        else:
                            # 数量为1时只显示建筑名称
                            build_items.append(building_title)
                else:
                    # 旧格式：元组形式，默认数量为1
                    for building_type in u.can_build:
                        from .definitions import style
                        building_title = style.get(building_type, "title")
                        build_items.append(building_title)
                
                if build_items:
                    # 保存为特殊格式，用 "CAN_BUILD_ITEMS" 标记这是可导航的项目列表
                    attrs.append(("b", mp.CAN_BUILD, ("CAN_BUILD_ITEMS", build_items)))
            
            # 可使用的技术
            if hasattr(u, "can_use_tech") and u.can_use_tech:
                tech_items = []
                for tech_type in u.can_use_tech:
                    from .definitions import style
                    tech_title = style.get(tech_type, "title")
                    tech_items.append(tech_title)
                
                if tech_items:
                    attrs.append(("", mp.CAN_USE_TECH, ("CAN_USE_TECH_ITEMS", tech_items)))
            
            # 可使用的技能
            if hasattr(u, "can_use_skill") and u.can_use_skill:
                skill_items = []
                for skill_type in u.can_use_skill:
                    from .definitions import style
                    skill_title = style.get(skill_type, "title")
                    skill_items.append(skill_title)
                
                if skill_items:
                    attrs.append(("", mp.CAN_USE_SKILL, ("CAN_USE_SKILL_ITEMS", skill_items)))
            
            # 可研究的科技
            if hasattr(u, "can_research") and u.can_research:
                research_items = []
                for research_type in u.can_research:
                    from .definitions import style
                    research_title = style.get(research_type, "title")
                    research_items.append(research_title)
                
                if research_items:
                    attrs.append(("", mp.CAN_RESEARCH, ("CAN_RESEARCH_ITEMS", research_items)))
            
            # 可升级到的单位
            if hasattr(u, "can_upgrade_to") and u.can_upgrade_to:
                upgrade_items = []
                for upgrade_type in u.can_upgrade_to:
                    from .definitions import style
                    upgrade_title = style.get(upgrade_type, "title")
                    upgrade_items.append(upgrade_title)
                
                if upgrade_items:
                    attrs.append(("", mp.CAN_UPGRADE_TO, ("CAN_UPGRADE_TO_ITEMS", upgrade_items)))
            
            # 法力消耗
            if hasattr(u.model, "mana_cost"):
                mana_cost = getattr(u.model, "mana_cost", 0)
                if mana_cost > 0:
                    mana_cost_text = nb2msg_float(mana_cost / PRECISION)
                    attrs.append(("", mp.MANA_COST, mana_cost_text))
            
            # 效果
            if hasattr(u.model, "effect") and u.model.effect:
                effect_text = []
                if isinstance(u.model.effect, list):
                    # 检查是否是复杂的effect定义（如技能的effect）
                    if u.model.effect and isinstance(u.model.effect[0], (str, int)) and len(u.model.effect) > 1:
                        # 复杂effect格式，使用_format_effect_description处理
                        effect_desc = self._format_effect_description(u.model.effect)
                        if effect_desc:
                            effect_text.extend(effect_desc)
                    else:
                        # 简单effect格式，按原有逻辑处理
                        for effect_item in u.model.effect:
                            from .definitions import style
                            effect_title = style.get(effect_item, "title")
                            if effect_title:
                                effect_text.extend(effect_title)
                else:
                    # 单个effect，可能是字符串或复杂格式
                    from .definitions import style
                    effect_title = style.get(u.model.effect, "title")
                    if effect_title:
                        effect_text.extend(effect_title)
                    else:
                        # 尝试作为复杂格式处理
                        effect_desc = self._format_effect_description([u.model.effect])
                        if effect_desc:
                            effect_text.extend(effect_desc)
                
                if effect_text:
                    attrs.append(("", mp.EFFECT, effect_text))
            
            # 影响范围
            if hasattr(u.model, "effect_range"):
                effect_range = getattr(u.model, "effect_range", 0)
                if effect_range > 0:
                    # 检查是否为无限范围（32位整数最大值或接近值）
                    if effect_range >= 2147483647 or effect_range >= 2147483:
                        effect_range_text = mp.INFINITE
                    else:
                        effect_range_text = nb2msg_float(effect_range/1000)  # 转换为格子单位
                    attrs.append(("", mp.EFFECT_RANGE, effect_range_text))
            
            # 影响半径
            if hasattr(u.model, "effect_radius"):
                effect_radius = getattr(u.model, "effect_radius", 0)
                if effect_radius > 0:
                    # 检查是否为无限半径（32位整数最大值或接近值）
                    if effect_radius >= 2147483647 or effect_radius >= 2147483:
                        effect_radius_text = ["无限"]
                    else:
                        effect_radius_text = nb2msg_float(effect_radius/1000)  # 转换为格子单位
                    attrs.append(("", mp.EFFECT_RADIUS, effect_radius_text))
            
            # 效果伤害
            if hasattr(u.model, "harm_level"):
                harm_level = getattr(u.model, "harm_level", 0)
                if harm_level > 0:
                    harm_level_text = nb2msg_float(harm_level)
                    attrs.append(("", mp.HARM_LEVEL, harm_level_text))
            
            # 可伤害的目标类型
            if hasattr(u.model, "harm_target_type") and u.model.harm_target_type:
                harm_target_text = []
                if isinstance(u.model.harm_target_type, list):
                    for target_type in u.model.harm_target_type:
                        from .definitions import style
                        target_title = style.get(target_type, "title")
                        harm_target_text.extend(target_title + mp.COMMA)
                    # 移除最后一个逗号
                    if harm_target_text:
                        harm_target_text = harm_target_text[:-1]
                else:
                    from .definitions import style
                    target_title = style.get(u.model.harm_target_type, "title")
                    harm_target_text.extend(target_title)
                
                if harm_target_text:
                    attrs.append(("", mp.HARM_TARGET_TYPE, harm_target_text))
            
            # 已研发的科技
            if hasattr(u, "upgrades") and u.upgrades:
                # 直接使用upgrades_status属性获取升级科技的标题
                upgrades_list = u.upgrades_status
                if upgrades_list:
                    attrs.append(("u", mp.TECHNIC_STATS, upgrades_list))
            
            # 新增属性参数
            # 空地类型
            if hasattr(u.model, "airground_type") and u.model.airground_type:
                airground_type_text = []
                if isinstance(u.model.airground_type, list):
                    for airground_type in u.model.airground_type:
                        from .definitions import style
                        airground_title = style.get(airground_type, "title")
                        if airground_title:
                            if isinstance(airground_title, list):
                                airground_type_text.extend(airground_title)
                            else:
                                airground_type_text.append(str(airground_title))
                        else:
                            airground_type_text.append(str(airground_type))
                        airground_type_text.extend(mp.COMMA)
                    # 移除最后一个逗号
                    if airground_type_text and airground_type_text[-1] in mp.COMMA:
                        airground_type_text = airground_type_text[:-1]
                else:
                    # 单个类型
                    from .definitions import style
                    airground_title = style.get(u.model.airground_type, "title")
                    if airground_title:
                        if isinstance(airground_title, list):
                            airground_type_text.extend(airground_title)
                        else:
                            airground_type_text.append(str(airground_title))
                    else:
                        airground_type_text.append(str(u.model.airground_type))
                
                if airground_type_text:
                    attrs.append(("", mp.AIRGROUND_TYPE, airground_type_text))
            
            # 是否可修理 - 只有在原始定义中明确设置时才显示
            if (hasattr(u.model, "__dict__") and "is_repairable" in u.model.__dict__):
                is_repairable_value = getattr(u.model, "is_repairable", False)
                is_repairable_text = mp.YES if is_repairable_value else mp.NO
                attrs.append(("", mp.IS_REPAIRABLE, is_repairable_text))
            
            # 是否可治疗 - 只有在原始定义中明确设置时才显示
            if (hasattr(u.model, "__dict__") and "is_healable" in u.model.__dict__):
                is_healable_value = getattr(u.model, "is_healable", False)
                is_healable_text = mp.YES if is_healable_value else mp.NO
                attrs.append(("", mp.IS_HEALABLE, is_healable_text))
            
            # 运输容量
            if hasattr(u.model, "transport_capacity") and u.model.transport_capacity > 0:
                transport_capacity_text = nb2msg(u.model.transport_capacity)
                attrs.append(("", mp.TRANSPORT_CAPACITY, transport_capacity_text))
            
            # 运输体积 - 只有在原始定义中明确设置时才显示
            if (hasattr(u.model, "__dict__") and "transport_volume" in u.model.__dict__):
                transport_volume_value = getattr(u.model, "transport_volume", 99)
                transport_volume_text = nb2msg(transport_volume_value)
                attrs.append(("", mp.TRANSPORT_VOLUME, transport_volume_text))
            
            # 容器内可攻击的单位类型
            passenger_attack_types = getattr(u.model, "passenger_attack_types", None)
            if passenger_attack_types:
                passenger_attack_text = []
                if isinstance(passenger_attack_types, list):
                    for unit_type in passenger_attack_types:
                        from .definitions import style
                        unit_title = style.get(unit_type, "title")
                        if unit_title:
                            if isinstance(unit_title, list):
                                passenger_attack_text.extend(unit_title)
                            else:
                                passenger_attack_text.append(str(unit_title))
                        else:
                            passenger_attack_text.append(str(unit_type))
                        passenger_attack_text.extend(mp.COMMA)
                    if passenger_attack_text and passenger_attack_text[-1] in mp.COMMA:
                        passenger_attack_text = passenger_attack_text[:-1]
                else:
                    from .definitions import style
                    unit_title = style.get(passenger_attack_types, "title")
                    if unit_title:
                        if isinstance(unit_title, list):
                            passenger_attack_text.extend(unit_title)
                        else:
                            passenger_attack_text.append(str(unit_title))
                    else:
                        passenger_attack_text.append(str(passenger_attack_types))

                if passenger_attack_text:
                    attrs.append(("", mp.PASSENGER_ATTACK_TYPES, passenger_attack_text))

            def _format_transport_bonus(bonus):
                bonus_text = []
                if isinstance(bonus, dict):
                    for attr_name, value in bonus.items():
                        attr_display_name = self._get_stat_tts_name(attr_name)
                        if isinstance(attr_display_name, list):
                            bonus_text.extend(attr_display_name)
                        else:
                            bonus_text.append(str(attr_display_name))
                        bonus_text.append(f" +{value}")
                        bonus_text.extend(mp.COMMA)
                    if bonus_text and bonus_text[-1] in mp.COMMA:
                        bonus_text = bonus_text[:-1]
                elif isinstance(bonus, list):
                    for attr_name in bonus:
                        attr_display_name = self._get_stat_tts_name(attr_name)
                        if isinstance(attr_display_name, list):
                            bonus_text.extend(attr_display_name)
                        else:
                            bonus_text.append(str(attr_display_name))
                        bonus_text.extend(mp.COMMA)
                    if bonus_text and bonus_text[-1] in mp.COMMA:
                        bonus_text = bonus_text[:-1]
                else:
                    bonus_text.append(str(bonus))
                return bonus_text

            # 装载加成（给容器）
            load_bonus = getattr(u.model, "load_bonus", None)
            if load_bonus:
                load_bonus_text = _format_transport_bonus(load_bonus)
                if load_bonus_text:
                    attrs.append(("", mp.LOAD_BONUS, load_bonus_text))

            # 乘客加成（给进入容器的单位）
            passenger_bonus = getattr(u.model, "passenger_bonus", None)
            if passenger_bonus:
                passenger_bonus_text = _format_transport_bonus(passenger_bonus)
                if passenger_bonus_text:
                    attrs.append(("", mp.PASSENGER_BONUS, passenger_bonus_text))
            
            # 尸体
            if hasattr(u.model, "corpse"):
                corpse_value = getattr(u.model, "corpse", 0)
                corpse_text = mp.PRODUCE if corpse_value else mp.NOT_PRODUCE
                attrs.append(("", mp.CORPSE, corpse_text))
            
            # 保存属性列表以供界面使用
            self._attributes_screen_attrs = attrs
            
            # 显示标题和提示
            voice.item(u.title + mp.ATTRIBUTES + mp.PRESS_LETTER_FOR_INFO + mp.COMMA + mp.PRESS_ESC_TO_EXIT)
            
            # 显示第一个属性开始
            if attrs:
                self._current_attribute_index = 0
                self._current_sub_item_index = 0
                self._display_current_attribute()
            else:
                voice.item(mp.NO_ATTRIBUTES)
                self._current_attribute_index = -1
            
            # 进入属性界面模式
            self._in_attributes_screen = True
            
            # 保存原始按键绑定
            self._original_bindings = self._bindings
            
            # 创建新的按键绑定用于属性界面
            self._setup_attributes_screen_bindings()
        else:
            # 如果选择了多个单位，显示数量
            voice.item(mp.SEVERAL_UNITS_SELECTED + nb2msg(len(self.group)))
    
    def _display_current_attribute(self, show_attribute_name=True):
        """显示当前选中的属性
        
        Args:
            show_attribute_name: 是否显示属性名称，False时只显示值（用于子项导航）
        """
        if self._current_attribute_index < 0 or self._current_attribute_index >= len(self._attributes_screen_attrs):
            return
            
        _, name, value = self._attributes_screen_attrs[self._current_attribute_index]
        
        # 检查是否是特殊的可导航项目列表
        if isinstance(value, tuple) and len(value) == 2 and value[0] in [
            "CAN_TRAIN_ITEMS", "CAN_BUILD_ITEMS", "CAN_USE_TECH_ITEMS", "CAN_USE_SKILL_ITEMS", 
            "CAN_RESEARCH_ITEMS", "CAN_UPGRADE_TO_ITEMS", "CAN_GATHER_ITEMS", "AVAILABLE_WEAPONS_ITEMS", "INVENTORY_ITEMS"
        ]:
            items = value[1]
            self._current_attribute_sub_items = items
            
            if len(items) > 0:
                # 确保子项索引在有效范围内
                if self._current_sub_item_index >= len(items):
                    self._current_sub_item_index = 0
                elif self._current_sub_item_index < 0:
                    self._current_sub_item_index = len(items) - 1
                    
                current_item = items[self._current_sub_item_index]
                
                # 如果有多个项目，显示当前项目和总数
                if len(items) > 1:
                    position_info = [f"({self._current_sub_item_index + 1}/{len(items)})"]
                    if show_attribute_name:
                        voice.item(name + mp.COLON + current_item + position_info)
                    else:
                        voice.item(current_item + position_info)
                else:
                    if show_attribute_name:
                        voice.item(name + mp.COLON + current_item)
                    else:
                        voice.item(current_item)
            else:
                if show_attribute_name:
                    voice.item(name + mp.COLON + ["无"])
                else:
                    voice.item(["无"])
        else:
            # 普通属性，直接显示
            self._current_attribute_sub_items = []
            if show_attribute_name:
                voice.item(name + mp.COLON + value)
            else:
                voice.item(value)
            
    def _setup_attributes_screen_bindings(self):
        """设置属性界面的按键绑定"""
        # 创建新的绑定对象
        new_bindings = Bindings()
        
        # 创建绑定字符串
        bindings_str = ""
        
        # 尝试从自定义文件加载用户定义的属性界面热键绑定
        user_bindings_path = os.path.join("res", "ui", "attributes_bindings.txt")
        if os.path.exists(user_bindings_path):
            try:
                with open(user_bindings_path, "r", encoding="utf-8") as f:
                    user_bindings = f.read()
                # 使用用户定义的绑定，但强制覆盖LEFT/RIGHT键
                bindings_str = user_bindings
                # 移除用户文件中的LEFT/RIGHT绑定
                lines = bindings_str.split('\n')
                filtered_lines = []
                for line in lines:
                    line_stripped = line.strip()
                    if not (line_stripped.startswith('LEFT:') or line_stripped.startswith('RIGHT:')):
                        filtered_lines.append(line)
                bindings_str = '\n'.join(filtered_lines)
                # 添加我们自己的LEFT/RIGHT绑定和回车键绑定
                bindings_str += "\nLEFT: _attribute_sub_prev\n"
                bindings_str += "RIGHT: _attribute_sub_next\n"
                bindings_str += "RETURN: _attribute_sub_detail\n"
                bindings_str += "KP_ENTER: _attribute_sub_detail\n"
            except Exception as e:
                # 加载失败时使用默认绑定
                bindings_str = self._setup_default_attributes_bindings()
        else:
            # 如果没有自定义文件，则使用默认绑定
            bindings_str = self._setup_default_attributes_bindings()
            
        # 加载绑定
        try:
            # 只在第一次进入属性界面时保存原始绑定
            if not self._in_attributes_screen:
                self._original_bindings = self._bindings
            
            # 创建新的绑定对象并加载绑定字符串
            self._bindings = Bindings()
            self._bindings.load(bindings_str, self)
        except Exception as e:
            # 出错时还原回原始绑定
            if self._original_bindings:
                self._bindings = self._original_bindings
                self._original_bindings = None

    def _setup_default_attributes_bindings(self):
        """设置默认的属性界面绑定"""
        bindings_str = ""
        
        # 创建属性键到索引的映射
        attr_key_to_index = {}
        
        # 为每个属性的首字母设置跳转绑定
        for i, (key, name, _) in enumerate(self._attributes_screen_attrs):
            # 记录每个键对应的索引
            if key:  # 只为有键的属性添加跳转绑定
                attr_key_to_index[key] = i
                
                # 添加小写字母绑定
                bindings_str += f"{key}: _attribute_jump {i}\n"
                # 添加大写字母绑定
                bindings_str += f"{key.upper()}: _attribute_jump {i}\n"
        
        # 定义常用属性键及其属性信息
        common_attrs = {
            'm': ('mdg', ['近战伤害']),
            'r': ('rdg', ['远程伤害']),
            'e': ('rdg_range', ['远程射程']),
            'g': ('can_gather', ['采集能力']),
            'c': ('can_repair', ['修理能力']),
            't': ('gather_time', ['采集时间']),
            'q': ('gather_qty', ['采集数量']),
            'k': ('armor', ['护甲']),
            'p': ('production_type', ['生产类型']),
            "cost": mp.COST_NAME,
            "time_cost": mp.TIME_COST_NAME,
            "population_cost": mp.POPULATION_COST_NAME,
            "population_provided": mp.POPULATION_PROVIDED,
            "heal_level": mp.HEAL_LEVEL,
            "production_time": mp.PRODUCTION_TIME_NAME,
            "production_qty": mp.PRODUCTION_QUANTITY_NAME,
        }
        
        # 获取当前单位
        unit = self._attributes_screen_unit
        
        # 为不在属性列表中但常用的属性键添加特殊处理
        for key, (attr_name, display_name) in common_attrs.items():
            if key not in attr_key_to_index:
                # 检查单位的model是否有这个属性
                if hasattr(unit.model, attr_name):
                    attr_value = getattr(unit.model, attr_name, 0)
                    # 如果属性值大于0，说明单位有这个属性，但可能在界面逻辑中没有被包含
                    if attr_value > 0:
                        # 添加特殊处理，在下次按下该键时检测这个属性
                        bindings_str += f"{key}: _attribute_check_dynamic {attr_name} {display_name[0]}\n"
                        bindings_str += f"{key.upper()}: _attribute_check_dynamic {attr_name} {display_name[0]}\n"
                    else:
                        # 如果属性值为0，说明单位没有这个属性
                        bindings_str += f"{key}: _attribute_not_available {display_name[0]}\n"
                        bindings_str += f"{key.upper()}: _attribute_not_available {display_name[0]}\n"
                else:
                    # 单位完全没有这个属性
                    bindings_str += f"{key}: _attribute_not_available {display_name[0]}\n"
                    bindings_str += f"{key.upper()}: _attribute_not_available {display_name[0]}\n"
        
        # 动态检测单位的gather属性并添加快捷键绑定
        dynamic_bindings = self._get_dynamic_gather_bindings(unit, attr_key_to_index)
        bindings_str += dynamic_bindings
        
        # 添加ESC键退出
        bindings_str += "ESCAPE: _exit_attributes_screen\n"
        
        # 添加上下键导航
        bindings_str += "UP: _attribute_prev\n"
        bindings_str += "DOWN: _attribute_next\n"
        
        # 添加左右键导航子项
        bindings_str += "LEFT: _attribute_sub_prev\n"
        bindings_str += "RIGHT: _attribute_sub_next\n"
        
        # 添加回车键打开子项详细属性
        bindings_str += "RETURN: _attribute_sub_detail\n"
        bindings_str += "KP_ENTER: _attribute_sub_detail\n"
        
        return bindings_str

    def _get_dynamic_gather_bindings(self, unit, attr_key_to_index):
        """获取动态采集属性的键盘绑定"""
        dynamic_bindings = ""
        
        try:
            # 收集所有gather_time和gather_qty属性
            gather_attrs = []
            
            # 遍历单位模型的所有属性
            for attr_name in dir(unit.model):
                # 跳过私有属性和方法
                if attr_name.startswith('_') or callable(getattr(unit.model, attr_name, None)):
                    continue
                
                # 检查是否是gather相关属性
                if attr_name.startswith("gather_time_") or attr_name.startswith("gather_qty_"):
                    attr_value = getattr(unit.model, attr_name, 0)
                    if isinstance(attr_value, (int, float)) and attr_value > 0:
                        gather_attrs.append(attr_name)
            
            # 为找到的gather属性添加绑定（限制数量避免键盘冲突）
            added_count = 0
            max_dynamic_bindings = 5  # 最多添加5个动态绑定
            
            for attr_name in gather_attrs:
                if added_count >= max_dynamic_bindings:
                    break
                
                # 提取资源类型名称
                if attr_name.startswith("gather_time_"):
                    resource_type = attr_name[12:]
                elif attr_name.startswith("gather_qty_"):
                    resource_type = attr_name[11:]
                else:
                    continue
                
                # 获取资源类型的友好名称
                resource_name = self._get_resource_type_name(resource_type)
                
                # 尝试找一个没有被使用的数字键（1-9）
                for num in range(1, 10):
                    key = str(num)
                    if key not in attr_key_to_index:
                        # 添加绑定
                        dynamic_bindings += f"{key}: _attribute_check_dynamic {attr_name} {resource_name}\n"
                        attr_key_to_index[key] = -1  # 标记为已使用
                        added_count += 1
                        break
            
        except Exception as e:
            print(f"生成动态采集绑定时出错: {e}")
        
        return dynamic_bindings

    def cmd_attributes_attr(self, attr_name):
        """响应自定义属性热键，找到并显示指定名称的属性"""
        if not self._in_attributes_screen or not self._attributes_screen_unit:
            return
        
        # 处理可能的情况：属性名可以是msgparts中的常量名，也可以是单字符快捷键
        if len(attr_name) == 1:
            # 单字符快捷键情况，检查是否对应属性界面绑定表中的某个热键
            for i, (key, name, value) in enumerate(self._attributes_screen_attrs):
                if key and key.lower() == attr_name.lower():
                    self._current_attribute_index = i
                    voice.item(name + mp.COLON + value)
                    return
        
        # 特殊属性名称映射表，将常量名映射到模型属性名
        special_attr_map = {
            'HP': 'hp',
            'MANA': 'mana',
            'MELEE_DAMAGE': 'mdg',
            'RANGE_DAMAGE': 'rdg',
            'MELEE_DEFENSE': 'melee_armor',
            'RANGE_DEFENSE': 'range_armor',
            'MDG_RANGE': 'mdg_range',
            'RANGED_RANGE': 'rdg_range',
            'MDG_CD': 'mcd',
            'RDG_CD': 'rcd',
            'SPEED': 'speed',
            'MDG_DODGE': 'dodge',
            'RDG_DODGE': 'dodge',
            'MDG_READY': 'mready',
            'RDG_READY': 'rready',
            'MDG_COVER': 'mcover',
            'RDG_COVER': 'rcover',
            'MDG_VS': 'mdg_vs',
            'RDG_VS': 'rdg_vs',
            'STATS': 'stats',
            'TECHNIC_STATS': 'technic_stats',
            'CAN_GATHER': 'can_gather',
            'GATHER_TIME': 'gather_time',
            'GATHER_QTY': 'gather_qty',
            'CAN_REPAIR': 'can_repair',
        }
        
        # 尝试查找属性常量
        import soundrts.msgparts as mp
        attr_msg_id = None
        
        # 检查是否为已知特殊属性名称
        model_attr_name = special_attr_map.get(attr_name, attr_name.lower())
        
        try:
            # 先尝试直接从mp模块获取属性名常量
            attr_msg_id = getattr(mp, attr_name, None)
        except (AttributeError, TypeError):
            print(f"在msgparts中未找到属性常量: {attr_name}")
            pass
        
        # 在属性列表中查找匹配的属性
        found = False
        
        # 如果找到了消息ID，在属性列表中查找
        if attr_msg_id:
            for i, (_, name, value) in enumerate(self._attributes_screen_attrs):
                # 检查属性名称是否匹配
                if name == attr_msg_id:
                    # 跳转到这个属性
                    self._current_attribute_index = i
                    voice.item(name + mp.COLON + value)
                    found = True
                    break
        
        # 如果没有找到匹配的属性，但是单位模型中存在该属性
        if not found:
            unit = self._attributes_screen_unit
            
            # 尝试从模型中获取属性值
            if hasattr(unit.model, model_attr_name):
                try:
                    attr_value = getattr(unit.model, model_attr_name, 0)
                    # 如果是数值类型的属性
                    if isinstance(attr_value, (int, float)):
                        if attr_value > 0:
                            # 格式化数值
                            from .lib.nofloat import PRECISION
                            value = int(attr_value/PRECISION) if hasattr(PRECISION, "__int__") else attr_value
                            voice.item([attr_name, ":", str(value)])
                            found = True
                    # 如果是字符串或列表类型
                    elif attr_value:
                        voice.item([attr_name, ":", str(attr_value)])
                        found = True
                except Exception as e:
                    pass
            
        # 如果仍然没有找到匹配属性，播放提示音
        if not found:
            voice.item(mp.BEEP)
    
    def cmd__attribute_not_available(self, name):
        """显示属性不可用的消息"""
        # 根据名称获取对应的消息ID
        msg_id = None
        if name == "近战伤害":
            msg_id = mp.MELEE_DAMAGE
        elif name == "远程伤害":
            msg_id = mp.RANGE_DAMAGE
        elif name == "近战射程":
            msg_id = mp.MDG_RANGE
        elif name == "远程射程":
            msg_id = mp.RANGED_RANGE
        else:
            msg_id = [name]
            
        voice.item(msg_id + mp.COLON + mp.NO_SUCH_ATTRIBUTE)
        
    def cmd__attribute_check_dynamic(self, attr_name, display_name):
        """动态检查并显示属性值"""
        unit = self._attributes_screen_unit
        if not hasattr(unit.model, attr_name):
            voice.item([display_name] + mp.COLON + mp.NO_SUCH_ATTRIBUTE)
            return
            
        attr_value = getattr(unit.model, attr_name, 0)
        if attr_value <= 0:
            voice.item([display_name] + mp.COLON + mp.NO_SUCH_ATTRIBUTE)
            return
            
        # 处理不同类型的属性
        if attr_name == "rdg":  # 远程伤害
            value = int(attr_value/PRECISION)
            text = nb2msg(value)
            display_name_msg = mp.RANGE_DAMAGE
            voice.item(display_name_msg + mp.COLON + text)
            
        elif attr_name == "mdg":  # 近战伤害
            value = int(attr_value/PRECISION)
            text = nb2msg(value)
            display_name_msg = mp.MELEE_DAMAGE
            voice.item(display_name_msg + mp.COLON + text)
            
        elif attr_name == "rdg_vs":  # 远程伤害加成
            vs_dict = getattr(unit.model, attr_name, {})
            if not vs_dict:
                display_name_msg = mp.RDG_VS
                voice.item(display_name_msg + mp.COLON + mp.NO_BONUS)
                return
                
            vs_text = []
            for target_type, bonus_value in vs_dict.items():
                bonus_int = int(bonus_value/PRECISION)
                if bonus_int > 0:
                    vs_text += mp.VERSUS + style.get(target_type, "title") + nb2msg(bonus_int) + mp.COMMA
            
            if vs_text:
                # 移除最后一个逗号
                vs_text = vs_text[:-1]
                display_name_msg = mp.RDG_VS
                voice.item(display_name_msg + mp.COLON + vs_text)
            else:
                display_name_msg = mp.RDG_VS
                voice.item(display_name_msg + mp.COLON + mp.NO_BONUS)
                
        elif attr_name == "mdg_vs":  # 近战伤害加成
            vs_dict = getattr(unit.model, attr_name, {})
            if not vs_dict:
                display_name_msg = mp.MDG_VS
                voice.item(display_name_msg + mp.COLON + mp.NO_BONUS)
                return
                
            vs_text = []
            for target_type, bonus_value in vs_dict.items():
                bonus_int = int(bonus_value/PRECISION)
                if bonus_int > 0:
                    vs_text += mp.VERSUS + style.get(target_type, "title") + nb2msg(bonus_int) + mp.COMMA
            
            if vs_text:
                # 移除最后一个逗号
                vs_text = vs_text[:-1]
                display_name_msg = mp.MDG_VS
                voice.item(display_name_msg + mp.COLON + vs_text)
            else:
                display_name_msg = mp.MDG_VS
                voice.item(display_name_msg + mp.COLON + mp.NO_BONUS)
            
        elif attr_name == "rdg_range":  # 远程射程
            value = round(attr_value / 1000.0, 1)  # 转换为格子单位，保留一位小数
            text = nb2msg_float(value)
            display_name_msg = mp.RANGED_RANGE
            voice.item(display_name_msg + mp.COLON + text)
            
        elif attr_name == "mdg_range":  # 近战射程
            value = round(attr_value / 1000.0, 1)  # 转换为格子单位，保留一位小数
            text = nb2msg_float(value)
            display_name_msg = mp.MDG_RANGE
            voice.item(display_name_msg + mp.COLON + text)
            
        elif attr_name == "can_gather":  # 采集能力
            if attr_value and isinstance(attr_value, list):
                gather_types_text = []
                for resource_type in attr_value:
                    resource_name = self._get_resource_type_name(resource_type)
                    gather_types_text.append(resource_name)
                    gather_types_text.extend(mp.COMMA)
                
                if gather_types_text:
                    gather_types_text = gather_types_text[:-1]  # 移除最后一个逗号
                    voice.item(mp.CAN_GATHER + mp.COLON + gather_types_text)
                else:
                    voice.item(mp.CAN_GATHER + mp.COLON + mp.NO_SUCH_ATTRIBUTE)
            else:
                voice.item(mp.CAN_GATHER + mp.COLON + mp.NO_SUCH_ATTRIBUTE)
                
        elif attr_name == "gather_time":  # 采集时间
            if hasattr(unit.model, "gather_time") and unit.model.gather_time:
                if isinstance(unit.model.gather_time, dict):
                    gather_time_text = []
                    for resource_type, time_value in unit.model.gather_time.items():
                        if time_value > 0:
                            # 智能转换时间单位
                            if time_value > 1000:
                                time_seconds = round(time_value / 1000.0, 1)
                            else:
                                time_seconds = round(time_value, 1)
                            resource_name = self._get_resource_type_name(resource_type)
                            gather_time_text.extend([resource_name, ":", str(time_seconds), "秒"])
                            gather_time_text.extend(mp.COMMA)
                    
                    if gather_time_text:
                        gather_time_text = gather_time_text[:-1]  # 移除最后一个逗号
                        voice.item(mp.GATHER_TIME + mp.COLON + gather_time_text)
                    else:
                        voice.item(mp.GATHER_TIME + mp.COLON + mp.NO_SUCH_ATTRIBUTE)
                else:
                    # 单一采集时间值，结合can_gather信息显示
                    # 智能转换时间单位
                    if unit.model.gather_time > 1000:
                        time_seconds = round(unit.model.gather_time / 1000.0, 1)
                    else:
                        time_seconds = round(unit.model.gather_time, 1)
                    
                    # 检查can_gather来确定采集的资源类型
                    if hasattr(unit.model, "can_gather") and unit.model.can_gather:
                        if isinstance(unit.model.can_gather, list) and len(unit.model.can_gather) >= 1:
                            # 有采集类型信息，显示每种类型的采集时间
                            gather_time_text = []
                            for resource_type in unit.model.can_gather:
                                resource_name = self._get_resource_type_name(resource_type)
                                gather_time_text.extend([resource_name, ":", str(time_seconds), "秒"])
                                gather_time_text.extend(mp.COMMA)
                            
                            if gather_time_text:
                                gather_time_text = gather_time_text[:-1]  # 移除最后一个逗号
                                voice.item(mp.GATHER_TIME + mp.COLON + gather_time_text)
                            else:
                                voice.item(mp.GATHER_TIME + mp.COLON + [str(time_seconds), "秒"])
                        else:
                            # can_gather不是列表格式，显示通用时间
                            voice.item(mp.GATHER_TIME + mp.COLON + [str(time_seconds), "秒"])
                    else:
                        # 没有can_gather信息，显示通用时间
                        voice.item(mp.GATHER_TIME + mp.COLON + [str(time_seconds), "秒"])
            else:
                voice.item(mp.GATHER_TIME + mp.COLON + mp.NO_SUCH_ATTRIBUTE)
                
        elif attr_name == "gather_qty":  # 采集数量
            if hasattr(unit.model, "gather_qty") and unit.model.gather_qty:
                if isinstance(unit.model.gather_qty, dict):
                    gather_qty_text = []
                    for resource_type, qty_value in unit.model.gather_qty.items():
                        if qty_value > 0:
                            resource_name = self._get_resource_type_name(resource_type)
                            gather_qty_text.extend([resource_name, ":", str(qty_value)])
                            gather_qty_text.extend(mp.COMMA)
                    
                    if gather_qty_text:
                        gather_qty_text = gather_qty_text[:-1]  # 移除最后一个逗号
                        voice.item(mp.GATHER_QTY + mp.COLON + gather_qty_text)
                    else:
                        voice.item(mp.GATHER_QTY + mp.COLON + mp.NO_SUCH_ATTRIBUTE)
                else:
                    # 单一采集数量值，结合can_gather信息显示
                    qty_value = unit.model.gather_qty
                    
                    # 检查can_gather来确定采集的资源类型
                    if hasattr(unit.model, "can_gather") and unit.model.can_gather:
                        if isinstance(unit.model.can_gather, list) and len(unit.model.can_gather) >= 1:
                            # 有采集类型信息，显示每种类型的采集数量
                            gather_qty_text = []
                            for resource_type in unit.model.can_gather:
                                resource_name = self._get_resource_type_name(resource_type)
                                gather_qty_text.extend([resource_name, ":", str(qty_value)])
                                gather_qty_text.extend(mp.COMMA)
                            
                            if gather_qty_text:
                                gather_qty_text = gather_qty_text[:-1]  # 移除最后一个逗号
                                voice.item(mp.GATHER_QTY + mp.COLON + gather_qty_text)
                            else:
                                voice.item(mp.GATHER_QTY + mp.COLON + [str(qty_value)])
                        else:
                            # can_gather不是列表格式，显示通用数量
                            voice.item(mp.GATHER_QTY + mp.COLON + [str(qty_value)])
                    else:
                        # 没有can_gather信息，显示通用数量
                        voice.item(mp.GATHER_QTY + mp.COLON + [str(qty_value)])
            else:
                voice.item(mp.GATHER_QTY + mp.COLON + mp.NO_SUCH_ATTRIBUTE)
                
        elif attr_name == "can_repair":  # 修理能力
            can_repair_text = mp.YES if attr_value > 0 else mp.NO
            voice.item(mp.CAN_REPAIR + mp.COLON + can_repair_text)
            
        elif attr_name == "production_type":  # 生产类型
            unit = self._attributes_screen_unit
            # 检查单位是否真的有生产能力
            has_production_capability = (
                hasattr(unit.model, "production_type") and unit.model.production_type and
                hasattr(unit.model, "production_time") and unit.model.production_time is not None and
                unit.model.production_time > 0
            )
            
            if has_production_capability and attr_value:
                production_type_name = self._get_resource_type_name(attr_value)
                voice.item(mp.PRODUCTION_TYPE + mp.COLON + [production_type_name])
            else:
                voice.item(mp.PRODUCTION_TYPE + mp.COLON + mp.NO_SUCH_ATTRIBUTE)
                
        elif attr_name == "production_time":  # 生产时间
            # 使用经过科技修正后的生产时间
            unit = self._attributes_screen_unit
            modified_time = self._calculate_modified_production_time(unit)
            if modified_time is not None and modified_time > 0:
                # 智能转换时间单位
                if modified_time > 1000:
                    time_seconds = round(modified_time / 1000.0, 1)
                else:
                    time_seconds = round(modified_time, 1)
                time_text = nb2msg_float(time_seconds) + mp.SECONDS
                voice.item(mp.PRODUCTION_TIME_NAME + mp.COLON + time_text)
            else:
                voice.item(mp.PRODUCTION_TIME_NAME + mp.COLON + mp.NO_SUCH_ATTRIBUTE)
                
        elif attr_name == "production_qty":  # 生产数量
            # 使用经过科技修正后的生产数量
            unit = self._attributes_screen_unit
            modified_qty = self._calculate_modified_production_qty(unit)
            if modified_qty is not None and modified_qty > 0:
                qty_text = nb2msg(modified_qty)
                voice.item(mp.PRODUCTION_QUANTITY_NAME + mp.COLON + qty_text)
            else:
                voice.item(mp.PRODUCTION_QUANTITY_NAME + mp.COLON + mp.NO_SUCH_ATTRIBUTE)
            
        else:  # 其他属性
            # 检查是否是动态采集属性
            if self._check_dynamic_gather_attribute(unit, attr_name, display_name):
                return
                
            # 尝试根据属性名找到对应的消息ID
            display_name_msg = [display_name]
            voice.item(display_name_msg + mp.COLON + [str(attr_value)])

    def cmd__attribute_jump(self, index):
        """跳转到指定属性"""
        index = int(index)
        if 0 <= index < len(self._attributes_screen_attrs):
            self._current_attribute_index = index
            # 重置子项索引
            self._current_sub_item_index = 0
            self._display_current_attribute()

    def cmd__attribute_prev(self):
        """移动到上一个属性（循环）"""
        if len(self._attributes_screen_attrs) == 0:
            return
            
        if self._current_attribute_index > 0:
            self._current_attribute_index -= 1
        else:
            # 如果当前是第一个属性，则循环到最后一个属性
            self._current_attribute_index = len(self._attributes_screen_attrs) - 1
            
        # 重置子项索引
        self._current_sub_item_index = 0
        self._display_current_attribute()
            
    def cmd__attribute_next(self):
        """移动到下一个属性（循环）"""
        if len(self._attributes_screen_attrs) == 0:
            return
            
        if self._current_attribute_index < len(self._attributes_screen_attrs) - 1:
            self._current_attribute_index += 1
        else:
            # 如果当前是最后一个属性，则循环到第一个属性
            self._current_attribute_index = 0
            
        # 重置子项索引
        self._current_sub_item_index = 0
        self._display_current_attribute()
    
    def cmd__attribute_sub_prev(self):
        """在当前属性的子项中向前导航（仅对可导航属性有效）"""
        if len(self._current_attribute_sub_items) <= 1:
            # 如果没有子项或只有一个子项，播放提示音
            voice.item(mp.BEEP)
            return
            
        if self._current_sub_item_index > 0:
            self._current_sub_item_index -= 1
        else:
            # 循环到最后一个子项
            self._current_sub_item_index = len(self._current_attribute_sub_items) - 1
            
        # 子项导航时不显示属性名
        self._display_current_attribute(show_attribute_name=False)
    
    def cmd__attribute_sub_next(self):
        """在当前属性的子项中向后导航（仅对可导航属性有效）"""
        if len(self._current_attribute_sub_items) <= 1:
            # 如果没有子项或只有一个子项，播放提示音
            voice.item(mp.BEEP)
            return
            
        if self._current_sub_item_index < len(self._current_attribute_sub_items) - 1:
            self._current_sub_item_index += 1
        else:
            # 循环到第一个子项
            self._current_sub_item_index = 0
            
        # 子项导航时不显示属性名
        self._display_current_attribute(show_attribute_name=False)
    
    def cmd__attribute_sub_detail(self):
        """打开当前选中的可训练单位/可升级单位/可研究科技/护甲的详细属性界面"""
        # 检查是否在属性界面
        if not self._in_attributes_screen:
            voice.item(mp.BEEP)
            return
            
        # 检查当前是否在可导航属性上
        if (self._current_attribute_index < 0 or 
            self._current_attribute_index >= len(self._attributes_screen_attrs)):
            voice.item(mp.BEEP)
            return
            
        _, attr_name, attr_value = self._attributes_screen_attrs[self._current_attribute_index]
        current_unit = self._attributes_screen_unit
        
        # 检查是否是护甲属性（单个项目，非列表）
        if attr_name == mp.CURRENT_ARMOR:
            # 处理护甲详情查看
            if not hasattr(current_unit, "armor") or not current_unit.armor:
                voice.item(mp.BEEP)
                return
            
            # 显示护甲详情
            self._show_armor_detail(current_unit, current_unit.armor)
            return
        
        # 检查是否是当前武器属性（单个项目，非列表）
        if attr_name == mp.CURRENT_WEAPON:
            # 处理当前武器详情查看
            if not hasattr(current_unit, "weapons") or not current_unit.weapons:
                voice.item(mp.BEEP)
                return
            
            # 获取当前武器
            current_weapon = None
            if hasattr(current_unit, 'current_weapon') and current_unit.current_weapon:
                current_weapon = current_unit.current_weapon
            elif hasattr(current_unit.model, 'current_weapon') and current_unit.model.current_weapon:
                current_weapon = current_unit.model.current_weapon
            else:
                # 如果没有current_weapon或者为None，使用第一个武器
                current_weapon = current_unit.weapons[0]
            
            if current_weapon:
                # 显示武器详情
                self._show_weapon_detail(current_unit, current_weapon)
                return
            else:
                voice.item(mp.BEEP)
                return
            
        # 检查当前属性是否有子项
        if len(self._current_attribute_sub_items) == 0:
            voice.item(mp.BEEP)
            return
            
        # 确认这是可导航的属性（可训练单位、可建造建筑、可升级单位、可研究科技、可使用技能、可采集资源、可用武器或库存物品）
        if not (isinstance(attr_value, tuple) and len(attr_value) == 2 and 
                attr_value[0] in ["CAN_TRAIN_ITEMS", "CAN_BUILD_ITEMS", "CAN_UPGRADE_TO_ITEMS", "CAN_RESEARCH_ITEMS", "CAN_USE_SKILL_ITEMS", "CAN_GATHER_ITEMS", "AVAILABLE_WEAPONS_ITEMS", "INVENTORY_ITEMS"]):
            voice.item(mp.BEEP)
            return
        
        item_type = attr_value[0]
        current_unit = self._attributes_screen_unit
        
        # 根据不同类型处理
        if item_type == "CAN_TRAIN_ITEMS":
            # 处理可训练单位
            if not hasattr(current_unit, "can_train") or not current_unit.can_train:
                voice.item(mp.BEEP)
                return
                
            # 获取当前选中的子项（可训练单位类型）
            train_items = attr_value[1]
            if self._current_sub_item_index >= len(train_items):
                voice.item(mp.BEEP)
                return
                
            # 从 can_train 中获取单位类型名称
            unit_types = []
            if isinstance(current_unit.can_train, dict):
                unit_types = list(current_unit.can_train.keys())
            else:
                unit_types = list(current_unit.can_train)
                
            if self._current_sub_item_index >= len(unit_types):
                voice.item(mp.BEEP)
                return
                
            selected_unit_type = unit_types[self._current_sub_item_index]
            
        elif item_type == "CAN_BUILD_ITEMS":
            # 处理可建造建筑
            if not hasattr(current_unit, "can_build") or not current_unit.can_build:
                voice.item(mp.BEEP)
                return
                
            # 获取当前选中的子项（可建造建筑类型）
            build_items = attr_value[1]
            if self._current_sub_item_index >= len(build_items):
                voice.item(mp.BEEP)
                return
                
            # 从 can_build 中获取建筑类型名称
            building_types = []
            if isinstance(current_unit.can_build, dict):
                building_types = list(current_unit.can_build.keys())
            else:
                building_types = list(current_unit.can_build)
                
            if self._current_sub_item_index >= len(building_types):
                voice.item(mp.BEEP)
                return
                
            selected_unit_type = building_types[self._current_sub_item_index]
            
        elif item_type == "CAN_UPGRADE_TO_ITEMS":
            # 处理可升级单位
            if not hasattr(current_unit, "can_upgrade_to") or not current_unit.can_upgrade_to:
                voice.item(mp.BEEP)
                return
                
            # 获取当前选中的子项（可升级单位类型）
            upgrade_items = attr_value[1]
            if self._current_sub_item_index >= len(upgrade_items):
                voice.item(mp.BEEP)
                return
                
            # 从 can_upgrade_to 中获取单位类型名称
            upgrade_types = list(current_unit.can_upgrade_to)
            if self._current_sub_item_index >= len(upgrade_types):
                voice.item(mp.BEEP)
                return
                
            selected_unit_type = upgrade_types[self._current_sub_item_index]
            
        elif item_type == "CAN_RESEARCH_ITEMS":
            # 处理可研究科技
            if not hasattr(current_unit, "can_research") or not current_unit.can_research:
                voice.item(mp.BEEP)
                return
                
            # 获取当前选中的子项（可研究科技类型）
            research_items = attr_value[1]
            if self._current_sub_item_index >= len(research_items):
                voice.item(mp.BEEP)
                return
                
            # 从 can_research 中获取科技类型名称
            research_types = list(current_unit.can_research)
            if self._current_sub_item_index >= len(research_types):
                voice.item(mp.BEEP)
                return
                
            selected_unit_type = research_types[self._current_sub_item_index]
            
        elif item_type == "CAN_USE_SKILL_ITEMS":
            # 处理可使用技能
            if not hasattr(current_unit, "can_use_skill") or not current_unit.can_use_skill:
                voice.item(mp.BEEP)
                return
                
            # 获取当前选中的子项（可使用技能类型）
            skill_items = attr_value[1]
            if self._current_sub_item_index >= len(skill_items):
                voice.item(mp.BEEP)
                return
                
            # 从 can_use_skill 中获取技能类型名称
            skill_types = list(current_unit.can_use_skill)
            if self._current_sub_item_index >= len(skill_types):
                voice.item(mp.BEEP)
                return
                
            selected_unit_type = skill_types[self._current_sub_item_index]
            
        elif item_type == "CAN_GATHER_ITEMS":
            # 处理可采集资源
            if not hasattr(current_unit.model, "can_gather") or not current_unit.model.can_gather:
                voice.item(mp.BEEP)
                return
                
            # 获取当前选中的子项（可采集资源类型）
            gather_items = attr_value[1]
            if self._current_sub_item_index >= len(gather_items):
                voice.item(mp.BEEP)
                return
                
            # 从 can_gather 中获取资源类型名称
            resource_types = list(current_unit.model.can_gather)
            if self._current_sub_item_index >= len(resource_types):
                voice.item(mp.BEEP)
                return
                
            selected_resource_type = resource_types[self._current_sub_item_index]
            
            # 显示增强的资源采集详情
            self._show_enhanced_resource_gather_detail(current_unit, selected_resource_type)
            return
        
        elif item_type == "AVAILABLE_WEAPONS_ITEMS":
            # 处理可用武器
            if not hasattr(current_unit, "weapons") or not current_unit.weapons:
                voice.item(mp.BEEP)
                return
                
            # 获取当前选中的子项（可用武器类型）
            weapon_items = attr_value[1]
            if self._current_sub_item_index >= len(weapon_items):
                voice.item(mp.BEEP)
                return
                
            # 从 weapons 中获取武器类型名称
            weapon_types = list(current_unit.weapons)
            if self._current_sub_item_index >= len(weapon_types):
                voice.item(mp.BEEP)
                return
                
            selected_weapon_type = weapon_types[self._current_sub_item_index]
            
            # 显示武器详情
            self._show_weapon_detail(current_unit, selected_weapon_type)
            return
        
        elif item_type == "INVENTORY_ITEMS":
            # 处理库存物品
            if not hasattr(current_unit, "inventory") or not current_unit.inventory:
                voice.item(mp.BEEP)
                return
                
            # 获取当前选中的子项（库存物品）
            inventory_items = attr_value[1]
            if self._current_sub_item_index >= len(inventory_items):
                voice.item(mp.BEEP)
                return
                
            # 从 inventory 中获取物品类型名称
            if self._current_sub_item_index >= len(current_unit.inventory):
                voice.item(mp.BEEP)
                return
                
            selected_item = current_unit.inventory[self._current_sub_item_index]
            
            # 显示物品详情
            self._show_item_detail(selected_item.type_name)
            return
        
        self._show_unit_detail(selected_unit_type)

    def _show_weapon_detail(self, unit, weapon_type_name):
        """显示指定武器类型的详细属性界面"""
        try:
            # 导入 rules
            from .definitions import rules, style
            
            # 获取武器类型定义
            weapon_class = rules.unit_class(weapon_type_name)
            
            # 如果找不到武器类型定义，显示基本信息
            if weapon_class is None:
                voice.item(mp.NO_SUCH_ATTRIBUTE)
                return
            
            # 保存当前状态，以便返回
            self._saved_attributes_state = {
                'unit': self._attributes_screen_unit,
                'attrs': self._attributes_screen_attrs,
                'index': self._current_attribute_index,
                'sub_index': self._current_sub_item_index,
                'sub_items': self._current_attribute_sub_items
            }
            
            # 切换到详细界面
            self._in_detail_attributes_screen = True
            
            # 构建武器属性列表
            attrs = []
            
            # 显示武器名称
            weapon_title = style.get(weapon_type_name, "title")
            if weapon_title:
                if isinstance(weapon_title, list):
                    title_text = weapon_title
                else:
                    title_text = [str(weapon_title)]
            else:
                title_text = [weapon_type_name]
            
            attrs.append(("", mp.WEAPON_NAME, title_text))
            
            # 创建临时武器实例来获取property属性的值
            try:
                temp_weapon = weapon_class()
            except:
                temp_weapon = None
            
            # 显示武器类型 (is_a)
            if hasattr(weapon_class, "is_a") and weapon_class.is_a:
                is_a_text = []
                if isinstance(weapon_class.is_a, (list, tuple)):
                    for weapon_type in weapon_class.is_a:
                        type_title = style.get(weapon_type, "title")
                        if type_title:
                            if isinstance(type_title, list):
                                is_a_text.extend(type_title)
                            else:
                                is_a_text.append(str(type_title))
                        else:
                            is_a_text.append(str(weapon_type))
                        is_a_text.extend(mp.COMMA)
                    # 移除最后一个逗号
                    if is_a_text and is_a_text[-1] in mp.COMMA:
                        is_a_text = is_a_text[:-1]
                else:
                    # 单个类型
                    type_title = style.get(weapon_class.is_a, "title")
                    if type_title:
                        if isinstance(type_title, list):
                            is_a_text.extend(type_title)
                        else:
                            is_a_text.append(str(type_title))
                    else:
                        is_a_text.append(str(weapon_class.is_a))
                
                if is_a_text:
                    attrs.append(("i", mp.IS_A, is_a_text))
            
            # 显示武器职业 (class)
            if hasattr(weapon_class, "class"):
                weapon_classes = getattr(weapon_class, "class")
                if weapon_classes:
                    class_text = []
                    if isinstance(weapon_classes, list):
                        for class_type in weapon_classes:
                            class_title = style.get(class_type, "title")
                            if class_title:
                                if isinstance(class_title, list):
                                    class_text.extend(class_title)
                                else:
                                    class_text.append(str(class_title))
                            else:
                                class_text.append(str(class_type))
                            class_text.extend(mp.COMMA)
                        # 移除最后一个逗号
                        if class_text and class_text[-1] in mp.COMMA:
                            class_text = class_text[:-1]
                    else:
                        # 单个职业
                        class_title = style.get(weapon_classes, "title")
                        if class_title:
                            if isinstance(class_title, list):
                                class_text.extend(class_title)
                            else:
                                class_text.append(str(class_title))
                        else:
                            class_text.append(str(weapon_classes))
                    
                    if class_text:
                        attrs.append(("c", mp.CLASS, class_text))
            
            # 显示武器的各种属性
            # 从武器类获取基础属性值
            if hasattr(weapon_class, "mdg") and weapon_class.mdg > 0:
                mdg_text = nb2msg_float(weapon_class.mdg / PRECISION)
                attrs.append(("m", mp.MELEE_DAMAGE, mdg_text))
            
            if hasattr(weapon_class, "rdg") and weapon_class.rdg > 0:
                rdg_text = nb2msg_float(weapon_class.rdg / PRECISION)
                attrs.append(("r", mp.RANGE_DAMAGE, rdg_text))
            
            # 显示bonus属性 - 需要从临时实例获取或检查类定义
            if temp_weapon:
                # 从临时实例获取bonus属性
                if hasattr(temp_weapon, "mdg_bonus") and temp_weapon.mdg_bonus > 0:
                    mdg_bonus_text = nb2msg_float(temp_weapon.mdg_bonus / PRECISION)
                    attrs.append(("", mp.MELEE_DAMAGE + [" "] + mp.BONUS, mdg_bonus_text))
                
                if hasattr(temp_weapon, "rdg_bonus") and temp_weapon.rdg_bonus > 0:
                    rdg_bonus_text = nb2msg_float(temp_weapon.rdg_bonus / PRECISION)
                    attrs.append(("", mp.RANGE_DAMAGE + [" "] + mp.BONUS, rdg_bonus_text))
            else:
                # 如果无法创建实例，尝试从类的__dict__获取原始值
                if hasattr(weapon_class, "__dict__"):
                    class_dict = weapon_class.__dict__
                    if "mdg_bonus" in class_dict and isinstance(class_dict["mdg_bonus"], (int, float)) and class_dict["mdg_bonus"] > 0:
                        mdg_bonus_text = nb2msg_float(class_dict["mdg_bonus"] / PRECISION)
                        attrs.append(("", mp.MELEE_DAMAGE + [" "] + mp.BONUS, mdg_bonus_text))
                    
                    if "rdg_bonus" in class_dict and isinstance(class_dict["rdg_bonus"], (int, float)) and class_dict["rdg_bonus"] > 0:
                        rdg_bonus_text = nb2msg_float(class_dict["rdg_bonus"] / PRECISION)
                        attrs.append(("", mp.RANGE_DAMAGE + [" "] + mp.BONUS, rdg_bonus_text))
            
            if hasattr(weapon_class, "mdf") and weapon_class.mdf > 0:
                mdf_text = nb2msg_float(weapon_class.mdf / PRECISION)
                attrs.append(("d", mp.MELEE_DEFENSE, mdf_text))
            
            if hasattr(weapon_class, "rdf") and weapon_class.rdf > 0:
                rdf_text = nb2msg_float(weapon_class.rdf / PRECISION)
                attrs.append(("f", mp.RANGE_DEFENSE, rdf_text))
            
            if hasattr(weapon_class, "mdg_cd") and weapon_class.mdg_cd > 0:
                mdg_cd_text = nb2msg_float(weapon_class.mdg_cd / PRECISION)
                attrs.append(("a", mp.MDG_CD, mdg_cd_text))
            
            if hasattr(weapon_class, "rdg_cd") and weapon_class.rdg_cd > 0:
                rdg_cd_text = nb2msg_float(weapon_class.rdg_cd / PRECISION)
                attrs.append(("a", mp.RDG_CD, rdg_cd_text))
            
            if hasattr(weapon_class, "mdg_range") and weapon_class.mdg_range > 0:
                mdg_range_text = nb2msg_float(weapon_class.mdg_range / PRECISION)
                attrs.append(("m", mp.MDG_RANGE, mdg_range_text))
            
            if hasattr(weapon_class, "rdg_range") and weapon_class.rdg_range > 0:
                rdg_range_text = nb2msg_float(weapon_class.rdg_range / PRECISION)
                attrs.append(("r", mp.RANGED_RANGE, rdg_range_text))
            
            # 处理最小射程属性
            if hasattr(weapon_class, "mdg_minimal_range") and weapon_class.mdg_minimal_range > 0:
                mdg_minimal_range_text = nb2msg_float(weapon_class.mdg_minimal_range / PRECISION)
                attrs.append(("", mp.MDG_MINIMAL_RANGE, mdg_minimal_range_text))
            
            if hasattr(weapon_class, "rdg_minimal_range") and weapon_class.rdg_minimal_range > 0:
                rdg_minimal_range_text = nb2msg_float(weapon_class.rdg_minimal_range / PRECISION)
                attrs.append(("", mp.RDG_MINIMAL_RANGE, rdg_minimal_range_text))
            
            # 处理攻击前摇属性
            if hasattr(weapon_class, "mdg_ready") and weapon_class.mdg_ready > 0:
                mdg_ready_text = nb2msg_float(weapon_class.mdg_ready / PRECISION)
                attrs.append(("", mp.MDG_READY, mdg_ready_text))
            
            if hasattr(weapon_class, "rdg_ready") and weapon_class.rdg_ready > 0:
                rdg_ready_text = nb2msg_float(weapon_class.rdg_ready / PRECISION)
                attrs.append(("", mp.RDG_READY, rdg_ready_text))
            
            # 处理暴击相关属性
            if hasattr(weapon_class, "mdg_crit") and weapon_class.mdg_crit > 0:
                mdg_crit_text = nb2msg_float(weapon_class.mdg_crit / 1000)
                attrs.append(("", mp.MDG_CRIT, mdg_crit_text))
            
            if hasattr(weapon_class, "rdg_crit") and weapon_class.rdg_crit > 0:
                rdg_crit_text = nb2msg_float(weapon_class.rdg_crit / 1000)
                attrs.append(("", mp.RDG_CRIT, rdg_crit_text))
            
            if hasattr(weapon_class, "mdg_crit_rate") and weapon_class.mdg_crit_rate > 0:
                mdg_crit_rate_text = nb2msg_float(weapon_class.mdg_crit_rate)
                attrs.append(("", mp.MDG_CRIT_RATE, mdg_crit_rate_text))
            
            if hasattr(weapon_class, "rdg_crit_rate") and weapon_class.rdg_crit_rate > 0:
                rdg_crit_rate_text = nb2msg_float(weapon_class.rdg_crit_rate)
                attrs.append(("", mp.RDG_CRIT_RATE, rdg_crit_rate_text))
            
            # 显示暴击bonus属性
            if temp_weapon:
                if hasattr(temp_weapon, "mdg_crit_bonus") and temp_weapon.mdg_crit_bonus > 0:
                    mdg_crit_bonus_text = nb2msg_float(temp_weapon.mdg_crit_bonus / 1000)
                    attrs.append(("", mp.MDG_CRIT + [" "] + mp.BONUS, mdg_crit_bonus_text))
                
                if hasattr(temp_weapon, "rdg_crit_bonus") and temp_weapon.rdg_crit_bonus > 0:
                    rdg_crit_bonus_text = nb2msg_float(temp_weapon.rdg_crit_bonus / 1000)
                    attrs.append(("", mp.RDG_CRIT + [" "] + mp.BONUS, rdg_crit_bonus_text))
                
                if hasattr(temp_weapon, "mdg_crit_rate_bonus") and temp_weapon.mdg_crit_rate_bonus > 0:
                    mdg_crit_rate_bonus_text = nb2msg_float(temp_weapon.mdg_crit_rate_bonus)
                    attrs.append(("", mp.MDG_CRIT_RATE + [" "] + mp.BONUS, mdg_crit_rate_bonus_text))
                
                if hasattr(temp_weapon, "rdg_crit_rate_bonus") and temp_weapon.rdg_crit_rate_bonus > 0:
                    rdg_crit_rate_bonus_text = nb2msg_float(temp_weapon.rdg_crit_rate_bonus)
                    attrs.append(("", mp.RDG_CRIT_RATE + [" "] + mp.BONUS, rdg_crit_rate_bonus_text))
            
            # 处理穿甲相关属性
            if hasattr(weapon_class, "mdg_piercing") and weapon_class.mdg_piercing > 0:
                mdg_piercing_text = nb2msg_float(weapon_class.mdg_piercing)
                attrs.append(("", mp.MDG_PIERCING, mdg_piercing_text))
            
            if hasattr(weapon_class, "rdg_piercing") and weapon_class.rdg_piercing > 0:
                rdg_piercing_text = nb2msg_float(weapon_class.rdg_piercing)
                attrs.append(("", mp.RDG_PIERCING, rdg_piercing_text))
            
            if hasattr(weapon_class, "mdg_piercing_rate") and weapon_class.mdg_piercing_rate > 0:
                mdg_piercing_rate_text = nb2msg_float(weapon_class.mdg_piercing_rate)
                attrs.append(("", mp.MDG_PIERCING_RATE, mdg_piercing_rate_text))
            
            if hasattr(weapon_class, "rdg_piercing_rate") and weapon_class.rdg_piercing_rate > 0:
                rdg_piercing_rate_text = nb2msg_float(weapon_class.rdg_piercing_rate)
                attrs.append(("", mp.RDG_PIERCING_RATE, rdg_piercing_rate_text))
            
            # 显示穿甲bonus属性
            if temp_weapon:
                if hasattr(temp_weapon, "mdg_piercing_bonus") and temp_weapon.mdg_piercing_bonus > 0:
                    mdg_piercing_bonus_text = nb2msg_float(temp_weapon.mdg_piercing_bonus)
                    attrs.append(("", mp.MDG_PIERCING + [" "] + mp.BONUS, mdg_piercing_bonus_text))
                
                if hasattr(temp_weapon, "rdg_piercing_bonus") and temp_weapon.rdg_piercing_bonus > 0:
                    rdg_piercing_bonus_text = nb2msg_float(temp_weapon.rdg_piercing_bonus)
                    attrs.append(("", mp.RDG_PIERCING + [" "] + mp.BONUS, rdg_piercing_bonus_text))
            
            # 处理速度属性
            if hasattr(weapon_class, "speed") and weapon_class.speed > 0:
                speed_text = nb2msg_float(weapon_class.speed / PRECISION)
                attrs.append(("s", mp.SPEED, speed_text))
            
            # 处理溅射伤害属性
            if hasattr(weapon_class, "mdg_splash") and weapon_class.mdg_splash > 0:
                mdg_splash_text = nb2msg_float(weapon_class.mdg_splash / PRECISION)
                attrs.append(("", mp.MDG_SPLASH, mdg_splash_text))
            
            if hasattr(weapon_class, "rdg_splash") and weapon_class.rdg_splash > 0:
                rdg_splash_text = nb2msg_float(weapon_class.rdg_splash / PRECISION)
                attrs.append(("", mp.RDG_SPLASH, rdg_splash_text))
            
            if hasattr(weapon_class, "mdg_radius") and weapon_class.mdg_radius > 0:
                mdg_radius_text = nb2msg_float(weapon_class.mdg_radius / PRECISION)
                attrs.append(("", mp.MDG_RADIUS, mdg_radius_text))
            
            if hasattr(weapon_class, "rdg_radius") and weapon_class.rdg_radius > 0:
                rdg_radius_text = nb2msg_float(weapon_class.rdg_radius / PRECISION)
                attrs.append(("", mp.RDG_RADIUS, rdg_radius_text))
            
            # 处理覆盖和闪避属性
            if hasattr(weapon_class, "mdg_cover") and weapon_class.mdg_cover > 0:
                mdg_cover_text = nb2msg_float(weapon_class.mdg_cover / PRECISION)
                attrs.append(("", mp.MDG_COVER, mdg_cover_text))
            
            if hasattr(weapon_class, "rdg_cover") and weapon_class.rdg_cover > 0:
                rdg_cover_text = nb2msg_float(weapon_class.rdg_cover / PRECISION)
                attrs.append(("", mp.RDG_COVER, rdg_cover_text))
            
            if hasattr(weapon_class, "mdg_dodge") and weapon_class.mdg_dodge > 0:
                mdg_dodge_text = nb2msg_float(weapon_class.mdg_dodge / PRECISION)
                attrs.append(("", mp.MDG_DODGE, mdg_dodge_text))
            
            if hasattr(weapon_class, "rdg_dodge") and weapon_class.rdg_dodge > 0:
                rdg_dodge_text = nb2msg_float(weapon_class.rdg_dodge / PRECISION)
                attrs.append(("", mp.RDG_DODGE, rdg_dodge_text))
            
            # 处理攻击目标类型
            # 近战攻击目标（只有武器有近战攻击能力时才显示）
            if (hasattr(weapon_class, "mdg") and weapon_class.mdg > 0 and 
                hasattr(weapon_class, "mdg_targets") and weapon_class.mdg_targets):
                targets_text = []
                for target_type in weapon_class.mdg_targets:
                    if target_type == "ground":
                        targets_text.extend(mp.TARGET_GROUND)
                    elif target_type == "air":
                        targets_text.extend(mp.TARGET_AIR)
                    elif target_type == "building":
                        targets_text.extend(mp.TARGET_BUILDING)
                    elif target_type == "unit":
                        targets_text.extend(mp.TARGET_UNIT)
                    else:
                        # 如果是具体的单位类型名称，尝试获取其标题
                        type_title = style.get(target_type, "title")
                        if type_title:
                            targets_text.extend(type_title)
                        else:
                            targets_text.append(target_type)
                    targets_text.extend(mp.COMMA)
                
                if targets_text:
                    targets_text = targets_text[:-1]  # 移除最后一个逗号
                    attrs.append(("", mp.MDG_TARGETS, targets_text))
            
            # 远程攻击目标（只有武器有远程攻击能力时才显示）
            if (hasattr(weapon_class, "rdg") and weapon_class.rdg > 0 and 
                hasattr(weapon_class, "rdg_targets") and weapon_class.rdg_targets):
                targets_text = []
                for target_type in weapon_class.rdg_targets:
                    if target_type == "ground":
                        targets_text.extend(mp.TARGET_GROUND)
                    elif target_type == "air":
                        targets_text.extend(mp.TARGET_AIR)
                    elif target_type == "building":
                        targets_text.extend(mp.TARGET_BUILDING)
                    elif target_type == "unit":
                        targets_text.extend(mp.TARGET_UNIT)
                    else:
                        # 如果是具体的单位类型名称，尝试获取其标题
                        type_title = style.get(target_type, "title")
                        if type_title:
                            targets_text.extend(type_title)
                        else:
                            targets_text.append(target_type)
                    targets_text.extend(mp.COMMA)
                
                if targets_text:
                    targets_text = targets_text[:-1]  # 移除最后一个逗号
                    attrs.append(("", mp.RDG_TARGETS, targets_text))
            
            # 处理vs属性
            if hasattr(weapon_class, "mdg_vs") and weapon_class.mdg_vs:
                vs_text = []
                grouped_targets = {}
                for target_type, value in weapon_class.mdg_vs.items():
                    value_float = value / PRECISION
                    if value_float > 0:
                        if value_float not in grouped_targets:
                            grouped_targets[value_float] = []
                        grouped_targets[value_float].append(target_type)
                
                for value_float, target_types in grouped_targets.items():
                    combined_text = []
                    for target_type in target_types:
                        target_title = style.get(target_type, "title")
                        if target_title:
                            combined_text.extend(target_title)
                        else:
                            combined_text.append(target_type)
                        combined_text.extend(mp.COMMA)
                    
                    if combined_text:
                        combined_text = combined_text[:-1]  # 移除最后一个逗号
                        combined_text.extend(nb2msg_float(value_float))
                        combined_text.extend(mp.COMMA)
                    vs_text.extend(mp.VERSUS)
                    vs_text.extend(combined_text)
                
                if vs_text:
                    vs_text = vs_text[:-1]  # 移除最后一个逗号
                    attrs.append(("", mp.MDG_VS, vs_text))
            
            if hasattr(weapon_class, "rdg_vs") and weapon_class.rdg_vs:
                vs_text = []
                grouped_targets = {}
                for target_type, value in weapon_class.rdg_vs.items():
                    value_float = value / PRECISION
                    if value_float > 0:
                        if value_float not in grouped_targets:
                            grouped_targets[value_float] = []
                        grouped_targets[value_float].append(target_type)
                
                for value_float, target_types in grouped_targets.items():
                    combined_text = []
                    for target_type in target_types:
                        target_title = style.get(target_type, "title")
                        if target_title:
                            combined_text.extend(target_title)
                        else:
                            combined_text.append(target_type)
                        combined_text.extend(mp.COMMA)
                    
                    if combined_text:
                        combined_text = combined_text[:-1]  # 移除最后一个逗号
                        combined_text.extend(nb2msg_float(value_float))
                        combined_text.extend(mp.COMMA)
                    vs_text.extend(mp.VERSUS)
                    vs_text.extend(combined_text)
                
                if vs_text:
                    vs_text = vs_text[:-1]  # 移除最后一个逗号
                    attrs.append(("", mp.RDG_VS, vs_text))
            
            # 显示可使用的科技 (can_use_tech)
            if hasattr(weapon_class, "can_use_tech") and weapon_class.can_use_tech:
                tech_text = []
                if isinstance(weapon_class.can_use_tech, (list, tuple)):
                    for tech_name in weapon_class.can_use_tech:
                        tech_title = style.get(tech_name, "title")
                        if tech_title:
                            if isinstance(tech_title, list):
                                tech_text.extend(tech_title)
                            else:
                                tech_text.append(str(tech_title))
                        else:
                            tech_text.append(str(tech_name))
                        tech_text.extend(mp.COMMA)
                    # 移除最后一个逗号
                    if tech_text and tech_text[-1] in mp.COMMA:
                        tech_text = tech_text[:-1]
                else:
                    # 单个科技
                    tech_title = style.get(weapon_class.can_use_tech, "title")
                    if tech_title:
                        if isinstance(tech_title, list):
                            tech_text.extend(tech_title)
                        else:
                            tech_text.append(str(tech_title))
                    else:
                        tech_text.append(str(weapon_class.can_use_tech))
                
                if tech_text:
                    attrs.append(("", mp.CAN_USE_TECH, tech_text))
            
            # 显示所有武器属性（用于调试）
            # 如果上面的属性都没有，显示武器类的所有属性
            if len(attrs) == 1:  # 只有武器名称
                debug_attrs = []
                for attr_name in dir(weapon_class):
                    if not attr_name.startswith('_') and not callable(getattr(weapon_class, attr_name)):
                        attr_value = getattr(weapon_class, attr_name)
                        if isinstance(attr_value, (int, float)) and attr_value > 0:
                            debug_attrs.append(f"{attr_name}: {attr_value}")
                
                if debug_attrs:
                    attrs.append(("", ["所有属性"], debug_attrs[:5]))  # 只显示前5个属性
            
            # 创建一个简单的临时对象用于属性界面
            class SimpleWeapon:
                def __init__(self):
                    self.model = weapon_class
                    self.hp = 0
                    self.hp_max = 0
                    self.mana = 0
                    self.mana_max = 0
                    self.is_a_building = False
                    
                @property
                def hp_status(self):
                    return ["无生命值"]
                    
                @property
                def mana_status(self):
                    return ["无魔法值"]
            
            # 设置新的属性界面
            self._attributes_screen_unit = SimpleWeapon()
            self._attributes_screen_attrs = attrs
            self._current_attribute_index = 0
            self._current_sub_item_index = 0
            self._current_attribute_sub_items = []
            
            # 播放武器名称
            if len(attrs) > 1:
                voice.item(title_text + ["的属性"])
            else:
                voice.item(title_text + ["没有可用属性"])
            
            # 显示第一个属性
            if len(attrs) > 1:
                self._display_current_attribute()
            
            # 不需要重新设置键盘绑定，保持现有的绑定
            
        except Exception as e:
            # 错误处理
            voice.item(["显示武器详情时出错"] + [str(e)])

    def _show_armor_detail(self, unit, armor_type_name):
        """显示指定护甲类型的详细属性界面"""
        try:
            # 导入 rules
            from .definitions import rules, style
            
            # 获取护甲类型定义
            armor_class = rules.unit_class(armor_type_name)
            
            # 如果找不到护甲类型定义，显示基本信息
            if armor_class is None:
                voice.item(mp.NO_SUCH_ATTRIBUTE)
                return
            
            # 保存当前状态，以便返回
            self._saved_attributes_state = {
                'unit': self._attributes_screen_unit,
                'attrs': self._attributes_screen_attrs,
                'index': self._current_attribute_index,
                'sub_index': self._current_sub_item_index,
                'sub_items': self._current_attribute_sub_items
            }
            
            # 切换到详细界面
            self._in_detail_attributes_screen = True
            
            # 构建护甲属性列表
            attrs = []
            
            # 显示护甲名称
            armor_title = style.get(armor_type_name, "title")
            if armor_title:
                if isinstance(armor_title, list):
                    title_text = armor_title
                else:
                    title_text = [str(armor_title)]
            else:
                title_text = [armor_type_name]
            
            attrs.append(("", mp.ARMOR_NAME, title_text))
            
            # 创建临时护甲实例来获取property属性的值
            try:
                temp_armor = armor_class()
            except:
                temp_armor = None
            
            # 显示护甲类型 (is_a)
            if hasattr(armor_class, "is_a") and armor_class.is_a:
                is_a_text = []
                if isinstance(armor_class.is_a, (list, tuple)):
                    for armor_type in armor_class.is_a:
                        type_title = style.get(armor_type, "title")
                        if type_title:
                            if isinstance(type_title, list):
                                is_a_text.extend(type_title)
                            else:
                                is_a_text.append(str(type_title))
                        else:
                            is_a_text.append(str(armor_type))
                        is_a_text.extend(mp.COMMA)
                    # 移除最后一个逗号
                    if is_a_text and is_a_text[-1] in mp.COMMA:
                        is_a_text = is_a_text[:-1]
                else:
                    # 单个类型
                    type_title = style.get(armor_class.is_a, "title")
                    if type_title:
                        if isinstance(type_title, list):
                            is_a_text.extend(type_title)
                        else:
                            is_a_text.append(str(type_title))
                    else:
                        is_a_text.append(str(armor_class.is_a))
                
                if is_a_text:
                    attrs.append(("i", mp.IS_A, is_a_text))
            
            # 显示护甲职业 (class)
            if hasattr(armor_class, "class"):
                armor_classes = getattr(armor_class, "class")
                if armor_classes:
                    class_text = []
                    if isinstance(armor_classes, list):
                        for class_type in armor_classes:
                            class_title = style.get(class_type, "title")
                            if class_title:
                                if isinstance(class_title, list):
                                    class_text.extend(class_title)
                                else:
                                    class_text.append(str(class_title))
                            else:
                                class_text.append(str(class_type))
                            class_text.extend(mp.COMMA)
                        # 移除最后一个逗号
                        if class_text and class_text[-1] in mp.COMMA:
                            class_text = class_text[:-1]
                    else:
                        # 单个职业
                        class_title = style.get(armor_classes, "title")
                        if class_title:
                            if isinstance(class_title, list):
                                class_text.extend(class_title)
                            else:
                                class_text.append(str(class_title))
                        else:
                            class_text.append(str(armor_classes))
                    
                    if class_text:
                        attrs.append(("c", mp.CLASS, class_text))
            
            # 显示护甲的各种属性
            # 从护甲类获取基础属性值
            if hasattr(armor_class, "mdf") and armor_class.mdf > 0:
                mdf_text = nb2msg_float(armor_class.mdf / PRECISION)
                attrs.append(("d", mp.MELEE_DEFENSE, mdf_text))
            
            if hasattr(armor_class, "rdf") and armor_class.rdf > 0:
                rdf_text = nb2msg_float(armor_class.rdf / PRECISION)
                attrs.append(("f", mp.RANGE_DEFENSE, rdf_text))
            
            # 显示bonus属性 - 需要从临时实例获取或检查类定义
            if temp_armor:
                # 从临时实例获取bonus属性
                if hasattr(temp_armor, "mdf_bonus") and temp_armor.mdf_bonus > 0:
                    mdf_bonus_text = nb2msg_float(temp_armor.mdf_bonus / PRECISION)
                    attrs.append(("", mp.MELEE_DEFENSE + [" "] + mp.BONUS, mdf_bonus_text))
                
                if hasattr(temp_armor, "rdf_bonus") and temp_armor.rdf_bonus > 0:
                    rdf_bonus_text = nb2msg_float(temp_armor.rdf_bonus / PRECISION)
                    attrs.append(("", mp.RANGE_DEFENSE + [" "] + mp.BONUS, rdf_bonus_text))
            else:
                # 如果无法创建实例，尝试从类的__dict__获取原始值
                if hasattr(armor_class, "__dict__"):
                    class_dict = armor_class.__dict__
                    if "mdf_bonus" in class_dict and isinstance(class_dict["mdf_bonus"], (int, float)) and class_dict["mdf_bonus"] > 0:
                        mdf_bonus_text = nb2msg_float(class_dict["mdf_bonus"] / PRECISION)
                        attrs.append(("", mp.MELEE_DEFENSE + [" "] + mp.BONUS, mdf_bonus_text))
                    
                    if "rdf_bonus" in class_dict and isinstance(class_dict["rdf_bonus"], (int, float)) and class_dict["rdf_bonus"] > 0:
                        rdf_bonus_text = nb2msg_float(class_dict["rdf_bonus"] / PRECISION)
                        attrs.append(("", mp.RANGE_DEFENSE + [" "] + mp.BONUS, rdf_bonus_text))
            
            # 处理暴击抗性属性
            if hasattr(armor_class, "mdf_crit_rate") and armor_class.mdf_crit_rate > 0:
                mdf_crit_rate_text = nb2msg_float(armor_class.mdf_crit_rate)
                attrs.append(("", mp.MDF_CRIT_RATE, mdf_crit_rate_text))
            
            if hasattr(armor_class, "rdf_crit_rate") and armor_class.rdf_crit_rate > 0:
                rdf_crit_rate_text = nb2msg_float(armor_class.rdf_crit_rate)
                attrs.append(("", mp.RDF_CRIT_RATE, rdf_crit_rate_text))
            
            # 显示暴击抗性bonus属性
            if temp_armor:
                if hasattr(temp_armor, "mdf_crit_rate_bonus") and temp_armor.mdf_crit_rate_bonus > 0:
                    mdf_crit_rate_bonus_text = nb2msg_float(temp_armor.mdf_crit_rate_bonus)
                    attrs.append(("", mp.MDF_CRIT_RATE + [" "] + mp.BONUS, mdf_crit_rate_bonus_text))
                
                if hasattr(temp_armor, "rdf_crit_rate_bonus") and temp_armor.rdf_crit_rate_bonus > 0:
                    rdf_crit_rate_bonus_text = nb2msg_float(temp_armor.rdf_crit_rate_bonus)
                    attrs.append(("", mp.RDF_CRIT_RATE + [" "] + mp.BONUS, rdf_crit_rate_bonus_text))
            
            # 处理穿甲抗性属性
            if hasattr(armor_class, "mdf_piercing") and armor_class.mdf_piercing > 0:
                mdf_piercing_text = nb2msg_float(armor_class.mdf_piercing)
                attrs.append(("", mp.MDF_PIERCING, mdf_piercing_text))
            
            if hasattr(armor_class, "rdf_piercing") and armor_class.rdf_piercing > 0:
                rdf_piercing_text = nb2msg_float(armor_class.rdf_piercing)
                attrs.append(("", mp.RDF_PIERCING, rdf_piercing_text))
            
            # 显示穿甲抗性bonus属性
            if temp_armor:
                if hasattr(temp_armor, "mdf_piercing_bonus") and temp_armor.mdf_piercing_bonus > 0:
                    mdf_piercing_bonus_text = nb2msg_float(temp_armor.mdf_piercing_bonus)
                    attrs.append(("", mp.MDF_PIERCING + [" "] + mp.BONUS, mdf_piercing_bonus_text))
                
                if hasattr(temp_armor, "rdf_piercing_bonus") and temp_armor.rdf_piercing_bonus > 0:
                    rdf_piercing_bonus_text = nb2msg_float(temp_armor.rdf_piercing_bonus)
                    attrs.append(("", mp.RDF_PIERCING + [" "] + mp.BONUS, rdf_piercing_bonus_text))
            
            # 处理vs属性
            if hasattr(armor_class, "mdf_vs") and armor_class.mdf_vs:
                vs_text = []
                grouped_targets = {}
                for target_type, value in armor_class.mdf_vs.items():
                    value_float = value / PRECISION
                    if value_float > 0:
                        if value_float not in grouped_targets:
                            grouped_targets[value_float] = []
                        grouped_targets[value_float].append(target_type)
                
                for value_float, target_types in grouped_targets.items():
                    combined_text = []
                    for target_type in target_types:
                        target_title = style.get(target_type, "title")
                        if target_title:
                            combined_text.extend(target_title)
                        else:
                            combined_text.append(target_type)
                        combined_text.extend(mp.COMMA)
                    
                    if combined_text:
                        combined_text = combined_text[:-1]  # 移除最后一个逗号
                        combined_text.extend(nb2msg_float(value_float))
                        combined_text.extend(mp.COMMA)
                    vs_text.extend(mp.VERSUS)
                    vs_text.extend(combined_text)
                
                if vs_text:
                    vs_text = vs_text[:-1]  # 移除最后一个逗号
                    attrs.append(("", mp.MDF_VS, vs_text))
            
            if hasattr(armor_class, "rdf_vs") and armor_class.rdf_vs:
                vs_text = []
                grouped_targets = {}
                for target_type, value in armor_class.rdf_vs.items():
                    value_float = value / PRECISION
                    if value_float > 0:
                        if value_float not in grouped_targets:
                            grouped_targets[value_float] = []
                        grouped_targets[value_float].append(target_type)
                
                for value_float, target_types in grouped_targets.items():
                    combined_text = []
                    for target_type in target_types:
                        target_title = style.get(target_type, "title")
                        if target_title:
                            combined_text.extend(target_title)
                        else:
                            combined_text.append(target_type)
                        combined_text.extend(mp.COMMA)
                    
                    if combined_text:
                        combined_text = combined_text[:-1]  # 移除最后一个逗号
                        combined_text.extend(nb2msg_float(value_float))
                        combined_text.extend(mp.COMMA)
                    vs_text.extend(mp.VERSUS)
                    vs_text.extend(combined_text)
                
                if vs_text:
                    vs_text = vs_text[:-1]  # 移除最后一个逗号
                    attrs.append(("", mp.RDF_VS, vs_text))
            
            # 显示可使用的科技 (can_use_tech)
            if hasattr(armor_class, "can_use_tech") and armor_class.can_use_tech:
                tech_text = []
                if isinstance(armor_class.can_use_tech, (list, tuple)):
                    for tech_name in armor_class.can_use_tech:
                        tech_title = style.get(tech_name, "title")
                        if tech_title:
                            if isinstance(tech_title, list):
                                tech_text.extend(tech_title)
                            else:
                                tech_text.append(str(tech_title))
                        else:
                            tech_text.append(str(tech_name))
                        tech_text.extend(mp.COMMA)
                    # 移除最后一个逗号
                    if tech_text and tech_text[-1] in mp.COMMA:
                        tech_text = tech_text[:-1]
                else:
                    # 单个科技
                    tech_title = style.get(armor_class.can_use_tech, "title")
                    if tech_title:
                        if isinstance(tech_title, list):
                            tech_text.extend(tech_title)
                        else:
                            tech_text.append(str(tech_title))
                    else:
                        tech_text.append(str(armor_class.can_use_tech))
                
                if tech_text:
                    attrs.append(("", mp.CAN_USE_TECH, tech_text))
            
            # 创建临时护甲对象用于显示
            class SimpleArmor:
                def __init__(self):
                    self.type_name = armor_type_name
                
                @property
                def title(self):
                    return title_text
                
                @property
                def hp_status(self):
                    return ["无生命值"]
                
                @property
                def mana_status(self):
                    return ["无魔法值"]
                
                @property
                def upgrades_status(self):
                    return []
            
            # 设置新的属性界面
            self._attributes_screen_unit = SimpleArmor()
            self._attributes_screen_attrs = attrs
            self._current_attribute_index = 0
            self._current_sub_item_index = 0
            self._current_attribute_sub_items = []
            
            # 播放护甲名称
            if len(attrs) > 1:
                voice.item(title_text + ["的属性"])
            else:
                voice.item(title_text + ["没有可用属性"])
            
            # 显示第一个属性
            if len(attrs) > 1:
                self._display_current_attribute()
            
        except Exception as e:
            # 错误处理
            voice.item(["显示护甲详情时出错"] + [str(e)])
            
    def _show_unit_detail(self, unit_type_name):
        """显示指定单位类型或科技的详细属性界面"""
        try:
            # 导入 rules
            from .definitions import rules, style
            from .worldupgrade import Upgrade
            from .worldskill import Skill
            
            # 获取单位类型定义
            unit_class = rules.unit_class(unit_type_name)
            
            # 判断是否为科技或技能类型
            is_tech = isinstance(unit_class, type) and (issubclass(unit_class, Upgrade) or issubclass(unit_class, Skill))
            
            # 创建一个更完整的临时单位对象，模拟真实单位的所有属性
            class TempUnit:
                def __init__(self, unit_class, unit_type_name):
                    # 设置基本属性
                    self.model = unit_class
                    self.title = style.get(unit_type_name, "title")
                    
                    # 从单位类获取所有属性，保持原始值
                    # 生命值
                    if hasattr(unit_class, "hp_max"):
                        self.hp_max = unit_class.hp_max
                        self.hp = unit_class.hp_max  # 假设满血
                    
                    # 魔法值
                    if hasattr(unit_class, "mana_max"):
                        self.mana_max = getattr(unit_class, "mana_max", 0)
                        self.mana = self.mana_max
                    
                    # 升级信息（如果有的话）
                    if hasattr(unit_class, "upgrades"):
                        self.upgrades = getattr(unit_class, "upgrades", [])
                    
                @property
                def hp_status(self):
                    if hasattr(self, "hp") and hasattr(self, "hp_max"):
                        return nb2msg(int(self.hp/PRECISION)) + mp.ON + nb2msg(int(self.hp_max/PRECISION))
                    return ["无生命值信息"]
                    
                @property
                def mana_status(self):
                    if hasattr(self, "mana") and hasattr(self, "mana_max") and self.mana_max > 0:
                        return nb2msg(int(self.mana/PRECISION)) + mp.ON + nb2msg(int(self.mana_max/PRECISION))
                    return ["无魔法值信息"]
                
                @property
                def upgrades_status(self):
                    """获取升级状态信息"""
                    if hasattr(self, "upgrades") and self.upgrades:
                        upgrades_list = []
                        for upgrade in self.upgrades:
                            upgrade_title = style.get(upgrade, "title")
                            if upgrade_title:
                                # 确保 upgrade_title 是列表
                                if isinstance(upgrade_title, list):
                                    upgrades_list.extend(upgrade_title)
                                else:
                                    upgrades_list.append(str(upgrade_title))
                                upgrades_list.extend(mp.COMMA)
                        if upgrades_list:
                            return upgrades_list[:-1]  # 移除最后一个逗号
                    return []
            
            # 创建临时单位对象
            temp_unit = TempUnit(unit_class, unit_type_name)
            
            # 保存当前状态，以便返回
            self._saved_attributes_state = {
                'unit': self._attributes_screen_unit,
                'attrs': self._attributes_screen_attrs,
                'index': self._current_attribute_index,
                'sub_index': self._current_sub_item_index,
                'sub_items': self._current_attribute_sub_items
            }
            
            # 设置详细属性界面标志
            self._in_detail_attributes_screen = True
            
            # 设置新的单位
            self._attributes_screen_unit = temp_unit
            
            # 重新调用完整的属性构建逻辑，就像在 cmd_unit_attributes_screen 中一样
            u = temp_unit
            attrs = []
            
            if is_tech:
                # 科技项目的属性显示
                # 成本
                if hasattr(u.model, "cost") and u.model.cost:
                    cost_text = []
                    for i, cost_value in enumerate(u.model.cost):
                        if cost_value > 0:
                            # 成本值需要除以PRECISION来显示正确的数值
                            display_value = int(cost_value / PRECISION)
                            cost_text.extend(nb2msg(display_value))
                            # 使用通用的资源名称，如 resource1, resource2 等
                            resource_name = f"resource{i + 1}"
                            resource_title = style.get(resource_name, "title")
                            if resource_title:
                                if isinstance(resource_title, list):
                                    cost_text.extend(resource_title)
                                else:
                                    cost_text.append(str(resource_title))
                            cost_text.extend(mp.COMMA)
                    if cost_text:
                        cost_text = cost_text[:-1]  # 移除最后一个逗号
                        attrs.append(("c", mp.COST, cost_text))
                
                # 时间成本
                if hasattr(u.model, "time_cost") and u.model.time_cost > 0:
                    time_text = nb2msg_float(u.model.time_cost / 1000) + mp.SECONDS
                    attrs.append(("t", mp.TIME, time_text))
                
                # 人口成本
                if hasattr(u.model, "population_cost") and u.model.population_cost > 0:
                    pop_text = nb2msg(u.model.population_cost)
                    attrs.append(("p", mp.POPULATION, pop_text))
                
                # 效果 - 这是科技的核心属性
                if hasattr(u.model, "effect") and u.model.effect:
                    effect_text = []
                    effect_desc_style = style.get(unit_type_name, "effect_desc")
                    if effect_desc_style:
                        if isinstance(effect_desc_style, list):
                            effect_text.extend(effect_desc_style)
                        else:
                            effect_text.append(str(effect_desc_style))
                    elif isinstance(u.model.effect, list):
                        # 如果是多个效果的列表
                        if u.model.effect and isinstance(u.model.effect[0], list):
                            # 多个effect定义
                            for effect_def in u.model.effect:
                                if effect_def:
                                    effect_desc = self._format_effect_description(effect_def)
                                    if effect_desc:
                                        effect_text.extend(effect_desc)
                                        effect_text.extend(mp.COMMA)
                        else:
                            # 单个effect定义
                            effect_desc = self._format_effect_description(u.model.effect)
                            if effect_desc:
                                effect_text.extend(effect_desc)
                    
                    if effect_text:
                        # 移除最后一个逗号
                        if effect_text and effect_text[-1] in mp.COMMA:
                            effect_text = effect_text[:-1]
                        attrs.append(("e", mp.EFFECT, effect_text))
                
                # 需求
                if hasattr(u.model, "requirements") and u.model.requirements:
                    req_text = []
                    for req in u.model.requirements:
                        req_title = style.get(req, "title")
                        if req_title:
                            if isinstance(req_title, list):
                                req_text.extend(req_title)
                            else:
                                req_text.append(str(req_title))
                            req_text.extend(mp.COMMA)
                    if req_text:
                        req_text = req_text[:-1]  # 移除最后一个逗号
                        attrs.append(("r", mp.REQUIREMENTS, req_text))
            else:
                # 普通单位的属性显示
                # 基本信息
                if hasattr(u, "hp") and hasattr(u, "hp_max"):
                    attrs.append(("h", mp.HP, u.hp_status))
                
                # 魔法值/能量
                if hasattr(u, "mana") and hasattr(u, "mana_max") and u.mana_max > 0:
                    attrs.append(("n", mp.MANA, u.mana_status))
            
            # 单位简介
            unit_type_name = getattr(u, 'type_name', None) or getattr(u.model, 'type_name', None)
            if unit_type_name:
                intro = style.get(unit_type_name, "intro")
                if intro:
                    if isinstance(intro, list):
                        attrs.append(("i", mp.INTRO, intro))
                    else:
                        attrs.append(("i", mp.INTRO, [str(intro)]))
            
            # 提供人口
            if hasattr(u.model, "population_provided") and u.model.population_provided > 0:
                pop_provided_text = nb2msg(u.model.population_provided)
                attrs.append(("", mp.POPULATION_PROVIDED, pop_provided_text))
            
            # 治疗能力
            if hasattr(u.model, "heal_level") and u.model.heal_level > 0:
                heal_level_text = nb2msg_float(u.model.heal_level / PRECISION)
                attrs.append(("", mp.HEAL_LEVEL, heal_level_text))
            
            # 近战伤害
            if hasattr(u.model, "mdg"):
                mdg = getattr(u.model, "mdg", 0)
                if mdg > 0:
                    mdg_text = nb2msg_float(mdg/PRECISION)
                    attrs.append(("m", mp.MELEE_DAMAGE, mdg_text))
            
            # 检查是否有对特定单位类型的近战伤害加成
            mdg_vs = getattr(u.model, "mdg_vs", {})
            if mdg_vs:
                mdg_vs_text = []
                grouped_targets = {}
                for target_type, value in mdg_vs.items():
                    value_float = value/PRECISION
                    if value_float > 0:
                        if value_float not in grouped_targets:
                            grouped_targets[value_float] = []
                        grouped_targets[value_float].append(target_type)
                
                for value_float, target_types in grouped_targets.items():
                    combined_text = []
                    for target_type in target_types:
                        target_title = style.get(target_type, "title")
                        if target_title:
                            if isinstance(target_title, list):
                                combined_text.extend(target_title)
                            else:
                                combined_text.append(str(target_title))
                            combined_text.extend(mp.COMMA)
                    
                    if combined_text:
                        combined_text = combined_text[:-1]  # 移除最后一个逗号
                        combined_text.extend(nb2msg_float(value_float))
                        combined_text.extend(mp.COMMA)
                    mdg_vs_text.extend(mp.VERSUS)
                    mdg_vs_text.extend(combined_text)
                
                if mdg_vs_text:
                    mdg_vs_text = mdg_vs_text[:-1]
                    attrs.append(("", mp.MDG_VS, mdg_vs_text))

            # 远程伤害
            if hasattr(u.model, "rdg"):
                rdg = getattr(u.model, "rdg", 0)
                if rdg > 0:
                    rdg_text = nb2msg_float(rdg/PRECISION)
                    attrs.append(("r", mp.RANGE_DAMAGE, rdg_text))
            
            # 检查是否有对特定单位类型的远程伤害加成
            rdg_vs = getattr(u.model, "rdg_vs", {})
            if rdg_vs:
                rdg_vs_text = []
                grouped_targets = {}
                for target_type, value in rdg_vs.items():
                    value_float = value/PRECISION
                    if value_float > 0:
                        if value_float not in grouped_targets:
                            grouped_targets[value_float] = []
                        grouped_targets[value_float].append(target_type)
                
                for value_float, target_types in grouped_targets.items():
                    combined_text = []
                    for target_type in target_types:
                        target_title = style.get(target_type, "title")
                        if target_title:
                            if isinstance(target_title, list):
                                combined_text.extend(target_title)
                            else:
                                combined_text.append(str(target_title))
                            combined_text.extend(mp.COMMA)
                    
                    if combined_text:
                        combined_text = combined_text[:-1]  # 移除最后一个逗号
                        combined_text.extend(nb2msg_float(value_float))
                        combined_text.extend(mp.COMMA)
                    rdg_vs_text.extend(mp.VERSUS)
                    rdg_vs_text.extend(combined_text)
                
                if rdg_vs_text:
                    rdg_vs_text = rdg_vs_text[:-1]
                    attrs.append(("", mp.RDG_VS, rdg_vs_text))

            # 近战防御
            if hasattr(u.model, "mdf"):
                mdf = getattr(u.model, "mdf", 0)
                if mdf > 0:
                    mdf_text = nb2msg_float(mdf/PRECISION)
                    attrs.append(("d", mp.MELEE_DEFENSE, mdf_text))

            # 远程防御
            if hasattr(u.model, "rdf"):
                rdf = getattr(u.model, "rdf", 0)
                if rdf > 0:
                    rdf_text = nb2msg_float(rdf/PRECISION)
                    attrs.append(("f", mp.RANGE_DEFENSE, rdf_text))

            # 近战射程
            if hasattr(u.model, "mdg_range") and u.model.mdg_range > 0:
                # 检查是否为无限射程（32位整数最大值或接近值）
                if u.model.mdg_range >= 2147483647 or u.model.mdg_range >= 2147483:
                    mdg_range_text = mp.INFINITE
                else:
                    mdg_range = round(u.model.mdg_range / 1000.0, 1)
                    mdg_range_text = nb2msg_float(mdg_range)
                attrs.append(("g", mp.MDG_RANGE, mdg_range_text))

            # 远程射程
            if hasattr(u.model, "rdg_range") and u.model.rdg_range > 0:
                # 检查是否为无限射程（32位整数最大值或接近值）
                if u.model.rdg_range >= 2147483647 or u.model.rdg_range >= 2147483:
                    rdg_range_text = mp.INFINITE
                else:
                    rdg_range = round(u.model.rdg_range / 1000.0, 1)
                    rdg_range_text = nb2msg_float(rdg_range)
                attrs.append(("e", mp.RANGED_RANGE, rdg_range_text))

            # 近战攻击冷却
            if hasattr(u.model, "mdg_cd") and u.model.mdg_cd > 0:
                cd = round(u.model.mdg_cd / 1000.0, 1)
                cd_text = nb2msg_float(cd) + mp.SECONDS
                attrs.append(("a", mp.MDG_CD, cd_text))

            # 远程攻击冷却
            if hasattr(u.model, "rdg_cd") and u.model.rdg_cd > 0:
                cd = round(u.model.rdg_cd / 1000.0, 1)
                cd_text = nb2msg_float(cd) + mp.SECONDS
                attrs.append(("c", mp.RDG_CD, cd_text))

            # 速度
            if hasattr(u.model, "speed") and u.model.speed > 0:
                speed = round(u.model.speed / 1000.0, 1)
                speed_text = nb2msg_float(speed)
                attrs.append(("s", mp.SPEED, speed_text))

            # 暴击相关属性
            if hasattr(u.model, "mdg_crit") and u.model.mdg_crit > 0:
                mdg_crit_text = nb2msg_float(u.model.mdg_crit/1000)  # 暴击倍率确实应该除以1000
                attrs.append(("", mp.MDG_CRIT, mdg_crit_text))

            if hasattr(u.model, "rdg_crit") and u.model.rdg_crit > 0:
                rdg_crit_text = nb2msg_float(u.model.rdg_crit/1000)  # 暴击倍率确实应该除以1000
                attrs.append(("", mp.RDG_CRIT, rdg_crit_text))

            if hasattr(u.model, "mdg_crit_rate") and u.model.mdg_crit_rate > 0:
                mdg_crit_rate_text = nb2msg_float(u.model.mdg_crit_rate)
                attrs.append(("", mp.MDG_CRIT_RATE, mdg_crit_rate_text))

            if hasattr(u.model, "rdg_crit_rate") and u.model.rdg_crit_rate > 0:
                rdg_crit_rate_text = nb2msg_float(u.model.rdg_crit_rate)
                attrs.append(("", mp.RDG_CRIT_RATE, rdg_crit_rate_text))

            # 特殊状态
            status_text = []
            if getattr(u.model, "is_invisible", 0) or getattr(u.model, "is_cloaked", 0):
                status_text.extend(mp.INVISIBLE)
            if getattr(u.model, "is_a_detector", 0):
                status_text.extend(mp.DETECTOR)
            if getattr(u.model, "is_a_cloaker", 0):
                status_text.extend(mp.CLOAKER)
            
            if status_text:
                attrs.append(("t", mp.STATS, status_text))
            
            # 单位类型
            if hasattr(u.model, "is_a") and u.model.is_a:
                is_a_text = []
                if isinstance(u.model.is_a, list):
                    for unit_type in u.model.is_a:
                        from .definitions import style
                        type_title = style.get(unit_type, "title")
                        if type_title:
                            if isinstance(type_title, list):
                                is_a_text.extend(type_title)
                            else:
                                is_a_text.append(str(type_title))
                            is_a_text.extend(mp.COMMA)
                    # 移除最后一个逗号
                    if is_a_text and is_a_text[-1] in mp.COMMA:
                        is_a_text = is_a_text[:-1]
                else:
                    # 单个类型
                    from .definitions import style
                    type_title = style.get(u.model.is_a, "title")
                    if type_title:
                        if isinstance(type_title, list):
                            is_a_text.extend(type_title)
                        else:
                            is_a_text.append(str(type_title))
                    else:
                        is_a_text.append(str(u.model.is_a))
                
                if is_a_text:
                    attrs.append(("i", mp.IS_A, is_a_text))
            
            # 单位职业
            try:
                from .definitions import rules
                # 在详情界面中，unit_type_name应该是我们查看的单位类型
                unit_type_name = temp_unit.type_name
                if unit_type_name:
                    unit_class_obj = rules.unit_class(unit_type_name)
                    if unit_class_obj and hasattr(unit_class_obj, "class"):
                        unit_classes = getattr(unit_class_obj, "class")
                        if unit_classes:
                            class_text = []
                            if isinstance(unit_classes, list):
                                for class_type in unit_classes:
                                    from .definitions import style
                                    class_title = style.get(class_type, "title")
                                    if class_title:
                                        if isinstance(class_title, list):
                                            class_text.extend(class_title)
                                        else:
                                            class_text.append(str(class_title))
                                    else:
                                        class_text.append(str(class_type))
                                    class_text.extend(mp.COMMA)
                                # 移除最后一个逗号
                                if class_text and class_text[-1] in mp.COMMA:
                                    class_text = class_text[:-1]
                            else:
                                # 单个职业
                                from .definitions import style
                                class_title = style.get(unit_classes, "title")
                                if class_title:
                                    if isinstance(class_title, list):
                                        class_text.extend(class_title)
                                    else:
                                        class_text.append(str(class_title))
                                else:
                                    class_text.append(str(unit_classes))
                            
                            if class_text:
                                attrs.append(("c", mp.CLASS, class_text))
            except Exception as e:
                pass
            
            # 可训练单位（如果有的话）
            if hasattr(u.model, "can_train") and u.model.can_train:
                train_items = []
                if isinstance(u.model.can_train, dict):
                    for unit_type, count in u.model.can_train.items():
                        unit_title = style.get(unit_type, "title")
                        if unit_title:
                            if isinstance(unit_title, list):
                                item_text = unit_title[:]  # 复制列表
                            else:
                                item_text = [str(unit_title)]
                            
                            if count > 1:
                                item_text.append("×")
                                item_text.extend(nb2msg(count))
                            train_items.append(item_text)
                else:
                    for unit_type in u.model.can_train:
                        unit_title = style.get(unit_type, "title")
                        if unit_title:
                            if isinstance(unit_title, list):
                                train_items.append(unit_title)
                            else:
                                train_items.append([str(unit_title)])
                
                if train_items:
                    attrs.append(("o", mp.CAN_TRAIN, ("CAN_TRAIN_ITEMS", train_items)))
            
            # 可建造建筑（如果有的话）
            if hasattr(u.model, "can_build") and u.model.can_build:
                build_items = []
                if isinstance(u.model.can_build, dict):
                    for building_type, count in u.model.can_build.items():
                        building_title = style.get(building_type, "title")
                        if building_title:
                            if isinstance(building_title, list):
                                item_text = building_title[:]  # 复制列表
                            else:
                                item_text = [str(building_title)]
                            
                            if count > 1:
                                item_text.append("×")
                                item_text.extend(nb2msg(count))
                            build_items.append(item_text)
                else:
                    for building_type in u.model.can_build:
                        building_title = style.get(building_type, "title")
                        if building_title:
                            if isinstance(building_title, list):
                                build_items.append(building_title)
                            else:
                                build_items.append([str(building_title)])
                
                if build_items:
                    attrs.append(("b", mp.CAN_BUILD, ("CAN_BUILD_ITEMS", build_items)))
            
            # 可升级到的单位（如果有的话）
            if hasattr(u.model, "can_upgrade_to") and u.model.can_upgrade_to:
                upgrade_items = []
                for upgrade_type in u.model.can_upgrade_to:
                    upgrade_title = style.get(upgrade_type, "title")
                    if upgrade_title:
                        if isinstance(upgrade_title, list):
                            upgrade_items.append(upgrade_title)
                        else:
                            upgrade_items.append([str(upgrade_title)])
                
                if upgrade_items:
                    attrs.append(("", mp.CAN_UPGRADE_TO, ("CAN_UPGRADE_TO_ITEMS", upgrade_items)))
            
            # 可研究的科技（如果有的话）
            if hasattr(u.model, "can_research") and u.model.can_research:
                research_items = []
                for research_type in u.model.can_research:
                    research_title = style.get(research_type, "title")
                    if research_title:
                        if isinstance(research_title, list):
                            research_items.append(research_title)
                        else:
                            research_items.append([str(research_title)])
                
                if research_items:
                    attrs.append(("", mp.CAN_RESEARCH, ("CAN_RESEARCH_ITEMS", research_items)))
            
            # 效果属性 - 只对非科技类型显示（科技类型在上面已经显示过了）
            if not is_tech and hasattr(u.model, "effect") and u.model.effect:
                effect_text = []
                effect_desc_style = style.get(unit_type_name, "effect_desc")
                if effect_desc_style:
                    if isinstance(effect_desc_style, list):
                        effect_text.extend(effect_desc_style)
                    else:
                        effect_text.append(str(effect_desc_style))
                elif isinstance(u.model.effect, list):
                    # 如果是多个效果的列表
                    if u.model.effect and isinstance(u.model.effect[0], list):
                        # 多个effect定义
                        for effect_def in u.model.effect:
                            if effect_def:
                                effect_desc = self._format_effect_description(effect_def)
                                if effect_desc:
                                    effect_text.extend(effect_desc)
                                    effect_text.extend(mp.COMMA)
                    else:
                        # 单个effect定义
                        effect_desc = self._format_effect_description(u.model.effect)
                        if effect_desc:
                            effect_text.extend(effect_desc)
                
                if effect_text:
                    # 移除最后一个逗号
                    if effect_text and effect_text[-1] in mp.COMMA:
                        effect_text = effect_text[:-1]
                    attrs.append(("e", mp.EFFECT, effect_text))
            
            # 技能特有属性显示
            
            # 法力消耗
            if hasattr(u.model, "mana_cost"):
                mana_cost = getattr(u.model, "mana_cost", 0)
                if mana_cost > 0:
                    mana_cost_text = nb2msg_float(mana_cost / PRECISION)
                    attrs.append(("", mp.MANA_COST, mana_cost_text))
            
            # 影响范围
            if hasattr(u.model, "effect_range"):
                effect_range = getattr(u.model, "effect_range", 0)
                if effect_range > 0:
                    # 检查是否为无限范围（32位整数最大值或接近值）
                    if effect_range >= 2147483647 or effect_range >= 2147483:
                        effect_range_text = mp.INFINITE
                    else:
                        effect_range_text = nb2msg_float(effect_range/1000)  # 转换为格子单位
                    attrs.append(("", mp.EFFECT_RANGE, effect_range_text))
            
            # 影响半径
            if hasattr(u.model, "effect_radius"):
                effect_radius = getattr(u.model, "effect_radius", 0)
                if effect_radius > 0:
                    # 检查是否为无限半径（32位整数最大值或接近值）
                    if effect_radius >= 2147483647 or effect_radius >= 2147483:
                        effect_radius_text = mp.INFINITE
                    else:
                        effect_radius_text = nb2msg_float(effect_radius/1000)  # 转换为格子单位
                    attrs.append(("", mp.EFFECT_RADIUS, effect_radius_text))
            
            # 效果伤害
            if hasattr(u.model, "harm_level"):
                harm_level = getattr(u.model, "harm_level", 0)
                if harm_level > 0:
                    harm_level_text = nb2msg_float(harm_level * 1000)
                    attrs.append(("", mp.HARM_LEVEL, harm_level_text))
            
            # 可伤害的目标类型
            if hasattr(u.model, "harm_target_type") and u.model.harm_target_type:
                harm_target_text = []
                if isinstance(u.model.harm_target_type, list):
                    for target_type in u.model.harm_target_type:
                        from .definitions import style
                        target_title = style.get(target_type, "title")
                        harm_target_text.extend(target_title + mp.COMMA)
                    # 移除最后一个逗号
                    if harm_target_text:
                        harm_target_text = harm_target_text[:-1]
                else:
                    from .definitions import style
                    target_title = style.get(u.model.harm_target_type, "title")
                    harm_target_text.extend(target_title)
                
                if harm_target_text:
                    attrs.append(("", mp.HARM_TARGET_TYPE, harm_target_text))
            
            # 冷却时间
            if hasattr(u.model, "cooldown") and u.model.cooldown > 0:
                cooldown_text = nb2msg_float(u.model.cooldown / 1000) + mp.SECONDS
                attrs.append(("", mp.COOLDOWN, cooldown_text))
            
            # 采集能力（详细属性界面）
            if hasattr(u.model, "can_gather") and u.model.can_gather:
                # 显示基础采集能力
                if isinstance(u.model.can_gather, list):
                    gather_items = []
                    for resource_type in u.model.can_gather:
                        resource_name = self._get_resource_type_name(resource_type)
                        gather_items.append([resource_name])
                    
                    if gather_items:
                        # 保存为特殊格式，用 "CAN_GATHER_ITEMS" 标记这是可导航的项目列表
                        attrs.append(("g", mp.CAN_GATHER, ("CAN_GATHER_ITEMS", gather_items)))
                
                # 显示采集时间
                if hasattr(u.model, "gather_time") and u.model.gather_time:
                    if isinstance(u.model.gather_time, dict):
                        for resource_type, time_value in u.model.gather_time.items():
                            if time_value > 0:
                                # 智能转换时间单位
                                if time_value > 1000:
                                    time_seconds = round(time_value / 1000.0, 1)
                                else:
                                    time_seconds = round(time_value, 1)
                                time_text = nb2msg_float(time_seconds) + mp.SECONDS
                                resource_name = self._get_resource_type_name(resource_type)
                                gather_time_msg = mp.GATHER_TIME + ["_"] + [resource_name]
                                attrs.append(("", gather_time_msg, time_text))
                    elif isinstance(u.model.gather_time, (int, float)):
                        # 单一采集时间值，结合can_gather信息显示（详细界面）
                        # 智能转换时间单位
                        if u.model.gather_time > 1000:
                            time_seconds = round(u.model.gather_time / 1000.0, 1)
                        else:
                            time_seconds = round(u.model.gather_time, 1)
                        time_text = nb2msg_float(time_seconds) + mp.SECONDS
                        
                        # 检查can_gather来确定采集的资源类型
                        if hasattr(u.model, "can_gather") and u.model.can_gather:
                            if isinstance(u.model.can_gather, list) and len(u.model.can_gather) == 1:
                                # 只有一种采集类型，显示具体的采集时间
                                resource_type = u.model.can_gather[0]
                                resource_name = self._get_resource_type_name(resource_type)
                                gather_time_msg = mp.GATHER_TIME + ["_"] + [resource_name]
                                attrs.append(("", gather_time_msg, time_text))
                            elif isinstance(u.model.can_gather, list) and len(u.model.can_gather) > 1:
                                # 多种采集类型，但只有一个时间值，为每种类型显示相同时间
                                for resource_type in u.model.can_gather:
                                    resource_name = self._get_resource_type_name(resource_type)
                                    gather_time_msg = mp.GATHER_TIME + ["_"] + [resource_name]
                                    attrs.append(("", gather_time_msg, time_text))
                            else:
                                # can_gather不是列表格式，显示通用采集时间
                                attrs.append(("", mp.GATHER_TIME, time_text))
                        else:
                            # 没有can_gather信息，显示通用采集时间
                            attrs.append(("", mp.GATHER_TIME, time_text))
                
                # 显示采集数量
                if hasattr(u.model, "gather_qty") and u.model.gather_qty:
                    if isinstance(u.model.gather_qty, dict):
                        for resource_type, qty_value in u.model.gather_qty.items():
                            if qty_value > 0:
                                qty_text = nb2msg(qty_value)
                                resource_name = self._get_resource_type_name(resource_type)
                                gather_qty_msg = mp.GATHER_QTY + ["_"] + [resource_name]
                                attrs.append(("", gather_qty_msg, qty_text))
                    elif isinstance(u.model.gather_qty, (int, float)):
                        # 单一采集数量值，结合can_gather信息显示（详细界面）
                        qty_text = nb2msg(u.model.gather_qty)
                        
                        # 检查can_gather来确定采集的资源类型
                        if hasattr(u.model, "can_gather") and u.model.can_gather:
                            if isinstance(u.model.can_gather, list) and len(u.model.can_gather) == 1:
                                # 只有一种采集类型，显示具体的采集数量
                                resource_type = u.model.can_gather[0]
                                resource_name = self._get_resource_type_name(resource_type)
                                gather_qty_msg = mp.GATHER_QTY + ["_"] + [resource_name]
                                attrs.append(("", gather_qty_msg, qty_text))
                            elif isinstance(u.model.can_gather, list) and len(u.model.can_gather) > 1:
                                # 多种采集类型，但只有一个数量值，为每种类型显示相同数量
                                for resource_type in u.model.can_gather:
                                    resource_name = self._get_resource_type_name(resource_type)
                                    gather_qty_msg = mp.GATHER_QTY + ["_"] + [resource_name]
                                    attrs.append(("", gather_qty_msg, qty_text))
                            else:
                                # can_gather不是列表格式，显示通用采集数量
                                attrs.append(("", mp.GATHER_QTY, qty_text))
                        else:
                            # 没有can_gather信息，显示通用采集数量
                            attrs.append(("", mp.GATHER_QTY, qty_text))
                
                # 显示deposit相关信息
                if hasattr(u.model, "can_gather_deposit") and u.model.can_gather_deposit:
                    if isinstance(u.model.can_gather_deposit, list):
                        deposit_types_text = []
                        for deposit_type in u.model.can_gather_deposit:
                            deposit_name = self._get_resource_type_name(deposit_type)
                            deposit_types_text.append(deposit_name)
                            deposit_types_text.extend(mp.COMMA)
                        
                        if deposit_types_text:
                            deposit_types_text = deposit_types_text[:-1]
                            attrs.append(("", mp.CAN_GATHER + ["矿床"], deposit_types_text))
                    elif isinstance(u.model.can_gather_deposit, dict):
                        for deposit_type, can_gather in u.model.can_gather_deposit.items():
                            if can_gather:
                                deposit_name = self._get_resource_type_name(deposit_type)
                                attrs.append(("", mp.CAN_GATHER + ["矿床_"] + [deposit_name], mp.YES))
                
                # 显示deposit采集时间
                if hasattr(u.model, "gather_time_deposit") and u.model.gather_time_deposit:
                    if isinstance(u.model.gather_time_deposit, dict):
                        for deposit_type, time_value in u.model.gather_time_deposit.items():
                            if time_value > 0:
                                time_seconds = round(time_value / 1000.0, 1)
                                time_text = nb2msg_float(time_seconds) + mp.SECONDS
                                deposit_name = self._get_resource_type_name(deposit_type)
                                gather_time_deposit_msg = mp.GATHER_TIME + ["_矿床_"] + [deposit_name]
                                attrs.append(("", gather_time_deposit_msg, time_text))
                
                # 显示deposit采集数量
                if hasattr(u.model, "gather_qty_deposit") and u.model.gather_qty_deposit:
                    if isinstance(u.model.gather_qty_deposit, dict):
                        for deposit_type, qty_value in u.model.gather_qty_deposit.items():
                            if qty_value > 0:
                                qty_text = nb2msg(qty_value)
                                deposit_name = self._get_resource_type_name(deposit_type)
                                gather_qty_deposit_msg = mp.GATHER_QTY + ["_矿床_"] + [deposit_name]
                                attrs.append(("", gather_qty_deposit_msg, qty_text))
                
                # 检测动态属性：gather_time_xxx 格式（详细界面）
                self._add_dynamic_gather_attributes(attrs, u, "gather_time")
                
                # 检测动态属性：gather_qty_xxx 格式（详细界面）
                self._add_dynamic_gather_attributes(attrs, u, "gather_qty")
            
            # 处理建筑物的资源属性（详细界面）- 只有建筑物才显示这些属性
            if hasattr(u, "is_a_building") and u.is_a_building:
                # 资源类型
                if hasattr(u, "resource_type") and u.resource_type:
                    resource_type_name = self._get_resource_type_name(u.resource_type)
                    attrs.append(("", mp.RESOURCE_TYPE, [resource_type_name]))
                
                # 开采时间
                if hasattr(u, "extraction_time") and u.extraction_time is not None:
                    extraction_time = u.extraction_time
                    if isinstance(extraction_time, list) and extraction_time:
                        extraction_time = extraction_time[0]
                    
                    if extraction_time > 0:
                        # 智能转换时间单位
                        if extraction_time > 1000:
                            time_seconds = round(extraction_time / 1000.0, 1)
                        else:
                            time_seconds = round(extraction_time, 1)
                        time_text = nb2msg_float(time_seconds) + mp.SECONDS
                        attrs.append(("", mp.EXTRACTION_TIME, time_text))
                
                # 开采数量
                if hasattr(u, "extraction_qty") and u.extraction_qty is not None:
                    extraction_qty = u.extraction_qty
                    if isinstance(extraction_qty, list) and extraction_qty:
                        extraction_qty = extraction_qty[0]
                    
                    if extraction_qty > 0:
                        qty_text = nb2msg(extraction_qty)
                        attrs.append(("", mp.EXTRACTION_QTY, qty_text))
                
                # 最大资源容量
                if hasattr(u, "resource_volume_max") and u.resource_volume_max is not None:
                    if u.resource_volume_max > 0:
                        volume_max_text = nb2msg(u.resource_volume_max)
                        attrs.append(("", mp.RESOURCE_VOLUME_MAX, volume_max_text))
                
                # 初始资源容量
                if hasattr(u, "resource_volume_start") and u.resource_volume_start is not None:
                    if u.resource_volume_start > 0:
                        volume_start_text = nb2msg(u.resource_volume_start)
                        attrs.append(("", mp.RESOURCE_VOLUME_START, volume_start_text))
                
                # 资源再生时间
                if hasattr(u, "resource_regen") and u.resource_regen is not None:
                    if u.resource_regen > 0:
                        # 智能转换时间单位
                        if u.resource_regen > 1000:
                            regen_seconds = round(u.resource_regen / 1000.0, 1)
                        else:
                            regen_seconds = round(u.resource_regen, 1)
                        regen_text = nb2msg_float(regen_seconds) + mp.SECONDS
                        attrs.append(("", mp.RESOURCE_REGEN, regen_text))
            
            # 处理生产相关属性（详细界面）- 只有具有生产能力的单位才显示
            # 首先检查单位是否真的有生产能力（需要同时有production_type和production_time）
            has_production_capability = (
                hasattr(u.model, "production_type") and u.model.production_type and
                hasattr(u.model, "production_time") and u.model.production_time is not None and
                u.model.production_time > 0
            )
            
            if has_production_capability:
                # 生产类型
                production_type_name = self._get_resource_type_name(u.model.production_type)
                attrs.append(("", mp.PRODUCTION_TYPE, [production_type_name]))
                
                # 生产时间 - 显示经过科技修正后的值
                modified_production_time = self._calculate_modified_production_time(temp_unit)
                if modified_production_time is not None and modified_production_time > 0:
                    # 智能转换时间单位
                    if modified_production_time > 1000:
                        time_seconds = round(modified_production_time / 1000.0, 1)
                    else:
                        time_seconds = round(modified_production_time, 1)
                    time_text = nb2msg_float(time_seconds) + mp.SECONDS
                    attrs.append(("", mp.PRODUCTION_TIME_NAME, time_text))
                
                # 生产数量 - 显示经过科技修正后的值
                modified_production_qty = self._calculate_modified_production_qty(temp_unit)
                if modified_production_qty is not None and modified_production_qty > 0:
                    qty_text = nb2msg(modified_production_qty)
                    attrs.append(("", mp.PRODUCTION_QUANTITY_NAME, qty_text))
            
            # 已研发的科技
            try:
                upgrades_list = u.upgrades_status
                if upgrades_list:
                    attrs.append(("u", mp.TECHNIC_STATS, upgrades_list))
            except:
                pass  # 如果获取升级状态失败，忽略
            
            self._attributes_screen_attrs = attrs
            
            # 显示该单位的属性界面
            voice.item(temp_unit.title + mp.ATTRIBUTES_OF)
            
            # 显示第一个属性
            if attrs:
                self._current_attribute_index = 0
                self._current_sub_item_index = 0
                self._current_attribute_sub_items = []
                self._display_current_attribute()
            else:
                voice.item(mp.NO_ATTRIBUTES)
                
        except Exception as e:
            # 出错时恢复原始状态
            voice.item(mp.BEEP)
            print(f"Error opening unit detail: {e}")

    def _show_resource_attributes(self, resource):
        """显示资源（Deposit 或 Resource）的属性界面"""
        try:
            from .worldresource import Deposit, Resource
            
            # 构建资源属性列表
            attrs = []
            
            # 基本信息
            # 资源类型
            resource_type = getattr(resource, 'resource_type', None)
            if resource_type:
                resource_type_name = self._get_resource_type_name(resource_type)
                attrs.append(("", mp.RESOURCE_TYPE, [resource_type_name]))
            
            # 资源名称（从style获取）
            if hasattr(resource, 'type_name') and resource.type_name:
                from .definitions import style
                resource_title = style.get(resource.type_name, "title")
                if resource_title:
                    if isinstance(resource_title, list):
                        resource_name = " ".join(str(x) for x in resource_title)
                    else:
                        resource_name = str(resource_title)
                    attrs.append(("", mp.RESOURCE_NAME, [resource_name]))
            
            # 当前资源数量
            if hasattr(resource, 'qty') and resource.qty is not None:
                qty_text = nb2msg(resource.qty)
                attrs.append(("", ["当前数量"], qty_text))
            
            # 最大资源数量
            if hasattr(resource, 'qty_max') and resource.qty_max is not None:
                qty_max_text = nb2msg(resource.qty_max)
                attrs.append(("", ["最大数量"], qty_max_text))
            
            # 开采时间
            if hasattr(resource, 'extraction_time') and resource.extraction_time is not None:
                extraction_time = resource.extraction_time
                if isinstance(extraction_time, list) and extraction_time:
                    extraction_time = extraction_time[0]
                
                if extraction_time > 0:
                    # 智能转换时间单位
                    if extraction_time > 1000:
                        time_seconds = round(extraction_time / 1000.0, 1)
                    else:
                        time_seconds = round(extraction_time, 1)
                    time_text = nb2msg_float(time_seconds) + mp.SECONDS
                    attrs.append(("", mp.EXTRACTION_TIME, time_text))
            
            # 开采数量
            if hasattr(resource, 'extraction_qty') and resource.extraction_qty is not None:
                extraction_qty = resource.extraction_qty
                if isinstance(extraction_qty, list) and extraction_qty:
                    extraction_qty = extraction_qty[0]
                
                if extraction_qty > 0:
                    qty_text = nb2msg(extraction_qty)
                    attrs.append(("", mp.EXTRACTION_QTY, qty_text))
            
            # 资源再生时间（只对 Deposit 有效）
            if isinstance(resource, Deposit) and hasattr(resource, 'resource_regen') and resource.resource_regen:
                regen_time = resource.resource_regen
                if regen_time > 0:
                    # 智能转换时间单位
                    if regen_time > 1000:
                        regen_seconds = round(regen_time / 1000.0, 1)
                    else:
                        regen_seconds = round(regen_time, 1)
                    regen_text = nb2msg_float(regen_seconds) + mp.SECONDS
                    attrs.append(("", mp.RESOURCE_REGEN, regen_text))
            
            # 最大资源容量
            if hasattr(resource, 'resource_volume_max') and resource.resource_volume_max is not None:
                volume_max_text = nb2msg(resource.resource_volume_max)
                attrs.append(("", mp.RESOURCE_VOLUME_MAX, volume_max_text))
            
            # 初始资源容量
            if hasattr(resource, 'resource_volume_start') and resource.resource_volume_start is not None:
                volume_start_text = nb2msg(resource.resource_volume_start)
                attrs.append(("", mp.RESOURCE_VOLUME_START, volume_start_text))
            
            # 矿床类型（对于 Deposit）
            if isinstance(resource, Deposit):
                attrs.append(("", mp.DEPOSIT_TYPE, ["矿床"]))
            else:
                attrs.append(("", mp.DEPOSIT_TYPE, mp.RESOURCE_POINT))
            
            # 保存属性列表以供界面使用
            self._attributes_screen_attrs = attrs
            
            # 显示标题和提示
            resource_display_name = getattr(resource, 'type_name', '资源')
            if hasattr(resource, 'type_name') and resource.type_name:
                from .definitions import style
                resource_title = style.get(resource.type_name, "title")
                if resource_title:
                    if isinstance(resource_title, list):
                        resource_display_name = " ".join(str(x) for x in resource_title)
                    else:
                        resource_display_name = str(resource_title)
            
            voice.item([resource_display_name] + mp.ATTRIBUTES + mp.PRESS_LETTER_FOR_INFO + mp.COMMA + mp.PRESS_ESC_TO_EXIT)
            
            # 显示第一个属性开始
            if attrs:
                self._current_attribute_index = 0
                self._current_sub_item_index = 0
                self._display_current_attribute()
            else:
                voice.item(mp.NO_ATTRIBUTES)
                self._current_attribute_index = -1
            
            # 进入属性界面模式
            self._in_attributes_screen = True
            
            # 保存原始按键绑定
            self._original_bindings = self._bindings
            
            # 创建新的按键绑定用于属性界面
            self._setup_attributes_screen_bindings()
            
        except Exception as e:
            # 出错时恢复原始状态
            voice.item(mp.BEEP)
            print(f"Error showing resource attributes: {e}")

    def _show_enhanced_resource_gather_detail(self, current_unit, resource_type):
        """显示增强的资源采集详情，包括class、resource_type、extraction_time、extraction_qty、resource_regen等信息"""
        try:
            # 获取资源类型的友好名称
            resource_name = self._get_resource_type_name(resource_type)
            
            # 构建资源详情属性列表
            attrs = []
            
            # 1. 基本信息
            # 资源名称
            attrs.append(("", mp.RESOURCE_NAME, [resource_name]))
            
            # 2. 尝试从rules系统获取资源类型的详细信息
            try:
                from .definitions import rules, style
                
                # 检查是否是矿床类型
                resource_class = rules.unit_class(resource_type)
                if resource_class:
                    # 显示class信息（矿床或资源）
                    if hasattr(resource_class, 'class'):
                        class_info = getattr(resource_class, 'class')
                        if class_info:
                            if isinstance(class_info, list):
                                class_name = class_info[0] if class_info else resource_type
                            else:
                                class_name = class_info
                            
                            # 转换class名称为中文
                            if class_name == "deposit":
                                attrs.append(("", ["类别"], ["矿床"]))
                            elif class_name == "resource":
                                attrs.append(("", ["类别"], mp.RESOURCE_POINT))
                            else:
                                attrs.append(("", ["类别"], [class_name]))
                    
                    # 显示resource_type（出产的资源类型）
                    if hasattr(resource_class, 'resource_type') and resource_class.resource_type:
                        produced_resource_name = self._get_resource_type_name(resource_class.resource_type)
                        attrs.append(("", mp.RESOURCE_TYPE, [produced_resource_name]))
                    
                    # 显示extraction_time（开采时间）
                    if hasattr(resource_class, 'extraction_time') and resource_class.extraction_time is not None:
                        extraction_time = resource_class.extraction_time
                        if isinstance(extraction_time, list) and extraction_time:
                            extraction_time = extraction_time[0]
                        
                        if extraction_time != 0:  # 显示所有非零值，包括负数
                            # 智能转换时间单位
                            if abs(extraction_time) > 1000:
                                time_seconds = round(extraction_time / 1000.0, 1)
                            else:
                                time_seconds = round(extraction_time, 1)
                            time_text = nb2msg_float(time_seconds) + mp.SECONDS
                            attrs.append(("", mp.EXTRACTION_TIME, time_text))
                    
                    # 显示extraction_qty（开采数量）
                    if hasattr(resource_class, 'extraction_qty') and resource_class.extraction_qty is not None:
                        extraction_qty = resource_class.extraction_qty
                        if isinstance(extraction_qty, list) and extraction_qty:
                            extraction_qty = extraction_qty[0]
                        
                        if extraction_qty != 0:  # 显示所有非零值，包括负数
                            qty_text = nb2msg(extraction_qty)
                            attrs.append(("", mp.EXTRACTION_QTY, qty_text))
                    
                    # 显示resource_regen（资源再生时间）
                    if hasattr(resource_class, 'resource_regen') and resource_class.resource_regen:
                        regen_time = resource_class.resource_regen
                        if regen_time > 0:
                            # 智能转换时间单位
                            if regen_time > 1000:
                                regen_seconds = round(regen_time / 1000.0, 1)
                            else:
                                regen_seconds = round(regen_time, 1)
                            regen_text = nb2msg_float(regen_seconds) + mp.SECONDS
                            attrs.append(("", mp.RESOURCE_REGEN, regen_text))
                    
                    # 显示resource_volume_max（最大资源容量）
                    if hasattr(resource_class, 'resource_volume_max') and resource_class.resource_volume_max is not None:
                        if resource_class.resource_volume_max > 0:
                            volume_max_text = nb2msg(resource_class.resource_volume_max)
                            attrs.append(("", mp.RESOURCE_VOLUME_MAX, volume_max_text))
                    
                    # 显示resource_volume_start（初始资源容量）
                    if hasattr(resource_class, 'resource_volume_start') and resource_class.resource_volume_start is not None:
                        if resource_class.resource_volume_start > 0:
                            volume_start_text = nb2msg(resource_class.resource_volume_start)
                            attrs.append(("", mp.RESOURCE_VOLUME_START, volume_start_text))
                    
                    # 显示其他属性
                    if hasattr(resource_class, 'hp_max') and resource_class.hp_max > 0:
                        hp_text = nb2msg_float(resource_class.hp_max / PRECISION)
                        attrs.append(("", mp.HP, hp_text))
                    
                    if hasattr(resource_class, 'is_a') and resource_class.is_a:
                        is_a_text = []
                        if isinstance(resource_class.is_a, list):
                            for unit_type in resource_class.is_a:
                                type_title = style.get(unit_type, "title")
                                if type_title:
                                    if isinstance(type_title, list):
                                        is_a_text.extend(type_title)
                                    else:
                                        is_a_text.append(str(type_title))
                                    is_a_text.extend(mp.COMMA)
                            # 移除最后一个逗号
                            if is_a_text and is_a_text[-1] in mp.COMMA:
                                is_a_text = is_a_text[:-1]
                        else:
                            type_title = style.get(resource_class.is_a, "title")
                            if type_title:
                                if isinstance(type_title, list):
                                    is_a_text.extend(type_title)
                                else:
                                    is_a_text.append(str(type_title))
                            else:
                                is_a_text.append(str(resource_class.is_a))
                        
                        if is_a_text:
                            attrs.append(("", mp.IS_A, is_a_text))
                            
            except Exception as e:
                # 如果不是rules中定义的类型，忽略错误
                pass
            
            # 3. 显示当前单位对这个资源类型的采集信息
            
            # 检查动态采集时间属性 gather_time_xxx
            gather_time_attr = f"gather_time_{resource_type}"
            if hasattr(current_unit.model, gather_time_attr):
                time_value = getattr(current_unit.model, gather_time_attr, 0)
                if time_value > 0:
                    # 智能转换时间单位
                    if time_value > 1000:
                        time_seconds = round(time_value / 1000.0, 1)
                    else:
                        time_seconds = round(time_value, 1)
                    time_text = nb2msg_float(time_seconds) + mp.SECONDS
                    attrs.append(("", ["单位采集时间"], time_text))
            
            # 检查通用采集时间
            elif hasattr(current_unit.model, "gather_time"):
                gather_time = current_unit.model.gather_time
                if isinstance(gather_time, dict) and resource_type in gather_time:
                    time_value = gather_time[resource_type]
                    if time_value > 0:
                        if time_value > 1000:
                            time_seconds = round(time_value / 1000.0, 1)
                        else:
                            time_seconds = round(time_value, 1)
                        time_text = nb2msg_float(time_seconds) + mp.SECONDS
                        attrs.append(("", ["单位采集时间"], time_text))
                elif isinstance(gather_time, (int, float)) and gather_time > 0:
                    # 通用时间应用到所有资源类型
                    if gather_time > 1000:
                        time_seconds = round(gather_time / 1000.0, 1)
                    else:
                        time_seconds = round(gather_time, 1)
                    time_text = nb2msg_float(time_seconds) + mp.SECONDS
                    attrs.append(("", ["单位采集时间"], time_text))
            
            # 检查动态采集数量属性 gather_qty_xxx
            gather_qty_attr = f"gather_qty_{resource_type}"
            if hasattr(current_unit.model, gather_qty_attr):
                qty_value = getattr(current_unit.model, gather_qty_attr, 0)
                if qty_value > 0:
                    qty_text = nb2msg(qty_value)
                    attrs.append(("", ["单位采集数量"], qty_text))
            
            # 检查通用采集数量
            elif hasattr(current_unit.model, "gather_qty"):
                gather_qty = current_unit.model.gather_qty
                if isinstance(gather_qty, dict) and resource_type in gather_qty:
                    qty_value = gather_qty[resource_type]
                    if qty_value > 0:
                        qty_text = nb2msg(qty_value)
                        attrs.append(("", ["单位采集数量"], qty_text))
                elif isinstance(gather_qty, (int, float)) and gather_qty > 0:
                    # 通用数量应用到所有资源类型
                    qty_text = nb2msg(gather_qty)
                    attrs.append(("", ["单位采集数量"], qty_text))
            
            # 保存当前状态，以便返回
            self._saved_attributes_state = {
                'unit': self._attributes_screen_unit,
                'attrs': self._attributes_screen_attrs,
                'index': self._current_attribute_index,
                'sub_index': self._current_sub_item_index,
                'sub_items': self._current_attribute_sub_items
            }
            
            # 设置详细属性界面标志
            self._in_detail_attributes_screen = True
            
            # 更新属性界面
            self._attributes_screen_attrs = attrs
            
            # 显示资源采集详情
            voice.item([resource_name] + ["详细信息"])
            
            # 显示第一个属性
            if attrs:
                self._current_attribute_index = 0
                self._current_sub_item_index = 0
                self._current_attribute_sub_items = []
                self._display_current_attribute()
            else:
                voice.item(mp.NO_ATTRIBUTES)
                
        except Exception as e:
            # 出错时恢复原始状态
            voice.item(mp.BEEP)
            print(f"Error showing enhanced resource gather detail: {e}")

    def _show_resource_gather_detail(self, current_unit, resource_type):
        """显示指定资源类型的详细采集信息"""
        try:
            # 获取资源类型的友好名称
            resource_name = self._get_resource_type_name(resource_type)
            
            # 构建资源采集的详细属性列表
            attrs = []
            
            # 资源类型基本信息
            attrs.append(("", ["资源类型"], [resource_name]))
            
            # 尝试从rules获取资源类型的详细信息
            try:
                from .definitions import rules, style
                resource_class = rules.unit_class(resource_type)
                if resource_class:
                    # 如果在rules中找到了这个资源类型的定义，显示其属性
                    resource_title = style.get(resource_type, "title")
                    if resource_title:
                        attrs.append(("", ["名称"], resource_title))
                    
                    # 显示资源类型的属性（如果有的话）
                    if hasattr(resource_class, "hp_max") and resource_class.hp_max > 0:
                        hp_text = nb2msg_float(resource_class.hp_max / PRECISION)
                        attrs.append(("", mp.HP, hp_text))
                    
                    if hasattr(resource_class, "is_a") and resource_class.is_a:
                        is_a_text = []
                        if isinstance(resource_class.is_a, list):
                            for unit_type in resource_class.is_a:
                                type_title = style.get(unit_type, "title")
                                if type_title:
                                    if isinstance(type_title, list):
                                        is_a_text.extend(type_title)
                                    else:
                                        is_a_text.append(str(type_title))
                                    is_a_text.extend(mp.COMMA)
                            # 移除最后一个逗号
                            if is_a_text and is_a_text[-1] in mp.COMMA:
                                is_a_text = is_a_text[:-1]
                        else:
                            type_title = style.get(resource_class.is_a, "title")
                            if type_title:
                                if isinstance(type_title, list):
                                    is_a_text.extend(type_title)
                                else:
                                    is_a_text.append(str(type_title))
                            else:
                                is_a_text.append(str(resource_class.is_a))
                        
                        if is_a_text:
                            attrs.append(("", mp.IS_A, is_a_text))
                            
            except Exception:
                # 如果不是rules中定义的类型，忽略错误
                pass
            
            # 检查当前单位对这个资源类型的采集信息
            
            # 1. 检查动态采集时间属性 gather_time_xxx
            gather_time_attr = f"gather_time_{resource_type}"
            if hasattr(current_unit.model, gather_time_attr):
                time_value = getattr(current_unit.model, gather_time_attr, 0)
                if time_value > 0:
                    # 智能转换时间单位
                    if time_value > 1000:
                        time_seconds = round(time_value / 1000.0, 1)
                    else:
                        time_seconds = round(time_value, 1)
                    time_text = nb2msg_float(time_seconds) + mp.SECONDS
                    attrs.append(("", mp.GATHER_TIME, time_text))
            
            # 2. 检查通用采集时间
            elif hasattr(current_unit.model, "gather_time"):
                gather_time = current_unit.model.gather_time
                if isinstance(gather_time, dict) and resource_type in gather_time:
                    time_value = gather_time[resource_type]
                    if time_value > 0:
                        if time_value > 1000:
                            time_seconds = round(time_value / 1000.0, 1)
                        else:
                            time_seconds = round(time_value, 1)
                        time_text = nb2msg_float(time_seconds) + mp.SECONDS
                        attrs.append(("", mp.GATHER_TIME, time_text))
                elif isinstance(gather_time, (int, float)) and gather_time > 0:
                    # 通用时间应用到所有资源类型
                    if gather_time > 1000:
                        time_seconds = round(gather_time / 1000.0, 1)
                    else:
                        time_seconds = round(gather_time, 1)
                    time_text = nb2msg_float(time_seconds) + mp.SECONDS
                    attrs.append(("", mp.GATHER_TIME, time_text))
            
            # 3. 检查动态采集数量属性 gather_qty_xxx
            gather_qty_attr = f"gather_qty_{resource_type}"
            if hasattr(current_unit.model, gather_qty_attr):
                qty_value = getattr(current_unit.model, gather_qty_attr, 0)
                if qty_value > 0:
                    qty_text = nb2msg(qty_value)
                    attrs.append(("", mp.GATHER_QTY, qty_text))
            
            # 4. 检查通用采集数量
            elif hasattr(current_unit.model, "gather_qty"):
                gather_qty = current_unit.model.gather_qty
                if isinstance(gather_qty, dict) and resource_type in gather_qty:
                    qty_value = gather_qty[resource_type]
                    if qty_value > 0:
                        qty_text = nb2msg(qty_value)
                        attrs.append(("", mp.GATHER_QTY, qty_text))
                elif isinstance(gather_qty, (int, float)) and gather_qty > 0:
                    # 通用数量应用到所有资源类型
                    qty_text = nb2msg(gather_qty)
                    attrs.append(("", mp.GATHER_QTY, qty_text))
            
            # 5. 检查deposit相关信息
            if hasattr(current_unit.model, "can_gather_deposit") and current_unit.model.can_gather_deposit:
                deposit_info = current_unit.model.can_gather_deposit
                if isinstance(deposit_info, list) and resource_type in deposit_info:
                    attrs.append(("", mp.CAN_GATHER + ["矿床"], mp.YES))
                elif isinstance(deposit_info, dict) and resource_type in deposit_info and deposit_info[resource_type]:
                    attrs.append(("", mp.CAN_GATHER + ["矿床"], mp.YES))
            
            # 6. 检查deposit采集时间
            if hasattr(current_unit.model, "gather_time_deposit") and current_unit.model.gather_time_deposit:
                deposit_time = current_unit.model.gather_time_deposit
                if isinstance(deposit_time, dict) and resource_type in deposit_time:
                    time_value = deposit_time[resource_type]
                    if time_value > 0:
                        if time_value > 1000:
                            time_seconds = round(time_value / 1000.0, 1)
                        else:
                            time_seconds = round(time_value, 1)
                        time_text = nb2msg_float(time_seconds) + mp.SECONDS
                        attrs.append(("", mp.GATHER_TIME + ["矿床"], time_text))
            
            # 7. 检查deposit采集数量
            if hasattr(current_unit.model, "gather_qty_deposit") and current_unit.model.gather_qty_deposit:
                deposit_qty = current_unit.model.gather_qty_deposit
                if isinstance(deposit_qty, dict) and resource_type in deposit_qty:
                    qty_value = deposit_qty[resource_type]
                    if qty_value > 0:
                        qty_text = nb2msg(qty_value)
                        attrs.append(("", mp.GATHER_QTY + ["矿床"], qty_text))
            
            # 保存当前状态，以便返回
            self._saved_attributes_state = {
                'unit': self._attributes_screen_unit,
                'attrs': self._attributes_screen_attrs,
                'index': self._current_attribute_index,
                'sub_index': self._current_sub_item_index,
                'sub_items': self._current_attribute_sub_items
            }
            
            # 设置详细属性界面标志
            self._in_detail_attributes_screen = True
            
            # 更新属性界面
            self._attributes_screen_attrs = attrs
            
            # 显示资源采集详情
            voice.item([resource_name] + ["采集详情"])
            
            # 显示第一个属性
            if attrs:
                self._current_attribute_index = 0
                self._current_sub_item_index = 0
                self._current_attribute_sub_items = []
                self._display_current_attribute()
            else:
                voice.item(mp.NO_ATTRIBUTES)
                
        except Exception as e:
            # 出错时恢复原始状态
            voice.item(mp.BEEP)
            print(f"Error showing resource gather detail: {e}")

    def _format_effect_description(self, effect_def):
        """格式化效果描述为可读的文本"""
        from .attributes.effect_formatter import EffectFormatter
        return EffectFormatter(self)._format_effect_description(effect_def)

    def _calculate_modified_production_time(self, unit):
        """计算经过科技修正后的生产时间"""
        if not hasattr(unit.model, "production_time") or unit.model.production_time is None:
            return None
            
        # 首先尝试从单位类获取基础值（与StartProduceOrder保持一致）
        unit_class = type(unit)
        base_time = getattr(unit_class, "production_time", 0)
        
        # 如果单位类没有production_time属性，则从model获取
        if base_time <= 0:
            base_time = unit.model.production_time
        
        if base_time <= 0:
            return None
            
        modified_time = base_time
        
        # 应用玩家的科技加成
        if hasattr(unit, 'player') and unit.player:
            player = unit.player
            
            # 应用固定值修正
            if hasattr(player, 'production_time_bonus'):
                modified_time += player.production_time_bonus
            
            # 应用百分比修正
            if hasattr(player, 'production_time_percent_bonus') and player.production_time_percent_bonus != 0:
                # 正确的百分比计算：-50% 意味着时间变为原来的 50%
                final_multiplier = 1.0 + player.production_time_percent_bonus
                modified_time = int(modified_time * final_multiplier)
        
        # 确保生产时间不为负
        modified_time = max(1, modified_time)
        
        return modified_time

    def _calculate_modified_production_qty(self, unit):
        """计算经过科技修正后的生产数量"""
        if not hasattr(unit.model, "production_qty") or unit.model.production_qty is None:
            return None
            
        # 首先尝试从单位类获取基础值（与StartProduceOrder保持一致）
        unit_class = type(unit)
        base_qty = getattr(unit_class, "production_qty", 0)
        
        # 如果单位类没有production_qty属性，则从model获取
        if base_qty <= 0:
            base_qty = unit.model.production_qty
        
        if base_qty <= 0:
            return None
            
        modified_qty = base_qty
        
        # 应用玩家的科技加成
        if hasattr(unit, 'player') and unit.player:
            player = unit.player
            
            # 应用固定值修正
            if hasattr(player, 'production_qty_bonus'):
                modified_qty += player.production_qty_bonus
            
            # 应用百分比修正
            if hasattr(player, 'production_qty_percent_bonus') and player.production_qty_percent_bonus != 0:
                # 正确的百分比计算：+50% 意味着数量变为原来的 150%
                final_multiplier = 1.0 + player.production_qty_percent_bonus
                modified_qty = int(modified_qty * final_multiplier)
        
        # 确保产量不为负
        modified_qty = max(0, modified_qty)
        
        return modified_qty

    def _get_stat_tts_name(self, stat):
        """将属性名转换为 TTS 消息 ID 列表。"""
        return get_stat_tts_name(stat)

    def _is_precision_stat(self, stat):
        """判断属性是否需要除以PRECISION来显示正确数值"""
        # 这些属性在游戏内部以PRECISION为单位存储，显示时需要除以PRECISION
        precision_stats = {
            "hp", "hp_max", "mana", "mana_max",
            "mdg", "rdg", "mdf", "rdf", 
            "mdg_range", "rdg_range",
            "speed", "sight_range",
            "gather_qty", "production_qty",
            # 添加其他可能的精度相关属性
            "minimal_damage",
            "mdg_crit", "rdg_crit",
            "mdg_piercing", "rdg_piercing",
        }
        # 以下属性需要特殊处理（乘以1000而不是除以PRECISION）
        # "heal_level", "harm_level"
        # 以下属性通常不需要除以PRECISION（整数类属性）
        # "population_cost", "time_cost", "mdg_cd", "rdg_cd", "gather_time", "production_time"
        return stat in precision_stats
            
    def cmd__exit_attributes_screen(self):
        """退出属性界面或从详细属性界面返回"""
        if not self._in_attributes_screen:
            return
            
        # 如果在详细属性界面，返回到原始属性界面
        if self._in_detail_attributes_screen and self._saved_attributes_state:
            # 恢复原始状态
            self._attributes_screen_unit = self._saved_attributes_state['unit']
            self._attributes_screen_attrs = self._saved_attributes_state['attrs']
            self._current_attribute_index = self._saved_attributes_state['index']
            self._current_sub_item_index = self._saved_attributes_state['sub_index']
            self._current_attribute_sub_items = self._saved_attributes_state['sub_items']
            
            # 清理详细属性界面状态
            self._in_detail_attributes_screen = False
            self._saved_attributes_state = None
            
            # 播放返回音并显示当前属性
            voice.item(mp.BEEP)
            self._display_current_attribute()
            
            # 重新设置键盘绑定以确保正确的按键处理
            self._setup_attributes_screen_bindings()
        else:
            # 完全退出属性界面
            self._in_attributes_screen = False
            voice.item(mp.EXITING_ATTRIBUTES_SCREEN)
            
            # 重置状态变量
            self._current_sub_item_index = 0
            self._current_attribute_sub_items = []
            self._in_detail_attributes_screen = False
            self._saved_attributes_state = None
            
            # 恢复原始按键绑定
            if self._original_bindings is not None:
                self._bindings = self._original_bindings
                self._original_bindings = None
            
    def _process_keyboard_event(self, e):
        # 如果处于属性界面模式，优先处理属性界面的按键
        if self._in_attributes_screen:
            try:
                result = self._bindings.process_keydown_event(e)
                if result:
                    return True  # 按键被处理
            except Exception as err:
                from .lib.log import debug
                debug(f"属性界面按键处理错误: {err}")
                return False
        return False  # 按键未被处理

    # 添加新的命令方法用于处理键绑定
    def _show_item_detail(self, item_type_name):
        """显示指定物品类型的详细属性界面"""
        try:
            # 导入 rules
            from .definitions import rules, style
            
            # 获取物品类型定义
            item_class = rules.unit_class(item_type_name)
            
            # 如果找不到物品类型定义，显示基本信息
            if item_class is None:
                voice.item(mp.NO_SUCH_ATTRIBUTE)
                return
            
            # 保存当前状态，以便返回
            self._saved_attributes_state = {
                'unit': self._attributes_screen_unit,
                'attrs': self._attributes_screen_attrs,
                'index': self._current_attribute_index,
                'sub_index': self._current_sub_item_index,
                'sub_items': self._current_attribute_sub_items
            }
            
            # 切换到详细界面
            self._in_detail_attributes_screen = True
            
            # 构建物品属性列表
            attrs = []
            
            # 显示物品名称
            item_title = style.get(item_type_name, "title")
            if item_title:
                if isinstance(item_title, list):
                    title_text = item_title
                else:
                    title_text = [str(item_title)]
            else:
                title_text = [item_type_name]
            
            attrs.append(("", mp.ITEM_NAME, title_text))
            
            # 创建临时物品实例来获取property属性的值
            try:
                temp_item = item_class()
            except:
                temp_item = None
            
            # 显示物品类型 (is_a)
            if hasattr(item_class, "is_a") and item_class.is_a:
                is_a_text = []
                if isinstance(item_class.is_a, (list, tuple)):
                    for item_type in item_class.is_a:
                        type_title = style.get(item_type, "title")
                        if type_title:
                            if isinstance(type_title, list):
                                is_a_text.extend(type_title)
                            else:
                                is_a_text.append(str(type_title))
                        else:
                            is_a_text.append(str(item_type))
                        is_a_text.extend(mp.COMMA)
                    # 移除最后一个逗号
                    if is_a_text and is_a_text[-1] in mp.COMMA:
                        is_a_text = is_a_text[:-1]
                else:
                    # 单个类型
                    type_title = style.get(item_class.is_a, "title")
                    if type_title:
                        if isinstance(type_title, list):
                            is_a_text.extend(type_title)
                        else:
                            is_a_text.append(str(type_title))
                    else:
                        is_a_text.append(str(item_class.is_a))
                
                if is_a_text:
                    attrs.append(("i", mp.IS_A, is_a_text))
            
            # 显示物品职业 (class)
            if hasattr(item_class, "class"):
                item_classes = getattr(item_class, "class")
                if item_classes:
                    class_text = []
                    if isinstance(item_classes, list):
                        for class_type in item_classes:
                            class_title = style.get(class_type, "title")
                            if class_title:
                                if isinstance(class_title, list):
                                    class_text.extend(class_title)
                                else:
                                    class_text.append(str(class_title))
                            else:
                                class_text.append(str(class_type))
                            class_text.extend(mp.COMMA)
                        # 移除最后一个逗号
                        if class_text and class_text[-1] in mp.COMMA:
                            class_text = class_text[:-1]
                    else:
                        # 单个职业
                        class_title = style.get(item_classes, "title")
                        if class_title:
                            if isinstance(class_title, list):
                                class_text.extend(class_title)
                            else:
                                class_text.append(str(class_title))
                        else:
                            class_text.append(str(item_classes))
                    
                    if class_text:
                        attrs.append(("c", mp.CLASS, class_text))
            
            # 显示物品属性
            # 拾取时是否消耗
            if hasattr(item_class, "consume_on_pickup") and item_class.consume_on_pickup:
                consume_text = mp.YES if item_class.consume_on_pickup else mp.NO
                attrs.append(("", mp.CONSUME_ON_PICKUP, consume_text))
            
            # 运输体积
            if hasattr(item_class, "transport_volume") and item_class.transport_volume > 0:
                volume_text = nb2msg(item_class.transport_volume)
                attrs.append(("", mp.TRANSPORT_VOLUME, volume_text))
            
            # 是否为战利品
            if hasattr(item_class, "is_loot") and item_class.is_loot:
                loot_text = mp.YES if item_class.is_loot else mp.NO
                attrs.append(("", mp.IS_LOOT, loot_text))
            
            # 资源奖励
            if hasattr(item_class, "resource_rewards") and item_class.resource_rewards:
                rewards_text = []
                for i, reward in enumerate(item_class.resource_rewards):
                    if reward > 0:
                        rewards_text.extend(nb2msg(reward))
                        # 使用通用的资源名称
                        resource_name = f"resource{i + 1}"
                        resource_title = style.get(resource_name, "title")
                        if resource_title:
                            if isinstance(resource_title, list):
                                rewards_text.extend(resource_title)
                            else:
                                rewards_text.append(str(resource_title))
                        rewards_text.extend(mp.COMMA)
                if rewards_text:
                    rewards_text = rewards_text[:-1]  # 移除最后一个逗号
                    attrs.append(("", mp.RESOURCE_REWARDS, rewards_text))
            
            # 技能
            if hasattr(item_class, "skills") and item_class.skills:
                skills_text = []
                for skill in item_class.skills:
                    skill_title = style.get(skill, "title")
                    if skill_title:
                        if isinstance(skill_title, list):
                            skills_text.extend(skill_title)
                        else:
                            skills_text.append(str(skill_title))
                    else:
                        skills_text.append(str(skill))
                    skills_text.extend(mp.COMMA)
                if skills_text:
                    skills_text = skills_text[:-1]  # 移除最后一个逗号
                    attrs.append(("", mp.SKILLS, skills_text))
            
            # Buff效果
            if hasattr(item_class, "buffs") and item_class.buffs:
                buffs_text = []
                for buff in item_class.buffs:
                    buff_title = style.get(buff, "title")
                    if buff_title:
                        if isinstance(buff_title, list):
                            buffs_text.extend(buff_title)
                        else:
                            buffs_text.append(str(buff_title))
                    else:
                        buffs_text.append(str(buff))
                    buffs_text.extend(mp.COMMA)
                if buffs_text:
                    buffs_text = buffs_text[:-1]  # 移除最后一个逗号
                    attrs.append(("", mp.BUFFS, buffs_text))
            
            # 显示所有物品属性（用于调试）
            # 如果上面的属性都没有，显示物品类的所有属性
            if len(attrs) == 1:  # 只有物品名称
                debug_attrs = []
                for attr_name in dir(item_class):
                    if not attr_name.startswith('_') and not callable(getattr(item_class, attr_name)):
                        attr_value = getattr(item_class, attr_name)
                        if isinstance(attr_value, (int, float)) and attr_value > 0:
                            debug_attrs.append(f"{attr_name}: {attr_value}")
                        elif isinstance(attr_value, (str, list, tuple)) and attr_value:
                            debug_attrs.append(f"{attr_name}: {attr_value}")
                
                if debug_attrs:
                    attrs.append(("", ["所有属性"], debug_attrs[:5]))  # 只显示前5个属性
            
            # 创建临时物品对象用于显示
            class SimpleItem:
                def __init__(self):
                    self.type_name = item_type_name
                
                @property
                def title(self):
                    return title_text
                
                @property
                def hp_status(self):
                    return ["无生命值"]
                
                @property
                def mana_status(self):
                    return ["无魔法值"]
                
                @property
                def upgrades_status(self):
                    return []
            
            # 设置新的属性界面
            self._attributes_screen_unit = SimpleItem()
            self._attributes_screen_attrs = attrs
            self._current_attribute_index = 0
            self._current_sub_item_index = 0
            self._current_attribute_sub_items = []
            
            # 播放物品名称
            if len(attrs) > 1:
                voice.item(title_text + ["的属性"])
            else:
                voice.item(title_text + ["没有可用属性"])
            
            # 显示第一个属性
            if len(attrs) > 1:
                self._display_current_attribute()
            
        except Exception as e:
            # 错误处理
            voice.item(["显示物品详情时出错"] + [str(e)])

