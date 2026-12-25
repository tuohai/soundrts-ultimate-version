"""
工具函数和辅助方法模块
"""

from .. import msgparts as mp
from ..definitions import style, rules, _raw_class_attr


def display_class_names(type_class, context, rules=None):
    """解析属性详情界面应显示的 class 名称列表。

    可装备物品（rules 里 class item + equippable_as_weapon/armor）在武器/护甲
    详情中应显示 weapon/armor，而不是 item。
    """
    if context == "weapon" and getattr(type_class, "equippable_as_weapon", 0):
        return ["weapon"]
    if context == "armor" and getattr(type_class, "equippable_as_armor", 0):
        return ["armor"]

    raw = getattr(type_class, "class", None)
    if isinstance(raw, (list, tuple)):
        names = list(raw)
    elif raw:
        names = [raw]
    else:
        names = []

    if names and names != ["item"]:
        return names

    if rules is not None:
        is_a = getattr(type_class, "is_a", ()) or ()
        if not isinstance(is_a, (list, tuple)):
            is_a = [is_a]
        for parent in is_a:
            parent_class = rules.get(parent, "class")
            if not parent_class:
                continue
            parent_name = (
                parent_class[0]
                if isinstance(parent_class, (list, tuple))
                else parent_class
            )
            if parent_name in ("weapon", "armor"):
                return [parent_name]

    return names


def format_class_text(type_class, context, rules=None):
    """将 class 名称列表格式化为属性界面用的语音文本。"""
    class_names = display_class_names(type_class, context, rules)
    if not class_names:
        return []

    class_text = []
    for class_type in class_names:
        class_title = style.get(class_type, "title")
        if class_title:
            if isinstance(class_title, list):
                class_text.extend(class_title)
            else:
                class_text.append(str(class_title))
        else:
            class_text.append(str(class_type))
        class_text.extend(mp.COMMA)
    if class_text and class_text[-1] in mp.COMMA:
        class_text = class_text[:-1]
    return class_text


