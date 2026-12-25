from ..worldaction import Action, AttackAction, MoveAction, MoveXYAction
import math
from ..lib.nofloat import (
    PRECISION,
    int_angle,
    int_cos_1000,
    int_distance,
    int_sin_1000,
    square_of_distance,
    to_int,
)
from ..lib.log import warning, debug
import re
from ..definitions import MAX_NB_OF_RESOURCE_TYPES, VIRTUAL_TIME_INTERVAL, rules
from ..worldentity import Entity
from ..worldbuff import unit_buff_list
class CreatureAttributes(Entity):

    def _speed_with_formation_cap(self, speed):
        """keep_pace writes ``_formation_speed_cap``; walking reads actual_speed.

        ``class formation`` ``speed`` is added after the cap so a slow circle
        stays together, just slower (or a fast wedge stays together, faster).
        """
        try:
            speed = int(speed or 0)
        except (TypeError, ValueError):
            return speed
        # Round 6: Entity declares _formation_speed_cap = 0 as a class default.
        cap = int(self._formation_speed_cap or 0)
        if cap > 0 and speed > cap:
            speed = max(cap, int(getattr(self, "VERY_SLOW", 1) or 1))
        # Round 7: Entity declares _formation_combat_spec = None as a class
        # default, so a plain read replaces the getattr-with-default lookup.
        try:
            spec = self._formation_combat_spec
        except AttributeError:
            spec = None
        extra = spec.get("speed", 0) if spec else 0
        if extra:
            from ..world_formation import _bonus_delta, formation_ranks_formed

            if formation_ranks_formed(self):
                speed += _bonus_delta(speed, extra)
                if speed > 0:
                    speed = max(speed, int(getattr(self, "VERY_SLOW", 1) or 1))
                else:
                    speed = 0
        return speed

    @property
    def actual_speed(self):
        # Rule-driven speed debuffs (Slow / Time Warp / Fungal / Temporal):
        # multiplicative, recomputed from the live base speed so a slow
        # applied before/after a speed upgrade stays correct.
        return self._speed_with_formation_cap(
            self._apply_speed_debuffs(self._actual_speed)
        )

    @actual_speed.setter
    def actual_speed(self, val):
        self._actual_speed = val

    def _apply_speed_debuffs(self, speed):
        try:
            # Single pass over the buff list: the old code walked it three
            # times (rooted / stop_actions / slow-percent) on every call,
            # and this runs per unit per tick via ``actual_speed``.
            pct = 0
            for b in unit_buff_list(self):
                if getattr(b, "rooted", 0) or getattr(b, "stop_actions", 0):
                    return 0
                pct += int(getattr(b, "speed_slow_percent", 0) or 0)
            if pct and int(speed) > 0:
                return max(0, int(speed) * max(0, 100 + pct) // 100)
        except Exception:
            pass
        return int(speed)

    @property
    def current_speed(self) -> int:
        """只读，始终根据状态动态返回"当前真实移动速度"""
        if isinstance(self.action, AttackAction) and self.action.target:
            return self._speed_with_formation_cap(
                self._apply_speed_debuffs(self._get_speed_vs(self.action.target))
            )
        return self._speed_with_formation_cap(
            self._apply_speed_debuffs(self._actual_speed)
        )

    @property
    def is_melee(self) -> bool:
        """
        若我们认定 "近战" 表示: 具有mdg_range>0 并且没有rdg_range(或rdg_range=0)
        """
        return (self.mdg_range > 0) and (self.rdg_range <= 0)

    @property
    def upgrades(self):
        """The techs this unit enjoys and the player has researched.

        Two sources:

        * the classic one — the tech is listed in the unit's ``can_use`` /
          ``can_use_tech``;
        * the *target-as-authorisation* one — the tech carries a filtered
          ``effect bonus`` row whose ``effect_bonus_targets`` list names
          this unit's type (e.g. the AoE2 马轭 / 重犁 / 轮作 name ``farm``).
          Such a row's target list is the sole definition of its reach, so
          the tech applies to the unit even though the unit does not repeat
          it in ``can_use_tech``.  Those techs must be listed too, otherwise
          the status readout (the ``v`` key) would not mention them.
        """
        player = getattr(self, "player", None)
        can_use = self.can_use
        can_use_tech = self.can_use_tech if hasattr(self, "can_use_tech") else ()
        if player is None:
            # Historical contract: the old code read ``self.player.upgrades``,
            # which raises AttributeError for an ownerless unit — so
            # ``hasattr(u, "upgrades")`` was False for it.  The read only
            # happened once there was something to compare against, so an
            # ownerless unit with no ``can_use`` / ``can_use_tech`` simply
            # returned an empty list.
            if can_use or can_use_tech:
                raise AttributeError("upgrades")
            return []
        researched = player.upgrades
        result = [u for u in can_use if u in researched]
        # 添加can_use_tech中的科技
        result.extend([u for u in can_use_tech if u in researched])
        # effect_bonus_targets 指向本单位类型的科技（研究后即对本单位生效）
        for u in self._target_authorized_upgrades(researched):
            if u not in result:
                result.append(u)
        return result

    def _target_authorized_upgrades(self, researched):
        """The researched techs whose ``effect_bonus_targets`` name this unit.

        Returns an empty list when the rules cannot be consulted; the
        classic ``can_use`` / ``can_use_tech`` path stays authoritative.
        """
        if not researched:
            return []
        try:
            from ..worldupgrade.effect_bonus_parse import researched_techs_for_unit
        except Exception:
            return []
        try:
            return researched_techs_for_unit(self, researched)
        except Exception:
            return []

    @property
    def height(self):
        # D-Phase 2: place / bonus_height / place.height 都是 Entity / _Space
        # 的 class-level defaults. Square and Inside both define high_ground_at.
        if self.airground_type == "air":
            return 2
        place = self.place
        if place is None:
            return self.bonus_height
        return (
            (1 if place.high_ground_at(self.x, self.y) else 0) + self.bonus_height
        )
    # Round 4: class-level cache 默认值, 消除 hasattr 检查
    # menace 是单位 @property, 每帧调几百万次, 原版每 call 2 hasattr + 3 getattr
    _cached_menace = 0
    _menace_cache_timestamp = -1_000_000
    # Relative threat weight (1.0). Effective threat = auto_damage * menace_mult.
    # Prefer this over absolute ``menace`` so upgrades still change priority.
    menace_mult = PRECISION

    def _menace_rule_param(self, name, default):
        """Read optional parameters.<name> (PRECISION int); fall back to default."""
        try:
            v = rules.get("parameters", name, False)
        except Exception:
            return default
        if v is None or v == []:
            return default
        if isinstance(v, list):
            if not v:
                return default
            v = v[0]
        try:
            return int(v)
        except (TypeError, ValueError):
            return default

    def _auto_combat_menace_base(self):
        """Multi-dimensional combat threat (no menace_mult applied).

        Uses damage, cover (hit), cd+ready, hp, armor, dodge, range, speed.
        Tunable via parameters: menace_armor_weight, menace_dodge_weight,
        menace_range_weight, menace_speed_weight, menace_hp_ref.
        """
        mdg = getattr(self, "mdg", 0) or 0
        rdg = getattr(self, "rdg", 0) or 0
        if not mdg and not rdg:
            tc = getattr(self, "transport_capacity", 0) or 0
            if tc:
                return tc * PRECISION * 2
            return 0

        if mdg >= rdg:
            damage = mdg
            cd = getattr(self, "mdg_cd", 0) or 0
            ready = getattr(self, "mdg_ready", 0) or 0
            cover = getattr(self, "mdg_hit_rate", 0) or 0
            rng = getattr(self, "mdg_range", 0) or 0
        else:
            damage = rdg
            cd = getattr(self, "rdg_cd", 0) or 0
            ready = getattr(self, "rdg_ready", 0) or 0
            cover = getattr(self, "rdg_hit_rate", 0) or 0
            rng = getattr(self, "rdg_range", 0) or 0

        # cover: 0 → 100% hit (same as hit_miss); else PRECISION-scaled percent
        cover_pct = cover // PRECISION if cover else 100
        if cover_pct < 1:
            cover_pct = 1
        elif cover_pct > 100:
            cover_pct = 100

        period = cd + ready
        if period < PRECISION // 10:
            period = PRECISION // 10  # floor 0.1s
        # effective DPS ~ damage * hit% / period_sec
        dps = damage * cover_pct * PRECISION // (period * 100)

        hp = getattr(self, "hp", 0) or 0
        if hp <= 0:
            hp = getattr(self, "hp_max", 0) or 0
        if hp <= 0:
            hp = PRECISION
        hp_d = hp // PRECISION if hp >= PRECISION else hp

        armor = max(getattr(self, "mdf", 0) or 0, getattr(self, "rdf", 0) or 0)
        dodge_raw = max(
            getattr(self, "mdg_dodge_rate", 0) or 0,
            getattr(self, "rdg_dodge_rate", 0) or 0,
        )
        dodge_pct = dodge_raw // PRECISION if dodge_raw else 0
        if dodge_pct < 0:
            dodge_pct = 0
        elif dodge_pct > 100:
            dodge_pct = 100

        armor_w = CreatureAttributes._menace_rule_param(
            self, "menace_armor_weight", PRECISION
        )
        dodge_w = CreatureAttributes._menace_rule_param(
            self, "menace_dodge_weight", PRECISION
        )
        range_w = CreatureAttributes._menace_rule_param(
            self, "menace_range_weight", 150
        )  # 0.15
        speed_w = CreatureAttributes._menace_rule_param(
            self, "menace_speed_weight", 200
        )  # 0.20
        hp_ref = CreatureAttributes._menace_rule_param(
            self, "menace_hp_ref", 50 * PRECISION
        )
        hp_ref_d = max(1, hp_ref // PRECISION if hp_ref >= PRECISION else hp_ref)

        # survivability ~ hp * (1 + w*armor) * (1 + w*dodge%)
        armor_f = PRECISION + armor * armor_w // PRECISION
        dodge_f = PRECISION + (dodge_pct * PRECISION // 100) * dodge_w // PRECISION
        tough = hp_d * armor_f // PRECISION
        tough = tough * dodge_f // PRECISION

        range_d = rng // PRECISION if rng else 0
        speed = getattr(self, "speed", 0) or 0
        speed_d = speed // PRECISION if speed else 0
        reach_f = PRECISION + range_d * range_w
        mob_f = PRECISION + speed_d * speed_w

        # Normalize toughness vs reference HP so scale stays near damage-order
        score = dps * max(1, tough) // hp_ref_d
        score = score * reach_f // PRECISION
        score = score * mob_f // PRECISION
        return max(0, score)

    @property
    def menace(self):
        """Unit threat for AI targeting and square threat sums.

        Auto: multi-dim combat score (damage, cover, cd+ready, hp, armor,
        dodge, range, speed) × ``menace_mult``.

        If rules.txt sets absolute ``menace`` on the unit type, that class
        attribute overrides this property (fixed; does not scale with stats).

        Round 4: mdg/rdg/transport_capacity 在 Creature 类已有 class-level default (=0),
        _cached_menace / _menace_cache_timestamp 也由本类提供 default;
        hasattr/getattr 全部删除, 直接属性访问.
        """
        current_time = self.world.time

        # 检查缓存是否有效（5秒内）
        if current_time - self._menace_cache_timestamp < 5000:
            return self._cached_menace

        menace = self._auto_combat_menace_base()
        if menace:
            mult = self.menace_mult or PRECISION
            menace = menace * mult // PRECISION

        # 缓存结果
        self._cached_menace = menace
        self._menace_cache_timestamp = current_time

        return menace

    @property
    def activity(self):
        try:
            o = self.orders[0]
        except IndexError:
            return
        # 优化9：缓存命令对象的属性检查
        if not hasattr(o, '_cached_has_mode'):
            o._cached_has_mode = hasattr(o, "mode")
        
        if o._cached_has_mode and o.mode == "build":
            # Hammer SFX uses the worker's noise_when_building, spatialized
            # on the site / building (see EntityView.noise_position).
            return "building"
        if o._cached_has_mode and o.mode == "gather":
            # 缓存target的type_name属性检查 - 添加空值检查
            if o.target is not None:
                if not hasattr(o.target, '_cached_has_type_name'):
                    o.target._cached_has_type_name = hasattr(o.target, "type_name")
                if o.target._cached_has_type_name:
                    return "exploiting_%s" % o.target.type_name
    @property
    def is_dead(self):
        return self.hp <= 0
    @property
    def max_level(self):
        return len(self.xp_thresholds) + 1

    def _delta(self, total, percentage):
        # Initial formula (reordered for a better precision):
        # delta = (percentage / 100) * total / (self.time_cost / VIRTUAL_TIME_INTERVAL)
        try:
            delta = int(
                total * percentage * VIRTUAL_TIME_INTERVAL // self.time_cost // 100
            )
        except ZeroDivisionError:
            delta = int(total * percentage * VIRTUAL_TIME_INTERVAL // 100)
        if delta == 0 and total != 0:
            warning("insufficient precision (delta: %s total: %s)", delta, total)
        return delta

    @property
    def hp_delta(self):
        return self._delta(self.hp_max, 70)

    @property
    def repair_cost(self):  # per turn
        # AoE2 DE Georgians team bonus: "Building repairs cost -25%".
        # The bonus is a team-wide percentage; it applies to every allied
        # player's buildings, so it is read from the owner of the unit.
        # 规则驱动 ``repair_cost_free 1``（吴 Careening / Dry Dock 免费修理）：
        # 直接返回零成本。
        if int(getattr(self, "repair_cost_free", 0) or 0):
            return (0 for c in self.cost)
        pct = 0
        try:
            from ..world_civ_bonuses import team_repair_cost_pct

            pct = team_repair_cost_pct(getattr(self, "player", None))
        except Exception:
            pct = 0
        if pct:
            factor = max(0.0, 1.0 + float(pct) / 100.0)
            return (int(self._delta(c, 30) * factor) for c in self.cost)
        return (self._delta(c, 30) for c in self.cost)
    @property
    def is_fully_repaired(self):
        return getattr(self, "is_repairable", False) and self.hp == self.hp_max
    @property
    def is_idle(self):
        return self.action_target is None
    @classmethod
    def interpret_vs_attributes(cls, d, attrs):
        """
        通用 vs 属性解析函数，例如将:
        ["footman", "2", "knight", "4", "archer", "3"]
        解析为 { "footman":2, "knight":4, "archer":3 }。

        仅处理规则里已经写出的键；不要给定义字典塞空 ``{}``。
        否则 Skill 等基类没有 ``menace_vs`` 时会被 Rules.interpret 刷一堆告警
        （威胁选敌只作用于单位，技能本不该带这些字段）。
        """
        for attr in attrs:
            if attr not in d:
                continue
            items = d.get(attr, [])
            d[attr] = dict()
            targets = []
            for s in items:
                try:
                    n = to_int(s)
                    for t in targets:
                        # 只设置单数形式，不自动处理复数形式
                        d[attr][t] = n
                    targets = []
                except ValueError:
                    targets.append(s)
    @classmethod
    def interpret(cls, d):
        """
        不再处理旧的 damage/damage_vs，仅解析新字段
        """
        vs_attributes = [
            # "armor_vs",
            "mdg_vs",
            "rdg_vs",
            "mdg_vs_pct",
            "rdg_vs_pct",
            "mdf_vs",
            "rdf_vs",
            "mdg_cd_vs",
            "rdg_cd_vs",
            "mdg_ready_vs",
            "rdg_ready_vs",
            "mdg_range_vs",
            "rdg_range_vs",
            "mdg_minimal_range_vs",
            "rdg_minimal_range_vs",
            "speed_vs",
            "mdg_hit_rate_vs",
            "rdg_hit_rate_vs",
            "mdg_dodge_rate_vs",
            "rdg_dodge_rate_vs",
            "mdg_splash_vs",
            "rdg_splash_vs",
            "mdg_splash_decay_min_vs",
            "rdg_splash_decay_min_vs",
            "mdg_radius_vs",
            "rdg_radius_vs",
            "mdg_crit_vs",
            "rdg_crit_vs",
            "mdg_crit_rate_vs",
            "rdg_crit_rate_vs",
            "mdg_piercing_vs",
            "rdg_piercing_vs",
            "mdg_piercing_rate_vs",
            "rdg_piercing_rate_vs",
            "mdg_explode_vs",
            "rdg_explode_vs",
            "exp_dgf_vs",
            "mdf_crit_rate_vs",
            "rdf_crit_rate_vs",
            "mdf_piercing_vs",
            "rdf_piercing_vs",
            "charge_mdg_vs",
            "charge_rdg_vs",
            "op_charge_mdg_vs",
            "op_charge_rdg_vs",
            "charge_mdg_splash_vs",
            "charge_rdg_splash_vs",
            "charge_mdg_radius_vs",
            "charge_rdg_radius_vs",
            "charge_mdg_splash_decay_min_vs",
            "charge_rdg_splash_decay_min_vs",
            "menace_vs",
            "menace_mult_vs",
        ]
        cls.interpret_vs_attributes(d, vs_attributes)

        # 解析属性效果
        #        cls.interpret_prop_effects(d, "mdg_prop")

        # 解析harm_target_type
        harm_targets_val = d.get("harm_target_type", "")
        if isinstance(harm_targets_val, list):
            cls.harm_target_type = harm_targets_val
        else:
            cls.harm_target_type = harm_targets_val.replace(";", "").strip().split()

        # 解析heal_target_type
        heal_targets_val = d.get("heal_target_type", "")
        if isinstance(heal_targets_val, list):
            cls.heal_target_type = heal_targets_val
        else:
            cls.heal_target_type = heal_targets_val.replace(";", "").strip().split()

        # 解析是否允许攻击内部目标（写入 d，避免污染共享基类）
        if "allow_attack_inside" in d:
            d["allow_attack_inside"] = int(d["allow_attack_inside"]) == 1

        # 解析容器被外部攻击时乘客被命中的几率（0-100，写入 d，避免污染共享基类）
        if "attack_inside_chance" in d:
            d["attack_inside_chance"] = max(0, min(100, int(d["attack_inside_chance"])))

        # 注意：can_gather属性已移至Worker.interpret方法中处理，避免影响其他单位类型

        # 解析奖励资源数量
        if "resource_rewards" in d:
            rewards = d["resource_rewards"]
            if isinstance(rewards, str):
                # 如果是字符串，尝试分割
                rewards = rewards.split()

            # 确保有至少两个值
            if len(rewards) >= 2:
                try:
                    # 转换为整数列表
                    cls.resource_rewards = [int(rewards[0]), int(rewards[1])]
                except (ValueError, IndexError):
                    # 保持默认值
                    pass
        else:
            # 如果没有明确定义，确保重置为默认值
            cls.resource_rewards = [0, 0]

        # 解析夺取占领 - 只在明确定义时设置
        if "capture_hp_threshold" in d:
            cls.capture_hp_threshold = int(d["capture_hp_threshold"])
        else:
            cls.capture_hp_threshold = 0  # 默认不可夺取

        if "yield_on_defeat" in d:
            cls.yield_on_defeat = int(d["yield_on_defeat"])
        else:
            cls.yield_on_defeat = 0

        # ``respawn_time``：被摧毁后原地刷新的时限。规则里写的是**秒**，
        # 这里换算成毫秒（内部时间单位）。0 = 永不刷新。
        # 只写在 d 里（不写 cls），避免污染共享基类 —— 每个单位类型
        # 由 ``type(k, (base,), v)`` 单独建类，d 的键会变成类属性。
        if "respawn_time" in d:
            raw = d["respawn_time"]
            if isinstance(raw, (list, tuple)):
                raw = raw[0] if raw else 0
            try:
                d["respawn_time"] = int(float(raw) * PRECISION)
            except (TypeError, ValueError):
                d["respawn_time"] = 0

        if "passenger_attack_types" in d:
            if "all" in d["passenger_attack_types"]:
                d["passenger_attack_types"] = ["all"]
            # 显式定义的 pass —— 写回 d（而非 cls=Building），避免污染共享基类 Building.
            # 否则中间夹杂的 house / mill / lumbermill / mining_camp 等无
            # passenger_attack_types 的建筑会通过 MRO 继承到最后一次处理
            # 的建筑（通常 aoe_castle）的值，mining_camp 错误地显示
            # town_center 的 ['archer_unit', 'peasant'].
        # 默认值留给 type(name, (base,), v) 处理：d 中没有该键，
        # 新类也就没有该属性（与 d["..."] = [] 不一样 —— 后者会经
        # Definitions.interpret 过滤对 Skill 这类不带此字段的基类
        # 触发"doesn't have any attribute"警告）。

        for bonus_key, attr_name in (
            ("load_bonus", "load_bonus"),
            ("passenger_bonus", "passenger_bonus"),
        ):
            if bonus_key not in d:
                continue
            raw = d.get(bonus_key, {})
            if isinstance(raw, dict):
                # Write back into d — unit classes are type(name, (base,), d).
                # Do not setattr on the shared base (pollutes Soldier across loads).
                d[bonus_key] = {str(k): float(v) for k, v in raw.items()}
                continue
            bonus = {}
            items = raw
            i = 0
            while i < len(items):
                if i + 1 >= len(items):
                    break
                try:
                    stat = str(items[i])
                    value = float(items[i + 1])
                    bonus[stat] = value
                    i += 2
                except (ValueError, IndexError):
                    i += 1
            d[bonus_key] = bonus

        # 解析近战溅射衰减
        if "mdg_splash_decay" in d:
            try:
                decay_str = d["mdg_splash_decay"]
                if "-" in decay_str:
                    min_val = float(decay_str.split("-")[0])
                    cls.mdg_splash_decay_min = min_val
                else:
                    cls.mdg_splash_decay_min = float(decay_str)
            except (ValueError, IndexError):
                warning(f"Invalid mdg_splash_decay format: {decay_str}")

        # 解析远程溅射衰减
        if "rdg_splash_decay" in d:
            try:
                decay_str = d["rdg_splash_decay"]
                if "-" in decay_str:
                    min_val = float(decay_str.split("-")[0])
                    cls.rdg_splash_decay_min = min_val
                else:
                    cls.rdg_splash_decay_min = float(decay_str)
            except (ValueError, IndexError):
                warning(f"Invalid rdg_splash_decay format: {decay_str}")

        # 解析 status_damage
        if "status_damage" in d:
            status_str = d["status_damage"]

            # 情况1: 统一设置两种伤害持续时间
            # 例如: "status_damage 2"
            if status_str.isdigit():
                duration = float(status_str)
                cls.mdg_status_duration = duration
                cls.rdg_status_duration = duration
                return

            # 情况2: 分别设置
            parts = status_str.split()
            i = 0
            while i < len(parts):
                if parts[i] == "melee_damage":
                    if i + 1 < len(parts) and parts[i + 1].replace(".", "").isdigit():
                        cls.mdg_status_duration = float(parts[i + 1])
                        i += 2
                    else:
                        i += 1
                elif parts[i] == "range_damage":
                    if i + 1 < len(parts) and parts[i + 1].replace(".", "").isdigit():
                        cls.rdg_status_duration = float(parts[i + 1])
                        i += 2
                    else:
                        i += 1
                else:
                    i += 1

        if "damage_seq" in d:
            seq_str = d["damage_seq"]

            # 解析攻击类型和次数
            match = re.search(r'(mdg|rdg)\s+(\d+)', seq_str)
            if match:
                damage_type = match.group(1)
                times = int(match.group(2))

                # 解析伤害序列
                damage_match = re.search(r'\(damage\s+([0-9\s]+)\)', seq_str)
                interval_match = re.search(r'\(interval\s+([\d\.]+)\)', seq_str)
                secondary_match = re.search(
                    r'\(secondary\s+(-?\d+)\s+(-?\d+)\)', seq_str
                )
                interval = float(interval_match.group(1)) if interval_match else 0.0
                base_prec = d.get(damage_type, 0)
                damages = None
                secondary_mode = False
                secondary_rdg = 0
                secondary_mdg = 0

                if secondary_match:
                    # AoE2 Chu Ko Nu: first = live attack; rest = fixed pierce + melee
                    secondary_mode = True
                    secondary_rdg = int(secondary_match.group(1)) * PRECISION
                    secondary_mdg = int(secondary_match.group(2)) * PRECISION
                    times = max(1, min(times, 6))
                    damages = []
                elif damage_match:
                    damages = [int(x) * PRECISION for x in damage_match.group(1).split()]
                    times = len(damages)
                elif base_prec > 0 and times > 0:
                    per_shot = base_prec // times
                    remainder = base_prec % times
                    damages = [
                        per_shot + (1 if i < remainder else 0)
                        for i in range(times)
                    ]

                if secondary_mode or (damages and sum(damages) == base_prec):
                    if damage_type == "mdg":
                        cls.mdg_seq_times = times
                        cls.mdg_seq_damages = damages if damages else []
                        cls.mdg_seq_interval = interval
                        cls.mdg_seq_secondary = 1 if secondary_mode else 0
                        cls.mdg_seq_secondary_rdg = secondary_rdg
                        cls.mdg_seq_secondary_mdg = secondary_mdg
                    else:
                        cls.rdg_seq_times = times
                        cls.rdg_seq_damages = damages if damages else []
                        cls.rdg_seq_interval = interval
                        cls.rdg_seq_secondary = 1 if secondary_mode else 0
                        cls.rdg_seq_secondary_rdg = secondary_rdg
                        cls.rdg_seq_secondary_mdg = secondary_mdg

        # 解析近战目标
        mdg_targets_val = d.get("mdg_targets", "")
        if isinstance(mdg_targets_val, list):
            cls.mdg_targets = mdg_targets_val
        else:
            cls.mdg_targets = mdg_targets_val.replace(";", "").strip().split() or ["ground"]

        # 解析远程目标
        rdg_targets_val = d.get("rdg_targets", "")
        if isinstance(rdg_targets_val, list):
            cls.rdg_targets = rdg_targets_val
        else:
            cls.rdg_targets = rdg_targets_val.replace(";", "").strip().split() or ["ground"]
        
        # 解析自动武器切换设置
        if "auto_weapon_switch" in d:
            cls.auto_weapon_switch = int(d["auto_weapon_switch"]) == 1
        else:
            # 如果没有在rules.txt中明确设置，强制设为False
            cls.auto_weapon_switch = False
        
        # 解析武器切换策略
        if "weapon_switch_strategy" in d:
            value = d["weapon_switch_strategy"]
            # 如果是列表，取第一个元素
            if isinstance(value, list):
                value = value[0] if value else "distance"
            cls.weapon_switch_strategy = value
        
        # 解析武器优先级
        if "weapon_priority" in d:
            if isinstance(d["weapon_priority"], list):
                cls.weapon_priority = d["weapon_priority"]
            else:
                cls.weapon_priority = d["weapon_priority"].split()
    def _expand_is_a(self, is_a_list):
        """展开并记录所有继承关系"""
        if not is_a_list:
            return

        for base_type in is_a_list:
            if base_type not in self.expanded_is_a:
                self.expanded_is_a.add(base_type)
                # 递归处理基类的继承
                base_class = rules.get(base_type)
                if base_class and hasattr(base_class, 'is_a'):
                    self._expand_is_a(base_class.is_a)
    def next_free_number(self):
        numbers = [
            u.number
            for u in self.player.units
            if u.type_name == self.type_name and u is not self
        ]
        n = 1
        while n in numbers:
            n += 1
        return n
    def set_player(self, player):
        self.stop()
        self.cancel_all_orders(unpay=False)
        if self.player:
            # 归属转移（claim / herd / 夺回建筑）：新主人没有「生产」过这个单位，
            # 所以清掉生产标记。否则该单位会带着**前任主人**的生产标记，
            # 让后来者在阵亡统计上被误判成「自己造的兵」。
            # 旧主人的 produced 计数保持不变（东西还是他造的）。
            self._stats_counted_produced = False
            self._stats_produced_for = None
            self.player.remove(self)
        elif player:
            # 牲口（羊/牛等）不是军事单位：既不记「生产」，死亡时也不记
            # 「阵亡」，被杀时也不记「消灭」——三者口径一致，结算里不会
            # 出现「阵亡比生产还多」这种自相矛盾的数字。
            from ..worldplayerbase.base import counts_in_unit_stats

            if counts_in_unit_stats(self):
                player.stats.add("produced", self.stat_type)
                self._stats_counted_produced = True
                # 记住 produced 是记给谁 的：归属转移后据此判断新主人是否造过它。
                self._stats_produced_for = player
            else:
                self._stats_counted_produced = False
                self._stats_produced_for = None
        self.player = player
        if player:
            player.add(self)
        if self.inside:
            for o in self.inside.objects:
                o.set_player(player)
    @classmethod
    def create_from_nowhere(cls):
        return cls.__new__(cls)

    def _parse_level_skill_pairs(self, attr_name):
        """Parse ``level skill [level skill ...]`` pairs from a unit attribute."""
        return CreatureAttributes._parse_level_skill_pairs_raw(
            getattr(self, attr_name, ()) or ()
        )

    @staticmethod
    def _parse_level_skill_pairs_raw(raw):
        if isinstance(raw, str):
            raw = raw.split()
        result = {}
        i = 0
        while i + 1 < len(raw):
            try:
                lvl = int(raw[i])
            except (ValueError, TypeError):
                i += 1
                continue
            skill = raw[i + 1]
            result.setdefault(lvl, []).append(skill)
            i += 2
        return result

    def _get_level_skills_map(self):
        """Skills granted automatically when the unit reaches each level."""
        return self._parse_level_skill_pairs("level_skills")

    def _get_learn_level_skills_map(self):
        """Minimum level required to learn each skill from a skill book."""
        return self._parse_level_skill_pairs("learn_level_skills")

    def _ensure_can_use_skill_list(self):
        if not hasattr(self, "can_use_skill") or self.can_use_skill is None:
            self.can_use_skill = []
        elif isinstance(self.can_use_skill, tuple):
            self.can_use_skill = list(self.can_use_skill)
        elif not isinstance(self.can_use_skill, list):
            self.can_use_skill = list(self.can_use_skill)

    def _skill_class(self, skill_name):
        from ..definitions import rules
        world = getattr(self, "world", None)
        if world is not None and hasattr(world, "unit_class"):
            cls = world.unit_class(skill_name)
            if cls is not None:
                return cls
        return rules.unit_class(skill_name)

    def _known_skill_names(self):
        """All skill ids the unit currently has (manual + auto sources, deduped)."""
        names = []
        seen = set()
        for seq in (
            getattr(self, "can_use_skill", ()) or (),
            getattr(self, "active_trigger_skills", ()) or (),
        ):
            for name in seq:
                if name and name not in seen:
                    seen.add(name)
                    names.append(name)
        return names

    def _skill_trigger_timing(self, skill_name, *, legacy_list_attr=None):
        """Return when an auto skill fires: on_hit / on_attack / on_attack_replace / on_damaged / on_death."""
        cls = self._skill_class(skill_name)
        if cls is not None:
            timing = getattr(cls, "trigger_timing", "on_hit") or "on_hit"
            return str(timing)
        if legacy_list_attr == "active_trigger_skills":
            return "on_hit"
        if legacy_list_attr == "attack_trigger_skills":
            return "on_attack"
        if legacy_list_attr == "attack_replace_skills":
            return "on_attack_replace"
        if legacy_list_attr == "passive_trigger_skills":
            return "on_damaged"
        if legacy_list_attr == "death_trigger_skills":
            return "on_death"
        return "on_hit"

    def iter_skills_with_trigger_timing(self, timing):
        """Yield learned/legacy skills that auto-fire at the given trigger point."""
        legacy_attr = {
            "on_hit": "active_trigger_skills",
            "on_attack": "attack_trigger_skills",
            "on_attack_replace": "attack_replace_skills",
            "on_damaged": "passive_trigger_skills",
            "on_death": "death_trigger_skills",
        }.get(timing)
        seen = set()
        if legacy_attr:
            for name in getattr(self, legacy_attr, ()) or ():
                if name not in seen:
                    seen.add(name)
                    yield name
        for name in getattr(self, "can_use_skill", ()) or ():
            if name in seen:
                continue
            cls = self._skill_class(name)
            if cls is None or not getattr(cls, "auto_trigger", 0):
                continue
            skill_timing = getattr(cls, "trigger_timing", "on_hit") or "on_hit"
            if skill_timing == timing:
                seen.add(name)
                yield name

    def iter_auto_trigger_skill_names(self):
        """Skills that fire after a successful hit (legacy: active_trigger_skills)."""
        yield from self.iter_skills_with_trigger_timing("on_hit")

    def iter_attack_trigger_skill_names(self):
        """Skills that fire when an attack starts; normal attack still continues."""
        yield from self.iter_skills_with_trigger_timing("on_attack")

    def iter_attack_replace_skill_names(self):
        """Skills that fire when an attack starts and replace the normal attack."""
        yield from self.iter_skills_with_trigger_timing("on_attack_replace")

    def iter_passive_trigger_skill_names(self):
        """Skills that fire when this unit is hit by an enemy."""
        yield from self.iter_skills_with_trigger_timing("on_damaged")

    def iter_death_trigger_skill_names(self):
        """Skills that fire when this unit/building dies (legacy: death_trigger_skills)."""
        yield from self.iter_skills_with_trigger_timing("on_death")

    def _mark_death_skill_done(self, skill_name):
        """Record that an on_death skill already ran (manual cast or death trigger)."""
        if not skill_name:
            return
        done = getattr(self, "_death_skills_done", None)
        if done is None:
            done = set()
            self._death_skills_done = done
        done.add(skill_name)

    def _death_skill_already_done(self, skill_name):
        done = getattr(self, "_death_skills_done", None)
        return bool(done) and skill_name in done

    def _trigger_death_skills(self, attacker=None):
        """Fire on_death auto skills. Allows hp<=0; skips mana/cooldown/ready.

        Skills already cast manually (same on_death skill) are skipped so self-detonate
        does not explode twice when the blast then destroys the caster.
        """
        if getattr(self, "_death_effect_fired", False):
            return
        if getattr(self, "place", None) is None:
            return
        if getattr(self, "player", None) is None:
            return
        skill_names = [
            name
            for name in self.iter_death_trigger_skill_names()
            if not self._death_skill_already_done(name)
        ]
        # Always latch: even if every on_death skill was already used manually,
        # do not re-enter after the ensuing self-kill.
        self._death_effect_fired = True
        if not skill_names:
            return
        world = getattr(self, "world", None)
        for skill_name in skill_names:
            skill_cls = self._skill_class(skill_name)
            if skill_cls is None or not getattr(skill_cls, "effect", None):
                continue
            rate = getattr(skill_cls, "passive_trigger_rate", 100)
            try:
                rate = int(rate)
            except (TypeError, ValueError):
                rate = 100
            if rate <= 0:
                continue
            if rate < 100 and world is not None and hasattr(world, "random"):
                if world.random.randint(1, 100) > rate:
                    continue
            effect_target = getattr(skill_cls, "effect_target", ()) or ["self"]
            if isinstance(effect_target, str):
                effect_target = [effect_target]
            if list(effect_target) == ["ask"] and attacker is not None:
                skill_target = attacker
            else:
                skill_target = self
            try:
                self._triggering_skill = True
                success = bool(skill_cls.execute_skill(self, skill_target, world))
            finally:
                self._triggering_skill = False
            if success:
                self._mark_death_skill_done(skill_name)
                if hasattr(self, "notify"):
                    self.notify(
                        f"skill_triggered,{skill_name},{getattr(skill_target, 'id', None)}"
                    )

    def iter_manual_skill_names(self):
        """Skills that may appear in the manual command menu."""
        seen = set()
        can_use = getattr(self, "can_use_skill", ()) or ()
        active = getattr(self, "active_trigger_skills", ()) or ()
        for name in can_use:
            if name in seen:
                continue
            cls = self._skill_class(name)
            if cls is None or getattr(cls, "manual_use", 1):
                seen.add(name)
                yield name
        for name in active:
            if name in seen:
                continue
            # Legacy: active_trigger_skills alone enables both auto and manual.
            seen.add(name)
            yield name

    def _required_level_for_skill(self, skill_name, item=None):
        """Minimum level to learn from a skill book (unit + item rules, strictest wins)."""
        reqs = []
        unit_req = None
        for lvl, skills in self._get_learn_level_skills_map().items():
            if skill_name in skills:
                unit_req = lvl if unit_req is None else max(unit_req, lvl)
        if unit_req is not None:
            reqs.append(unit_req)
        if item is not None:
            learn_level = getattr(item, "learn_level", 0) or 0
            try:
                learn_level = int(learn_level)
            except (TypeError, ValueError):
                learn_level = 0
            if learn_level > 0:
                reqs.append(learn_level)
            for lvl, skills in CreatureAttributes._parse_level_skill_pairs_raw(
                getattr(item, "learn_level_skills", ()) or ()
            ).items():
                if skill_name in skills:
                    reqs.append(lvl)
        if not reqs:
            return None
        return max(reqs)

    def _try_learn_skill(self, skill_name, *, item=None, notify=True):
        """Permanently learn a skill. Returns (ok, failure_reason)."""
        self._ensure_can_use_skill_list()
        if skill_name in self.can_use_skill:
            return False, "skill_already_known"
        req = self._required_level_for_skill(skill_name, item=item)
        if req is not None and self.level < req:
            return False, "skill_level_too_low"
        self.can_use_skill.append(skill_name)
        if notify:
            self.notify(f"skill_unlock,{skill_name},{self.id}")
        return True, None

    def _unlock_level_skills(self, level, *, notify=True):
        """Add skills defined for the given level to can_use_skill."""
        skills = self._get_level_skills_map().get(level, [])
        if not skills:
            return
        self._ensure_can_use_skill_list()
        for skill in skills:
            if skill not in self.can_use_skill:
                self.can_use_skill.append(skill)
                if notify:
                    self.notify(f"skill_unlock,{skill},{self.id}")

    def _apply_level_skills_up_to(self, level=None, *, notify=False):
        """Unlock all level_skills for levels up to and including level."""
        if level is None:
            level = self.level
        level_map = self._get_level_skills_map()
        if not level_map:
            return
        for lvl in sorted(l for l in level_map if l <= level):
            self._unlock_level_skills(lvl, notify=notify)

    def upgrade_to_player_level(self):
        """将单位升级到玩家的科技等级

        逐个应用所有可用科技的效果，确保单位拥有所有已研究科技的加成。
        支持原始的can_use以及新增的can_use_tech和can_use_skill属性。
        """
        # 如果单位没有玩家或者玩家没有升级，直接返回
        if not self.player or not hasattr(self.player, 'upgrades') or not self.player.upgrades:
            return

        debug(f"将单位 {self.type_name}({self.id}) 升级到玩家科技等级")

        # 收集单位可以使用的所有科技类型
        tech_sources = [
            ('can_use', getattr(self, 'can_use', [])),
            ('can_use_tech', getattr(self, 'can_use_tech', [])),
            ('can_use_skill', getattr(self, 'can_use_skill', []))
        ]

        # 对每一种科技类型进行处理
        for source_name, techs in tech_sources:
            if not techs:
                continue

            debug(f"处理 {source_name} 中的科技: {techs}")

            # 处理每一个科技
            for tech_name in techs:
                # 检查该科技是否已被研究
                if tech_name in self.player.upgrades:
                    # 获取科技等级
                    tech_level = self.player.level(tech_name)
                    debug(f"应用科技 {tech_name} (等级 {tech_level}) 到单位 {self.type_name}({self.id})")

                    # 应用科技效果
                    tech_class = rules.unit_class(tech_name)
                    if tech_class:
                        tech_class.upgrade_unit_to_player_level(self)

        # 目标即授权的科技：其 ``effect_bonus_targets`` 列表本身定义了
        # 过滤行的作用范围，因此单位不必在 ``can_use_tech`` 里重复列出该科技。
        # 这里补上“玩家已研究、且该单位匹配其目标”的科技，否则新建的单位
        # 会漏掉这部分加成（``upgrade_unit_to_player_level`` 只按单位的
        # ``can_use*`` 列表逐个调用）。
        from ..worldupgrade.effect_bonus_parse import (
            unit_matches_tech_targets,
        )

        for tech_name in self.player.upgrades:
            tech_class = rules.unit_class(tech_name)
            if tech_class is None:
                continue
            if not unit_matches_tech_targets(self, tech_class):
                continue
            # 已由 can_use* 路径处理过的科技会自行去重，这里只补漏。
            tech_class.upgrade_unit_to_player_level(self)
        
        # 升级单位装备的武器
        if hasattr(self, 'update_weapons'):
            self.update_weapons()
        
        # 升级单位装备的护甲
        if hasattr(self, 'update_armors'):
            self.update_armors()