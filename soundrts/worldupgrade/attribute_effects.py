"""属性效果处理器模块

包含处理各种属性效果的方法，如：
- 通用属性加成
- 多属性bonus值应用
- 特殊属性处理
"""

import copy
from ..definitions import MAX_NB_OF_RESOURCE_TYPES, Rules
from ..lib.nofloat import PRECISION


class AttributeEffectsMixin:
    """属性效果处理混入类"""

    @classmethod
    def effect_bonus(cls, unit, start_level, *args, phase=False):
        """通用属性加成处理器

        参数：
            unit: 要应用效果的单位
            start_level: 起始等级
            *args: 属性名/值（``*_vs`` 三元组），末尾可为已存储的
                   ``effect_bonus_targets``（含 ``-type`` 排除）。
                   rules 里不要在 ``effect bonus`` 行写单位名。
            phase: True 表示这是**文明时代加成**（``on_phase …``），
                   采集类加成会存进 ``player.phase_gather_*_bonus``，
                   以免与科技加成互相覆盖。
        """
        from .effect_bonus_parse import split_effect_bonus_args, unit_matches_effect_types

        bonus_args, unit_types = split_effect_bonus_args(args)
        if not unit_matches_effect_types(unit, unit_types):
            return

        i = 0
        while i < len(bonus_args):
            # 获取属性名和值
            stat = bonus_args[i]
            
            # 确保i+1在args范围内
            if i + 1 >= len(bonus_args):
                i += 1
                continue

            # kill_resource_vs <type> <resource> <amount> — e.g. Chieftains
            if str(stat) == "kill_resource_vs":
                if i + 3 >= len(bonus_args):
                    break
                victim = bonus_args[i + 1]
                resource = bonus_args[i + 2]
                amount = bonus_args[i + 3]
                try:
                    from ..worldmarket import canonical_resource_name

                    res_name = canonical_resource_name(resource)
                    if res_name is None:
                        raise ValueError(f"unknown resource {resource!r}")
                    cur = getattr(unit, "kill_resource_vs", None)
                    if not isinstance(cur, dict):
                        cur = {}
                    by_res = cur.get(str(victim))
                    if not isinstance(by_res, dict):
                        by_res = {}
                    by_res[res_name] = int(by_res.get(res_name, 0) or 0) + int(
                        float(amount)
                    )
                    cur[str(victim)] = by_res
                    unit.kill_resource_vs = cur
                except (TypeError, ValueError) as e:
                    from ..lib.log import warning
                    warning(f"Error in bonus kill_resource_vs: {str(e)}")
                i += 4
                continue

            # mdg_vs / rdg_vs / … ：stat target value
            if str(stat).endswith("_vs"):
                if i + 2 >= len(bonus_args):
                    break
                target = bonus_args[i + 1]
                value = bonus_args[i + 2]
                cls._handle_vs_attribute_bonus(unit, stat, target, value)
                i += 3
                continue
                
            value = bonus_args[i + 1]
            
            # 处理 can_train 参数，增加或减少建筑物可同时训练的单位数量
            if stat == "can_train":
                # 让处理函数返回已消费到的位置，避免后续的数字被当作属性名处理
                i = cls._handle_can_train_bonus(unit, bonus_args, i)
                continue
            
            # 处理资源消耗修正（可跟多个资源槽：cost -50% 0）
            if stat == "cost":
                values, next_i = cls._take_list_bonus_values(bonus_args, i)
                cls._handle_cost_bonus(unit, values)
                i = next_i
                continue
                
            # 处理人口成本修正
            if stat == "population_cost":
                cls._handle_population_cost_bonus(unit, value)
                i += 2
                continue
                
            # 处理时间成本修正
            if stat == "time_cost":
                cls._handle_time_cost_bonus(unit, value)
                i += 2
                continue
                
            # 处理生产成本修正（与cost类似，可多槽）
            if stat == "production_cost":
                values, next_i = cls._take_list_bonus_values(bonus_args, i)
                cls._handle_production_cost_bonus(unit, values)
                i = next_i
                continue

            # storage_bonus 0 1 …
            if stat == "storage_bonus":
                values, next_i = cls._take_list_bonus_values(bonus_args, i)
                cls._handle_storage_bonus(unit, values)
                i = next_i
                continue
                
            # 处理运输相关属性
            if stat.startswith("transport_"):
                # 处理运输相关属性（如transport_volume, transport_capacity等）
                try:
                    current_value = getattr(unit, stat, 0)
                    if isinstance(value, str) and value.endswith('%'):
                        # 百分比增长
                        percent = float(value.rstrip('%')) / 100.0
                        new_value = current_value * (1 + percent)
                        setattr(unit, stat, int(new_value))
                    else:
                        # 直接增量
                        new_value = current_value + int(float(value))
                        setattr(unit, stat, new_value)
                except (ValueError, TypeError) as e:
                    from ..lib.log import warning
                    warning(f"Error in bonus {stat}: {str(e)}")
                i += 2
                continue
                
            # 处理攻击目标类型
            if stat.endswith("_targets") or stat == "passenger_attack_types":
                # 处理攻击目标类型（如air_targets, ground_targets等）及驻军开火类型
                try:
                    if isinstance(value, str):
                        # 字符串格式，可能是空格分隔的多个目标
                        new_targets = value.split()
                        current_targets = getattr(unit, stat, [])
                        if not isinstance(current_targets, list):
                            current_targets = list(current_targets) if current_targets else []
                        
                        # 添加新的目标类型（避免重复）
                        for target in new_targets:
                            if target not in current_targets:
                                current_targets.append(target)
                        
                        setattr(unit, stat, current_targets)
                    elif isinstance(value, (list, tuple)):
                        # 列表格式
                        current_targets = getattr(unit, stat, [])
                        if not isinstance(current_targets, list):
                            current_targets = list(current_targets) if current_targets else []
                        
                        for target in value:
                            if target not in current_targets:
                                current_targets.append(target)
                        
                        setattr(unit, stat, current_targets)
                except (ValueError, TypeError) as e:
                    from ..lib.log import warning
                    warning(f"Error in bonus {stat}: {str(e)}")
                i += 2
                continue

            # damage_seq fields: SET (not add) — Yasama etc.
            if stat in (
                "rdg_seq_times",
                "mdg_seq_times",
                "rdg_seq_secondary",
                "mdg_seq_secondary",
                "rdg_seq_secondary_live",
                "mdg_seq_secondary_live",
            ):
                try:
                    setattr(unit, stat, int(float(value)))
                except (TypeError, ValueError) as e:
                    from ..lib.log import warning
                    warning(f"Error in bonus {stat}: {str(e)}")
                i += 2
                continue
            if stat in (
                "rdg_seq_interval",
                "mdg_seq_interval",
                "unpack_time",
                "pack_time",
            ):
                try:
                    cur = getattr(unit, stat, 0) or 0
                    if isinstance(cur, (list, tuple)):
                        cur = cur[0] if cur else 0
                    cur = float(cur)
                    # Legacy seconds (<500) → ms so Kataparuto % matches PRECISION rules
                    if stat in ("unpack_time", "pack_time") and 0 < cur < 500:
                        cur *= 1000.0
                    if str(value).endswith("%"):
                        pct = float(str(value).rstrip("%")) / 100.0
                        setattr(unit, stat, cur * (1.0 + pct))
                    else:
                        v = float(value)
                        if stat in ("unpack_time", "pack_time") and 0 < v < 500:
                            v *= 1000.0
                        setattr(unit, stat, v)
                except (TypeError, ValueError) as e:
                    from ..lib.log import warning
                    warning(f"Error in bonus {stat}: {str(e)}")
                i += 2
                continue
            if stat in (
                "rdg_seq_secondary_rdg",
                "rdg_seq_secondary_mdg",
                "mdg_seq_secondary_rdg",
                "mdg_seq_secondary_mdg",
            ):
                try:
                    from ..lib.nofloat import PRECISION
                    setattr(unit, stat, int(float(value)) * PRECISION)
                except (TypeError, ValueError) as e:
                    from ..lib.log import warning
                    warning(f"Error in bonus {stat}: {str(e)}")
                i += 2
                continue

            # gather_byproduct <deposit_or_source> [product] <rate_per_sec>
            # First token is a deposit type (e.g. wood) or resourceN; keep as written.
            if stat == "gather_byproduct":
                from ..worldmarket import resource_or_type_key
                from .effect_bonus_parse import _looks_numeric

                if i + 2 >= len(bonus_args):
                    break
                source = bonus_args[i + 1]
                if (
                    i + 3 < len(bonus_args)
                    and _looks_numeric(bonus_args[i + 3])
                    and not _looks_numeric(bonus_args[i + 2])
                ):
                    product = bonus_args[i + 2]
                    rate = bonus_args[i + 3]
                    consumed = 4
                else:
                    product = "resource1"
                    rate = bonus_args[i + 2]
                    consumed = 3
                try:
                    cur = getattr(unit, "gather_byproduct", None)
                    if not isinstance(cur, dict):
                        cur = {}
                    source_key = str(source)
                    product_key = resource_or_type_key(product) or "resource1"
                    mode = None
                    if consumed == 4 and i + 4 < len(bonus_args):
                        extra = str(bonus_args[i + 4]).lower()
                        if extra in ("per_food", "ratio"):
                            mode = "per_food"
                            consumed = 5
                    if mode:
                        cur[source_key] = (float(rate), product_key, mode)
                    else:
                        cur[source_key] = (float(rate), product_key)
                    unit.gather_byproduct = cur
                except (TypeError, ValueError) as e:
                    from ..lib.log import warning
                    warning(f"Error in bonus gather_byproduct: {str(e)}")
                i += consumed
                continue
                
            # 处理gather_time（应用到玩家级别）
            if stat == "gather_time" or stat.startswith("gather_time_"):
                cls._handle_gather_time_bonus(unit, stat, value, phase=phase)
                i += 2
                continue
                
            # 处理gather_qty（应用到玩家级别）
            if stat == "gather_qty" or stat.startswith("gather_qty_"):
                cls._handle_gather_qty_bonus(unit, stat, value, phase=phase)
                i += 2
                continue
                
            # 处理production_time（生产时间，越小越好）
            # 注意：production_time 和 production_qty 由玩家级别的加成在 _update_production_parameters 中统一处理
            # 在 effect_bonus 中不直接修改这些属性，避免重复应用
            if stat == "production_time":
                from ..lib.log import debug
                debug(f"Skipping direct modification of production_time in effect_bonus - will be handled by player-level bonuses")
                i += 2
                continue
                
            # 处理production_qty（生产数量，越大越好）
            # 注意：production_qty 由玩家级别的加成在 _update_production_parameters 中统一处理
            # 在 effect_bonus 中不直接修改这些属性，避免重复应用
            if stat == "production_qty":
                from ..lib.log import debug
                debug(f"Skipping direct modification of production_qty in effect_bonus - will be handled by player-level bonuses")
                i += 2
                continue
                
            # 处理auto_production（自动生产）
            if stat == "auto_production":
                cls._handle_auto_production_bonus(unit, value)
                i += 2
                continue
                
            # 处理auto_cultivate（自动耕种，是auto_production的别名）
            if stat == "auto_cultivate":
                cls._handle_auto_cultivate_bonus(unit, value)
                i += 2
                continue
                
            # 处理manual_production（手动生产）
            if stat == "manual_production":
                cls._handle_manual_production_bonus(unit, value)
                i += 2
                continue
                
            # 处理manual_cultivate（手动耕种，是manual_production的别名）
            if stat == "manual_cultivate":
                cls._handle_manual_cultivate_bonus(unit, value)
                i += 2
                continue
                
            # 处理resource_rewards（单位击杀奖励资源，越大越好）
            if stat == "resource_rewards":
                cls._handle_resource_rewards_bonus(unit, value)
                i += 2
                continue

            # 狩猎尸体食物储量加成（应用到玩家级别）
            if stat == "food_deposit_qty":
                if hasattr(unit, "player") and unit.player:
                    player = unit.player
                    player.food_deposit_qty_bonus = int(
                        getattr(player, "food_deposit_qty_bonus", 0) or 0
                    ) + int(float(value))
                i += 2
                continue
                
            # 处理resource_volume_max（资源容量上限，越大越好）
            if stat == "resource_volume_max":
                cls._handle_resource_volume_max_bonus(unit, value)
                i += 2
                continue

            # D-Phase 2: trade_reward_bonus_pct — scales gold earned per market
            # round-trip for trade carts. Stored per-player so market logic can
            # look it up regardless of which cart is delivering.
            if stat == "trade_reward_bonus_pct":
                try:
                    pct = float(value)
                except (TypeError, ValueError):
                    from ..lib.log import warning
                    warning(
                        "Cannot parse trade_reward_bonus_pct value %r", value
                    )
                    i += 2
                    continue
                player = getattr(unit, "player", None)
                if player is not None:
                    cur = getattr(player, "trade_reward_bonus_pct", 0) or 0
                    if isinstance(cur, (list, tuple)):
                        cur = list(cur)
                    else:
                        cur = [cur]
                    cur.append(pct)
                    player.trade_reward_bonus_pct = cur
                else:
                    setattr(unit, "trade_reward_bonus_pct",
                            (getattr(unit, "trade_reward_bonus_pct", 0) or 0)
                            + pct)
                i += 2
                continue

            # D-Phase 3: AoE2 Bulgarians Mill-tech discount.
            # Format: research_cost_tech_discount <slot> <pct> <flat> <tech>…
            #   slot   = resource index (0=gold,1=wood,2=food,3=stone)
            #   pct    = percent discount, e.g. -50%
            #   flat   = flat reduction, e.g. 0
            #   tech…  = one or more tech type-names this applies to
            # We consume the remaining args (from i+2 onward) directly so
            # split_effect_bonus_args doesn't try to parse them as stats.
            # NB: do NOT name this ``research_cost_discount`` — that field
            # means "per-age global research discount" (e.g. Chinese -5%
            # feudal). This new field is per-tech and per-resource-slot.
            if stat == "research_cost_tech_discount":
                slot_str = str(bonus_args[i + 1])
                pct_str = str(bonus_args[i + 2])
                flat_str = str(bonus_args[i + 3]) if i + 3 < len(bonus_args) else "0"
                tech_names = [str(t) for t in bonus_args[i + 4:]]
                entry = (slot_str, pct_str, flat_str, frozenset(tech_names))
                player = getattr(unit, "player", None)
                if player is not None:
                    if not hasattr(player, "research_cost_tech_discount_entries"):
                        player.research_cost_tech_discount_entries = []
                    entries = player.research_cost_tech_discount_entries
                    # The bonus is delivered once per matching unit of the
                    # player, so the very same entry would be appended many
                    # times.  Duplicates compound multiplicatively in
                    # apply_research_cost_modifiers (75 food -> ~4), so keep
                    # only one copy of each distinct entry.
                    if entry not in entries:
                        entries.append(entry)
                # Consume all remaining args
                i = len(bonus_args)
                continue

            # 处理普通数值属性
            if cls._special_rule_stat(stat):
                i = cls._handle_special_rule_bonus(unit, stat, bonus_args, i)
                continue
            cls._handle_general_attribute_bonus(unit, stat, value)
            i += 2

    # ------------------------------------------------------------------
    # Rules-driven gameplay knobs (5 DLC civs)
    # ------------------------------------------------------------------
    # These branches run BEFORE the generic numeric handler so that values
    # land on the right carrier (player dict, unit list, percent field …)
    # instead of being treated as a plain additive stat.
    _SPECIAL_RULE_STATS = frozenset(
        {
            "reflect_percent",
            "friendly_fire_damage_taken_pct",
            "hp_regen_in_combat_only",
            "melee_upgrade_multiplier",
            "repair_cost_free",
            "food_deposit_no_decay",
        "aura_hp_bonus",
        "aura_hp_radius",
        "death_explosion_damage",
            "death_explosion_radius",
            "rdg_explosion_damage",
            "flame_damage_vs",
            "flame_damage_duration",
            "poison_damage_vs",
            "poison_damage_duration",
            "passive_production_rates",
            "on_build_reward_resource",
            "on_research_grant_unit",
        }
    )

    @staticmethod
    def _special_rule_stat(stat):
        """Return the base keyword of a special stat (``flame_damage_vs`` …)."""
        s = str(stat)
        return s if s in AttributeEffectsMixin._SPECIAL_RULE_STATS else None

    @classmethod
    def _handle_special_rule_bonus(cls, unit, stat, bonus_args, i):
        """Apply one rules-driven knob; return the next arg index."""
        from ..lib.log import warning

        st = str(stat)
        player = getattr(unit, "player", None)
        try:
            if st in ("reflect_percent", "friendly_fire_damage_taken_pct",
                      "hp_regen_in_combat_only", "melee_upgrade_multiplier",
                      "repair_cost_free", "food_deposit_no_decay",
                      "death_explosion_damage", "death_explosion_radius",
                      "rdg_explosion_damage", "flame_damage_duration",
                      "poison_damage_duration"):
                value = bonus_args[i + 1]
                num = cls._to_plain_number(value)
                # Percentage-style and flag fields keep the raw value.
                setattr(unit, st, num)
                if player is not None and st in (
                    "melee_upgrade_multiplier", "food_deposit_no_decay"
                ):
                    setattr(player, st, num)
                return i + 2

            if st == "aura_hp_bonus":
                num = cls._to_plain_number(bonus_args[i + 1])
                setattr(unit, "aura_hp_bonus", num)
                return i + 2

            if st == "aura_hp_radius":
                num = cls._to_plain_number(bonus_args[i + 1])
                setattr(unit, "aura_hp_radius", num)
                return i + 2

            if st in ("flame_damage_vs", "poison_damage_vs"):
                # <stat> <type>… <duration>
                j = i + 1
                types = []
                while j < len(bonus_args) and not cls._is_number_token(bonus_args[j]):
                    types.append(str(bonus_args[j]))
                    j += 1
                if j >= len(bonus_args):
                    return len(bonus_args)
                duration = cls._to_plain_number(bonus_args[j])
                cur = dict(getattr(unit, st, None) or {})
                for t in types:
                    cur[t] = duration
                setattr(unit, st, cur)
                return j + 1

            if st == "passive_production_rates":
                # passive_production_rates <slot> <rate> [<slot> <rate> …]
                rates = list(getattr(unit, "passive_production_rates", None) or ())
                j = i + 1
                while j + 1 < len(bonus_args) and cls._is_number_token(bonus_args[j]):
                    slot = int(float(bonus_args[j]))
                    rate = cls._to_plain_number(bonus_args[j + 1])
                    while len(rates) <= slot:
                        rates.append(0)
                    rates[slot] += rate
                    j += 2
                unit.passive_production_rates = rates
                return j

            if st == "on_build_reward_resource":
                # on_build_reward_resource <resource> <amount> [<resource> <amount> …]
                if player is None:
                    return len(bonus_args)
                table = dict(getattr(player, "on_build_reward_resource", None) or {})
                j = i + 1
                while j + 1 < len(bonus_args) and cls._is_number_token(bonus_args[j + 1]):
                    key = str(bonus_args[j])
                    table[key] = int(table.get(key, 0)) + int(float(bonus_args[j + 1]))
                    j += 2
                player.on_build_reward_resource = table
                return j

            if st == "on_research_grant_unit":
                # on_research_grant_unit <unit> <count> [<tech>…]
                # The optional tech list restricts the grant to those
                # researches (魏：经济科技免费村民).  No list = every tech.
                if player is None:
                    return len(bonus_args)
                name = str(bonus_args[i + 1])
                count = int(float(bonus_args[i + 2])) if i + 2 < len(bonus_args) else 1
                j = i + 3
                techs = []
                while j < len(bonus_args) and not cls._is_number_token(bonus_args[j]):
                    techs.append(str(bonus_args[j]))
                    j += 1
                entries = list(getattr(player, "on_research_grant_unit", None) or ())
                entries.append((name, count, tuple(techs)))
                player.on_research_grant_unit = entries
                return j
        except (TypeError, ValueError, IndexError) as e:
            warning("Error in bonus %s: %s", st, e)
            return i + 2
        return i + 1

    @staticmethod
    def _to_plain_number(value):
        """Rules value → plain int/float (never PRECISION-scaled)."""
        if isinstance(value, (int, float)):
            return value
        s = str(value).strip()
        if s.endswith("%"):
            return float(s.rstrip("%"))
        f = float(s)
        return int(f) if f.is_integer() else f

    @staticmethod
    def _is_number_token(tok):
        t = str(tok)
        if t.endswith("%"):
            t = t[:-1]
        try:
            float(t)
            return True
        except (TypeError, ValueError):
            return False

    @classmethod
    def effect_unit_line_upgrade(cls, unit, start_level, *args):
        """Unlock a unit-line form for training and morph field units.

        rules::

            effect unit_line_upgrade man_at_arms

        Generic: any type name; no engine hardcoding of civ/unit ids.
        """
        from ..world_build_rules import apply_unit_line_upgrade

        if not args:
            return
        target = args[0]
        player = getattr(unit, "player", None)
        if player is None:
            return
        # upgrade_player may invoke this once per matching unit — run morph once.
        flag = f"_line_upgrade_done_{target}"
        if getattr(player, flag, False):
            return
        setattr(player, flag, True)
        apply_unit_line_upgrade(player, target)

    @classmethod
    def _handle_vs_attribute_bonus(cls, unit, stat, target, value):
        """Apply ``effect bonus mdg_vs building 2`` style bonuses."""
        from ..lib.log import warning

        try:
            current = getattr(unit, stat, None)
            if not isinstance(current, dict):
                current = {}
                setattr(unit, stat, current)
            key = str(target)
            try:
                add = int(value) if not isinstance(value, float) else int(value)
            except (TypeError, ValueError):
                add = int(float(value))
            current[key] = int(current.get(key, 0) or 0) + add
        except Exception as e:
            warning(f"Error in bonus {stat} {target}: {str(e)}")

    @classmethod
    def _baseline_can_train_dict(cls, unit):
        """Rules/effective train batch sizes for a building (or empty for non-trainers)."""
        from ..world_build_rules import _base_can_train, _normalize_train_list, _rules_can_train_dict, _unit_type

        raw = getattr(unit, "can_train", None)
        if isinstance(raw, dict):
            return copy.deepcopy(raw)
        if raw:
            return {name: 1 for name in _normalize_train_list(raw)}
        host_cls = _unit_type(unit)
        if host_cls is None:
            return {}
        names = _normalize_train_list(_base_can_train(unit))
        counts = _rules_can_train_dict(host_cls)
        return {name: max(1, int(counts.get(name, 1))) for name in names}

    @classmethod
    def _handle_can_train_bonus(cls, unit, args, i):
        """处理can_train属性加成，并返回新的参数索引

        语法支持（位于 effect bonus 之后）：
        - can_train <unit> <count> [<unit> <count> ...]
        - can_train <unit> ... <count>    # 最后一个数字应用于前面所有单位
        - can_train <count>               # 对所有已可训练单位统一增量

        返回值：新的索引位置，指向下一个属性键（跳过本次已消费的参数）。
        """
        player = unit.player
        baseline = cls._baseline_can_train_dict(unit)
        if player:
            if not hasattr(player, "_unit_can_train"):
                player._unit_can_train = {}
            unit_id = id(unit)
            if unit_id not in player._unit_can_train:
                player._unit_can_train[unit_id] = copy.deepcopy(baseline)
            can_train_dict = player._unit_can_train[unit_id]
        else:
            can_train_dict = copy.deepcopy(baseline)
        
        try:
            # 起始位置：i 指向 'can_train'
            pos = i + 1
            # 没有更多参数则直接返回下一个位置
            if pos >= len(args):
                return pos

            # 构建可识别的属性名集合，用于判定下一个属性的起始
            recognized_attrs = set()
            try:
                recognized_attrs.update(getattr(Rules, 'precision_properties', set()))
                recognized_attrs.update(getattr(Rules, 'int_properties', set()))
                recognized_attrs.update(getattr(Rules, 'string_properties', set()))
                recognized_attrs.update(getattr(Rules, 'int_list_properties', set()))
                recognized_attrs.update(getattr(Rules, 'precision_list_properties', set()))
                recognized_attrs.update(getattr(Rules, 'string_list_properties', set()))
            except Exception:
                # 若无法获取，保持为空，仅依靠数字模式解析
                recognized_attrs = set()

            def is_attr_token(tok: str) -> bool:
                if not isinstance(tok, str):
                    return False
                if tok in recognized_attrs:
                    return True
                if tok.startswith('gather_time_') or tok.startswith('gather_qty_'):
                    return True
                if tok.startswith('transport_'):
                    return True
                if tok.startswith('formation_rank_'):
                    return True
                if tok.endswith('_targets'):
                    return True
                # 特殊键
                if tok in {"can_train", "storage_bonus", "cost", "population_cost", "time_cost", "production_cost",
                           "resource_rewards", "resource_volume_max", "auto_production", "auto_cultivate",
                           "manual_production", "manual_cultivate", "production_time", "production_qty"}:
                    return True
                return False

            # 形式1：can_train <count>
            if str(args[pos]).isdigit():
                count_increment = int(args[pos])
                for unit_type in list(can_train_dict.keys()):
                    current_count = can_train_dict[unit_type]
                    can_train_dict[unit_type] = max(1, current_count + count_increment)
                pos += 1
            else:
                # 形式2/3：解析 <unit> <count> 对，或 <unit>... <count>
                while pos < len(args):
                    tok = args[pos]
                    # 如果命中下一个属性名，则停止
                    if is_attr_token(tok):
                        break

                    # 如果后面紧跟数字，则解析成 pair
                    if pos + 1 < len(args) and str(args[pos + 1]).isdigit():
                        unit_type = str(tok)
                        count_val = int(args[pos + 1])
                        can_train_dict[unit_type] = max(1, count_val)
                        pos += 2
                        continue

                    # 否则，尝试查找后续的统一数量：收集连续的单位直到遇到数字或下一个属性
                    units_batch = []
                    while pos < len(args):
                        look = args[pos]
                        if str(look).isdigit() or is_attr_token(look):
                            break
                        units_batch.append(str(look))
                        pos += 1

                    # 如果接下来是数字，则该数字应用到前面收集的单位
                    if pos < len(args) and str(args[pos]).isdigit():
                        batch_count = int(args[pos])
                        for unit_type in units_batch:
                            can_train_dict[unit_type] = max(1, batch_count)
                        pos += 1
                    else:
                        # 没有数量可用，默认数量设为1，并结束
                        for unit_type in units_batch:
                            can_train_dict[unit_type] = max(1, 1)
                        # 不回退 pos；此时 pos 指向下一个属性或末尾
                        break

            # Persist on player; Building.can_train is a read-only @property.
            if player:
                type_name = getattr(unit, "type_name", None)
                if type_name:
                    # ``setdefault`` returns the *existing* value, so an
                    # attribute that is present but ``None`` would be handed
                    # back as ``None`` and the assignment below would raise
                    # ``TypeError: 'NoneType' object does not support item
                    # assignment``.  Players are created with the attribute
                    # set to ``None``, so the ``None`` case must be handled
                    # explicitly.
                    by_type = player.__dict__.get("_can_train_overrides_by_type")
                    if not isinstance(by_type, dict):
                        by_type = {}
                        player.__dict__["_can_train_overrides_by_type"] = by_type
                    by_type[type_name] = copy.deepcopy(can_train_dict)

            return pos
        except (ValueError, IndexError) as e:
            from ..lib.log import warning
            warning(f"Error in bonus can_train: {str(e)}")
            # 出错时，至少跳过 'can_train' 与其后一个参数，避免死循环
            return min(len(args), i + 2)

    @classmethod
    def _take_list_bonus_values(cls, bonus_args, i):
        """Consume ``stat v1 [v2 …]`` starting at index ``i``.

        Returns ``(values, next_index)``. Used for multi-slot bonuses such as
        ``cost -50% 0`` and ``storage_bonus 0 1``.
        """
        from .effect_bonus_parse import _looks_numeric, is_effect_bonus_stat

        values = [bonus_args[i + 1]]
        j = i + 2
        while (
            j < len(bonus_args)
            and _looks_numeric(bonus_args[j])
            and not is_effect_bonus_stat(bonus_args[j])
        ):
            values.append(bonus_args[j])
            j += 1
        return values, j

    @staticmethod
    def _iter_bonus_value_parts(value):
        """Normalize a bonus value to a list of per-slot tokens."""
        if isinstance(value, (list, tuple)):
            return [str(v) for v in value]
        s = str(value).strip()
        if " " in s:
            return s.split()
        return [s]

    @classmethod
    def _parse_cost_like_bonus_parts(cls, value):
        """Parse cost/production_cost slots; mix of ``-50%`` and ``0`` allowed.

        Returns ``(is_percent_mode, values)``. In percent mode, non-``%`` slots
        contribute ``0.0`` (same as ``cost_effects.py``).
        """
        parts = cls._iter_bonus_value_parts(value)
        if any(p.endswith("%") for p in parts):
            out = []
            for p in parts:
                if p.endswith("%"):
                    out.append(float(p.rstrip("%")) / 100.0)
                else:
                    out.append(0.0)
            return True, out
        out = []
        for p in parts:
            out.append(int(float(p) * PRECISION))
        return False, out

    @classmethod
    def _handle_storage_bonus(cls, unit, value):
        """处理storage_bonus属性"""
        if not hasattr(unit, 'storage_bonus') or not unit.storage_bonus:
            # 如果没有则初始化
            unit.storage_bonus = [0] * MAX_NB_OF_RESOURCE_TYPES
        
        try:
            # 解析参数值（支持 list 或多空格分隔）
            bonus_values = []
            for val in cls._iter_bonus_value_parts(value):
                bonus_values.append(int(float(val)))
            
            # 确保长度不超过资源类型数量
            while len(bonus_values) < MAX_NB_OF_RESOURCE_TYPES:
                bonus_values.append(0)
            
            # 更新storage_bonus
            for j, bonus_value in enumerate(bonus_values):
                if j < len(unit.storage_bonus):
                    unit.storage_bonus[j] += bonus_value
            
            # 如果单位是玩家单位，更新玩家的存储奖励
            if hasattr(unit, 'player') and unit.player:
                unit.player._update_storage_bonus()
        except (ValueError, IndexError) as e:
            from ..lib.log import warning
            warning(f"Error in bonus storage_bonus: {str(e)}")

    @classmethod
    def _handle_cost_bonus(cls, unit, value):
        """处理cost属性加成"""
        try:
            is_percent, cost_values = cls._parse_cost_like_bonus_parts(value)
            
            # 确保长度不超过资源类型数量
            while len(cost_values) < MAX_NB_OF_RESOURCE_TYPES:
                cost_values.append(0)
            
            # 如果单位有cost_bonus属性，添加到现有的加成
            if not hasattr(unit, 'cost_bonus'):
                unit.cost_bonus = [0] * MAX_NB_OF_RESOURCE_TYPES
            if not hasattr(unit, 'cost_percent_bonus'):
                unit.cost_percent_bonus = [0.0] * MAX_NB_OF_RESOURCE_TYPES
            
            # 更新cost_bonus或cost_percent_bonus
            for j, cost_value in enumerate(cost_values):
                if j < len(unit.cost_bonus):
                    if is_percent:
                        unit.cost_percent_bonus[j] += cost_value
                    else:
                        unit.cost_bonus[j] += cost_value
                        
        except (ValueError, IndexError) as e:
            from ..lib.log import warning
            warning(f"Error in bonus cost: {str(e)}")

    @classmethod
    def _handle_population_cost_bonus(cls, unit, value):
        """处理population_cost属性加成"""
        try:
            # 检查是否是百分比表示
            is_percent = False
            if str(value).endswith('%'):
                is_percent = True
                val_str = str(value).rstrip('%')
                population_cost_value = float(val_str) / 100.0
            else:
                # 解析参数值，不需要PRECISION转换
                population_cost_value = int(float(value))
            
            # 如果单位有population_cost_bonus属性，添加到现有的加成
            if not hasattr(unit, 'population_cost_bonus'):
                unit.population_cost_bonus = 0
            if not hasattr(unit, 'population_cost_percent_bonus'):
                unit.population_cost_percent_bonus = 0.0
            
            # 更新population_cost_bonus或population_cost_percent_bonus
            if is_percent:
                unit.population_cost_percent_bonus += population_cost_value
            else:
                unit.population_cost_bonus += population_cost_value
                        
        except (ValueError, IndexError) as e:
            from ..lib.log import warning
            warning(f"Error in bonus population_cost: {str(e)}")

    @classmethod
    def _handle_time_cost_bonus(cls, unit, value):
        """处理time_cost属性加成"""
        try:
            # 检查是否是百分比表示
            is_percent = False
            if str(value).endswith('%'):
                is_percent = True
                val_str = str(value).rstrip('%')
                time_cost_value = float(val_str) / 100.0
            else:
                # 解析参数值，不需要PRECISION转换
                time_cost_value = int(float(value))
            
            # 如果单位有time_cost_bonus属性，添加到现有的加成
            if not hasattr(unit, 'time_cost_bonus'):
                unit.time_cost_bonus = 0
            if not hasattr(unit, 'time_cost_percent_bonus'):
                unit.time_cost_percent_bonus = 0.0
            
            # 更新time_cost_bonus或time_cost_percent_bonus
            if is_percent:
                unit.time_cost_percent_bonus += time_cost_value
            else:
                unit.time_cost_bonus += time_cost_value
                        
        except (ValueError, IndexError) as e:
            from ..lib.log import warning
            warning(f"Error in bonus time_cost: {str(e)}")

    @classmethod
    def _handle_production_cost_bonus(cls, unit, value):
        """处理production_cost属性加成"""
        try:
            is_percent, cost_values = cls._parse_cost_like_bonus_parts(value)
            
            # 确保长度不超过资源类型数量
            while len(cost_values) < MAX_NB_OF_RESOURCE_TYPES:
                cost_values.append(0)
            
            # 如果单位有production_cost_bonus属性，添加到现有的加成
            if not hasattr(unit, 'production_cost_bonus'):
                unit.production_cost_bonus = [0] * MAX_NB_OF_RESOURCE_TYPES
            if not hasattr(unit, 'production_cost_percent_bonus'):
                unit.production_cost_percent_bonus = [0.0] * MAX_NB_OF_RESOURCE_TYPES
            
            # 更新production_cost_bonus或production_cost_percent_bonus
            for j, cost_value in enumerate(cost_values):
                if j < len(unit.production_cost_bonus):
                    if is_percent:
                        unit.production_cost_percent_bonus[j] += cost_value
                    else:
                        unit.production_cost_bonus[j] += cost_value
                        
        except (ValueError, IndexError) as e:
            from ..lib.log import warning
            warning(f"Error in bonus production_cost: {str(e)}")

    @staticmethod
    def _combine_gather_bonus_value(old, new):
        """Stack gather bonuses for ints (add). Percents overwrite.

        Percent gather techs are applied once per villager with ``can_use_tech``;
        multiplying would N-stack incorrectly. Each tech should set the *cumulative*
        percent (e.g. second wood upgrade writes ``-31%``, not another ``-17%``).
        """
        if old is None:
            return new
        old_pct = isinstance(old, str) and str(old).endswith("%")
        new_pct = isinstance(new, str) and str(new).endswith("%")
        if old_pct or new_pct:
            return new
        return int(float(old)) + int(float(new))

    @classmethod
    def _handle_gather_time_bonus(cls, unit, stat, value, phase=False):
        """处理gather_time属性加成（应用到玩家级别）"""
        from ..lib.log import debug
        debug(f"Processing {stat} with value: {value}")
        if hasattr(unit, "player") and unit.player:
            player = unit.player
            # 初始化玩家的 gather_time_bonus（如果还没有）
            if not hasattr(player, 'gather_time_bonus'):
                player.gather_time_bonus = {}
            # 文明时代加成存到独立的 dict，避免与科技加成互相覆盖
            # （两者可能用同一个键，如采矿场科技与罗马的全资源加成都是 resource1）。
            if phase:
                if not hasattr(player, 'phase_gather_time_bonus'):
                    player.phase_gather_time_bonus = {}
                store = player.phase_gather_time_bonus
            else:
                store = player.gather_time_bonus
            
            # 检查是否是特定资源的属性（如 gather_time_wood）
            if stat.startswith("gather_time_") and stat != "gather_time":
                resource_identifier = stat.replace("gather_time_", "")
                
                # 检查是否是百分比格式
                if str(value).endswith('%'):
                    # 百分比格式，直接存储为字符串
                    value_to_store = str(value)
                else:
                    # 普通数值格式
                    value_to_store = int(float(value))
                
                old = store.get(resource_identifier)
                store[resource_identifier] = cls._combine_gather_bonus_value(
                    old, value_to_store
                )
                
                from ..lib.log import debug
                debug(f"Applied gather_time bonus {value_to_store} to {resource_identifier} for player {player.number}")
            else:
                # 处理通用的 gather_time 属性
                # 解析参数：可能是 "value" 或 "resource_type value" 或 "resource_type1 value1 resource_type2 value2"
                args_str = str(value)
                args_parts = args_str.split()
                
                if len(args_parts) == 1:
                    # 格式: effect bonus gather_time value
                    # 适用于只能采集一种资源的工人或对所有资源类型应用相同值
                    try:
                        # 检查是否是百分比格式
                        if str(args_parts[0]).endswith('%'):
                            # 百分比格式，直接存储为字符串
                            value_to_store = str(args_parts[0])
                        else:
                            # 普通数值格式
                            value_to_store = int(float(args_parts[0]))
                        
                        gather_perms = (
                            (getattr(unit, "can_gather_deposit", None) or [])
                            + (getattr(unit, "can_gather_building", None) or [])
                        )
                        if len(gather_perms) == 1:
                            gather_identifier = gather_perms[0]
                            old = store.get(gather_identifier)
                            store[gather_identifier] = (
                                cls._combine_gather_bonus_value(old, value_to_store)
                            )
                            
                            from ..lib.log import debug
                            debug(f"Applied gather_time bonus {value_to_store} to {gather_identifier} for player {player.number}")
                        else:
                            # 对所有可采集类型设置相同的时间增量
                            old = store.get("all")
                            store["all"] = cls._combine_gather_bonus_value(
                                old, value_to_store
                            )
                            
                            from ..lib.log import debug
                            debug(f"Applied gather_time bonus {value_to_store} to all for player {player.number}")
                    except (ValueError, IndexError):
                        pass
                else:
                    # 格式: effect bonus gather_time "resource_type value [resource_type2 value2 ...]"
                    # 或: effect bonus gather_time "all value"
                    j = 0
                    while j < len(args_parts) - 1:
                        resource_identifier = args_parts[j]
                        resource_value = args_parts[j + 1]
                        
                        try:
                            # 检查是否是百分比格式
                            if str(resource_value).endswith('%'):
                                # 百分比格式，直接存储为字符串
                                value_to_store = str(resource_value)
                            else:
                                # 普通数值格式
                                value_to_store = int(float(resource_value))
                            
                            # 直接使用resource_identifier应用到玩家级别
                            old = store.get(resource_identifier)
                            store[resource_identifier] = (
                                cls._combine_gather_bonus_value(old, value_to_store)
                            )
                            
                            from ..lib.log import debug
                            debug(f"Applied gather_time bonus {value_to_store} to {resource_identifier} for player {player.number}")
                            
                        except (ValueError, AttributeError):
                            pass
                            
                        j += 2

    @classmethod
    def _handle_gather_qty_bonus(cls, unit, stat, value, phase=False):
        """处理gather_qty属性加成（应用到玩家级别）"""
        from ..lib.log import debug
        debug(f"Processing {stat} with value: {value}")
        if hasattr(unit, "player") and unit.player:
            player = unit.player
            # 初始化玩家的 gather_qty_bonus（如果还没有）
            if not hasattr(player, 'gather_qty_bonus'):
                player.gather_qty_bonus = {}
            # 文明时代加成存到独立的 dict，避免与科技加成互相覆盖。
            if phase:
                if not hasattr(player, 'phase_gather_qty_bonus'):
                    player.phase_gather_qty_bonus = {}
                store = player.phase_gather_qty_bonus
            else:
                store = player.gather_qty_bonus
            
            # 检查是否是特定资源的属性（如 gather_qty_wood）
            if stat.startswith("gather_qty_") and stat != "gather_qty":
                resource_identifier = stat.replace("gather_qty_", "")
                
                # 检查是否是百分比格式
                if str(value).endswith('%'):
                    # 百分比格式，直接存储为字符串
                    value_to_store = str(value)
                else:
                    # 普通数值格式
                    value_to_store = int(float(value))
                
                old = store.get(resource_identifier)
                store[resource_identifier] = cls._combine_gather_bonus_value(
                    old, value_to_store
                )
                
                from ..lib.log import debug
                debug(f"Applied gather_qty bonus {value_to_store} to {resource_identifier} for player {player.number}")
            else:
                # 处理通用的 gather_qty 属性
                # 解析参数：可能是 "value" 或 "resource_type value" 或 "resource_type1 value1 resource_type2 value2"
                args_str = str(value)
                args_parts = args_str.split()
                
                if len(args_parts) == 1:
                    # 格式: effect bonus gather_qty value
                    # 适用于只能采集一种资源的工人或对所有资源类型应用相同值
                    try:
                        # 检查是否是百分比格式
                        if str(args_parts[0]).endswith('%'):
                            # 百分比格式，直接存储为字符串
                            value_to_store = str(args_parts[0])
                        else:
                            # 普通数值格式
                            value_to_store = int(float(args_parts[0]))
                        
                        gather_perms = (
                            (getattr(unit, "can_gather_deposit", None) or [])
                            + (getattr(unit, "can_gather_building", None) or [])
                        )
                        if len(gather_perms) == 1:
                            gather_identifier = gather_perms[0]
                            old = store.get(gather_identifier)
                            store[gather_identifier] = (
                                cls._combine_gather_bonus_value(old, value_to_store)
                            )
                            
                            from ..lib.log import debug
                            debug(f"Applied gather_qty bonus {value_to_store} to {gather_identifier} for player {player.number}")
                        else:
                            # 对所有可采集类型设置相同的数量增量
                            old = store.get("all")
                            store["all"] = cls._combine_gather_bonus_value(
                                old, value_to_store
                            )
                            
                            from ..lib.log import debug
                            debug(f"Applied gather_qty bonus {value_to_store} to all for player {player.number}")
                    except (ValueError, IndexError):
                        pass
                else:
                    # 格式: effect bonus gather_qty "resource_type value [resource_type2 value2 ...]"
                    # 或: effect bonus gather_qty "all value"
                    j = 0
                    while j < len(args_parts) - 1:
                        resource_identifier = args_parts[j]
                        resource_value = args_parts[j + 1]
                        
                        try:
                            # 检查是否是百分比格式
                            if str(resource_value).endswith('%'):
                                # 百分比格式，直接存储为字符串
                                value_to_store = str(resource_value)
                            else:
                                # 普通数值格式
                                value_to_store = int(float(resource_value))
                            
                            # 直接使用resource_identifier应用到玩家级别
                            old = store.get(resource_identifier)
                            store[resource_identifier] = (
                                cls._combine_gather_bonus_value(old, value_to_store)
                            )
                            
                            from ..lib.log import debug
                            debug(f"Applied gather_qty bonus {value_to_store} to {resource_identifier} for player {player.number}")
                            
                        except (ValueError, AttributeError):
                            pass
                            
                        j += 2

    @classmethod
    def _handle_auto_production_bonus(cls, unit, value):
        """处理auto_production属性加成"""
        try:
            # 转换value为整数
            enabled = int(float(value)) > 0
            
            # 设置auto_production属性
            unit.auto_production = enabled
            
            # 记录级别信息
            if not hasattr(unit, 'auto_production_level'):
                unit.auto_production_level = 1
        except (ValueError, TypeError) as e:
            from ..lib.log import warning
            warning(f"Error in bonus auto_production: {str(e)}")

    @classmethod
    def _handle_auto_cultivate_bonus(cls, unit, value):
        """处理auto_cultivate属性加成"""
        try:
            # 转换value为整数
            enabled = int(float(value)) > 0
            
            # 同时设置auto_cultivate和auto_production属性
            unit.auto_cultivate = enabled
            unit.auto_production = enabled  # 同时设置auto_production以保持兼容性
            
            # 记录升级信息
            if not hasattr(unit, 'auto_cultivate_level'):
                unit.auto_cultivate_level = 1
        except (ValueError, TypeError) as e:
            from ..lib.log import warning
            warning(f"Error in effect_auto_cultivate: {str(e)}")

    @classmethod
    def _handle_manual_production_bonus(cls, unit, value):
        """处理manual_production属性加成"""
        try:
            # 转换value为整数
            enabled = int(float(value)) > 0
            
            # 设置manual_production属性
            unit.manual_production = enabled
            
            # 记录级别信息
            if not hasattr(unit, 'manual_production_level'):
                unit.manual_production_level = 1
        except (ValueError, TypeError) as e:
            from ..lib.log import warning
            warning(f"Error in bonus manual_production: {str(e)}")

    @classmethod
    def _handle_manual_cultivate_bonus(cls, unit, value):
        """处理manual_cultivate属性加成"""
        try:
            # 转换value为整数
            enabled = int(float(value)) > 0
            
            # 同时设置manual_cultivate和manual_production属性
            unit.manual_cultivate = enabled
            unit.manual_production = enabled  # 同时设置manual_production以保持兼容性
            
            # 记录升级信息
            if not hasattr(unit, 'manual_cultivate_level'):
                unit.manual_cultivate_level = 1
        except (ValueError, TypeError) as e:
            from ..lib.log import warning
            warning(f"Error in effect_manual_cultivate: {str(e)}")

    @classmethod
    def _handle_resource_rewards_bonus(cls, unit, value):
        """处理resource_rewards属性加成"""
        if hasattr(unit, "resource_rewards"):
            try:
                # 将参数拆分为资源量
                resource_values = value.split()
                if len(resource_values) > 0:
                    # 获取当前奖励值
                    current_rewards = getattr(unit, "resource_rewards", [0, 0])
                    # 确保current_rewards是列表
                    if not isinstance(current_rewards, list):
                        current_rewards = [current_rewards, 0]
                    # 更新每种资源的奖励
                    for j, resource_value in enumerate(resource_values):
                        if j < len(current_rewards):
                            current_rewards[j] += int(float(resource_value))
                    # 设置回单位
                    unit.resource_rewards = current_rewards
            except (ValueError, AttributeError):
                pass

    @classmethod
    def _handle_resource_volume_max_bonus(cls, unit, value):
        """处理resource_volume_max属性加成"""
        if hasattr(unit, "resource_volume_max"):
            try:
                # 检查是否是百分比表示
                is_percent = False
                if str(value).endswith('%'):
                    is_percent = True
                    val_str = str(value).rstrip('%')
                    percent_value = float(val_str) / 100.0
                    
                    # 根据resource_volume_max的类型处理
                    if isinstance(unit.resource_volume_max, list):
                        # 多种资源类型的情况
                        for j in range(len(unit.resource_volume_max)):
                            # 按百分比增加容量
                            bonus_value = int(unit.resource_volume_max[j] * percent_value)
                            unit.resource_volume_max[j] += bonus_value
                    else:
                        # 单一资源类型
                        bonus_value = int(unit.resource_volume_max * percent_value)
                        unit.resource_volume_max += bonus_value
                else:
                    # 非百分比值
                    # 将参数值拆分（如果有多个值）
                    if ' ' in str(value):
                        values = [int(float(v)) for v in str(value).split()]
                        # 如果是list类型的resource_volume_max
                        if isinstance(unit.resource_volume_max, list):
                            for j, val in enumerate(values):
                                if j < len(unit.resource_volume_max):
                                    unit.resource_volume_max[j] += val
                        else:
                            # 单一值，使用第一个
                            unit.resource_volume_max += values[0]
                    else:
                        # 单一值
                        bonus_value = int(float(value))
                        if isinstance(unit.resource_volume_max, list):
                            # 对所有资源类型应用相同的增量
                            for j in range(len(unit.resource_volume_max)):
                                unit.resource_volume_max[j] += bonus_value
                        else:
                            # 单一资源类型
                            unit.resource_volume_max += bonus_value
                
                # 如果单位有qty_max属性，更新它以保持一致
                if hasattr(unit, 'qty_max'):
                    if isinstance(unit.resource_volume_max, list) and isinstance(unit.qty_max, list):
                        for j in range(min(len(unit.qty_max), len(unit.resource_volume_max))):
                            unit.qty_max[j] = unit.resource_volume_max[j]
                    elif isinstance(unit.resource_volume_max, list):
                        unit.qty_max = unit.resource_volume_max[0]
                    else:
                        unit.qty_max = unit.resource_volume_max
                        
                    # 通知资源量更新
                    if hasattr(unit, 'notify'):
                        unit.notify(f"qty_max_update,{unit.qty_max}")
            except (ValueError, IndexError) as e:
                from ..lib.log import warning
                warning(f"Error in bonus resource_volume_max: {str(e)}")

    @classmethod
    def _handle_general_attribute_bonus(cls, unit, stat, value):
        """处理普通数值属性加成

        ``hp`` vs ``hp_max`` (effect bonus):
        - ``hp_max``: only raises maximum HP (current HP unchanged).
        - ``hp``: raises current HP *and* ``hp_max`` by the same amount
          (flat delta, or the absolute growth from a percent of ``hp_max``).
        """
        from ..lib.log import debug, warning
        debug(f"Processing general attribute '{stat}' with value: {value}")
        
        # 检查是否是采集相关属性，如果是则不在这里处理
        if stat in ('gather_time', 'gather_qty') or stat.startswith('gather_time_') or stat.startswith('gather_qty_'):
            warning(f"Gather-related attribute '{stat}' should be handled specially, skipping general processing")
            return

        if stat == "hp":
            cls._handle_hp_bonus(unit, value)
            return

        if stat == "shield_max":
            cls._handle_shield_max_bonus(unit, value)
            return

        current = getattr(unit, stat, 0)
        try:
            # Percent: multiply current numeric value (never store "10%" on combat stats).
            if isinstance(value, str) and value.endswith('%'):
                try:
                    percent = float(str(value).rstrip('%')) / 100.0
                except (TypeError, ValueError):
                    warning(f"Cannot parse percent '{value}' for attribute '{stat}' - skipping")
                    return
                try:
                    if isinstance(current, str) and str(current).endswith('%'):
                        warning(
                            f"Attribute '{stat}' already holds percent '{current}' "
                            f"on {getattr(unit, 'type_name', unit)}; skipping '{value}'"
                        )
                        return
                    current_num = float(current or 0)
                except (TypeError, ValueError):
                    warning(
                        f"Cannot apply percent '{value}' to non-numeric '{stat}'="
                        f"{current!r} on {getattr(unit, 'type_name', unit)}"
                    )
                    return
                new_value = current_num * (1.0 + percent)
                if stat in cls.integer_stats:
                    new_value = int(new_value)
                setattr(unit, stat, new_value)
                # hp_max percent: max only (no current HP change).
                return
            if stat in cls.integer_stats:  # 必须使用整数的属性
                setattr(unit, stat, current + int(float(value)))
            else:
                value_float = float(value)
                setattr(unit, stat, current + value_float)
        except ValueError:
            try:
                setattr(unit, stat, current + int(value))
            except ValueError:
                warning(f"Cannot convert value '{value}' for attribute '{stat}' - skipping")

    @classmethod
    def _handle_hp_bonus(cls, unit, value):
        """``effect bonus hp …``: grow ``hp_max`` and current ``hp`` together."""
        from ..lib.log import warning

        try:
            old_max = float(getattr(unit, "hp_max", 0) or 0)
            old_hp = float(getattr(unit, "hp", 0) or 0)
        except (TypeError, ValueError):
            warning(
                f"Cannot apply hp bonus to non-numeric hp/hp_max on "
                f"{getattr(unit, 'type_name', unit)}"
            )
            return

        as_int = "hp" in cls.integer_stats or "hp_max" in cls.integer_stats

        if isinstance(value, str) and value.endswith("%"):
            try:
                percent = float(str(value).rstrip("%")) / 100.0
            except (TypeError, ValueError):
                warning(f"Cannot parse percent '{value}' for hp - skipping")
                return
            if old_max <= 0:
                return
            delta = old_max * percent
        else:
            try:
                delta = float(value)
            except (TypeError, ValueError):
                warning(f"Cannot convert value '{value}' for hp - skipping")
                return

        if as_int:
            delta = int(delta)
            new_max = int(old_max + delta)
            new_hp = int(old_hp + delta)
        else:
            new_max = old_max + delta
            new_hp = old_hp + delta
        if new_hp > new_max:
            new_hp = new_max
        unit.hp_max = new_max
        unit.hp = new_hp

    @classmethod
    def _handle_shield_max_bonus(cls, unit, value):
        """``effect bonus shield_max N``: grow the shield pool with it.

        The shield pool grows by the same amount as its maximum so an
        upgrade that adds shield capacity also grants that much extra
        shield right away (StarCraft plasma shield upgrades).
        """
        from ..lib.log import warning

        try:
            old_max = float(getattr(unit, "shield_max", 0) or 0)
            old_shield = float(getattr(unit, "shield", 0) or 0)
        except (TypeError, ValueError):
            warning(
                "Cannot apply shield_max bonus to non-numeric shield on "
                f"{getattr(unit, 'type_name', unit)}"
            )
            return

        if isinstance(value, str) and value.endswith("%"):
            try:
                percent = float(str(value).rstrip("%")) / 100.0
            except (TypeError, ValueError):
                warning(f"Cannot parse percent '{value}' for shield_max - skipping")
                return
            if old_max <= 0:
                return
            delta = old_max * percent
        else:
            try:
                delta = float(value)
            except (TypeError, ValueError):
                warning(f"Cannot convert value '{value}' for shield_max - skipping")
                return

        new_max = int(old_max + delta)
        new_shield = int(old_shield + delta)
        if new_shield > new_max:
            new_shield = new_max
        unit.shield_max = new_max
        unit.shield = new_shield

    @classmethod
    def effect_apply_bonus(cls, unit, start_level, *stats):
        """应用多个属性的bonus值
        格式: effect apply_bonus stat1 stat2 stat3 ...
        支持多级升级的bonus值，例如：
        sight_range_bonus 1 1 1  # 三级升级各加1
        rdg_bonus 1 2 6         # 三级升级分别加1,2,6
        """
        # 记录已经处理过的属性
        processed_stats = set()
        
        for stat in stats:
            # 处理目标类型
            if stat.endswith("_targets"):
                targets_bonus = f"{stat}_bonus"
                if hasattr(unit, targets_bonus):
                    targets = getattr(unit, targets_bonus)
                    if isinstance(targets, (list, tuple)):
                        current_targets = getattr(unit, stat, [])
                        for target in targets:
                            if target not in current_targets:
                                current_targets.append(target)
                        setattr(unit, stat, current_targets)
                processed_stats.add(stat)
                continue
                
            # 处理继承关系和资源消耗
            if stat in ("is_a", "cost", "time_cost", "food_cost"):
                bonus_stat = f"{stat}_bonus"
                if hasattr(unit, bonus_stat):
                    bonus_value = getattr(unit, bonus_stat)
                    if stat in ("cost", "time_cost", "food_cost"):
                        # 将成本加成应用到玩家而不是单位
                        cls._apply_cost_bonus_to_player(unit, stat, bonus_value)
                processed_stats.add(stat)
                continue
            
            # 统一处理所有数值属性，包括伤害属性(mdg, rdg)和其他属性
            if stat not in processed_stats:
                cls._apply_attribute_bonus(unit, stat, start_level)
                # 记录已处理的属性
                processed_stats.add(stat)

    @classmethod
    def _apply_cost_bonus_to_player(cls, unit, stat, bonus_value):
        """将成本加成应用到玩家"""
        try:
            if hasattr(unit, 'player') and unit.player:
                player = unit.player
                
                # 根据不同类型的成本初始化不同的属性
                if stat == "cost":
                    # 初始化玩家的成本加成列表（如果还没有）
                    if not hasattr(player, 'cost_bonus'):
                        player.cost_bonus = [0] * MAX_NB_OF_RESOURCE_TYPES
                    bonus_attr = 'cost_bonus'
                    percent_attr = 'cost_percent_bonus'
                elif stat == "time_cost":
                    # 初始化玩家的时间成本加成（如果还没有）
                    if not hasattr(player, 'time_cost_bonus'):
                        player.time_cost_bonus = 0
                    if not hasattr(player, 'time_cost_percent_bonus'):
                        player.time_cost_percent_bonus = 0.0
                    bonus_attr = 'time_cost_bonus'
                    percent_attr = 'time_cost_percent_bonus'
                elif stat == "food_cost":
                    # 初始化玩家的食物成本加成（如果还没有）
                    if not hasattr(player, 'food_cost_bonus'):
                        player.food_cost_bonus = 0
                    if not hasattr(player, 'food_cost_percent_bonus'):
                        player.food_cost_percent_bonus = 0.0
                    bonus_attr = 'food_cost_bonus'
                    percent_attr = 'food_cost_percent_bonus'
                
                # 初始化已应用的成本加成追踪（防止重复应用）
                if not hasattr(player, '_applied_cost_bonuses'):
                    player._applied_cost_bonuses = set()
                
                # 创建一个唯一的标识符，用于跟踪这个特定的加成
                unit_type = getattr(unit, 'type_name', str(type(unit).__name__))
                bonus_id = f"{unit_type}_{stat}_{str(bonus_value)}"
                
                # 检查是否已经应用过这个加成
                if bonus_id not in player._applied_cost_bonuses:
                    # 应用成本加成到玩家
                    if isinstance(bonus_value, (list, tuple)):
                        # 处理列表形式的加成值
                        if stat == "cost":
                            for i, bonus in enumerate(bonus_value):
                                if i < len(player.cost_bonus):
                                    # 处理百分比格式和普通数值
                                    if isinstance(bonus, str) and bonus.endswith('%'):
                                        # 百分比格式，需要特殊处理
                                        # 初始化百分比加成（如果还没有）
                                        if not hasattr(player, 'cost_percent_bonus'):
                                            player.cost_percent_bonus = [0.0] * MAX_NB_OF_RESOURCE_TYPES
                                        
                                        bonus_str = bonus.rstrip('%')
                                        bonus_val = float(bonus_str) / 100.0
                                        if i < len(player.cost_percent_bonus):
                                            player.cost_percent_bonus[i] += bonus_val
                                    else:
                                        # 普通数值格式
                                        bonus_val = int(float(bonus) * PRECISION) if isinstance(bonus, str) else int(bonus * PRECISION)
                                        player.cost_bonus[i] += bonus_val
                        else:
                            # time_cost和food_cost不支持列表形式，只取第一个值
                            bonus = bonus_value[0]
                            if isinstance(bonus, str) and bonus.endswith('%'):
                                # 百分比格式
                                bonus_str = bonus.rstrip('%')
                                bonus_val = float(bonus_str) / 100.0
                                current_val = getattr(player, percent_attr, 0.0)
                                setattr(player, percent_attr, current_val + bonus_val)
                            else:
                                # 普通数值格式
                                bonus_val = int(float(bonus)) if isinstance(bonus, str) else int(bonus)
                                current_val = getattr(player, bonus_attr, 0)
                                setattr(player, bonus_attr, current_val + bonus_val)
                    else:
                        # 单个数值的情况
                        if isinstance(bonus_value, str) and bonus_value.endswith('%'):
                            # 百分比格式
                            if stat == "cost":
                                if not hasattr(player, 'cost_percent_bonus'):
                                    player.cost_percent_bonus = [0.0] * MAX_NB_OF_RESOURCE_TYPES
                                
                                bonus_str = bonus_value.rstrip('%')
                                bonus_val = float(bonus_str) / 100.0
                                if len(player.cost_percent_bonus) > 0:
                                    player.cost_percent_bonus[0] += bonus_val
                            else:
                                # time_cost或food_cost的百分比格式
                                bonus_str = bonus_value.rstrip('%')
                                bonus_val = float(bonus_str) / 100.0
                                current_val = getattr(player, percent_attr, 0.0)
                                setattr(player, percent_attr, current_val + bonus_val)
                        else:
                            # 普通数值格式
                            if stat == "cost":
                                bonus_val = int(float(bonus_value) * PRECISION) if isinstance(bonus_value, str) else int(bonus_value * PRECISION)
                                if len(player.cost_bonus) > 0:
                                    player.cost_bonus[0] += bonus_val
                            else:
                                # time_cost或food_cost的普通数值格式
                                bonus_val = int(float(bonus_value)) if isinstance(bonus_value, str) else int(bonus_value)
                                current_val = getattr(player, bonus_attr, 0)
                                setattr(player, bonus_attr, current_val + bonus_val)
                    
                    # 记录已应用的加成
                    player._applied_cost_bonuses.add(bonus_id)
                    
                    from ..lib.log import debug
                    debug(f"Applied {stat} bonus {bonus_value} to player {player.number}")
                else:
                    from ..lib.log import debug
                    debug(f"{stat} bonus {bonus_id} already applied to player {player.number}, skipping")
            else:
                from ..lib.log import warning
                warning(f"Cannot apply {stat} bonus to {unit}: no player reference")
        except (ValueError, TypeError) as e:
            from ..lib.log import warning
            warning(f"Error processing {stat} bonus for {unit}: {str(e)}")

    @classmethod
    def _apply_attribute_bonus(cls, unit, stat, start_level):
        """应用属性bonus"""
        bonus_stat = f"{stat}_bonus"
        level_stat = f"{stat}_level"
        
        if hasattr(unit, bonus_stat):
            bonus_values = getattr(unit, bonus_stat)
            base_value = getattr(unit, stat, 0)
            
            # 获取或初始化当前级别属性
            if not hasattr(unit, level_stat):
                setattr(unit, level_stat, 0)
            current_level = getattr(unit, level_stat)
            
            # 确保我们只应用当前级别的效果，避免重复应用
            if current_level <= start_level:
                # 如果是多级升级的bonus（列表类型）
                if isinstance(bonus_values, (list, tuple)):
                    # 确保start_level在有效范围内
                    if 0 <= start_level < len(bonus_values):
                        bonus_value = bonus_values[start_level]
                        try:
                            # 处理类型转换
                            base_val = int(float(base_value)) if isinstance(base_value, str) else base_value
                            bonus_val = int(float(bonus_value)) if isinstance(bonus_value, str) else bonus_value
                            new_value = base_val + bonus_val
                            setattr(unit, stat, new_value)
                            # 更新等级属性
                            setattr(unit, level_stat, start_level + 1)
                        except (ValueError, TypeError) as e:
                            from ..lib.log import warning
                            warning(f"Error processing multi-level bonus for {unit}.{stat}: {str(e)}")
                else:
                    # 单级bonus，确保只应用一次
                    if current_level == 0 and start_level == 0:
                        try:
                            # 处理类型转换
                            base_val = int(float(base_value)) if isinstance(base_value, str) else base_value
                            bonus_val = int(float(bonus_values)) if isinstance(bonus_values, str) else bonus_values
                            new_value = base_val + bonus_val
                            setattr(unit, stat, new_value)
                            # 更新等级属性
                            setattr(unit, level_stat, 1)
                        except (ValueError, TypeError) as e:
                            from ..lib.log import warning
                            warning(f"Error processing single-level bonus for {unit}.{stat}: {str(e)}")

    @classmethod
    def _resolve_gather_resource_type(cls, unit, identifier):
        """解析采集资源类型标识符
        
        Args:
            unit: 工人单位对象
            identifier: 可能是resource_type或deposit名称
            
        Returns:
            str: 实际的resource_type，如果无法解析则返回原值
        """
        if not identifier:
            return identifier
            
        # 如果已经是resource开头，直接返回
        if identifier.startswith("resource"):
            return identifier
            
        # 尝试从deposit映射中获取resource_type
        try:
            from ..worldunit import Worker
            deposit_mapping = Worker._get_deposit_resource_type_mapping()
            if identifier in deposit_mapping:
                return deposit_mapping[identifier]
        except Exception:
            pass
            
        # 如果无法解析，返回原值
        return identifier