STAT_TTS_NAMES = {
    "hp": mp.HIT_POINTS,
    "hp_max": mp.MAX_HIT_POINTS,
    "hp_regen": mp.HP_REGEN_NAME,
    "shield": mp.SHIELD,
    "shield_max": mp.SHIELD_MAX,
    "shield_regen": mp.SHIELD_REGEN,
    "shield_regen_cd": mp.SHIELD_REGEN_CD,
    "shield_regen_ready": mp.SHIELD_REGEN_READY,
    "mdg": mp.MELEE_DAMAGE_NAME,
    "rdg": mp.RANGED_DAMAGE_NAME,
    "mdf": mp.MELEE_DEFENSE_NAME,
    "rdf": mp.RANGED_DEFENSE_NAME,
    "menace": mp.MENACE,
    "menace_mult": mp.MENACE_MULT,
    "speed": mp.MOVE_SPEED,
    "sight_range": mp.SIGHT_RANGE_NAME,
    "mdg_range": mp.MELEE_RANGE_NAME,
    "rdg_range": mp.RANGED_RANGE_NAME,
    "mdg_cd": mp.MELEE_COOLDOWN_NAME,
    "rdg_cd": mp.RANGED_COOLDOWN_NAME,
            "mdg_ready": mp.MDG_READY,
    "rdg_ready": mp.RDG_READY,
    "damage_seq": mp.DAMAGE_SEQ_RDG,
    "mdg_seq_times": mp.DAMAGE_SEQ_MDG,
    "rdg_seq_times": mp.DAMAGE_SEQ_RDG,
    "mdg_hit_rate": mp.MDG_COVER,
    "rdg_hit_rate": mp.RDG_COVER,
    "mdg_dodge_rate": mp.MDG_DODGE,
    "rdg_dodge_rate": mp.RDG_DODGE,
    "mdg_minimal_range": mp.MDG_MINIMAL_RANGE,
    "rdg_minimal_range": mp.RDG_MINIMAL_RANGE,
    "mdg_splash": mp.MDG_SPLASH,
    "rdg_splash": mp.RDG_SPLASH,
    "mdg_splash_decay_min": mp.MDG_SPLASH_DECAY_MIN,
    "rdg_splash_decay_min": mp.RDG_SPLASH_DECAY_MIN,
    "mdg_radius": mp.MDG_RADIUS,
    "rdg_radius": mp.RDG_RADIUS,
    "minimal_mdg": mp.MDG_MINIMAL_DAMAGE,
    "minimal_rdg": mp.RDG_MINIMAL_DAMAGE,
    "minimal_damage": mp.MINIMAL_DAMAGE,
    "mana": mp.MANA_NAME,
    "mana_max": mp.MAX_MANA_NAME,
    "mana_regen": mp.MANA_REGEN_NAME,
    "gather_time": mp.GATHER_TIME_NAME,
    "gather_qty": mp.GATHER_QUANTITY_NAME,
    "gather_rate": mp.GATHER_RATE_NAME,
    "carry_capacity": mp.CARRY_CAPACITY_NAME,
    "production_type": mp.PRODUCTION_TYPE,
    "production_time": mp.PRODUCTION_TIME_NAME,
    "production_qty": mp.PRODUCTION_QUANTITY_NAME,
    "production_cost": mp.COST,
    "resource_type": mp.RESOURCE_TYPE,
    "extraction_time": mp.EXTRACTION_TIME,
    "extraction_qty": mp.EXTRACTION_QTY,
    "resource_volume_max": mp.RESOURCE_VOLUME_MAX,
    "resource_volume_start": mp.RESOURCE_VOLUME_START,
    "resource_regen": mp.RESOURCE_REGEN,
    "cost": mp.COST_NAME,
    "time_cost": mp.TIME_COST_NAME,
    "population_cost": mp.POPULATION_COST_NAME,
    "population_provided": mp.POPULATION_PROVIDED,
    "space": mp.SPACE,
    "heal": mp.HEAL_LEVEL,
    "heal_level": mp.HEAL_LEVEL,
    "heal_cd": mp.HEAL_CD,
    "heal_radius": mp.HEAL_RADIUS,
    "heal_range": mp.HEAL_RANGE,
    "heal_ready": mp.HEAL_READY,
    "harm": mp.HARM_LEVEL,
    "harm_level": mp.HARM_LEVEL,
    "harm_cd": mp.HARM_CD,
    "harm_radius": mp.HARM_RADIUS,
    "harm_range": mp.HARM_RANGE,
    "harm_ready": mp.HARM_READY,
    "hp_regen_cd": mp.HP_REGEN_CD,
    "hp_regen_ready": mp.HP_REGEN_READY,
    "mana_regen_cd": mp.MANA_REGEN_CD,
    "mana_regen_ready": mp.MANA_REGEN_READY,
    "buff_radius": mp.BUFF_RADIUS,
    "armor": mp.MELEE_DEFENSE,
    "damage": mp.MELEE_DAMAGE,
    "range": mp.RANGED_RANGE,
    "provides_build_field": mp.PROVIDES_BUILD_FIELD,
    "requires_build_field": mp.REQUIRES_BUILD_FIELD,
    "build_field_radius": mp.BUILD_FIELD_RADIUS,
    "build_mode": mp.BUILD_MODE,
    "self_constructs": mp.SELF_CONSTRUCTS,
    "build_sacrifices_worker": mp.BUILD_SACRIFICES_WORKER,
    "is_buildable_anywhere": mp.IS_BUILDABLE_ANYWHERE,
    "is_addon": mp.IS_ADDON,
    "addon_host_types": mp.ADDON_HOST_TYPES,
    "can_have_addon": mp.CAN_HAVE_ADDON,
    "addon_max": mp.ADDON_MAX,
    "build_field_persists": mp.BUILD_FIELD_PERSISTS,
    "build_field_spreads": mp.BUILD_FIELD_SPREADS,
    "build_field_spread_squares": mp.BUILD_FIELD_SPREAD_SQUARES,
    "requires_build_field_on_square": mp.REQUIRES_BUILD_FIELD_ON_SQUARE,
    "loses_power_without_field": mp.LOSES_POWER_WITHOUT_FIELD,
    "requires_deposit": mp.REQUIRES_DEPOSIT,
    # 等级成长属性（LEVEL_UP_STAT_ATTRS）
    "revival_time": mp.REVIVAL_TIME,
    "mdg_crit": mp.MDG_CRIT,
    "rdg_crit": mp.RDG_CRIT,
    "mdg_minimal_damage": mp.MDG_MINIMAL_DAMAGE,
    "rdg_minimal_damage": mp.RDG_MINIMAL_DAMAGE,
    "mdg_delay": mp.MDG_DELAY,
    "rdg_delay": mp.RDG_DELAY,
    "projectile_speed": mp.PROJECTILE_SPEED,
    "mdg_projectile_speed": mp.MDG_PROJECTILE_SPEED,
    "rdg_projectile_speed": mp.RDG_PROJECTILE_SPEED,
    "mdg_status_duration": mp.MDG_STATUS_DURATION,
    "rdg_status_duration": mp.RDG_STATUS_DURATION,
    "charge_mdg": mp.CHARGE_MDG,
    "charge_rdg": mp.CHARGE_RDG,
    "charge_mdg_dist": mp.CHARGE_MDG_DIST,
    "charge_rdg_dist": mp.CHARGE_RDG_DIST,
    "charge_mdg_min_dist": mp.CHARGE_MDG_MIN_DIST,
    "charge_rdg_min_dist": mp.CHARGE_RDG_MIN_DIST,
    "charge_mdg_cd": mp.CHARGE_MDG_CD,
    "charge_rdg_cd": mp.CHARGE_RDG_CD,
    "charge_mdg_splash": mp.CHARGE_MDG_SPLASH,
    "charge_rdg_splash": mp.CHARGE_RDG_SPLASH,
    "charge_mdg_radius": mp.CHARGE_MDG_RADIUS,
    "charge_rdg_radius": mp.CHARGE_RDG_RADIUS,
    "charge_mdg_splash_decay_min": mp.CHARGE_MDG_SPLASH_DECAY_MIN,
    "charge_rdg_splash_decay_min": mp.CHARGE_RDG_SPLASH_DECAY_MIN,
    "op_charge_mdg": mp.OP_CHARGE_MDG,
    "op_charge_rdg": mp.OP_CHARGE_RDG,
    "op_charge_mdg_dist": mp.OP_CHARGE_MDG_DIST,
    "op_charge_rdg_dist": mp.OP_CHARGE_RDG_DIST,
    "op_charge_mdg_cd": mp.OP_CHARGE_MDG_CD,
    "op_charge_rdg_cd": mp.OP_CHARGE_RDG_CD,
    "exp_dgf": mp.EXP_DGF,
    "exp_hp_cost": mp.EXP_HP_COST,
    "forced_damage": mp.FORCED_DAMAGE,
    "mdg_crit_rate": mp.MDG_CRIT_RATE,
    "rdg_crit_rate": mp.RDG_CRIT_RATE,
    "mdg_piercing": mp.MDG_PIERCING,
    "rdg_piercing": mp.RDG_PIERCING,
    "mdf_piercing": mp.MDF_PIERCING,
    "rdf_piercing": mp.RDF_PIERCING,
    "mdg_piercing_rate": mp.MDG_PIERCING_RATE,
    "rdg_piercing_rate": mp.RDG_PIERCING_RATE,
    "mdf_crit_rate": mp.MDF_CRIT_RATE,
    "rdf_crit_rate": mp.RDF_CRIT_RATE,
    "mdg_vs": mp.MDG_VS,
    "rdg_vs": mp.RDG_VS,
    "mdf_vs": mp.MDF_VS,
    "rdf_vs": mp.RDF_VS,
    "mdg_range_vs": mp.MDG_RANGE_VS,
    "rdg_range_vs": mp.RDG_RANGE_VS,
    "mdg_minimal_range_vs": mp.MDG_MINIMAL_RANGE_VS,
    "rdg_minimal_range_vs": mp.RDG_MINIMAL_RANGE_VS,
    "mdg_ready_vs": mp.MDG_READY_VS,
    "rdg_ready_vs": mp.RDG_READY_VS,
    "mdg_cd_vs": mp.MDG_CD_VS,
    "rdg_cd_vs": mp.RDG_CD_VS,
    "mdg_hit_rate_vs": mp.MDG_COVER_VS,
    "rdg_hit_rate_vs": mp.RDG_COVER_VS,
    "mdg_dodge_rate_vs": mp.MDG_DODGE_VS,
    "rdg_dodge_rate_vs": mp.RDG_DODGE_VS,
    "speed_vs": mp.SPEED_VS,
    "mdg_crit_vs": mp.MDG_CRIT_VS,
    "rdg_crit_vs": mp.RDG_CRIT_VS,
    "mdg_crit_rate_vs": mp.MDG_CRIT_RATE_VS,
    "rdg_crit_rate_vs": mp.RDG_CRIT_RATE_VS,
    "mdf_crit_rate_vs": mp.MDF_CRIT_RATE_VS,
    "rdf_crit_rate_vs": mp.RDF_CRIT_RATE_VS,
    "mdg_piercing_vs": mp.MDG_PIERCING_VS,
    "rdg_piercing_vs": mp.RDG_PIERCING_VS,
    "mdg_piercing_rate_vs": mp.MDG_PIERCING_RATE_VS,
    "rdg_piercing_rate_vs": mp.RDG_PIERCING_RATE_VS,
    "mdf_piercing_vs": mp.MDF_PIERCING_VS,
    "rdf_piercing_vs": mp.RDF_PIERCING_VS,
    "charge_mdg_vs": mp.CHARGE_MDG_VS,
    "charge_rdg_vs": mp.CHARGE_RDG_VS,
    "charge_mdg_splash_vs": mp.CHARGE_MDG_SPLASH_VS,
    "charge_rdg_splash_vs": mp.CHARGE_RDG_SPLASH_VS,
    "charge_mdg_splash_decay_min_vs": mp.CHARGE_MDG_SPLASH_DECAY_MIN_VS,
    "charge_rdg_splash_decay_min_vs": mp.CHARGE_RDG_SPLASH_DECAY_MIN_VS,
    "charge_mdg_radius_vs": mp.CHARGE_MDG_RADIUS_VS,
    "charge_rdg_radius_vs": mp.CHARGE_RDG_RADIUS_VS,
    "op_charge_mdg_vs": mp.OP_CHARGE_MDG_VS,
    "op_charge_rdg_vs": mp.OP_CHARGE_RDG_VS,
    "menace_vs": mp.MENACE_VS,
    "menace_mult_vs": mp.MENACE_MULT_VS,
    "cover_vs": mp.COVER_VS,
    "dodge_vs": mp.DODGE_VS,
    "kill_resource": mp.KILL_RESOURCE,
    "kill_resource_vs": mp.KILL_RESOURCE_VS,
    "gather_byproduct": mp.GATHER_BYPRODUCT,
    "mdg_pierce_line": mp.MDG_PIERCE_LINE,
    "rdg_pierce_line": mp.RDG_PIERCE_LINE,
    "mdg_pierce_width": mp.MDG_PIERCE_WIDTH,
    "rdg_pierce_width": mp.RDG_PIERCE_WIDTH,
    "mdg_pierce_max": mp.MDG_PIERCE_MAX,
    "rdg_pierce_max": mp.RDG_PIERCE_MAX,
    "mdg_pierce_decay": mp.MDG_PIERCE_DECAY,
    "rdg_pierce_decay": mp.RDG_PIERCE_DECAY,
    "mdg_bounce": mp.MDG_BOUNCE,
    "rdg_bounce": mp.RDG_BOUNCE,
    "mdg_bounce_range": mp.MDG_BOUNCE_RANGE,
    "rdg_bounce_range": mp.RDG_BOUNCE_RANGE,
    "mdg_bounce_decay": mp.MDG_BOUNCE_DECAY,
    "rdg_bounce_decay": mp.RDG_BOUNCE_DECAY,
    "spawns_unit": mp.SPAWNS_UNIT,
    "larva_spawn_time": mp.LARVA_SPAWN_TIME,
    "larva_cap": mp.LARVA_CAP,
    "spawn_player_cap": mp.SPAWN_PLAYER_CAP,
    "spawn_immediate": mp.SPAWN_IMMEDIATE,
    "claimable": mp.CLAIMABLE,
    "can_herd": mp.CAN_HERD,
    "storable_resource_types": mp.STORABLE_RESOURCE_TYPES,
    "gather_slots": mp.GATHER_SLOTS,
    "gather_max_workers": mp.GATHER_MAX_WORKERS,
    "gather_trip_interval_ms": mp.GATHER_TRIP_INTERVAL,
    "is_an_extractor": mp.IS_AN_EXTRACTOR,
    "depleted_production_qty": mp.DEPLETED_PRODUCTION_QTY,
    "deposit_volume": mp.DEPOSIT_VOLUME,
    "upkeep_tiers": mp.UPKEEP_TIERS,
    "upkeep_resources": mp.UPKEEP_RESOURCES,
    "is_revivable": mp.IS_REVIVABLE,
    "revival_cost": mp.REVIVAL_COST,
    "xp_thresholds": mp.XP_THRESHOLDS,
    "heal_mana_cost": mp.HEAL_MANA_COST,
    "mana_start": mp.MANA_START,
    "shield_start": mp.SHIELD_START,
    "burn_damage": mp.BURN_DAMAGE,
    "burn_interval": mp.BURN_INTERVAL,
    "burn_hp_threshold_pct": mp.BURN_HP_THRESHOLD_PCT,
    "bash_chance_percent": mp.BASH_CHANCE_PERCENT,
    "bash_damage_bonus": mp.BASH_DAMAGE_BONUS,
    "bash_stun_ms": mp.BASH_STUN_DURATION,
    "bash_stun_buff": mp.BASH_STUN_BUFF,
    "cleave_percent": mp.CLEAVE_PERCENT,
    "cleave_radius": mp.CLEAVE_RADIUS,
    "lifesteal_percent": mp.LIFESTEAL_PERCENT,
    "reflect_percent": mp.REFLECT_PERCENT,
    "miss_chance_percent": mp.MISS_CHANCE_PERCENT,
    "spell_vuln_percent": mp.SPELL_VULN_PERCENT,
    "damage_taken_percent": mp.DAMAGE_TAKEN_PERCENT,
    "attack_slow_percent": mp.ATTACK_SLOW_PERCENT,
    "speed_slow_percent": mp.SPEED_SLOW_PERCENT,
    "block_ranged": mp.BLOCK_RANGED,
    "block_regen": mp.BLOCK_REGEN,
    "stop_actions": mp.STOP_ACTIONS,
    "invulnerable": mp.INVULNERABLE,
    "rooted": mp.ROOTED,
    "true_sight": mp.TRUE_SIGHT,
    "explode_harm": mp.EXPLODE_HARM,
    "explode_radius": mp.EXPLODE_RADIUS,
    "aura_radius": mp.AURA_RADIUS,
    "aura_buffs": mp.AURA_BUFFS,
    "aura_buff": mp.AURA_BUFFS,
    "aura_enemy": mp.AURA_ENEMY,
    "aura_include_self": mp.AURA_INCLUDE_SELF,
    "debuffs": mp.DEBUFFS,
    "debuff_radius": mp.DEBUFF_RADIUS,
    "can_change_to": mp.CAN_CHANGE_TO,
    "can_merge_into": mp.CAN_MERGE_INTO,
    "merge_time": mp.MERGE_TIME,
    "morph_as_train": mp.MORPH_AS_TRAIN,
    "packable": mp.PACKABLE,
    "spawn_packed": mp.SPAWN_PACKED,
    "unpack_time": mp.UNPACK_TIME,
    "pack_time": mp.PACK_TIME,
    "packed_mdf": mp.PACKED_MDF,
    "packed_rdf": mp.PACKED_RDF,
    "transport_passenger_types": mp.TRANSPORT_PASSENGER_TYPES,
    "building_land": mp.BUILDING_LAND_TYPE,
    "hp_regen_out_of_combat_delay": mp.HP_REGEN_OUT_OF_COMBAT_DELAY,
    "mana_regen_out_of_combat_delay": mp.MANA_REGEN_OUT_OF_COMBAT_DELAY,
    "invisible": mp.INVISIBLE_EFFECT,
}


