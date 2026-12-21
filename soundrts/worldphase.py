"""时代（phase）系统模块

提供类似帝国时代中"时代推进"的机制：
- 研究后立即将 phase bonus 应用到玩家所有（或 phase_bonus_targets 指定的）单位
- 可选地把"与本时代绑定"的单位形态瞬时升级到其 can_upgrade_to 目标
  （绑定方式：把本时代名作为*简单* requirement 写入目标形态；
  ``any_buildings N <group>_buildings`` 子句里的分组名不计入）
- 时代名进入 player.upgrades，便于后续 phase 的 requirements 链式约束

``requirements`` 支持 ``any_buildings <n> <group>_buildings``：收集简单
requirements 含该键的建筑，玩家至少拥有 n 种即可。
DSL 示例（rules.txt）::

    def 城堡时代
    class phase
    cost 10 5 3
    time_cost 60
    requirements barracks 封建时代
    phase bonus mdg 5 rdg 3 sight_range 2 cost -5 -3 -2 time_cost -10 population_cost -1
    units_auto_upgrade 1                ; 仅升级把"城堡时代"写入 requirements 的形态
    can_upgrade_to 帝王时代

    ; 把某形态绑定到城堡时代（升级到城堡时代时自动取代旧形态）::
    def 长剑兵
    class soldier
    requirements 城堡时代               ; 关键：把时代名写入 requirements
    is_a 步兵
    ; ...
    def 步兵
    can_upgrade_to 长剑兵               ; 旧形态指向新形态

    ; 仅强化某类单位的"专精时代"示例：
    def 海洋时代
    class phase
    cost 100 50
    time_cost 60
    phase_bonus_targets boat destroyer  ; 仅这些类型/继承链匹配的单位
    phase_bonus_targets -building       ; 除建筑外的所有单位
    phase bonus speed 0.5 hp_max 10
"""

from .definitions import MAX_NB_OF_RESOURCE_TYPES
from .lib.log import warning, debug
from .lib.nofloat import PRECISION
from .worldupgrade import Upgrade


# 与 Unit._clear_weapon_attributes / _clear_armor_attributes 保持一致：
# 列出所有"会被武器/护甲重置回 base"的统计字段。phase bonus 一旦改写了
# 这些字段，紧接着的 weapon/armor 应用就会把它们清回去；因此武器/护甲
# 应用之后，需要从玩家的 _phase_bonus_pool 中再叠回这些字段，避免 phase
# 加成在装备/切换/科技刷新时被无声丢失（这是带 weapon/armor 的单位享受
# 不到 phase 攻防加成的根因）。
WEAPON_CLEARED_STATS = frozenset({
    "mdg", "rdg",
    "mdg_range", "rdg_range",
    "mdg_minimal_range", "rdg_minimal_range",
    "mdg_cd", "rdg_cd",
    "mdg_crit", "rdg_crit",
    "mdg_crit_rate", "rdg_crit_rate",
    "mdg_piercing", "rdg_piercing",
    "mdg_piercing_rate", "rdg_piercing_rate",
    "mdg_splash", "rdg_splash",
    "mdg_radius", "rdg_radius",
    "mdg_bonus", "rdg_bonus",
    "mdg_crit_bonus", "rdg_crit_bonus",
    "mdg_piercing_bonus", "rdg_piercing_bonus",
    "mdg_vs", "rdg_vs", "mdg_crit_vs", "rdg_crit_vs",
    "mdg_crit_rate_vs", "rdg_crit_rate_vs",
    "mdg_piercing_vs", "rdg_piercing_vs",
    "mdg_piercing_rate_vs", "rdg_piercing_rate_vs",
    "mdg_cd_vs", "rdg_cd_vs",
    "mdg_range_vs", "rdg_range_vs",
    "mdg_minimal_range_vs", "rdg_minimal_range_vs",
    "mdg_ready_vs", "rdg_ready_vs",
    "mdg_hit_rate_vs", "rdg_hit_rate_vs",
    "mdg_dodge_rate_vs", "rdg_dodge_rate_vs",
    "mdg_splash_vs", "rdg_splash_vs",
    "mdg_splash_decay_min_vs", "rdg_splash_decay_min_vs",
    "mdg_radius_vs", "rdg_radius_vs",
    "charge_mdg_vs", "charge_rdg_vs",
    "charge_mdg_splash_vs", "charge_rdg_splash_vs",
    "charge_mdg_radius_vs", "charge_rdg_radius_vs",
    "charge_mdg_splash_decay_min_vs", "charge_rdg_splash_decay_min_vs",
    "op_charge_mdg_vs", "op_charge_rdg_vs",
    "speed_vs", "menace_vs", "menace_mult_vs",
})