def _normalize_title_part(part):
    text = str(part)
    if text.isdigit():
        return int(text)
    return text


def _style_title_msg(type_name):
    """将 rules/style 类型名转为 TTS 消息列表。"""
    title = style.get(type_name, "title")
    if title:
        if isinstance(title, list):
            return [_normalize_title_part(part) for part in title]
        return [_normalize_title_part(title)]
    return [str(type_name)]


def get_stat_tts_name(stat):
    """将属性名转换为 TTS 消息 ID 列表（具体语言由 ui/tts.txt 决定）。"""
    if stat in STAT_TTS_NAMES:
        return STAT_TTS_NAMES[stat]
    # ``mdg_vs.building`` / ``rdg_vs.ship`` — load_bonus / passenger_bonus dotted vs
    if isinstance(stat, str) and "." in stat:
        base, target = stat.split(".", 1)
        if base.endswith("_vs") and target:
            vs_const = getattr(mp, base.upper(), None)
            if vs_const is not None:
                vs_label = list(vs_const)
            else:
                root = base[:-3]
                root_name = STAT_TTS_NAMES.get(root, [root])
                vs_label = list(root_name) + list(mp.VERSUS)
            return vs_label + [" "] + _style_title_msg(target)
    # Plain ``mdg_vs`` / ``rdg_vs`` (effect bonus rows) — same labels as dotted form.
    if isinstance(stat, str) and stat.endswith("_vs"):
        vs_const = getattr(mp, stat.upper(), None)
        if vs_const is not None:
            return list(vs_const)
        root = stat[:-3]
        root_name = STAT_TTS_NAMES.get(root, [root])
        return list(root_name) + list(mp.VERSUS)
    if stat.startswith("gather_time_") and stat != "gather_time":
        deposit_type = stat[len("gather_time_"):]
        return list(mp.GATHER_TIME) + ["_"] + _style_title_msg(deposit_type)
    if stat.startswith("gather_qty_") and stat != "gather_qty":
        deposit_type = stat[len("gather_qty_"):]
        return list(mp.GATHER_QTY) + ["_"] + _style_title_msg(deposit_type)
    if stat.startswith("gather_rate_") and stat != "gather_rate":
        deposit_type = stat[len("gather_rate_"):]
        return list(mp.GATHER_RATE) + ["_"] + _style_title_msg(deposit_type)
    if stat.startswith("carry_capacity_") and stat != "carry_capacity":
        deposit_type = stat[len("carry_capacity_"):]
        return list(mp.CARRY_CAPACITY) + ["_"] + _style_title_msg(deposit_type)
    if stat == "food_deposit_qty":
        return _style_title_msg("resource3") + list(mp.FOOD_DEPOSIT_QTY)
    return [stat]


class AttributeUtils:
    def __init__(self, parent):
        self.parent = parent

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
            "minimal_damage",
            "mdg_crit", "rdg_crit",
            "mdg_piercing", "rdg_piercing",
            "mdg_hit_rate", "rdg_hit_rate",
            "mdg_dodge_rate", "rdg_dodge_rate",
        }
        if isinstance(stat, str):
            base = stat.split(".", 1)[0] if "." in stat else stat
            # ``*_vs`` / ``mdg_vs.building``: match effect_bonus_parse (root in
            # rules.precision_properties → stored × PRECISION).
            if base.endswith("_vs"):
                from ..worldupgrade.effect_bonus_parse import _rules_stat_sets

                precision, _ = _rules_stat_sets()
                return base[:-3] in precision
            if base in precision_stats:
                return True
        return stat in precision_stats


RULES_DETAIL_ATTRS = (
    "can_train",
    "can_build",
    "can_upgrade_to",
    "can_research",
    "can_advance",
    "can_use_tech",
    "can_use_skill",
    "can_gather_deposit",
    "can_gather_building",
)


def _faction_equivalent_dests(faction):
    """Race-table destination type names for *faction* (e.g. ``briton_castle``)."""
    if not faction:
        return set()
    skip = ("class", "is_a", "abstract")
    dests = set()
    for key, val in (rules._dict.get(faction) or {}).items():
        if key in skip:
            continue
        if not isinstance(val, (list, tuple)) or not val:
            continue
        dest = val[0]
        if isinstance(dest, str) and dest:
            dests.add(dest)
    return dests