ARMOR_CLEARED_STATS = frozenset({
    "mdf", "rdf",
    "mdf_crit_rate", "rdf_crit_rate",
    "mdf_piercing", "rdf_piercing",
    "mdf_bonus", "rdf_bonus",
    "mdf_crit_rate_bonus", "rdf_crit_rate_bonus",
    "mdf_piercing_bonus", "rdf_piercing_bonus",
    "mdf_vs", "rdf_vs", "mdf_crit_rate_vs", "rdf_crit_rate_vs",
    "mdf_piercing_vs", "rdf_piercing_vs",
})

# Prefer later ages when several match ``research_cost_discount`` /
# ``advance_cost_discount``.
_DEFAULT_AGE_DISCOUNT_PRIORITY = (
    "imperial_age",
    "castle_age",
    "feudal_age",
    "dark_age",
)


def _parse_faction_age_percent_table(raw):
    """Parse ``feudal_age -10% castle_age -15% …`` → {age: float_fraction}."""
    table = {}
    if not raw:
        return table
    tokens = list(raw)
    i = 0
    while i + 1 < len(tokens):
        age_name = str(tokens[i])
        pct_token = str(tokens[i + 1])
        i += 2
        try:
            if pct_token.endswith("%"):
                pct = float(pct_token.rstrip("%")) / 100.0
            else:
                pct = float(pct_token) / 100.0
        except ValueError:
            warning(
                "faction age discount: bad percent %r for %s",
                pct_token, age_name,
            )
            continue
        table[age_name] = pct
    return table


def _pick_age_discount(table, upgrades):
    """Highest matching age wins (replace, do not stack rates)."""
    if not table:
        return None
    upgrades = set(upgrades or ())
    ordered = list(table.keys())
    for age in list(reversed(ordered)) + list(_DEFAULT_AGE_DISCOUNT_PRIORITY):
        if age in table and age in upgrades:
            return age, table[age]
    return None


def refresh_faction_research_cost_discount(player):
    """Set research-cost % from race ``research_cost_discount`` (any faction).

    Rules (no civ names in engine code)::

        research_cost_discount feudal_age -10% castle_age -15% imperial_age -20%

    Applies only to ResearchOrder / UpgradeToOrder via ``research_cost_*``.
    """
    from .definitions import rules

    n = MAX_NB_OF_RESOURCE_TYPES
    if not hasattr(player, "research_cost_percent_bonus"):
        player.research_cost_percent_bonus = [0.0] * n
    if not hasattr(player, "research_cost_bonus"):
        player.research_cost_bonus = [0] * n

    prev = getattr(player, "_faction_research_cost_percent", None)
    if prev:
        for i, v in enumerate(prev):
            if i < len(player.research_cost_percent_bonus):
                player.research_cost_percent_bonus[i] -= v

    new = [0.0] * n
    faction = getattr(player, "faction", None)
    raw = rules.get(faction, "research_cost_discount") if faction else None
    picked = _pick_age_discount(
        _parse_faction_age_percent_table(raw),
        getattr(player, "upgrades", ()),
    )
    if picked is not None:
        new = [picked[1]] * n

    for i, v in enumerate(new):
        if i < len(player.research_cost_percent_bonus):
            player.research_cost_percent_bonus[i] += v
    player._faction_research_cost_percent = new


def advance_cost_percent_for_age(player, age_name):
    """Percent for advancing to ``age_name`` from race ``advance_cost_discount``.

    Rules (no civ names in engine)::

        advance_cost_discount imperial_age -33%

    Lookup is by the age being purchased (AdvanceOrder type), not current age.
    """
    from .definitions import rules

    faction = getattr(player, "faction", None)
    if not faction or not age_name:
        return 0.0
    table = _parse_faction_age_percent_table(
        rules.get(faction, "advance_cost_discount")
    )
    return float(table.get(str(age_name), 0.0) or 0.0)


def refresh_faction_age_cost_discounts(player):
    """Refresh age-tied cost discounts after init / age advance."""
    refresh_faction_research_cost_discount(player)


# phase type_name -> already warned about cost + positive phase_targets
_PHASE_COST_TARGET_WARNED = set()