def _faction_buildable_types(faction):
    """The building types *faction* can actually construct.

    A civ reaches a building through its own units' ``can_build`` lists: the
    race table gives the civ's *types* (``peasant`` -> ``sicilian_villager``),
    and the civ-specific villager then lists the buildings it may raise.
    A civ that cannot raise a building can never research what that building
    researches.
    """
    if not faction:
        return set()
    cache = getattr(rules, "_faction_buildable_types_cache", None)
    if cache is None:
        cache = {}
        setattr(rules, "_faction_buildable_types_cache", cache)
    if faction in cache:
        return cache[faction]
    out = set()
    for dest in _faction_equivalent_dests(faction):
        uc = rules.unit_class(dest)
        if uc is None:
            continue
        for name in (rules.class_rules_attr(uc, "can_build", ()) or ()):
            if isinstance(name, str):
                out.add(name)
    cache[faction] = out
    return out


def is_tech_researchable_by_player(player, tech_name):
    """True if *player*'s civ can research *tech_name* (or already has it).

    Used to filter attribute ``can_use_tech`` lists so foreign unique techs
    (e.g. Chinese rocketry on a Briton scorpion) are not shown. Gameplay
    application still keys off ``player.upgrades`` + ``can_use_tech``.
    """
    if not tech_name:
        return False
    if player is None:
        return True
    upgrades = getattr(player, "upgrades", ()) or ()
    if tech_name in upgrades:
        return True
    forbidden = getattr(player, "forbidden_techs", ()) or ()
    if tech_name in forbidden:
        return False
    try:
        from ..world_civ_bonuses import team_share_research_names

        if tech_name in team_share_research_names(player):
            return True
    except Exception:
        pass
    faction = getattr(player, "faction", None)
    makers = rules.get_direct_makers(tech_name) or ()
    if not makers:
        return False
    race_dests = _faction_equivalent_dests(faction)
    race_skins = rules._race_equivalent_index()
    for maker in makers:
        if maker in race_skins:
            if maker in race_dests:
                return True
            continue
        # The maker is not a race skin of any civ (e.g. the Sicilian Donjon
        # or the Armenian Monastery).  It still only authorizes the tech for
        # the civ that can actually reach it: either the race table maps the
        # maker for this civ (the civ owns a skin of it), or one of the civ's
        # own units lists the maker in ``can_build``.
        mapped = rules.get(faction, maker) if faction else None
        if mapped:
            check = mapped[0]
        else:
            check = maker
            if maker not in _faction_buildable_types(faction):
                # Unreachable for this civ — do not leak a foreign unique tech.
                continue
        uc = rules.unit_class(check)
        if uc is None:
            continue
        if tech_name in (rules.class_rules_attr(uc, "can_research", ()) or ()):
            return True
    return False


def filter_can_use_tech_names(tech_names, player):
    """Keep ``can_use_tech`` entries researchable by *player*'s civilization."""
    if not tech_names:
        return []
    if player is None:
        return list(tech_names)
    return [
        name
        for name in tech_names
        if is_tech_researchable_by_player(player, name)
    ]


def self_authorizing_tech_names(unit_class):
    """The techs that reach *unit_class* through their own target list.

    A filtered ``effect bonus`` row names the unit types it applies to in
    ``effect_bonus_targets``; that list is the sole definition of the row's
    reach, so the targeted unit types need not repeat the tech in their
    ``can_use_tech``.  Such a tech is still a tech the unit enjoys, so the
    attribute panel must show it ("可使用的科技") even though it is not
    listed in ``can_use_tech``.

    Only techs whose target list actually matches the unit are returned, so
    a tech targeting ``farm`` is not shown on a villager.
    """
    if unit_class is None:
        return []
    try:
        from ..worldupgrade.effect_bonus_parse import (
            type_matches_tech_targets,
        )
        from ..definitions import rules as _rules
    except Exception:
        return []

    result = []
    for tech_name in _rules.classnames():
        tech_cls = _rules.unit_class(tech_name)
        if tech_cls is None:
            continue
        if not type_matches_tech_targets(unit_class, tech_cls):
            continue
        result.append(tech_name)
    return result