def apply_parsed_on_phase_bonus(player, bonus_args, unit_types, phase_name, faction):
    """Push one on_phase/team_on_phase bonus onto ``player`` (pool + live units)."""
    from .definitions import rules, MAX_NB_OF_RESOURCE_TYPES
    from .world_civ_bonuses import apply_player_level_bonus_args
    from .worldupgrade import Upgrade

    if not bonus_args:
        return
    bonus_args = list(bonus_args)
    unit_types = list(unit_types or ())
    leftover = []
    i = 0
    while i < len(bonus_args):
        st = str(bonus_args[i])
        if st in ("research_time", "research_time_percent") and i + 1 < len(bonus_args):
            apply_player_level_bonus_args(player, [st, bonus_args[i + 1]])
            i += 2
            continue
        if st == "grant_resources":
            j = i + 1
            while (
                j + 1 < len(bonus_args)
                and not str(bonus_args[j]).startswith("grant_resources")
                and rules.parse_resource_type(str(bonus_args[j])) is not None
            ):
                index = rules.parse_resource_type(str(bonus_args[j]))
                try:
                    amount = int(float(bonus_args[j + 1]))
                except (TypeError, ValueError):
                    warning(
                        "on_phase %s grant_resources: bad amount %s for %s",
                        phase_name,
                        bonus_args[j + 1],
                        faction,
                    )
                    j += 2
                    continue
                if (
                    index is not None
                    and index < MAX_NB_OF_RESOURCE_TYPES
                    and amount > 0
                    and index < len(getattr(player, "resources", ()) or ())
                ):
                    player.resources[index] += amount
                    try:
                        player.stats.add("gathered", index, amount)
                    except Exception:
                        pass
                j += 2
            i = j
            continue
        leftover.append(bonus_args[i])
        i += 1
    bonus_args = leftover
    if not bonus_args:
        return
    if not hasattr(player, "_phase_bonus_pool"):
        player._phase_bonus_pool = []
    player._phase_bonus_pool.append((list(bonus_args), list(unit_types)))
    gather_only = True
    i = 0
    while i < len(bonus_args):
        st = str(bonus_args[i])
        if not (
            st.startswith("gather_time") or st.startswith("gather_qty")
        ):
            gather_only = False
            break
        i += 2
    if gather_only:
        host = None
        for unit in list(getattr(player, "units", ()) or ()):
            if unit_types and not _unit_matches_type_names(unit, unit_types):
                continue
            host = unit
            break
        if host is None:
            class _GatherBonusHost:
                pass

            host = _GatherBonusHost()
            host.player = player
            host.can_gather_deposit = []
            host.can_gather_building = []
        try:
            # phase=True：加成存进 player.phase_gather_*_bonus，
            # 而不是与科技加成共用同一个 dict（两者可能用同一个键）。
            Upgrade.effect_bonus(host, 0, *bonus_args, phase=True)
        except Exception as e:
            warning(
                "on_phase %s gather bonus for %s failed: %s",
                phase_name,
                faction,
                str(e),
            )
        return
    for unit in list(getattr(player, "units", ()) or ()):
        if unit_types and not _unit_matches_type_names(unit, unit_types):
            continue
        try:
            Upgrade.effect_bonus(unit, 0, *bonus_args, phase=True)
        except Exception as e:
            warning(
                "on_phase %s for %s failed on %s: %s",
                phase_name,
                faction,
                getattr(unit, "type_name", unit),
                str(e),
            )


def apply_faction_on_phase_effects(player, phase_name):
    """Apply race ``on_phase <phase> …`` bonuses when that phase is reached.

    Example in rules::

        on_phase castle_age rdg_range 1 aoe_archer crossbowman longbowman

    Only the player's faction definition is read; shared ``phase bonus`` stays empty
    for aoe2 so every civ does not get the res demo combat buffs.
    """
    from .definitions import rules
    from .worldupgrade.effect_bonus_parse import split_effect_bonus_args
    from .world_civ_bonuses import (
        apply_faction_team_on_phase_effects,
        apply_grant_tech_on_phase,
    )

    faction = getattr(player, "faction", None)
    if not faction or not phase_name:
        return
    entries = rules.get(faction, "on_phase_effects") or []
    if not entries:
        raw = rules._dict.get(faction, {}).get("on_phase_effects")
        entries = raw or []
    for entry in entries:
        if not entry:
            continue
        tokens = entry if isinstance(entry[0], list) else list(entry)
        if not tokens or str(tokens[0]) != str(phase_name):
            continue
        rest = tokens[1:]
        if not rest:
            continue
        bonus_args, unit_types = split_effect_bonus_args(rest)
        if not bonus_args:
            continue
        apply_parsed_on_phase_bonus(
            player, bonus_args, unit_types, phase_name, faction
        )
    apply_grant_tech_on_phase(player, phase_name)
    apply_faction_team_on_phase_effects(player, phase_name)


def _unit_matches_type_names(unit, type_names):
    tn = getattr(unit, "type_name", None)
    if tn in type_names:
        return True
    expanded = getattr(unit, "expanded_is_a", None) or ()
    for name in type_names:
        if name in expanded:
            return True
    return False