def can_use_tech_display_names(unit):
    """The tech names the attribute panel lists for *unit*.

    This is ``unit.can_use_tech`` plus the techs that reach the unit through
    their own ``effect_bonus_targets`` list — the farm no longer repeats
    马轭/重犁/轮作 in its ``can_use_tech``, but the panel must still show
    them as techs the farm enjoys.

    The display side and the keyboard-navigation side both call this, so
    their indices stay aligned.
    """
    names = list(getattr(unit, "can_use_tech", ()) or ())
    unit_class = getattr(unit, "model", None) or getattr(unit, "cls", None)
    if unit_class is None:
        type_name = getattr(unit, "type_name", None)
        if type_name:
            try:
                unit_class = rules.unit_class(type_name)
            except Exception:
                unit_class = None
    for extra in self_authorizing_tech_names(unit_class):
        if extra not in names:
            names.append(extra)
    return names


def class_attr_for_detail(unit_class, attr):
    """从 rules 类读取详情界面需要的能力属性（避开 Building 上的 @property）。"""
    if attr == "can_train":
        return rules.class_can_train(unit_class)
    if attr in RULES_DETAIL_ATTRS:
        return _raw_class_attr(unit_class, attr, ())
    value = getattr(unit_class, attr, None)
    if isinstance(value, property):
        return None
    return value


# Stats copied onto type-detail proxies so phase / civ pool bonuses can stack
# (effect_bonus reads/writes instance attrs; class-only values would start at 0).
_DETAIL_BONUS_SEED_STATS = (
    "hp",
    "hp_max",
    "mana",
    "mana_max",
    "speed",
    "sight_range",
    "mdg_vs",
    "rdg_vs",
    "mdf_vs",
    "rdf_vs",
    "mdg_range_vs",
    "rdg_range_vs",
    "mdg_cd_vs",
    "rdg_cd_vs",
    "mdg_hit_rate_vs",
    "rdg_hit_rate_vs",
)


def _copy_class_stat(unit_class, stat):
    if not hasattr(unit_class, stat):
        return None
    value = getattr(unit_class, stat)
    if isinstance(value, property) or callable(value):
        return None
    if isinstance(value, dict):
        return dict(value)
    if isinstance(value, list):
        return list(value)
    if isinstance(value, tuple):
        return tuple(value)
    return value


def apply_player_phase_bonuses_for_detail(temp_unit, unit_class, player):
    """叠上玩家 ``_phase_bonus_pool``（时代/文明 on_phase、研究堆叠等）。

    可训练/可建造类型详情若只读 rules 底数，会漏掉马里民兵穿甲、
    不列颠弓兵射程等实战加成。已造成的单位在 ``Player.add`` 时已应用；
    此处对详情临时单位复用同一套 pool 逻辑。
    """
    if temp_unit is None or unit_class is None or player is None:
        return
    pool = getattr(player, "_phase_bonus_pool", None)
    if not pool:
        return

    from ..worldphase import (
        ARMOR_CLEARED_STATS,
        Phase,
        WEAPON_CLEARED_STATS,
    )

    expanded = set(getattr(unit_class, "expanded_is_a", ()) or ())
    for parent in getattr(unit_class, "is_a", ()) or ():
        expanded.add(parent)
    type_name = getattr(temp_unit, "type_name", None) or getattr(
        unit_class, "type_name", None
    ) or getattr(unit_class, "__name__", "")
    if type_name:
        expanded.add(type_name)
    temp_unit.expanded_is_a = expanded
    temp_unit.player = player

    for stat in WEAPON_CLEARED_STATS | ARMOR_CLEARED_STATS | frozenset(
        _DETAIL_BONUS_SEED_STATS
    ):
        copied = _copy_class_stat(unit_class, stat)
        if copied is None:
            continue
        # Keep hp already set on the proxy unless missing.
        if stat in ("hp", "hp_max", "mana", "mana_max") and getattr(
            temp_unit, stat, None
        ) is not None:
            continue
        setattr(temp_unit, stat, copied)

    try:
        # ``apply_pool_to_unit`` 已经把"没有武器/护甲实例"的单位（建筑，
        # 以及这里的详情代理 TempUnit）的武器/护甲时代加成一并补齐，
        # 所以这里**不能**再单独调用两个 subset 函数，否则会重复叠加。
        Phase.apply_pool_to_unit(temp_unit)
    except Exception:
        return

    # Preview as full HP after hp_max bonuses.
    if getattr(temp_unit, "hp_max", None) is not None:
        temp_unit.hp = temp_unit.hp_max


def gather_type_names(unit):
    """矿床与可采集建筑类型名合并列表（与属性界面显示顺序一致）。"""
    model = getattr(unit, "model", unit)
    deposits = list(getattr(model, "can_gather_deposit", None) or [])
    buildings = list(getattr(model, "can_gather_building", None) or [])
    if "all" in deposits and "all" in buildings:
        return ["all"]
    seen = set()
    merged = []
    for name in deposits + buildings:
        if name not in seen:
            seen.add(name)
            merged.append(name)
    return merged


NAVIGABLE_ITEM_TYPES = frozenset({
    "CAN_TRAIN_ITEMS",
    "CAN_BUILD_ITEMS",
    "CAN_USE_TECH_ITEMS",
    "CAN_USE_SKILL_ITEMS",
    "CAN_RESEARCH_ITEMS",
    "CAN_ADVANCE_ITEMS",
    "CAN_UPGRADE_TO_ITEMS",
    "CAN_GATHER_ITEMS",
    "CAN_GATHER_DEPOSIT_ITEMS",
    "CAN_GATHER_BUILDING_ITEMS",
    "AVAILABLE_WEAPONS_ITEMS",
    "AVAILABLE_FORMATIONS_ITEMS",
    "INVENTORY_ITEMS",
    "VS_ITEMS",
    "EFFECT_ITEMS",
})


def _is_comma_tts_part(part):
    return part == mp.COMMA or part == mp.COMMA[0]


def normalize_nav_item(item):
    """可左右导航子项：内容内用空格分隔，逗号仅留给 (n/m) 计数。"""
    if not isinstance(item, list):
        return [str(item)]
    result = []
    for part in item:
        if _is_comma_tts_part(part):
            if result and result[-1] != " ":
                result.append(" ")
        elif part == " ":
            if result and result[-1] != " ":
                result.append(" ")
        elif isinstance(part, list):
            nested = normalize_nav_item(part)
            if nested:
                if result and result[-1] != " ":
                    result.append(" ")
                result.extend(nested)
        else:
            result.append(part)
    while result and result[0] == " ":
        result.pop(0)
    while result and result[-1] == " ":
        result.pop()
    return result


def restore_sub_item_index(items, saved_index, saved_item):
    """Restore horizontal focus by item identity, falling back to index."""
    if saved_item is not None:
        for i, item in enumerate(items or ()):
            try:
                if normalize_nav_item(item) == saved_item:
                    return i
            except Exception:
                continue
    try:
        idx = int(saved_index)
    except (TypeError, ValueError):
        return 0
    if items and 0 <= idx < len(items):
        return idx
    return 0


def _attributes_stack(parent):
    stack = getattr(parent, "_saved_attributes_stack", None)
    if not isinstance(stack, list):
        stack = []
        try:
            parent._saved_attributes_stack = stack
        except Exception:
            pass
    return stack


def push_saved_attributes_state(parent):
    """Save current attribute-screen state onto the detail-navigation stack.

    The legacy single-slot ``_saved_attributes_state`` is kept pointing at
    the top of the stack for compatibility. ``sub_item`` records the
    normalized identity of the focused horizontal sub-item so Esc can
    restore focus to that item even if the list was rebuilt meanwhile.
    """
    sub_items = getattr(parent, "_current_attribute_sub_items", None) or []
    sub_index = getattr(parent, "_current_sub_item_index", 0)
    sub_item = None
    try:
        if 0 <= int(sub_index) < len(sub_items):
            sub_item = normalize_nav_item(sub_items[int(sub_index)])
    except Exception:
        sub_item = None
    state = {
        'unit': getattr(parent, "_attributes_screen_unit", None),
        'attrs': getattr(parent, "_attributes_screen_attrs", None),
        'index': getattr(parent, "_current_attribute_index", 0),
        'sub_index': sub_index,
        'sub_items': sub_items,
        'sub_item': sub_item,
        'terrain_type': getattr(parent, "_attrs_terrain_type", None),
    }
    stack = _attributes_stack(parent)
    if not stack:
        legacy = getattr(parent, "_saved_attributes_state", None)
        if isinstance(legacy, dict) and legacy:
            stack.append(legacy)
    stack.append(state)
    try:
        parent._saved_attributes_state = state
    except Exception:
        pass
    return state


def peek_saved_attributes_state(parent):
    stack = getattr(parent, "_saved_attributes_stack", None)
    if isinstance(stack, list) and stack:
        return stack[-1]
    state = getattr(parent, "_saved_attributes_state", None)
    return state if isinstance(state, dict) and state else None


def pop_saved_attributes_state(parent):
    stack = getattr(parent, "_saved_attributes_stack", None)
    if isinstance(stack, list) and stack:
        state = stack.pop()
    elif isinstance(stack, list):
        legacy = getattr(parent, "_saved_attributes_state", None)
        state = legacy if isinstance(legacy, dict) and legacy else None
    else:
        stack = []
        try:
            parent._saved_attributes_stack = stack
        except Exception:
            pass
        legacy = getattr(parent, "_saved_attributes_state", None)
        state = legacy if isinstance(legacy, dict) and legacy else None
    try:
        parent._saved_attributes_state = stack[-1] if stack else None
        parent._saved_attributes_stack = stack
    except Exception:
        pass
    return state