class Phase(Upgrade):
    """时代类——一种特殊的升级。

    若未设置 phase_bonus_targets，则 phase bonus 作用于该玩家的所有现有及未来单位；
    若设置了 phase_bonus_targets，则只作用于匹配（按 type_name、is_a 链或类别）的单位。
    前缀 ``-`` 表示排除（如 ``-building`` = 除建筑外全部）；可与正向项混用。
    注意：cost/time_cost/population_cost/production_* 等成本类加成始终作用于
    玩家级别（不受 phase_bonus_targets 限制），因为这些字段在引擎中本就是玩家全局聚合的。
    """

    phase_bonus = ()
    phase_bonus_targets = ()
    phase_targets = ()  # alias of phase_bonus_targets (compat)
    # ((bonus_args, targets), …) — each phase_bonus_targets binds to one phase bonus group
    phase_bonus_groups = ()
    units_auto_upgrade = 0
    can_upgrade_to = ()

    @classmethod
    def _phase_bonus_target_list(cls):
        """Prefer ``phase_bonus_targets``; fall back to legacy ``phase_targets``."""
        primary = getattr(cls, "phase_bonus_targets", None)
        legacy = getattr(cls, "phase_targets", None)
        if primary:
            return list(primary)
        if legacy:
            return list(legacy)
        if primary is not None:
            return list(primary or ())
        return list(legacy or ())

    @staticmethod
    def _targets_have_positive_includes(targets):
        """phase_targets 是否包含正向匹配项（非 ``-`` 排除项）。"""
        return any(not str(t).startswith("-") for t in targets)

    @staticmethod
    def _unit_matches_single_target(unit, target):
        """判定 unit 是否匹配单个 phase_targets 项。"""
        type_name = getattr(unit, "type_name", "")
        expanded = getattr(unit, "expanded_is_a", ()) or ()
        cls_name = getattr(getattr(unit, "cls", None), "__name__", "").lower()
        t_str = str(target)
        if type_name == t_str:
            return True
        if t_str in expanded:
            return True
        if cls_name and cls_name == t_str.lower():
            return True
        return False

    @staticmethod
    def _unit_matches_targets(unit, targets):
        """判定 unit 是否匹配 phase_targets 列表。

        正向项（任一命中即可）：
        1. 精确 type_name 匹配
        2. is_a 继承链匹配（包括 expanded_is_a）
        3. 基类类别匹配（如 worker/soldier/building/effect）

        排除项以 ``-`` 前缀书写（如 ``-building``）：命中排除项的单位不匹配。
        仅写排除项时（如 ``phase_targets -building``），表示除排除项外的所有单位。
        正向项与排除项可同时使用（如 ``phase_targets soldier -footman``）。
        """
        if not targets:
            return True
        try:
            includes = []
            excludes = []
            for t in targets:
                t_str = str(t)
                if t_str.startswith("-"):
                    excludes.append(t_str[1:])
                else:
                    includes.append(t_str)
            if includes and not any(
                Phase._unit_matches_single_target(unit, t) for t in includes
            ):
                return False
            if excludes and any(
                Phase._unit_matches_single_target(unit, t) for t in excludes
            ):
                return False
            return True
        except Exception:
            return False

    @classmethod
    def _iter_phase_bonus_groups(cls):
        """Yield ``(bonus_args, targets)`` for this phase.

        Prefers ``phase_bonus_groups``; falls back to legacy flat
        ``phase_bonus`` + ``phase_targets``.
        """
        groups = getattr(cls, "phase_bonus_groups", None) or ()
        if groups:
            for bonus, targets in groups:
                yield list(bonus or ()), list(targets or ())
            return
        bonus_args = list(getattr(cls, "phase_bonus", ()) or ())
        if bonus_args:
            yield bonus_args, list(cls._phase_bonus_target_list())

    @classmethod
    def upgrade_player(cls, player):
        """研究完成时被 ResearchOrder 调用。"""
        groups = list(cls._iter_phase_bonus_groups())

        if groups:
            if not hasattr(player, "_phase_bonus_pool"):
                player._phase_bonus_pool = []
            cost_stats = {
                "cost", "production_cost", "time_cost", "population_cost",
                "production_time", "production_qty",
            }
            for bonus_args, targets in groups:
                if not bonus_args:
                    continue
                # 若设置了正向 phase_targets 且 bonus 中有成本类项目，给一次性警告。
                # 仅写排除项（如 ``phase_targets -building``）是常见写法：全局减费 +
                # 仅对非建筑叠战斗属性，不算配置错误。
                if targets and cls._targets_have_positive_includes(targets):
                    cost_items = [
                        bonus_args[i] for i in range(0, len(bonus_args), 2)
                        if i < len(bonus_args) and bonus_args[i] in cost_stats
                    ]
                    if cost_items and cls.type_name not in _PHASE_COST_TARGET_WARNED:
                        _PHASE_COST_TARGET_WARNED.add(cls.type_name)
                        warning(
                            "phase %s: phase_targets is set but cost-type bonuses "
                            "(%s) are applied at player level globally and are NOT "
                            "filtered by phase_targets",
                            cls.type_name, ",".join(cost_items),
                        )

                cls._apply_phase_bonus_to_player(player, bonus_args)
                cls._apply_phase_bonus_to_existing_units(player, bonus_args, targets)
                # Cost/time_cost already went to player-level. Storing them in
                # the pool too makes merge_pool_time_for_type / merge_pool_cost
                # apply the same -5 twice (feudal footman 12s → 2s, skip 2/8).
                cls._store_non_cost_pool_entry(player, bonus_args, targets)

        if cls.type_name not in player.upgrades:
            player.upgrades.append(cls.type_name)
        player.current_phase = cls.type_name
        apply_faction_on_phase_effects(player, cls.type_name)
        refresh_faction_age_cost_discounts(player)

        if int(getattr(cls, "units_auto_upgrade", 0) or 0):
            cls._auto_upgrade_units(player)

        try:
            for unit in list(player.units):
                if hasattr(unit, "update_weapons"):
                    unit.update_weapons()
                if hasattr(unit, "update_armors"):
                    unit.update_armors()
        except Exception as e:
            warning("Error refreshing weapons/armors after phase %s: %s",
                    cls.type_name, str(e))

    @classmethod
    def _apply_phase_bonus_to_existing_units(cls, player, bonus_args, targets=()):
        """把 phase bonus 中的非成本项应用到所有现有（可选过滤后的）单位。"""
        non_cost_args = cls._filter_out_cost_args(bonus_args)
        if not non_cost_args:
            return
        for unit in list(player.units):
            if targets and not cls._unit_matches_targets(unit, targets):
                continue
            try:
                cls.effect_bonus(unit, 0, *non_cost_args, phase=True)
            except Exception as e:
                warning("Error applying phase bonus to unit %s: %s",
                        getattr(unit, "type_name", unit), str(e))

    @classmethod
    def _apply_phase_bonus_to_player(cls, player, bonus_args):
        """把 phase_bonus 中的成本类项目累积到 player 级别属性。

        非成本项（mdg/rdg/sight_range 等）由 _apply_phase_bonus_to_existing_units
        调用 effect_bonus 处理。这里仅处理 cost / time_cost / population_cost /
        production_cost / production_time / production_qty。

        cost / time_cost / population_cost 写入 phase_* 专用字段，供 ComplexOrder
        与各订单在无 can_use 关联时仍能应用；避免与科技累加到 cost_bonus 的通路重复计算。
        """
        if not hasattr(player, "phase_cost_bonus"):
            player.phase_cost_bonus = [0] * MAX_NB_OF_RESOURCE_TYPES
        if not hasattr(player, "phase_cost_percent_bonus"):
            player.phase_cost_percent_bonus = [0.0] * MAX_NB_OF_RESOURCE_TYPES

        i = 0
        while i < len(bonus_args):
            stat = bonus_args[i]
            if i + 1 >= len(bonus_args):
                break
            value = bonus_args[i + 1]

            if stat == "cost":
                cls._add_list_bonus_to_player(
                    player, "phase_cost_bonus", "phase_cost_percent_bonus",
                    value, scale=PRECISION
                )
            elif stat == "production_cost":
                if not hasattr(player, "production_cost_bonus"):
                    player.production_cost_bonus = [0] * MAX_NB_OF_RESOURCE_TYPES
                if not hasattr(player, "production_cost_percent_bonus"):
                    player.production_cost_percent_bonus = [0.0] * MAX_NB_OF_RESOURCE_TYPES
                cls._add_list_bonus_to_player(
                    player, "production_cost_bonus",
                    "production_cost_percent_bonus", value, scale=PRECISION
                )
            elif stat == "time_cost":
                cls._add_scalar_bonus_to_player(
                    player, "phase_time_cost_bonus", "phase_time_cost_percent_bonus", value
                )
            elif stat == "population_cost":
                cls._add_scalar_bonus_to_player(
                    player, "phase_population_cost_bonus",
                    "phase_population_cost_percent_bonus", value
                )
            elif stat == "production_time":
                cls._add_scalar_bonus_to_player(
                    player, "production_time_bonus",
                    "production_time_percent_bonus", value
                )
            elif stat == "production_qty":
                cls._add_scalar_bonus_to_player(
                    player, "production_qty_bonus",
                    "production_qty_percent_bonus", value
                )
            i += 2

    @staticmethod
    def _filter_out_cost_args(bonus_args):
        """从 phase_bonus 参数列表中剔除已被 _apply_phase_bonus_to_player 处理的项。"""
        cost_stats = {
            "cost", "production_cost", "time_cost", "population_cost",
            "production_time", "production_qty",
        }
        result = []
        i = 0
        while i < len(bonus_args):
            stat = bonus_args[i]
            if i + 1 >= len(bonus_args):
                break
            value = bonus_args[i + 1]
            if stat not in cost_stats:
                result.extend([stat, value])
            i += 2
        return result

    @classmethod
    def _store_non_cost_pool_entry(cls, player, bonus_args, targets):
        """Keep combat stats for future units; cost stats stay player-level only."""
        non_cost = cls._filter_out_cost_args(list(bonus_args or ()))
        if not non_cost:
            return
        pool = getattr(player, "_phase_bonus_pool", None)
        if pool is None:
            player._phase_bonus_pool = []
            pool = player._phase_bonus_pool
        pool.append((non_cost, list(targets or ())))

    @staticmethod
    def _add_list_bonus_to_player(player, abs_attr, percent_attr, value, scale=1):
        """为列表型属性（如 player.cost_bonus）加上多资源加成值。"""
        try:
            value_str = str(value)
            is_percent = value_str.endswith("%")
            if is_percent:
                tokens = value_str.rstrip("%").split()
                values = [float(v) / 100.0 for v in tokens]
                target = getattr(player, percent_attr)
            else:
                tokens = value_str.split()
                if scale == PRECISION:
                    values = [int(float(v) * PRECISION) for v in tokens]
                else:
                    values = [int(float(v)) for v in tokens]
                target = getattr(player, abs_attr)

            for j, v in enumerate(values):
                if j < len(target):
                    target[j] += v
        except (ValueError, TypeError) as e:
            warning("Error in phase player-level list bonus %s: %s", abs_attr, str(e))

    @staticmethod
    def _add_scalar_bonus_to_player(player, abs_attr, percent_attr, value):
        """为标量型属性（如 player.time_cost_bonus）累加加成值。"""
        try:
            value_str = str(value)
            if value_str.endswith("%"):
                if not hasattr(player, percent_attr):
                    setattr(player, percent_attr, 0.0)
                pv = float(value_str.rstrip("%")) / 100.0
                setattr(player, percent_attr, getattr(player, percent_attr) + pv)
            else:
                if not hasattr(player, abs_attr):
                    setattr(player, abs_attr, 0)
                v = int(float(value_str))
                setattr(player, abs_attr, getattr(player, abs_attr) + v)
        except (ValueError, TypeError) as e:
            warning("Error in phase player-level scalar bonus %s: %s", abs_attr, str(e))

    @staticmethod
    def _filter_args_by_stats(bonus_args, allowed_stats=None, denied_stats=None):
        """从 bonus_args（[stat1, val1, stat2, val2, ...]）里筛选出
        ``stat`` 命中 ``allowed_stats``（若给定）且未命中 ``denied_stats``
        （若给定）的项，按原顺序返回新的扁平列表。
        """
        result = []
        i = 0
        while i < len(bonus_args):
            stat = bonus_args[i]
            if i + 1 >= len(bonus_args):
                break
            value = bonus_args[i + 1]
            if allowed_stats is not None and stat not in allowed_stats:
                i += 2
                continue
            if denied_stats is not None and stat in denied_stats:
                i += 2
                continue
            result.extend([stat, value])
            i += 2
        return result

    @classmethod
    def _iter_pool_entries(cls, unit):
        """遍历 unit.player._phase_bonus_pool，yield 出适用于本单位、且
        已剥离成本类项目的 (non_cost_args,) 列表（元组）。
        """
        player = getattr(unit, "player", None)
        if player is None:
            return
        pool = getattr(player, "_phase_bonus_pool", None)
        if not pool:
            return
        for entry in pool:
            # 兼容老格式：直接是 list；新格式：(bonus_args, targets)
            if isinstance(entry, tuple) and len(entry) == 2:
                bonus_args, targets = entry
            else:
                bonus_args, targets = entry, ()

            if targets and not cls._unit_matches_targets(unit, targets):
                continue

            non_cost_args = cls._filter_out_cost_args(list(bonus_args))
            if not non_cost_args:
                continue
            yield non_cost_args

    @classmethod
    def apply_pool_to_unit(cls, unit):
        """供 Player.add() 调用：为新加入的单位应用所有已激活时代的非成本、
        且非"武器/护甲会重置"的加成。

        武器/护甲会重置的字段（mdg、rdg、mdf、rdf、相关 cd/range/crit 等）
        交给单位自己的 ``update_weapons`` / ``update_armors``（实际是
        :meth:`apply_pool_weapon_subset_to_unit` /
        :meth:`apply_pool_armor_subset_to_unit`）在装备/刷新时叠加，
        以避免后续每次刷新装备就把 phase 加成无声丢掉，也避免新单位双重加成。

        例外：**没有武器/护甲实例的单位**（典型是建筑）永远不会走到
        ``update_weapons`` / ``update_armors`` 的重叠加成分支——它们的
        ``_weapon_instances`` 为空且 ``_armor_instance`` 为 None，于是
        ``mdg``/``rdg``/``mdf``/``rdf`` 这类时代加成会被静默丢弃。
        （例如西西里的 Donjon 在封建时代建造时拿不到 +1/+1 护甲和
        5 点远程攻击。）对这类单位，本方法直接补齐武器/护甲子集，
        使其与"在时代之前就已存在"的建筑保持一致。

        每个 pool 条目是 (bonus_args, targets) 元组；若 targets 非空，仅当单位
        匹配时才应用。也兼容老格式（裸列表表示无 targets）。
        """
        denied = WEAPON_CLEARED_STATS | ARMOR_CLEARED_STATS
        for non_cost_args in cls._iter_pool_entries(unit):
            filtered = cls._filter_args_by_stats(non_cost_args, denied_stats=denied)
            if not filtered:
                continue
            # gather_* is stored on the player once; re-applying per new unit would stack.
            if all(
                str(filtered[i]).startswith("gather_time")
                or str(filtered[i]).startswith("gather_qty")
                for i in range(0, len(filtered), 2)
            ):
                continue
            try:
                cls.effect_bonus(unit, 0, *filtered)
            except Exception as e:
                warning("Error applying pooled phase bonus to %s: %s",
                        getattr(unit, "type_name", unit), str(e))

        # 没有武器/护甲实例的单位（建筑）拿不到重叠加成分支，这里补齐，
        # 否则时代攻防/护甲加成会在"时代之后才建成的建筑"上永久丢失。
        if cls._has_no_gear_instances(unit):
            cls.apply_pool_weapon_subset_to_unit(unit)
            cls.apply_pool_armor_subset_to_unit(unit)

    @staticmethod
    def _has_no_gear_instances(unit):
        """True 当单位既没有武器实例也没有护甲实例（典型是建筑）。

        这类单位的 ``update_weapons`` / ``update_armors`` 会直接 return，
        因此 phase 的武器/护甲加成必须由 :meth:`apply_pool_to_unit` 补齐。
        """
        weapons = getattr(unit, "_weapon_instances", None)
        armor = getattr(unit, "_armor_instance", None)
        return not weapons and not armor

    @classmethod
    def apply_pool_weapon_subset_to_unit(cls, unit):
        """供 ``Unit.update_weapons`` / 武器装备/切换流程在末尾调用：
        重新把已激活时代的"武器相关"加成叠加到单位上。

        因为 :meth:`Unit._clear_weapon_attributes` 会把 ``mdg``/``rdg`` 等
        清回 base，再由武器自己 ``apply_to_unit`` 涂上武器值，
        所以紧接着把 pool 中的对应字段加回来，phase 加成才不会被擦除。
        """
        for non_cost_args in cls._iter_pool_entries(unit):
            filtered = cls._filter_args_by_stats(
                non_cost_args, allowed_stats=WEAPON_CLEARED_STATS
            )
            if not filtered:
                continue
            try:
                cls.effect_bonus(unit, 0, *filtered)
            except Exception as e:
                warning(
                    "Error re-applying weapon-subset phase bonus to %s: %s",
                    getattr(unit, "type_name", unit), str(e),
                )

    @classmethod
    def apply_pool_armor_subset_to_unit(cls, unit):
        """供 ``Unit.update_armors`` / 护甲装备流程在末尾调用：
        重新把已激活时代的"护甲相关"加成（``mdf``/``rdf`` 等）叠加到单位上。
        """
        for non_cost_args in cls._iter_pool_entries(unit):
            filtered = cls._filter_args_by_stats(
                non_cost_args, allowed_stats=ARMOR_CLEARED_STATS
            )
            if not filtered:
                continue
            try:
                cls.effect_bonus(unit, 0, *filtered)
            except Exception as e:
                warning(
                    "Error re-applying armor-subset phase bonus to %s: %s",
                    getattr(unit, "type_name", unit), str(e),
                )

    @classmethod
    def _auto_upgrade_units(cls, player):
        """对与本次时代关联的单位执行瞬时形态升级。

        判定规则（避免误升纯手动建造的形态链，如 townhall→keep→castle、
        scouttower→guardtower 等）：
          - 单位必须有 ``can_upgrade_to`` 列表；
          - 仅当 ``can_upgrade_to`` 中存在某个目标，其 ``requirements`` 列表
            显式包含本次研究完成的时代名（``cls.type_name``）时，才视为
            "该形态升级与本次时代推进绑定"，进而免费瞬时升级。
          - 若多个目标命中，按 ``can_upgrade_to`` 中出现的先后顺序选择
            第一个命中的目标。
          - 若设置了 ``phase_targets``，仍按既有规则先做单位过滤。

        这样做后，把某个形态升级"挂"到时代上的方式很直观：在目标形态的
        ``requirements`` 里追加本时代名即可（例如让 ``swordsman`` 在
        ``castle_age`` 后自动取代 ``footman``：在 ``swordsman`` 上写
        ``requirements castle_age``）。
        """
        from .definitions import rules
        phase_name = cls.type_name
        # Multi-group: union of targets; empty targets in any group = no filter
        groups = list(cls._iter_phase_bonus_groups())
        if groups:
            targets = []
            unrestricted = False
            for _bonus, t in groups:
                if not t:
                    unrestricted = True
                    break
                targets.extend(t)
            if unrestricted:
                targets = []
            else:
                # unique, keep order
                seen = set()
                uniq = []
                for t in targets:
                    if t not in seen:
                        seen.add(t)
                        uniq.append(t)
                targets = uniq
        else:
            targets = list(cls._phase_bonus_target_list())
        for unit in list(player.units):
            if targets and not cls._unit_matches_targets(unit, targets):
                continue
            target_names = getattr(unit, "can_upgrade_to", ()) or ()
            if not target_names:
                continue
            if not isinstance(target_names, (list, tuple)):
                target_names = [target_names]

            chosen_cls = None
            chosen_name = None
            for target_name in target_names:
                candidate = rules.unit_class(target_name)
                if candidate is None:
                    continue
                if int(getattr(candidate, "no_auto_upgrade", 0) or 0):
                    # Elite / optional final upgrades stay manual (paid upgrade_to).
                    continue
                if int(getattr(candidate, "line_upgrade", 0) or 0):
                    # DE-style: unlocked by researching the form, not by age alone.
                    continue
                from .worldrequirements import has_phase_as_simple_requirement

                requirements = getattr(candidate, "requirements", ()) or ()
                if has_phase_as_simple_requirement(requirements, phase_name):
                    chosen_cls = candidate
                    chosen_name = target_name
                    break

            if chosen_cls is None:
                # 该单位的形态升级与本时代无关，不做处理。
                continue
            try:
                cls._instant_morph(unit, chosen_cls)
            except Exception as e:
                warning("Error auto-upgrading %s to %s: %s",
                        getattr(unit, "type_name", unit), chosen_name, str(e))

    @staticmethod
    def _instant_morph(unit, target_cls):
        """瞬时把单位变形为 target_cls，跳过资源/时间消耗。

        参考 UpgradeToOrder.complete() 的实现，但不收取任何代价。
        """
        player = unit.player
        place = unit.place
        x, y = unit.x, unit.y
        old_hp = getattr(unit, "hp", 0)
        old_hp_max = getattr(unit, "hp_max", 0) or 1
        hp_ratio = max(0.0, min(1.0, old_hp / old_hp_max))
        try:
            blocked_exit = getattr(unit, "blocked_exit", None)
        except Exception:
            blocked_exit = None

        try:
            unit.notify("upgrade_to,%s" % unit.world.get_next_id(increment=False))
        except Exception:
            pass
        old_unit = unit
        old_unit.delete()

        new_unit = target_cls(player, place, x, y)
        try:
            if blocked_exit and hasattr(new_unit, "block"):
                new_unit.block(blocked_exit)
        except Exception:
            pass
        try:
            new_unit.hp = max(1, int(new_unit.hp_max * hp_ratio))
        except Exception:
            pass
        # 把旧单位携带的物品转移到新单位（避免时代升级后物品消失）
        try:
            if hasattr(old_unit, "transfer_inventory_to"):
                old_unit.transfer_inventory_to(new_unit)
        except Exception:
            pass
        try:
            new_unit.notify("complete")
        except Exception:
            pass
        return new_unit


def is_a_phase(o):
    """Phase 探测器，类似 worldupgrade.is_an_upgrade。"""
    return isinstance(o, type) and issubclass(o, Phase)
