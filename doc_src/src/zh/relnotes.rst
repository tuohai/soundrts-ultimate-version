版本说明
========

.. contents::

1.5.3.5
-------

**修复：星际2 幼虫变异现受原版科技建筑门控、飞蛇双入口去重，星际1 小狗补血池前置**

- **修复**：星际争霸 2 的 ``larva`` 此前可直接变异成几乎所有虫族单位（``zergling``、蟑螂、刺蛇、飞龙等），只要资源足够、完全不需要科技建筑，因为这些单位未声明 ``requirements``；科技建筑上又以 ``can_train`` 重复挂载同一批单位，导致 ``viper``（飞蛇）在幼虫菜单出现两个入口——一个无门槛变异、一个在虫巢训练。现每个幼虫可变单位都声明原版门控建筑（``spawning_pool``、``baneling_nest``、``roach_warren``、``hydralisk_den``、``lurker_den``、``infestor_pit``、``spire``、``ultralisk_cavern``、``greater_spire`` 等），幼虫 ``can_upgrade_to`` 是唯一产出路径，建筑上的重复 ``can_train`` 已全部移除（虫巢保留工蜂训练）。``ravager`` 补入幼虫变异列表并声明 ``roach_warren`` 前置。
- **修复**：星际争霸 1 同步审计——除小狗外其余虫族单位已有建筑门控；``zergling`` 现声明 ``requirements spawning_pool``，孵化场 ``hatchery`` 不再直接训练小狗，小狗只能由血池产出。
- **修复**：魔兽争霸 1/2/3 同步审计出同类问题——高级单位未声明 ``requirements`` 可在资源足够时直接训练。魔兽 1/2 的弓兵（``archer``/``spearman``）现需伐木场，骑士/掠夺者/食人魔（``knight``/``raider``/``ogre``）现需铁匠铺，投石车（``catapult``）现需伐木场与铁匠铺；魔兽 3 的 ``knight`` 现需城堡、伐木场与奥术宝库，``priest`` 移至奥术圣殿训练，兽族 ``raider``/``shaman`` 分别移至兽栏/精神小屋，``troll_headhunter``/``troll_berserker`` 现需伐木场（后者另需二本），亡灵 ``abomination``/``necromancer`` 与女妖/石像鬼/冰霜巨龙统一由屠宰场生产（地穴仅训食尸鬼），``druid_of_the_claw`` 移至远古之智学者——高级单位不再同时挂在低级生产建筑上（``lumber_mill``、``blacksmith``、``arcane_vault``、``arcane_sanctum``、``beastiary``、``spirit_lodge``、``slaughterhouse``、``ancient_of_lore``）。
- **修复**：魔兽 1/2/3 与星际 2 的建筑升级此前可免费完成——升级订单按“目标建筑总价 − 当前建筑总价”差价计费，而规则里存的是升级费本身（通常比前一级总价还低），差价被截为 0。现主建筑升级链改为累计总价，差价恰为原版升级费：魔兽 3 的 ``keep``/``castle``、``stronghold``/``fortress``、``halls_of_the_dead``/``black_citadel``、``tree_of_ages``/``tree_of_eternity``，魔兽 2 的 ``keep``/``castle``/``fortress``，魔兽 1 的 ``keep``/``stronghold``，星际 2 的 ``orbital_command``/``planetary_fortress``、``warp_gate``、``hatchery``→``lair``→``hive`` 与 ``greater_spire`` 均按此规则收费；魔兽 2 的 ``tower``（防御塔）现需 ``blacksmith``，符合原版。墓地/地穴/祭坛/通灵塔等一本建筑开局即可建、无前置，本就与原版一致，未改动；单位形态升级（游侠、圣骑士等变形）原版亦免费，未改动。
- **说明**：开局孵化场持续产幼虫（上限 3、间隔 11 秒，巢穴/虫巢同理）本就与星际 2 原版一致，未作改动；本次只补科技门控与去重。
- **验证**：``soundrts/tests/test_classic_rts_mods.py`` 锁定 SC2 幼虫门控表、单一产出入口（``viper`` 仅 ``larva``）、SC1 虫族门控与魔兽 1/2/3 单位门控/单一产出；``soundrts/tests/test_changelog_1535.py`` 校验五语说明与规则 与建筑升级差价。
- **改动范围**：``mods/starcraft2/rules.txt``、``mods/starcraft1/rules.txt``、``mods/warcraft1/rules.txt``、``mods/warcraft2/rules.txt``、``mods/warcraft3/rules.txt``、``soundrts/tests/test_classic_rts_mods.py``、``soundrts/tests/test_changelog_1535.py``。

1.5.3.4
-------

**修复：五个经典 RTS 模组现强制执行原版建筑前置要求**

- **修复**：此前魔兽争霸 3（四大种族）、魔兽争霸 1、魔兽争霸 2、星际争霸 1 与星际争霸 2 的工人只要资源足够就能建造任何建筑，因为高级建筑未声明 ``requirements``。现所有在册建筑均声明原版科技树前置（例如魔兽 3 城堡需要长老祭坛、魔兽 2 城堡需要要塞、兵营、伐木场、铁匠铺与马厩、星际 2 星港需要兵工厂、虫族飞螳塔/感染坑需要巢穴、虫巢需要感染坑）。
- **修复**：魔兽 3 二/三级主基地（经 ``is_a`` 升级链）与星际 2 巢穴/虫巢/大飞螳塔改为只能升级进化、不可直建；星际 2 孵化场新增 ``can_upgrade_to lair`` 以保证虫族进化链可达。
- **验证**：``soundrts/tests/test_classic_rts_mods.py`` 为五个模组锁定原版前置表，并校验每个前置建筑在对应模组中存在。
- **改动范围**：``mods/warcraft3/rules.txt``、``mods/warcraft1/rules.txt``、``mods/warcraft2/rules.txt``、``mods/starcraft1/rules.txt``、``mods/starcraft2/rules.txt``、``soundrts/tests/test_classic_rts_mods.py``。

1.5.3.3
-------

**新增：五个经典 RTS 模组的合成音效已全部接入各风格槽位**

- **新增**：在 ``mods/starcraft1/ui/effects/``、``mods/starcraft2/ui/effects/``、``mods/warcraft1/ui/effects/``、``mods/warcraft2/ui/effects/`` 与 ``mods/warcraft3/ui/effects/`` 中新增合成的原创 ``.ogg`` 音效，覆盖单位武器与命中、法术、建筑作业、采集、向基地交资源、选中、移动与环境音。
- **新增**：移动音效现按移动方式区分（靴声、蹄声、轮声、履带声、羽翼声与重步声），步兵、骑兵、载具与飞行单位不再共用同一种脚步声。
- **新增**：两个星际模组均已绑定水晶矿与高能瓦斯的采集、气矿开采与交资源回仓库音效；采集与环境重复音效自第一下起即播放，不再整趟静默。
- **修复**：五个经典模组中的每个音效文件现在都在各自模组的 ``ui/style.txt`` 中被引用；此前孤悬未用的 54 个声音文件已全部绑定到攻击、命中、采集、入库、建造或移动槽位。
- **改动范围**：``mods/starcraft1/ui/``、``mods/starcraft2/ui/``、``mods/warcraft1/ui/``、``mods/warcraft2/ui/``、``mods/warcraft3/ui/``、``tools/gen_classic_rts_sfx.py``、``soundrts/tests/test_classic_rts_mods.py``。

**修复：星际地图必含高能瓦斯，魔兽 2 钻井平台真正产油**

- **修复**：星际争霸 1 与星际争霸 2 的多人地图现与水晶矿并列包含高能瓦斯喷泉，依赖瓦斯的单位/tech 线在正常游玩中切实可用。
- **修复**：魔兽争霸 2 多人地图包含 ``oil_patch`` 油田；建成后的 ``oil_rig`` 现在真正生产石油。该钻井平台带有 ``is_an_extractor 1``、``is_gather 1`` 与 ``auto_production 1``，并设 ``production_type resource3``，建成即自动开采并从其所建油田扣储量。
- **改动范围**：``mods/starcraft1/multi/``、``mods/starcraft2/multi/``、``mods/warcraft2/multi/``、``mods/warcraft2/rules.txt``、``soundrts/tests/test_classic_rts_mods.py``。

**修复：魔兽 3 英雄在正常对局中可以升级，并以合理价格复活**

- **问题**：九名魔兽 3 英雄（``paladin``、``archmage``、``mountain_king``、``blade_master``、``far_seer``、``death_knight``、``lich``、``demon_hunter``、``keeper_of_the_grove``）定义了 ``xp_thresholds`` 与英雄三围，但所有普通单位的 ``xp_reward 0`` 都是零，击杀敌人不产生经验，英雄实际上永远升不了级。
- **问题**：五名英雄的 ``revival_cost 100000 0`` 高得永远付不起，另四名则完全免费。
- **修复**：魔兽 3 全部 44 个单位现按造价缩放持有 ``xp_reward``（基础单位 25、高阶单位 50–80、英雄 150），九名英雄统一 ``revival_cost 150 50``、``revival_time 40``。
- **修复**：``soundrts/worldunit/world_status_update.py`` 中的 ``increase_xp`` 改为循环结算而非只升一级，一次大额经验可依次应用跨越的每一级属性与三围加成（``level_up_reset_xp`` 单位仍在首级后停止，与此前一致）。
- **验证**：1 级 ``paladin`` 一次获得 600 经验可升至 3 级且三围成长；死亡 40 秒后在祭坛复活，支付 150 金、50 木并保留等级。
- **改动范围**：``mods/warcraft3/rules.txt``、``soundrts/worldunit/world_status_update.py``、``soundrts/tests/test_level_skills.py``、``soundrts/tests/test_changelog_1533.py``。

1.5.3.2
-------

**新增：五个经典 RTS 模组 —— 星际争霸 1、星际争霸 2、魔兽争霸 1、魔兽争霸 2 和魔兽争霸 3**

- **新增**：五款独立、由规则驱动的完全转换模组。在 ``SoundRTS.ini`` 中设置 ``mods = starcraft1``、``mods = starcraft2``、``mods = warcraft1``、``mods = warcraft2`` 或 ``mods = warcraft3`` 即可游玩。每个模组都带有 96 张多人地图和 13 种语言的完整界面/TTS 文本。
- **新增**：``starcraft1``（母巢之战，标题 776001）和 ``starcraft2``（虚空之遗，776002）使用水晶矿与高能瓦斯经济，并共享星际系列机制 —— 护盾、菌毯与灵能场、插件、建筑升空、建筑燃烧与采集气矿 —— 外加各自的单位阵容、技能与 AI 脚本。
- **新增**：``warcraft1``（人类与兽人，776003）有 人类与兽人 两大阵营，黄金 + 木材经济和简单的施法者。``warcraft2``（黑暗之门，776004）新增石油、海军单位和法师/牧师施法者。``warcraft3``（混乱之治，776005）有 人类、兽人、不死族、暗夜精灵 四大阵营，黄金 + 木材、维护税、英雄与施法者。
- **新增**：通用战斗与经济音效在合适处复用主游戏资源；新模组中每个技能专属音效都是新合成的原创声音，存放在各模组的 ``ui/effects/`` 目录下。
- **改动范围**：``mods/starcraft1/``、``mods/starcraft2/``、``mods/warcraft1/``、``mods/warcraft2/``、``mods/warcraft3/``、``soundrts/tests/test_classic_rts_mods.py``。

**新增：通用引擎机制 —— 英雄属性、维护税、萃取建筑、技能效果与战斗状态**

- **新增**：规则驱动的英雄主属性：``attribute`` 行（基础值与每级成长）、把每点主属性换算成衍生属性的 ``attr_bonus`` 行、``xp_thresholds`` 升级门槛，以及 ``is_revivable`` 英雄 —— 其尸体只有支付 ``revival_cost`` 后才能复活。引擎不硬编码任何属性名。
- **新增**：``upkeep_tiers`` / ``upkeep_resources`` 收入税：玩家已用人口超过某一百分比门槛后，只对所列资源槽的采集收入按对应百分比扣税。
- **新增**：萃取建筑 ``is_an_extractor``、``deposit_volume`` 与 ``depleted_production_qty``（萃取建筑建成时吞并矿床储量，随生产消耗，耗尽后按耗尽产量继续生产），以及采集节奏控制：``gather_slots``（同时开采的工人数）、``gather_max_workers``（AI 派往该点的工人数上限）和 ``gather_trip_interval_ms`` —— 魔兽 3 金矿使用 1 / 5 / 1000，保证单个金矿永远不会超过每秒一趟的出矿节奏。
- **新增**：``hp_regen_out_of_combat_delay`` / ``mana_regen_out_of_combat_delay``，让生命与法力回复可以等单位脱战一段时间后再开始。
- **新增**：规则驱动的 Buff 状态 —— ``stop_actions``、``invulnerable``、``rooted``、``block_ranged``、``block_regen``、``invisible``、``attack_slow_percent``、``speed_slow_percent``、``spell_vuln_percent``、``damage_taken_percent``、``miss_chance_percent`` 与到期爆炸的 ``explode_harm`` / ``explode_radius`` —— 以及经 heal / emp / purge / cleanse / blink / pull / chain / burn_mana / consume / steal / dark_ritual / debuffs_area 路径结算的新技能效果。
- **新增**：新的战斗机制 —— ``lifesteal_percent`` / ``lifesteal_flat`` 吸血、近战 ``bash_chance_percent`` 击晕（附带 ``bash_damage_bonus``、``bash_stun_ms`` 与 ``bash_stun_buff``）、``cleave_percent`` / ``cleave_radius`` 顺劈、``true_sight`` 真视探测、通过 ``aura_buff`` / ``aura_buffs`` / ``aura_enemy`` / ``aura_include_self`` 的光环、建筑燃烧、变形、通过 ``can_merge_into`` / ``MergeIntoOrder`` 的单位合并（例如双高阶圣堂合成为一名执政官），以及带 ``unpack_time`` / ``pack_time`` 打包与架设的单位。
- **新增**：以上每个新参数都会出现在属性界面中，并在全部 13 种界面语言中提供朗读标签。
- **改动范围**：``soundrts/world_hero_attributes.py``、``soundrts/world_upkeep.py``、``soundrts/definitions.py``、``soundrts/worldbuff.py``、``soundrts/worldskill.py``、``soundrts/world_extractor.py``、``soundrts/worldresource.py``、``soundrts/msgparts.py``、``soundrts/tests/test_classic_rts_engine.py``、``soundrts/tests/test_classic_skill_settlement.py``、``soundrts/tests/test_new_mechanic_attributes_ui.py``。

**变更：感知、AI 决策与单位每 tick 更新的性能优化**

- **变更**：已去除目标选择、``decide`` / ``can_attack``、感知系统（``known_enemies``、``_update_perception``、``_update_memory``）、实际速度计算和规则查询等热路径上的反射查找（``getattr`` / ``hasattr``），改为直接属性读取，并以 ``try`` / ``except AttributeError`` 兜底鸭子类型对象。在内部 ``cw1`` 基准（15 个初级 AI，5 分钟游戏内时间）中，平均 tick 从约 235 ms 降到约 92 ms，同一窗口内的 ``getattr`` 调用从约 6100 万次降到约 4000 万次。
- **改动范围**：``soundrts/combat/targeting.py``、``soundrts/combat/damage_calculation.py``、``soundrts/definitions.py``、``soundrts/worldplayerbase/perception.py``、``soundrts/worldplayerbase/resources.py``、``soundrts/worldunit/world_ai_decision.py``、``soundrts/worldunit/worldcreature.py``、``soundrts/worldunit/worldworker.py``、``soundrts/world/world_game.py``。

**修复：属性界面回车查看详情后，按 Esc 返回时焦点仍停留在该项目上**

- **问题**：在属性界面按回车进入子项详情（训练 / 研究 / 使用 / 升级）后按 Esc 返回，焦点会跳回第一个子项，而不是停留在进入前的那一项；原因是地形刷新重建了属性列表，并无条件把左右（横向）焦点索引重置为 0。嵌套钻入详情时，外层焦点也会丢失。
- **修复**：进入详情时现在用 ``push_saved_attributes_state`` 把当前焦点（按子项本身标识）压入栈中，Esc 返回时按标识恢复，即使重建后的列表顺序变了，焦点仍跟着同一项；嵌套详情逐层返回，各层焦点互不覆盖。
- **改动范围**：``soundrts/attributes/utils.py``、``soundrts/attributes/key_bindings.py``、``soundrts/attributes/display_interface.py``、``soundrts/tests/test_attributes_focus_restore.py``。

**修复：采集与循环环境音不再整趟行程都听不到声音**

- **问题**：重复采集音效（``RepeatNoise``）第一次敲击前要随机等待至多一个间隔（约 1.5 秒），而 WC/SC 模组里一段采集阶段可能只有短短 2 秒 —— 于是整趟采矿/砍木常常一声不响。音效尚未解码（或没有空闲声道）时，还会白白耗掉一个完整间隔的静默；采集、建造与修理的循环音效此前也没有预加载。
- **修复**：重复音效的第一下现在立即播放；音效还没解码好或没有空闲声道时，改为 0.15 秒后重试，而不是等满一个间隔。延迟音效预加载器现在还会加载 ``noise``、``noise_when_building``、``noise_when_repairing`` 以及每种 ``noise_when_exploiting_<type>`` 采集循环音效。
- **改动范围**：``soundrts/animation.py``、``soundrts/clientgameentity/sfx_deferred.py``。

**修复：雷诺传说第 28 章 —— 刺客巷恢复通行，使节十字路口不再敌对**

- **问题**：刺客巷（Assassin Alley）的九个 ``demo_marker_footman`` 目标刷在山地/高地格子（``ad30``）上，第一 tick 就被淹死；把短剑送给使节十字路口的第三位信使时，还会引来当地中立营地的反击。
- **问题**：单人游玩时，合作模式的单人适配（除强）还会把 ``ad30 3 demo_marker_footman`` 的谜题目标从 3 个步兵压成 2 个，``killed_target 3`` 的目标判定就永远凑不齐了。
- **修复**：山地与高地格子从 ``ad30`` 移到 ``31,30``，刺客巷恢复通行；``o15`` 的中立营地现在命名为 ``envoy_camp`` 并设为联盟 1，使节十字路口不再攻击玩家。中英文目标文本同步澄清。
- **修复**：第 28 章新增 ``; solo: do not deintensify`` 标记，单人适配不再把该章的 ``computer_only`` 数量除以 1.5：单人模式下 ``ad30 3 demo_marker_footman`` 现在正常生成 3 个步兵，不再被悄悄压成 2 个；``; solo: keep pinned start`` 标记同样保留 ``random_starts 0``，固定出生点及其专属触发器在单人模式下也仍可达。
- **修复**：按 Tab 查看这些 NPC 时，现在也会播报它们的编号：同类型有多个单位时，播报与触发器选择器一致的编号（同格内用 ``map_select_index``，否则用 ``map_select_global_index``），从 1 号起全报；该类型只刷出过 1 个时不报号。
- **改动范围**：``res/single/The Legend of Raynor/28.txt``、``res/single/The Legend of Raynor/ui/tts.txt``、``res/single/The Legend of Raynor/ui-zh/tts.txt``、``soundrts/campaign_map_mode.py``、``soundrts/clientgameentity/properties.py``、``soundrts/tests/test_give_item_to_npc.py``。

**修复：循环或自引用的 ``is_a`` 规则定义不再让加载器崩溃**

- **修复**：规则继承查找（``soundrts/definitions.py`` 中的 ``_val``）现在会记录已访问的定义，自引用的 ``is_a`` 链（例如模组 style 文件里的 ``def footman`` / ``is_a footman``）会正常终止，而不是递归到 ``RecursionError``。
- **改动范围**：``soundrts/definitions.py``。


**修复：经典 RTS 模组地图矿点储量提升至足够运营的数量**

- **问题**：魔兽争霸 3、星际争霸 1 与 AoE2 的多人地图沿用了原版 75 单位的矿点储量，而其工人每趟携带 5-15 单位（AoE2 村民携带 10），导致起始金矿或树林仅采集数趟便会耗尽。
- **修复**：魔兽争霸 3、星际争霸 1 与 AoE2 多人地图中的金矿、树林与水晶矿数量统一放大 10 倍（共 261 张地图）。AoE2 仅放大从原版地图逐字继承的行；其战役地图以及石矿、浆果矿点原本已是正确量级，未作改动。
- **文档**：五种语言的 ``mod/modding.rst`` 新增经典 RTS 机制参考章节，涵盖英雄属性与复活、维护税、击晕/顺劈/吸血、Buff 百分比、状态标志、光环、单位合并、运输容器、采集节奏、建筑附件及相关参数，模组开发者无需阅读引擎源码即可使用这些新关键字。
- **改动范围**：``mods/warcraft3/multi/``、``mods/starcraft1/multi/``、``mods/aoe2/multi/``、``doc_src/src/zh/mod/modding.rst``。

1.5.3.1
-------

**修复：AoE2 模组补齐了单位和建筑的战斗音效**

- **问题**：部分 AoE2 单位和建筑缺少开火与命中音效，最明显的是城堡（castle）发射和箭矢命中完全没有声音；部分 DLC 单位、防御建筑和战象也存在同类问题。基础样式中的空 ``mdg_hit`` / ``rdg_hit`` 会作为终止值阻断继承，导致子类无法回退到可用音效。
- **修复**：为通用父类补充战斗音效兜底，并为城堡、箭塔、炮塔、城堡训练单位、DLC 单位和战象补充明确的开火/命中音效；新增 20 个短音效与坠落音效。现在 381 个有攻击距离的单位和建筑都能解析到开火、命中和死亡音效。
- **改动范围**：``mods/aoe2/ui/style.txt``、``mods/aoe2/ui/sounds/``、``soundrts/tests/test_aoe2_combat_sfx.py``。

**修复：数字登录名不再被音效或 TTS 文本替换**

- **问题**：登录名如果与音效文件名或数字 ``tts.txt`` 条目相同（例如 ``4228``），服务器端名称会被替换成对应文本。
- **修复**：登录名不再走音效/TTS 数字解析路径，输入内容原样保留。
- **改动范围**：登录名处理及相关回归测试。

**修复：巴巴罗萨战役目标不再开局自动完成**

- **问题**：第一关“保护皇冠”错误地使用 ``(has npc_barbarossa)`` 作为完成条件；该关键单位开局就属于玩家，因此目标立即完成。第六章“保护皇帝遗体”也存在相同的 ``(has npc_emperor_body)`` 问题。
- **修复**：移除两条开局即成立的完成条件，目标改为随胜利/失败条件正确推进，并加入回归测试。
- **改动范围**：``mods/aoe2/single/Barbarossa/1.txt``、``mods/aoe2/single/Barbarossa/6.txt``、``soundrts/tests/test_barbarossa_campaign.py``。

**变更：包含更广泛的 AoE2 数据、战役、本地化与引擎修复**

- **变更**：本版本还包含工作区中已有的 AoE2 文明、科技、战役、本地化和地图名称工作，以及相关引擎、界面和测试修复。
- **验证**：全量测试通过；仅有预期的英文限定本地化测试被跳过。

1.5.3.0
-------

**修复：TTS 文本 ID 不再与 6000-6010 数字音效冲突**

- **问题**：``res/ui/actor/6000.ogg`` 到 ``6010.ogg`` 是 0 到 10 的数字录音，但排位结果文本也用了 6000-6002 这几个 ID。冲突导致音效缓存跳过这些 OGG，并打印 ``didn't load 6000.ogg (text exists)``，尽管文件明明存在。
- **修复**：所有语言的 ``tts.txt`` 把这三条结果文本迁到空闲 ID 6025-6027，``WIN_NOT_COUNTED`` / ``RANKED_LOSS_RECORDED`` / ``RANKED_DRAW_RECORDED`` 同步更新。音效加载规则本身没有改动。
- **改动范围**：``soundrts/msgparts.py``、``res/ui*/tts.txt``、``soundrts/tests/test_tts_sound_id_conflict.py``。

**修复：使用 TTS 演讲者时，读屏不再朗读对局中的按键**

- **问题**：屏幕阅读器运行时，如果游戏内演讲者设为 TTS，按字母/数字（移动、快捷键、菜单跳转）会被读屏朗读出来，干扰操作。
- **修复**：在游戏窗口按字母或数字（A–Z、0–9、小键盘数字）时，短暂取消读屏当前的朗读。Ctrl/Alt 组合键和文本输入框不受影响，读屏命令和聊天/昵称输入照常可用；演讲者设为屏幕阅读器时，绝不取消它的朗读。
- **改动范围**：``soundrts/lib/tts.py``、``soundrts/lib/voice.py``、``soundrts/clientgame/game_input_handler.py``、``soundrts/clientmenu.py``、``soundrts/clientmain.py``、``soundrts/tests/test_sr_owns_primary.py``。

**改动：恢复调试输出**

- **改动**：上一版关闭的调试日志重新开放：音效缓存的 ``didn't load NNNN.ogg (text exists)``、控制台的 debug 级别输出（不再只显示警告），以及单位详情界面的 ``DEBUG: ...`` 跟踪信息。这些日志在排查音效、TTS 和属性问题时又派得上用场了。
- **改动范围**：``soundrts/lib/sound_cache.py``、``soundrts/clientmain.py``、``soundrts/attributes/unit_detail.py``。

1.5.2.9
-------

**新增：在线玩家、私聊、好友，以及官方的排位战绩**

- **新增**：大厅里现在有**在线玩家列表**（「玩家」一项）：谁在线、状态如何（在大厅、在房间、对战中、挂机、隐身）、和你的关系（好友 / 屏蔽），还有一个**玩家详情**界面，显示资料和战绩。
- **新增**：可以和任何在线玩家**私聊**（``whisper``），服务器会保存**好友**名单和**屏蔽**名单（``friend`` / ``block``）。加好友是立即生效的，不需要对方接受 —— 在没有账号体系的服务器上，双向申请并不能证明什么；对方仍然可以通过屏蔽名单拒绝。被屏蔽的玩家无法私聊你。
- **新增**：**隐身**模式（``invisible``）—— 不出现在其他玩家的列表里。
- **新增**：多人对局的**官方结果现在由服务器判定**。服务器不模拟任何东西：对局结束时每个客户端都会发送自己的 ``match_result``（胜 / 负 / 平），服务器比对各方报告，一致时就在玩家记录里给胜者记一胜、给败者记一负，然后把官方结果发回给双方。如果报告**互相矛盾**（两个人都自称获胜），则谁都不记胜。结果也会显示在排位称号上。
- **改动范围**：``soundrts/serverroom.py``、``soundrts/servermain.py``、``soundrts/serverclient.py``、``soundrts/clientservermenu.py``、``soundrts/player_records.py``、``soundrts/player_social.py``、``soundrts/player_text.py``、``soundrts/tests/test_online_players.py``、``soundrts/tests/test_official_match_result.py``。

**新增：聊天面板（F7）**

- **新增**：**F7** 在对局中打开聊天面板：一个输入框和它共享一屏的消息列表（Tab 在两者之间切换，Esc 关闭）。公聊和私聊会分别标记，可以往回翻阅更早的消息。
- **修复**：对局里 F7 的消息列表可能**是空的**，但聊天其实已经播报出来了：其他玩家的聊天是以重要消息到达的，而之前只把普通消息记入列表。现在两条路径都会记录（联盟通知仍不会混进聊天列表），Tab 也照常可以翻阅列表。
- **修复**：加入联盟频道后，对局聊天面板里的 Tab 可能失效（原生窗口里用到了一个未定义的按键常量）。现在 Tab 翻阅消息列表，Ctrl+Tab 切换频道。
- **新增**：对局中的**联盟频道**。**Ctrl+Tab** 在公聊和联盟频道之间切换，**Shift+F7** 直接打开联盟频道：在那里发送的消息只有你所在联盟的玩家能听见，其他联盟的玩家收不到。没有人类盟友时，该频道退回公聊（并会提示）。联盟消息会带「（联盟）」标记播报，并单独归类，方便在窗口里回看。
- **改动范围**：``soundrts/msgparts.py``（``CHAT_*``）、``soundrts/serverroom.py``、``soundrts/serverclient.py``、``soundrts/worldplayerbase/commands.py``、``soundrts/clientgame/game_audio.py``、``soundrts/clientmenu.py``、``soundrts/native_input.py``、``soundrts/tests/test_chat_panel.py``、``soundrts/tests/test_team_chat_channel.py``、``soundrts/tests/test_say_team_allowed_states.py``。

**修复：大厅里的菜单层层叠开**

- **问题**：退出好友菜单会落到在线玩家列表而不是大厅（「一个按什么键都没反应的空地方」），而且玩家菜单在自己的循环里又打开了另一个玩家菜单，Esc 永远回不到大厅。
- **修复**：好友菜单回到大厅，玩家菜单原地刷新。
- **问题**：菜单之间读到的行被丢掉了：对局结束后，刷新过的邀请行丢失（邀请了一个已经不存在的房间），玩家答案也丢失（玩家菜单打开是空的）。
- **修复**：在等待官方结果时读到的行会被保留，而不是丢弃。
- **改动范围**：``soundrts/clientservermenu.py``、``soundrts/tests/test_friends_menu.py``、``soundrts/tests/test_server_menu_line_polling.py``。

**修复：已结束的多人房间留在服务器的对局列表里**

- **修复**：已经结束的对局会从服务器的 ``games`` / ``list_games`` 里移除。
- **改动范围**：``soundrts/serverroom.py``、``soundrts/tests/test_server_game_cleanup.py``。

**修复：F7 聊天面板**

- **问题**：对局中打开聊天面板会让游戏暂停：pygame 面板跑自己的循环，阻塞了游戏循环，直到关闭面板游戏才继续。
- **修复**：对局中 pygame 面板改为逐步驱动：游戏循环把键入的按键交给面板，同时游戏照常运行（计时、单位、服务器更新）。菜单和大厅里面板保持原来的阻塞行为。
- **问题**：大厅里从 pygame 面板发出的消息，要等关闭面板后才播报（服务器回显由菜单循环读取，而面板阻塞了菜单循环）。
- **修复**：面板打开期间自己读取聊天行，回显和其他玩家的消息会立即播报。
- **改动**：发送消息后不再播报「已发送」，消息本身的回显已经足够。
- **改动范围**：``soundrts/clientmenu.py``、``soundrts/clientgame/game_input_handler.py``、``soundrts/clientgame/game_audio.py``、``soundrts/clientgame/game_interface_base.py``、``soundrts/tests/test_chat_panel.py``。

1.5.2.8
-------

**新增：演讲者设置（屏幕阅读器、TTS 或自动）**

- **新增**：语音库设置里现在有**演讲者**选项：可以选择**屏幕阅读器**、**TTS** 或**自动**（哪个可用就用哪个）。保存在 ``SoundRTS.ini`` 的 ``speaker`` 里。
- **改动范围**：``soundrts/clientmain.py``、``soundrts/msgparts.py``（``VOICE_SPEAKER*``）。

**修复：TTS 无法朗读历史（F5），并且跳过了开局目标**

- **问题**：在 TTS 模式下，F5 不会重放上一条消息。
- **原因一**：还没说过话时（刚开局，``current`` 指向列表末尾），``previous()`` 是从第一条往回退，而不是从最后一条开始。
- **原因二**：被打断的那一行还留在队列里的片段被当成了重放行的结尾，于是播放越过了它，F5 永远退不回去。
- **修复**：``previous()`` 在还没说过话时从最后一条开始；重放一行时会清空队列。
- **问题**：点击开始会跳过开局目标直接进入对局，而且 F5 重放后排队的消息不会自己读下去。
- **原因三**：TTS 的停止操作在语音工作线程上晚一步执行，把**更新的**那一行的「仍在朗读」状态清掉了，于是目标被当成已经读完。
- **原因四**：确认菜单项的 Enter 键留在了事件队列里，被滚动目标读成了「跳过」。
- **修复**：停止操作现在带上代数计数器，只清除它停止的那一行的状态；目标开始时丢弃残留的 Enter/Esc 事件；重放后排队的消息照常继续播放。
- **改动范围**：``soundrts/lib/voice.py``、``soundrts/lib/voicechannel.py``、``soundrts/lib/game_tts.py``。

1.5.2.7
-------

**修复：网络中断后，服务器上留下「幽灵」玩家**

- **问题**：在别人的服务器大厅里等人时，如果网络中断（比如拔网线、Wi-Fi 掉线），客户端过一会儿才会提示「连接中断」。等网络恢复、重新连上同一个服务器时，却发现**原来的那个玩家还挂在上面没被踢掉** —— 于是自己的名字被占用，重连后被改名为「player2」。
- **原因一（客户端没关套接字）**：``connect_and_play()`` 只在正常结束时才关闭连接，所以以「连接中断」结束的连接会一直开着，直到垃圾回收器碰巧运行。套接字还开着，服务器就会一直把这个玩家算作在线。
- **原因二（服务器察觉不到）**：在大厅里等人的客户端本来就不发任何数据。网络断了之后，TCP 连接**不一定**会关闭 —— 没有 FIN，也没有 RST，连接变成「半开」状态。服务器什么也看不到，就一直把玩家留在名单里。
- **原因三（清理从不触发）**：服务器只在「有事情发生」的时候清理名单。满大厅闲逛玩家的服务器几乎没动静，所以清理根本不跑。
- **修复**：加上了**心跳**（heartbeat）。客户端每 20 秒发一个 ``ping``，服务器回答 ``pong``。
    - **服务器端**：记录每个客户端最后一次被听到的时间。超过 60 秒没有回音的客户端被断开 —— 那就是网络断了、不再到达服务器了。服务器现在也**定期**跑这个清理，不再等事情发生。
    - **客户端端**：写数据到死掉的套接字**会成功**（数据进了系统缓冲区，然后在路上丢掉），所以客户端没法靠写来察觉服务器没了，只能靠**等回答**。服务器不再回答 ``ping`` 时，客户端会报「连接中断」，而不是把玩家晾在一个冻住的菜单里。
    - **心跳也挡住了 NAT 网关**：它们的探测包也是流量，所以空闲的连接不会那么容易被丢掉 —— 半开连接最常见的成因就是这个。
- **不会误踢在等人的人**：这**不是**「挂机 15 分钟就踢」那种超时。
    - 客户端**一直**在发心跳，所以在大厅里等一小时也没事。
    - 只有**确实发过心跳**的客户端才会被判定。旧版本（1.5.2.6）或第三方客户端从来不发 ``ping``，对它们来说「安静」是正常状态，因此**永远不会被判定、永远不会被踢** —— 它们和大厅里的老玩家完全兼容。
    - 判定时限很宽松（好几个心跳间隔），所以只是 momentarily 忙一下的客户端（超大地图、慢硬盘、一瞬间卡顿）不会被误杀。
- **新增**：``ping`` 在**所有**状态下都被接受 —— 大厅、准备房间、等待开局、对战中、旁观，以及登录之前。这样卡在登录画面上的客户端也能证明自己活着。
- **改动范围**：``soundrts/liveness.py`` （新增）、``soundrts/serverclient.py``、``soundrts/serverroom.py``、``soundrts/servermain.py``、``soundrts/clientserver.py``、``soundrts/clientservermenu.py``、``soundrts/worldclient.py``、``soundrts/tests/test_lobby_ghost_disconnect.py`` （新增）、``soundrts/tests/test_client_ghost_disconnect.py`` （新增）。

**验证**

- ``soundrts/tests/test_lobby_ghost_disconnect.py`` —— 新增测试：心跳存活判定；不发心跳的旧客户端永不被踢；服务器在真实套接字上断开不响应的客户端；幽灵被清理之后名字重新可用（重连不会被改名成 ``tester2``）；**并且**用一个可冻结的代理把网络真的切断（连接保持 ESTABLISHED，没有 FIN 也没有 RST —— 这正是幽灵的成因），验证服务器会忘记这个客户端、名字会释放出来。
- ``soundrts/tests/test_client_ghost_disconnect.py`` —— 新增测试：连接在正常退出、中断、意外错误三种情况下都会关闭；心跳的发送时机；服务器不再回答时客户端会报告连接中断；而**从不回答心跳的服务器永远不会被判死**（兼容旧版服务器）。

1.5.2.6
-------

**修复：建造建筑被扣了两次钱，而且第二次扣的是没打折的价钱**

- **问题**：封建时代有 10 黄金时，命令建造市政厅，界面提示「需要 10 黄金」，结果盖完之后黄金变成了 **-2**。市政厅在规则里的原始价是 ``cost 12 16``，而封建时代有 2 黄金的折扣（``phase bonus ... cost -2 0 ...``），于是**显示**的价钱（10）和**实际扣**的价钱（12）对不上。
- **原因一（资源被扣了两次）**：建造命令一开始按**折后价**（10）预留资源，等工人走到工地时又把这笔预留**退还**；接着 ``BuildingSite`` 又按**规则原始价**（12）扣了一次。也就是说建筑被计费了两次，而且第二次还是按没有折扣的价钱算的 —— 这就是 10 黄金最后被扣掉 12 的原因。
- **原因二（退款用的是「当前价」，不是「实付价」）**：退还预留资源时并没有记住当初实际扣了多少，而是重新算了一遍订单价钱。如果预留与退款之间价格发生了变化（升时代、研究科技、阵营加成），多出来或少掉的资源就会被凭空造出来或吞掉。
- **修复**：建造命令会把它**实际扣掉的金额**（``paid_cost``）交给建筑工地，工地按这个金额计费 —— 也就是玩家在界面上看到的那个价钱。预留资源时会把这个金额记成快照（``reserved_cost``），退款时原样退回。
- **修复**：取消正在建造的建筑（``cancel_building``）现在也只退还当初实际扣掉的金额，而不是规则原始价。
- **改动范围**：``soundrts/worldunit/worldcreature.py``、``soundrts/worldorders/production.py``、``soundrts/worldorders/base.py``、``soundrts/worldorders/immediate.py``、``soundrts/worldplayerbase/resources.py``、``soundrts/tests/test_build_cost_not_double_charged.py``。

**验证**

- ``soundrts/tests/test_build_cost_not_double_charged.py`` —— 新增测试：预留再释放会原样退回；预留与退款之间价格变化不会凭空增减资源；以及一个端到端场景 —— 封建时代 10 黄金进、命令建造市政厅、结束时 0 黄金 —— 黄金始终不会变成负数。
- 同一个场景用旧逻辑跑，会**精确复现**出报告里的 **-2 黄金**；修复之后结束时是 **0 黄金**。

1.5.2.5
-------

**新增：狩猎尸体与地上物品的消失时限**

- **新增**：动物（鹿 / 羊 / 野猪）被杀死后留在地上的可开采尸体，现在会**随时间消失**。新增的关键字是 ``deposit_decay`` （写在 ``class deposit`` 上，单位是**秒**；``0`` 表示永不消失）。帝国 2 模组里 ``food_carcass`` 与 ``food_livestock`` 都设成了 ``deposit_decay 120``（两分钟），地图上的金矿、树林等普通矿床不受影响。
- **新增**：掉在地上的物品现在也会**随时间消失**。新增的关键字是 ``item_decay`` （写在 ``class item`` 上，单位是**秒**；``0`` 表示永不消失）。计时**只在物品待在地上时**走 —— 物品被捡进背包就停止计时，重新掉到地上时重新计时。
- **修复**：地上的物品以前**根本不会被更新** —— ``Item`` 类压根没有 ``update`` / ``slow_update`` 方法，于是 ``world.register_entity`` 不会把它放进 ``active_objects`` ，世界循环永远不会调用它。这就是「地上的东西永远不消失」的根因。现在补上了这两个方法，物品才会被登记进活跃列表并真正计时。
- **注意**：**帝国 2 模组的 ``relic`` （圣物）故意没有设置 ``item_decay``** —— 战役关卡会把圣物当作必需目标（例如《The Legend of Raynor》第 12 章要求把 ``gold_coin`` 交给商人、第 22 章要求地上还剩着 ``gold_coin`` ），物品一旦到期消失，战役就通不过。``res/rules.txt`` 里的 ``treasure_chest`` / ``gold_pile`` / ``gold_coin`` 同样保持 ``0`` 。需要限时消失时，请在自定义 mod 里写 ``item_decay <秒>`` 。
- **改动范围**：``soundrts/worldresource.py`` 、``soundrts/worlditem.py`` 、``soundrts/worldunit/world_order.py`` 、``soundrts/worldunit/world_status_update.py`` 、``soundrts/definitions.py`` 、``mods/aoe2/rules.txt`` 、``res/rules.txt`` 、``soundrts/tests/test_ground_item_decay.py`` 。

**修复：归属自己的羊被播报成「阵亡」，杀掉一只羊被算成「消灭了敌人」**

- **问题**：玩家用 ``claim`` 归属的羊，在统计与语音里都被当成了**军事单位**。敌方斥候骑兵杀掉它时，游戏播报「羊 被消灭 在 2 , 1」与「羊 阵亡 在 2 , 1」，游戏结束后的统计则显示「4 单位 生产 , 1 阵亡 , 0 被消灭」——凭空多出一次阵亡，生存率评分也被拉低。反过来，我方单位杀掉一只羊却算「消灭了敌人」，战斗评分虚高。
- **原因**：羊由中立野生动物玩家生成时，身上带着当时的 ``_stats_counted_produced`` 标记；归属转移时这个标记没有被清掉。牲口与士兵共用同一套 ``lost`` / ``killed`` 计数。
- **改进（统计）**：牲口（可驱赶 / 可归属的动物）现在整体排除在单位计数之外 —— 无论怎么死，都不计入生产、阵亡或被消灭。单位发生归属转移时，旧的「已生产」标记会被清掉。同一个场景的结算现在显示「4 单位 生产 , 0 阵亡 , 0 被消灭」。
- **改进（播报）**：动物死亡有了专门的播报：游戏会说「1 羊 被宰杀 在 2 , 1」，不再用「被消灭 / 阵亡」这套军事措辞。数量照常读出来（一次打死多只会合成「2 羊 被宰杀」「20 羊 被宰杀」），和「xx 敌人被消灭」一致 —— 帝国 2 的羊 / 鹿 / 野猪在规则里带 ``no_number 1``（同类型只有一只时不报序号），那只适用于平时的羊群播报，不适用于死亡播报。**自己人（本人或盟友）打死自己名下的羊不再播报** —— 玩家自己动手的不用被告知；打中立（还没归属）的羊仍然正常播报，那属于狩猎。军事单位的播报保持不变。
- **改动范围**：``soundrts/worldplayerbase/base.py`` 、``soundrts/worldunit/world_attributes.py`` 、``soundrts/worldunit/worldbase.py`` 、``soundrts/worldunit/worldcreature.py`` 、``soundrts/clientgameentity/events.py`` 、``soundrts/clientgame/game_interface_base.py`` 、``soundrts/clientgame/game_unit_control.py`` 、``soundrts/msgparts.py`` 、``res/ui*/tts.txt`` （13 种语言）、``soundrts/tests/test_livestock_kill_stats.py`` 、``soundrts/tests/test_livestock_death_announcement.py`` 。
**新增：势力整体刷新（整个守军被打光后整队回来）**

- **新增**：除了逐单位刷新，现在还可以让**整个势力**被打败后整队回来 —— 就像 RPG 里的 BOSS 刷新点。地图的 ``computer_only`` 行新增了 ``respawn_group <秒>`` 语法：``computer_only 0 0 b3 20 footman 20 archer respawn_group 60`` 表示这个势力**全部单位被打光**的那一刻开始计时，60 秒后它的**原始阵容**原地回来 —— 同样的单位类型、同样的数量、同样的格子（建筑也在内）。
- **新增**：回来的都是**全新的**单位：满血、没有残留的 buff、不保留等级与经验。等待期间这个势力**不算输** —— 它马上就会回来。回来的守军可以再次被打光，再次排队复活，反复循环。
- **注意**：``respawn_group`` 与逐类型的 ``respawn <类型> <秒>`` **互斥**。两个都写时以 ``respawn_group`` 为准，逐类型的设置被忽略（地图加载时会给出警告）。原因很简单：逐单位刷新意味着势力永远不会被真的打光。在配了 ``respawn_group`` 的槽位里，规则里的 ``respawn_time`` 同样不生效。
- **示例**：《zombie planet》``res/multi/z5.txt`` 的 b3 守军改用 ``respawn_group 60`` —— 140 个敌军（20 步兵、20 弓箭手、20 骑士、20 投石机、20 飞龙、20 法师、20 祭司）被打光之后，60 秒后整队回到 b3。同格的中立野生动物（鹿 / 羊 / 野猪）不刷新。


**验证**

- ``soundrts/tests/test_ground_item_decay.py`` —— 新增测试：两个新关键字按秒解析、狩猎尸体带时限并按时消失、没有配置时限的矿床与物品永不过期、物品掉到地上开始计时、捡进背包停止计时。
- ``soundrts/tests/test_livestock_kill_stats.py`` 与 ``soundrts/tests/test_livestock_death_announcement.py`` —— 牲口死亡不计入阵亡 / 被消灭，动物死亡播报带数量，自己人误伤自己名下的羊不播报。

**新增：敌军刷新（RPG 式的怪物重生）**

- **新增**：单位与建筑现在可以在被摧毁后**重新刷新** —— 就像 RPG 里的无限刷怪点。规则里新增的关键字是 ``respawn_time <秒>``（写在 ``class`` 定义上；``0`` 表示永不刷新）。被摧毁的单位会在**它倒下的那个格子**上，过指定秒数后冒出一个**全新的**单位：满血、没有残留的 buff、也不保留原来的等级与经验。
- **新增**：地图的 ``computer_only`` 行新增了 ``respawn <类型> <秒>`` 语法，可以**逐类型**设置刷新时间。例如 ``computer_only 0 0 b3 20 footman 20 archer respawn footman 20 respawn archer 30`` 表示这个槽位里的步兵 20 秒刷新、弓箭手 30 秒刷新；写 ``respawn <类型> 0`` 表示该类型不刷新。地图里的设置优先于规则里的 ``respawn_time``。
- **新增**：**会刷新的部队永远不会输** —— 把它们全歼，游戏也不会宣布那个电脑失败，因为它的单位马上就会回来。判定同时覆盖旧的英雄复活机制（``is_revivable`` + ``revival_time``）：**正在等复活的单位同样让它的阵营保持存活**。以前这个漏洞会让「只有一个可复活单位」的电脑在单位被打死后被立刻判负，而它的单位马上就要复活了。
- **改进**：计时到了但格子被占满时（例如玩家正站在那儿），刷新会**推迟**到下一帧，而不是把单位硬叠在一起。
- **示例**：《zombie planet》``res/multi/z5.txt`` 的 b3 守军现在会刷新 —— 步兵与弓箭手 20 秒、骑士 25 秒、投石机 40 秒、飞龙 45 秒、法师与祭司 30 秒；同格的中立野生动物（鹿 / 羊 / 野猪）不刷新。
- **改动范围**：``soundrts/world_respawn.py`` 、``soundrts/worldunit/worldcreature.py`` 、``soundrts/worldunit/world_attributes.py`` 、``soundrts/worldplayerbase/base.py`` 、``soundrts/worldplayerbase/triggers.py`` 、``soundrts/world/world_map.py`` 、``soundrts/world/world_core.py`` 、``soundrts/world/world_objects.py`` 、``soundrts/world/world_game.py`` 、``soundrts/definitions.py`` 、``res/multi/z5.txt`` 。

**验证**

- ``soundrts/tests/test_respawn.py`` 与 ``soundrts/tests/test_respawn_end_to_end.py`` —— 新增测试：``respawn_time`` 按秒解析、地图 ``respawn`` 语法从单位列表里被摘出来并覆盖规则值、被打死的单位排进刷新队列、到期后原地长出一个满血的新单位、存档 / 读档后刷新队列仍在且能继续刷出来、刷新型部队与待 复活的英雄都不会让敌人被判负、普通玩家全军覆没照样判负。
- ``soundrts/tests/test_respawn_group.py`` 与 ``soundrts/tests/test_z5_group_respawn.py`` —— 势力整体刷新的测试：``respawn_group`` 从单位列表里被摘出来、与逐类型的 ``respawn`` 互斥（并给出警告）、守军被打光后整队回来、等待期间不算输、回来的守军可以再次被打光。

**改进：AI 不再为了「能不能走过去」而跑完整的寻路**

- **问题**：AI 其实只问了一个是 / 否问题 —— 「这个单位能走到那个格子吗？」—— 却为此付了完整寻路 A* 的代价。那次搜索会把起点方格与目标方格插进共享的世界图里、把它搜一遍，再顺着 ``came_from`` 链把整条路径重建出来。对一个答案只是一个布尔的问句来说，改图和重建路径全是白做的功。
- **改进**：现在改用专门的可达性搜索（``Square.can_reach``）在出口图上回答这个问题 —— 它不碰共享图、不重建路径，抵达目标即刻停止。结果另外按 1500 ms 的时间桶缓存（和寻路缓存用的是同一个窗口，一个桶横跨两帧）。
- **改进**：AI 也不再每次扫描都把「感知 + 记忆」整个集合复制一份。直接遍历这两个集合访问到的是同样的实体，却省掉了每次动辄几千个对象的拷贝。
- **改动范围**：``soundrts/worldroom.py`` 、``soundrts/worldplayercomputer.py`` 、``soundrts/tests/test_square_can_reach.py`` 。

**验证**

- ``soundrts/tests/test_square_can_reach.py`` —— 新增测试：可达性搜索与完整寻路在直接相连的方格、互不相通的方格、多跳链、被封锁的通道、被森林封住的出口、目标是自己、目标为 ``None`` 这些情况下结论一致，以及 1500 ms 的缓存能直接回答重复问句而不重新搜索。
- 与 ``shortest_path_to(places=True)`` 的差分测试 —— 10 分钟对局中 230,162 次实时调用，0 处不一致；跨全部玩家的 142,191 组方格对，0 处不一致。
- 把两种实现在 **同一个冻结的世界** 、**同一批问句** 上重放（这样比较不受引擎固有的不确定性影响）：可达性搜索每次问句便宜 1.6% 到 7.4%，平均约 4%。
- 40 分钟 cw1 完整跑（15 个初级电脑）从 2319.9s 降到 2273.6s 墙钟；寻路函数本身的累计时间从 358,578 次调用的 338.4s 降到 200,176 次调用的 243.3s —— 而且优化后的这一局以 1474 个单位结束（优化前是 1197 个），也就是说它用更少的时间干了更多的活。

1.5.2.4
-------

**新增：护盾层（神族等离子护盾 / SC2 护盾）**

- **新增**：单位现在可以在血量之前额外带一层**护盾池**。受到的伤害先扣护盾，溢出部分才打到血量。新增的关键字是 ``shield_max`` （护盾池上限）、``shield_start`` （出场时的护盾值）、``shield_regen`` （每次回复的点数）、``shield_regen_cd`` （两次回复的间隔）、``shield_regen_ready`` （首次回复的前摇）以及 ``shield_pierce`` （完全无视**对方**护盾层的伤害，例如 psi storm）。
- **新增**：护盾在**脱战后**回复。受到伤害会重置回复计时，所以单位脱战 ``shield_regen_ready`` + ``shield_regen_cd`` 秒之后才开始回盾 —— 这正是星际的等离子护盾行为。
- **新增**：升级可以用现有的 ``effect bonus shield_max N`` 行加护盾上限。加值会同时放大**当前**护盾，升级后不会留下一个偏小的旧护盾池。
- **改动范围**：``soundrts/combat/damage_effects.py`` 、``soundrts/worldunit/world_status_update.py`` 、``soundrts/worldunit/worldcreature.py`` 、``soundrts/worldupgrade/attribute_effects.py`` 、``soundrts/definitions.py`` 。

**新增：折跃传送门与虫道（瞬间召唤单位）**

- **新增**：建筑现在可以把单位瞬间传送到远处的格子。神族**折跃传送门**与异虫**虫道**用的是同一套引擎原语，而且两者都没有写死在代码里 —— 建筑自己声明可以召唤什么。
- **新增**：新增的关键字是 ``warp_in_types`` （可召唤的单位类型）、``warp_in_charge`` （充能次数）、``warp_in_recharge`` （充能秒数）、``warp_in_needs_field`` （目标格必须带有的建造场 —— 折跃传送门是 ``psi`` ，虫道是 ``creep`` ）、``warp_in_field_radius_m`` （建筑投射的场半径）、``warp_in_effect`` （在落点部署的特效类型）以及 ``warp_in_skill`` （命令关键字，``warp_in`` 或 ``nydus_in`` ）。
- **新增**：只要建筑声明了 ``warp_in_types`` ，它就会自动在自己的命令菜单里获得对应命令 —— 右键建筑 → 选择单位类型 → 点击目标格。目标格必须带有所需的建造场，且位于 ``warp_in_field_radius_m`` 半径内。
- **改动范围**：``soundrts/world_warp_in.py`` 、``soundrts/worldorders/warp_in.py`` 、``soundrts/definitions.py`` 。

**新增：建筑燃烧自毁（低血量着火）**

- **新增**：建筑血量降到阈值以下就会着火，持续掉血直到爆炸 —— 这就是星际 1 / 2 的「建筑着火」机制。新增的关键字是 ``burn_hp_threshold_pct`` （血量低于最大值的这个百分比时开始着火，默认 33）、``burn_damage`` （每次燃烧扣血）以及 ``burn_interval`` （两次燃烧扣血的间隔秒数）。
- **改动范围**：``soundrts/world_building_burn.py`` 、``soundrts/worldunit/world_status_update.py`` 、``soundrts/definitions.py`` 。

**改进：星际模组现在同时支持星际 1 与星际 2**

- **新增**：星际模组的 rules 文件现在给神族单位与建筑配上了**等离子护盾**，``protoss_plasma_shields`` 的 1–3 级升级会提高护盾上限。
- **新增**：补齐了 SC2 单位 —— 轨道命令中心、MULE、建造者、破坏者、恶蝠、渡鸦、旋风、哨兵、追猎者、禁卫、虚空舰、刺虫、感染者、刺蛛、毒蛇与巢虫。
- **新增**：折跃传送门与虫道建筑，并接入命令菜单。
- **改动**：战斗单位之间不再互相阻挡（在轻甲 / 重甲 / 巨型三个基类上设 ``collision 0`` ），这就是星际的移动模型；建筑仍然挡路。
- **改动**：异虫士兵与工人通过新增的 ``zerg_unit`` 基类获得脱战自然回血（``hp_regen 0.5`` 、``hp_regen_cd 5`` 、``hp_regen_ready 8`` ）。
- **改动范围**：``mods/starcraft/rules.txt`` 、``res/ui/style.txt`` 、``res/ui*/tts.txt`` 。

**新增：新关键字已写入文档**

- 模组制作指南新增了「星际争霸模组新关键字」一节，涵盖护盾层、折跃传送门 / 虫道、建筑燃烧自毁、脱战回血与单位碰撞，每一项都有对照表和 rules 示例。该节已用**全部 5 种文档语言**撰写（英文、中文、西班牙文、意大利文、巴西葡萄牙文）。
- **新增**：每项新原语都补了回归测试：``test_starcraft_shields.py``、``test_starcraft_warp_in.py`` 与 ``test_starcraft_building_burn.py``，另有发行说明审计 ``test_changelog_1524.py``。
- **改动范围**：``doc_src/src/*/mod/modding.rst`` 。

**修复：排阵型后「显示正在攻击」却并没有攻击，单位还会半路卡住**

- **问题**：给部队排好阵型之后，再用「移动」或「攻击」下达指令，界面会一直播报「正在攻击 XXX」，但单位其实既没有真的开打，也没有继续前进。有时几个单位会直接停在半路上，永远跟不上大部队 —— 例如 ``测试2`` 存档里 28 个战斗单位开往 a1 时，**必定有 3 个步弓手停在 d2 不再前进**。没有阵型时不会这样。
- **原因一（阵型槽位判定越界）**：阵型槽位会被换算成一个缩放子格目标 ``ZoomTarget``。``zoom_cell_contains()`` 判断「某点是否落在同一个子格」时，只把坐标折算成子格编号再夹到网格边界，却**没有先检查这个点是不是真的在目标方格内**。于是还在 d2（离 a1 有四格远）的单位被折算后夹到 a1 的**边缘子格**上，``contains()`` 误判成「已到达」，``go`` 指令随即判定完成 —— 单位就永久停在了半路上。队伍排成横队时槽位被压到方格边界，落在同一个角落子格上的单位就集体中招。
- **原因二（站桩不跨格）**：``formation_stand_ground()`` 只看单位是不是 ``guard`` 模式，完全无视玩家**明确下达**的跨格指令。玩家命令近战单位去攻击隔壁格的城堡时，单位被「不许离开本方格」的规则否决，于是站在原地不动，界面却播报「攻击城堡」。
- **原因三（阵型槽位离目标太远）**：横排阵型的两端单位离目标（城堡）可能有十几米，比自己的武器射程还远。单位死守槽位不动，就永远进不了射程 —— 同样是「显示攻击、实际没打」。
- **原因四（反击动作饿死其它指令）**：被远处敌人打中的站桩单位会对着一个**根本够不着**的敌人建立 ``AttackAction``。这个动作永远不会结束，而 ``update()`` 在 ``AttackAction`` 运行期间会跳过 ``_execute_orders()``，于是该单位自己的移动 / 攻击指令被永久饿死。
- **修复**：``zoom_cell_contains()`` 与 ``ZoomTarget.contains()`` 现在都要求被查询的点**必须落在该方格自己的边界内**，越界一律判否；``formation_stand_ground()`` 增加 ``target`` 参数，玩家明确下达的跨格指令会解除「不许离格」的限制；新增 ``_slot_can_reach_target()`` 与 ``_close_in_on_target()``，槽位离目标超出武器射程时单位会主动拉近距离而不是死守槽位；新增 ``_can_reach_attacker()``，够不着的攻击者不再建立死胡同动作（并清掉 ``last_attacker``），再次被攻击会重新触发。
- **改动范围**：``soundrts/worldroom.py``、``soundrts/world_formation.py``、``soundrts/worldunit/world_movement.py``、``soundrts/worldunit/world_ai_decision.py``、``soundrts/worldorders/movement.py`` 。

**修复：读取存档后镜头焦点回到出生点**

- **问题**：保存游戏时玩家正看着某个方格（例如 ``d1`` 或 ``10,5``），读取该存档后镜头却跳回出生点（城镇中心所在的 a1）。
- **原因**：存档时 ``_Savable.__getstate__()`` 会把 ``interface`` 整个从 pickle 里剔除（它带着 pygame 界面与线程状态，没法序列化），而**焦点所在的方格正是 ``interface.place``** —— 它跟着一起没了。读取时 ``set_obs_pos()`` 走兜底逻辑 ``_initial_observer_place()``，返回第一个可控单位所在的方格，也就是出生点。
- **改进**：新增 ``soundrts/clientgame/focus_persistence.py``，把焦点快照成一份**纯数据**（方格编号，外加可选的缩放子格坐标）存进存档的 ``_saved_focus`` 字段；读取时按方格编号还原 ``interface.place``，并把自由镜头重新对准该格。旧存档没有这个字段，读取时会自动跳过还原，不会出错。
- **改动范围**：``soundrts/clientgame/focus_persistence.py``、``soundrts/game.py`` 。

**修复：读取存档后焦点方格播报「未知」**

- **问题**：焦点恢复之后，读取一份焦点在 ``10,5`` 的存档，客户端会先播报「10 , 5 , 未知」。
- **原因**：读档流程里的播报发生在服务器的第一份战争迷雾数据（``voila`` 事件）到达**之前**，客户端此时 ``scouted_squares`` 还是空的，方格自然被判成「未探索」。
- **改进**：``GameInterface`` 增加 ``_fog_synced`` 标志，在收到第一份 ``voila`` 时置位；还原焦点后不再立即播报，而是排进客户端主循环每帧都会处理的待播报队列，并标记「必须等迷雾就绪」。``flush_pending_square_announce()`` 只在迷雾数据到达后才真正朗读；若玩家在此之前已经移动到别的方格，这条播报直接作废。
- **改动范围**：``soundrts/clientgame/game_interface_base.py``、``soundrts/clientgame/game_navigation.py``、``soundrts/clientgame/focus_persistence.py`` 。

**修复：帝国时代 2 决定版「圣女贞德」第二章的中立据点会攻击玩家**

- **问题**：第二章的奥尔良 h7 据点（民兵 + 瞭望箭塔）在界面上显示为**中立**，却会主动攻击玩家；玩家一打它，它就变成「法兰克」。
- **原因一（地图槽位错位）**：Blois 营地原本被拆成**三行** ``computer_only``，而地图只声明了九行 ``trigger computerN``。``trigger computerN`` 是按**文件顺序**绑定到第 N 行 ``computer_only`` 的，多出来的一行让后面每个槽位整体错位一位：奥尔良 h7 拿到了**敌方**联盟（同时还带着 ``neutral`` 关键字，于是界面上画成中立、行为上却打玩家），勃艮第 f3 拿到了玩家的联盟（所以从不主动进攻），Blois 修道院拿到敌方联盟，英军 l6 前哨则完全没有触发器，留在默认的 ``ai`` 联盟上。
- **原因二（别名的位置解析）**：即使给槽位起了名字，引擎此前也是按**位置**去 ``world.players`` 列表里取人。而电脑玩家被打败后会从该列表里被移除，列表一缩短，后面每个别名就指向了**错误的槽位** —— 第二章有「清空所有敌人即失败」的触发器，打下 f3 那个小前哨就足以让 ``orleans_h7`` 指向英军 k5，于是目标 2 的 ``transfer_units orleans_h7 player1`` 把**英军的城堡和军队**交给了玩家。
- **原因三（阵营与联盟是两回事）**：``note_combat_with`` 在据点被打后会清掉 ``neutral`` 标记，于是玩家看到「法兰克」—— 法兰克这个 faction 和「联盟 1 / 联盟 2」互相独立，两个法兰克 faction 完全可以是敌人。
- **改进（引擎）**：``computer_only`` 行新增 ``name <别名>`` 关键字，地图可用别名直接写 ``trigger <别名> ...``，别名不受插入 / 删除 ``computer_only`` 行的影响；引擎把每个槽位与它创建的 Player 按**对象身份**绑定（``world.computer_slot_players`` / ``world.human_slot_players``），别名解析不再依赖会缩短的列表位置；地图加载时新增两条**诊断告警**——``trigger computerN`` 提到的方格属于别的槽位时告警，槽位的联盟与它自身的 ``neutral`` 性质矛盾时告警（中立据点挂在敌方联盟、敌对据点挂在玩家联盟）。
- **改进（地图）**：``mods/aoe2/single/Joan of Arc/2.txt`` 把 Blois 的两行合并为一行，槽位恢复到九个，每个槽位都带上别名，全部触发器改用别名引用。
- **改动范围**：``soundrts/world/world_map.py``、``soundrts/world/world_core.py``、``soundrts/world/world_objects.py``、``soundrts/worldplayerbase/triggers.py``、``mods/aoe2/single/Joan of Arc/2.txt`` 。

**修复：圣女贞德第二章目标 3「推进到城堡时代」无法完成**

- **问题**：玩家报告「我主要目标 3 推进到城堡时代无法完成，因为没有城镇中心」。
- **原因**：章节原本**一个建筑都不给玩家**。只有 ``town_center`` 和 ``townhall`` 声明了 ``can_advance feudal_age castle_age imperial_age``，没有城镇中心就意味着：升级菜单里**根本没有**「推进到封建时代」这一项；没有仓库，农民采集的资源无处存放；没有建造菜单，不能盖房子、磨坊与农田。玩家唯一能拿到城镇中心的时机是完成目标 2（把贸易马车从 Blois 护送到奥尔良，约十五格路程），而那时还得凑够封建的 500 食物与城堡的 800 食物加 200 黄金 —— 而全图唯一的食物是一处**有限的** 200 食物果园，且没有磨坊也没有农田（磨坊要城镇中心，农田要磨坊）。这一章是**在构造上就不可通关**的。
- **改进（引擎）**：``soundrts/world_build_rules.py`` 新增 ``_auto_enable_farm_cultivation()``：声明了 ``auto_cultivate`` 的采集类建筑（农田）一建成就自动进入自动耕种模式。此前农田的 ``current_production_mode`` 是 ``None``，``world_status_update.py`` 没有这个分支，于是收完 175 食物后**永远不会再种**，玩家必须手点每一块农田的「开始自动耕种」，忘掉的农田就永久停产。
- **改进（地图）**：Chinon 现在按其它圣女贞德章节的样式开局，给玩家城镇中心、4 个农民、4 座房子、磨坊、3 块农田以及 300 金 / 300 木 / 1000 食物 / 150 石；奥尔良 h6 补上磨坊与 2 块农田，h7 补上市场（城堡时代要求「两座不同的封建时代建筑」，市场正好与瞭望箭塔凑齐两座）；地图另加两处果园（g6 / h5，各 300 食物）。
- **改动范围**：``soundrts/world_build_rules.py``、``mods/aoe2/single/Joan of Arc/2.txt`` 。

**修复：圣女贞德第二章目标 4「摧毁一座英军城堡」凭空完成**

- **问题**：完成目标 2 之后，目标 4 紧接着就自动完成了 —— 玩家根本没有摧毁英军城堡，反倒是英军的城堡和军队因为上面的槽位错位归到了玩家名下。
- **原因**：``enemy_building_destroyed <方格> <类型>`` 的语义是「该方格上**不再有敌方**的这类建筑」，因此**易主**（移交 / 占领）同样会让它成立 —— 建筑不再属于敌人，但它根本没有被摧毁。
- **改进**：目标 4 的条件改为 ``(and (enemy_building_destroyed k5 aoe_castle) (killed_target k5 1 aoe_castle enemy))`` 的形式，额外要求那座城堡确实是被玩家一方**摧毁**的。
- **改动范围**：``mods/aoe2/single/Joan of Arc/2.txt`` 。

**验证**

- ``soundrts/tests/test_formation_slot_and_save_focus.py`` —— 新增测试：阵型槽位不得把另一个方格的坐标误判为「已在槽位内」、整队行阵能走到远端方格、焦点数据的存档往返、迷雾未同步时不播报方格、玩家已经移动时丢弃待播报。
- ``soundrts/tests/test_joan_ch2_computer_slots.py`` 与 ``soundrts/tests/test_joan_ch2_computer_slots_runtime.py`` —— 新增测试：第二章九个槽位的方格 / 联盟 / 中立标志逐条核对，别名在运行时能正确解析，中立的 h7 据点不视玩家为敌人而敌对的 f3 前哨视玩家为敌人，引擎的两条诊断告警确实会响。
- ``soundrts/tests/test_joan_ch2_objective3_reachable.py`` —— 新增测试：真实构建第二章世界，逐项断言开局有城镇中心、有人口余量、有磨坊与农田、农田收完后会自动补种、拿到奥尔良后拥有两座不同的封建时代建筑、两段升级都能付得起。
- ``soundrts/tests/test_joan_ch2_objective4_requires_destruction.py`` 与 ``soundrts/tests/test_joan_ch2_full_flow.py`` —— 新增 / 扩充测试：目标 4 在城堡只是易主时**不得**完成，被真正摧毁时才算完成。

1.5.2.3
-------

**新增：关卡内容按难度分支**

- **新增**：引擎现在可以像帝国时代 2 决定版原版那样，让**关卡内容**随玩家选择的难度而变化。新的触发器条件是 ``(difficulty <档位>)``：``(difficulty standard)`` 只在标准档成立，``(difficulty >= hard)`` 从困难档起成立（因此也覆盖极难档），``(difficulty != easy)`` 在除简单档之外都成立。一个触发器只接受**一个**条件，所以复合判断要用布尔组合 ``(and ...)`` 与 ``(or ...)`` —— 例如 ``(and (difficulty >= hard) (timer 30))`` 就是「困难档起 **并且** 过了 30 个计时刻」。
- **新增**：``story`` **语义档**。``(difficulty story)`` 在**简单与标准**两档成立 —— 也就是拿到决定版「标准档礼物」的两档。简单档相当于决定版的 Story mode，比标准档更宽松，所以两档都发放这份礼物。``story`` 没有高低之分，因此 ``(difficulty >= story)`` 永远为假；它只支持等值与不等值比较。精确比较 ``(difficulty standard)`` 保持原义：只匹配标准档。
- **五档难度**：单人战役的难度档位 key 依次为 ``easy``、``standard``、``moderate``、``hard``、``extreme``，次序即 ``easy < standard < moderate < hard < extreme``。触发器里写的就是这些 key，例如 ``(difficulty standard)``、``(difficulty moderate)``、``(difficulty >= hard)``、``(difficulty extreme)``。
- **新增**：触发器动作 ``(remove_unit <方格> <类型> [数量])``。它删除该方格上该类型的单位或建筑，匹配方式与引擎其它地方一致（``man_at_arms`` 会被 ``militia`` 匹配到），而且是**真的删除**：对象会从主人的名册里摘掉、人口也会归还，路径随之确定性地恢复通畅。此前引擎只能删除地上的**物品**（``remove_ground_item``），所以「标准档下勃艮第城镇里没有守卫塔」这类差异根本无法表达。
- **范围**：``soundrts/worldplayerbase/triggers.py``、``soundrts/coop_difficulty.py``。

**改进：单人战役难度恢复为 5 档**

- **改动**：单人战役重新提供**五档**难度 —— 简单、标准、中等、困难、极难，极难档保留。决定版战役只有三档难度，但这不该让玩家失去额外这两档。
- **改动**：决定版的「标准档礼物」改用新的 ``story`` 语义档表达，覆盖**简单 + 标准**两档，因此简单档重新可选之后，这份礼物不会再悄悄丢失。
- **范围**：``soundrts/coop_difficulty.py``、``soundrts/campaign.py``。

**新增：三个 AoE2 战役逐章落实决定版难度差异**

三个 AoE2 战役共 **19 章**现在都按《帝国时代 2 决定版》原版记载的「难度差异」逐章落实。差异用新的触发器条件与新的 ``remove_unit`` 动作实现；当决定版的某个效果在本地章节里没有直接对应物时，映射关系在该章节的地图文件里写清楚了。

- **El Cid**（``mods/aoe2/single/El Cid/``）6 章：第 1 章 *Brother against Brother*（story 档玩家开局自带近射孔）、第 2 章 *The Enemy of my Enemy*（无差异）、第 3 章 *The Exile of the Cid*（story 档给玩家 1 座投石机用于攻取 GATA 营地）、第 4 章 *Black Guards*（story 档阿方索国王的基地带城堡，玩家开局自带近射孔）、第 5 章 *King of Valencia*（无差异）、第 6 章 *Reconquista*（起始舰队按档位不同：story 档 3 艘战船 + 3 艘快速火船 + 2 座攻城撞锤 + 4 名长枪兵，中等档 3 艘战船 + 3 艘火船 + 2 座包头撞锤 + 4 名长枪兵，困难与极难档 2 艘战船 + 2 艘火船 + 2 座 battering ram）。
- **Joan of Arc**（``mods/aoe2/single/Joan of Arc/``）6 章：第 1 章 *An Unlikely Messiah*（story 档英军据点没有守卫塔）、第 2 章 *The Maid of Orleans*（困难档起才有近射孔）、第 3 章 *The Cleansing of the Loire*（story 档没有蝎子，中等档多 1 座包头撞锤，困难与极难档再多 1 座 battering ram）、第 4 章 *The Rising*（无差异）、第 5 章 *The Siege of Paris*（story 档中央堡垒没有投石车与配重投石机、伏兵没有投石车；困难与极难档中央堡垒加城堡、轰炮塔与 2 名修士）、第 6 章 *A Perfect Martyr*（玩家得到 2 座投石机与 6 门轰炮，困难与极难档减半为 1 座投石机与 3 门轰炮；困难与极难档英军围城圈加 3 门轰炮与 1 座守卫塔；困难与极难档英军 15 分钟后多建一个城镇中心，写法是 ``(and (difficulty >= hard) (timer 30))``）。
- **William Wallace**（``mods/aoe2/single/William Wallace/``）7 章：第 4 章 *Research and Technology*（高于标准档时进攻的英格兰民兵换成 Men-at-Arms）；其余六章没有记载的差异，保持不动。
- **范围**：``mods/aoe2/single/El Cid/``、``mods/aoe2/single/Joan of Arc/``、``mods/aoe2/single/William Wallace/``。

**修复：触发器发放的科技不再只是「记个名字」**

- **修复**：``(add_units <科技>)`` 此前只是把科技名追加到 ``player.upgrades``，玩家已有的建筑与单位属性纹丝不动。现在科技会**真正作用**到已有单位上 —— 近射孔确实会去掉玩家继承的箭塔与城堡的最小射程，而不只是「被记下来」。
- **范围**：``soundrts/worldplayerbase/triggers.py``。

**修复：AoE2 战役脚本里的静默失败与过时文案**

圣女贞德与威廉·华莱士两个战役已逐章对照《帝国时代 2 决定版》原版审查，找出若干「表现与原版不符」甚至「根本没生效」的缺陷，现已全部修复。

- **修复**：*威廉·华莱士*第 7 章（城堡章）在玩家刚建完城堡时就触发 ``(victory)``，导致第二个目标还没达成章节就结束了。现在胜利统一由目标管理器判定，与其它章节一致。
- **修复**：*圣女贞德*第 4 章的失败条件写成了 ``(campaign_defeat)``，而引擎**不认识**这个动作 —— 触发器看上去生效了，实际什么也没做，该章根本不会判负。现在改为 ``(defeat)``，失去王太子的后果真正生效。
- **修复**：*圣女贞德*第 2 章的贸易车截止条件写成 ``(timer 600)``，但地图的 ``timer_coefficient 40`` 会乘在计时器上 —— 实际截止时间是 24 000 游戏秒（400 分钟），等于一段死代码。现在改为 ``(timer 15)``，正好是原本意图的 600 秒。
- **修复**：*圣女贞德*第 1 章只有一个目标，而原版把这件事拆成两个不同任务：先抵达罗贝尔在沃库勒尔的驻军，再把圣信送到希农的王太子处。现在两个目标分别注册：目标 1 文案 id ``8820``，目标 2 文案 id ``8821``。
- **修复**：*圣女贞德*第 2 章的开场文案仍在描述该章的**旧**设计（民兵与箭塔），而不是该章现在的样子 —— 前往布卢瓦领兵与 6 辆补给车、渡过卢瓦尔河桥运抵奥尔良、自建城镇进入城堡时代。文案（id ``8811``）已在该战役的**全部 13 种语言**中重写。同时用 ``global_population_limit 125`` 把该章人口上限设为城堡时代的 125。
- **修复**：*圣女贞德*第 4 章第二个目标误用了别的章节「歼灭伏兵」那一条文案，而献上圣物时播放的过场白用的是**奥尔良**城堡的过场。现在两者都有专用条目：目标 2 改用 id ``8904``（「护送王太子到兰斯大教堂」），过场白改用 id ``8905``（「兰斯祭坛的祝圣」），同样写进了**全部 13 种语言**。
- **修复**：*威廉·华莱士*第 1、4、5、6、7 章的英军只是触发器电脑：有起始部队，但**完全没有 AI**，于是他们站着不动，从不进攻。现在他们拿到真正的 AI（``(ai intermediate)``），并在需要的章节补上城镇中心、房屋、农场、兵营、箭塔与起始资源，英军这才真的能造兵与进攻。
- **修复**：*威廉·华莱士*第 6 章没有贸易经济：玩家没有市场、磨坊与贸易车，苏格兰盟友为圣物支付的报酬也从未写进脚本。该章现在提供市场、磨坊与贸易车，盟友在每件圣物送到时向玩家支付贡金。
- **范围**：``mods/aoe2/single/Joan of Arc/``、``mods/aoe2/single/William Wallace/``。

**新增：未知的触发器关键字现在会告警，不再静默失败**

- **新增**：引擎不认识的触发器动作关键字此前会被**一声不吭地丢弃**。所以像 ``(campaign_defeat)`` 这样的拼写错误看起来生效了，实际什么也没做。现在引擎会记录一条指明未知关键字的告警。每个关键字、每个触发器所属玩家只记一次，所以每秒触发的触发器不会刷屏。
- **范围**：``soundrts/worldplayerbase/triggers.py``。

**新增：可脚本化的镜头、高亮、揭雾与贡金**

新增四个触发器动作，让战役脚本控制玩家**看到**什么，以及盟友之间的资源流动。它们是引擎原语，任何 mod 都能用，不限于 AoE2 战役。

- **新增**：``(camera <方格>)`` 把玩家的视角移到某个方格并选中它。这是**纯客户端**效果 —— 服务器只发送方格编号 —— 因此绝不会造成不同步。
- **新增**：``(flash <方格> [r,g,b])`` 在某个方格上画一个短暂的扩散圆环，用来把玩家的注意力拉到某个位置。颜色可省略，默认为暖黄 ``255,220,90``。
- **新增**：``(reveal_map)`` 揭开整张地图的战争迷雾；``(reveal_area <方格> [半径])`` 揭开以某方格为中心、半径为*半径*个方格的邻域（默认 1，即只有该方格本身；省略方格则揭开整张地图）。被揭开的区域变成**已探索**区域，与作弊模式「显示全图」完全一致，也不会改变胜负判定。
- **新增**：``(tribute <资源> <数量> <目标>)`` 把资源从触发器所属玩家转给*目标*。资源名可以是引擎内部名（``resource1``…``resourceN``），也可以是 mod 在 ``parameters resource_names`` 里声明的名字（AoE2 mod 里是 ``gold``、``wood``、``food``、``stone``）。另外两种写法在触发器所属玩家**不是**付出方时明确方向：``(tribute from <付出方> <资源> <数量> <收取方>)`` 与 ``(tribute to <付出方> <资源> <数量> <收取方>)``。付出方资源不足时不会发生转移 —— 数量会被限制为实际拥有的量。
- **范围**：``soundrts/worldplayerbase/triggers.py``、``soundrts/clientgame/game_resources.py``、``soundrts/clientgame/game_visual_fx.py``、``soundrts/clientgamegridview.py``。

**文档**

- 制图文档现在说明 ``(difficulty ...)`` 触发器条件与 ``(remove_unit ...)`` 触发器动作，五种有文档的语言都有：``doc_src/src/zh/mod/mapmaking.rst``、``doc_src/src/en/mod/mapmaking.rst``、``doc_src/src/es/mod/mapmaking.rst``、``doc_src/src/it/mod/mapmaking.rst``、``doc_src/src/pt-BR/mod/mapmaking.rst``。
- 制图文档现在也在同样这五种语言里说明新增的 ``(camera ...)``、``(flash ...)``、``(reveal_map ...)``、``(reveal_area ...)``、``(tribute ...)`` 触发器动作，以及引擎对未知触发器关键字记下的告警。

**验证**

- ``soundrts/tests/test_campaign_difficulty_tiers.py`` —— 新增测试：在全部五档难度下载入全部 **19 章**，逐章断言 story 档确实拿到标准档礼物、更难的档位确实拿到额外敌人，以及决定版记为「无差异」的章节确实完全没有分支。
- ``soundrts/tests/test_difficulty_trigger.py`` —— 改回 5 档并补上 ``story`` 语义档的测试，另加 ``(remove_unit ...)`` 动作的测试（``is_a`` 链上的类型匹配、数量参数、方格名，以及确定性的删除顺序）。
- ``soundrts/tests/test_changelog_1523.py`` —— 审计测试：检查五种语言的发行说明都点名了本次发布的每一个主题，并且引擎侧的行为确实如此。
- ``soundrts/tests/test_campaign_script_primitives_and_fixes.py`` —— 本批修复新增的测试：验证 ``(camera ...)``、``(flash ...)``、``(reveal_map ...)``、``(reveal_area ...)``、``(tribute ...)`` 动作（含 ``from`` 写法与不足时的截断），断言未知触发器关键字会告警且只告警一次，逐条检查八个地图缺陷，验证华莱士的贡金确实进了玩家的钱袋，检查圣女贞德的新文案 id 在**全部 13 种语言**里都存在，并构建圣女贞德全部 6 章与华莱士全部 7 章。

1.5.2.2
-------

**新增：帝国时代 2 决定版剧情战役「El Cid」（熙德）**

- **内容**：新增第六个 AoE2 战役，取材自帝国时代 2 决定版《The Conquerors》的熙德战役，共 6 章，全部依据 Age of Empires 系列 Wiki 的真实战役资料编写：第一章 *Brother against Brother*（1072 年 tournaments 决斗，徒步的熙德先赢得比赛，再到马厩骑上巴比埃卡重新参战）、第二章 *The Enemy of my Enemy*（1081 年，托莱多叛乱，要用四件圣物买下伊玛目的帮助）、第三章 *The Exile of the Cid*（1082–1084 年，熙德只身流亡，独自走进塔霍城里）、第四章 *Black Guards*（1086–1089 年，护送阿方索国王回家，同时摧毁黑卫队的六座海港）、第五章 *King of Valencia*（1087–1094 年，德尼亚守不住，南渡埃布罗逃往瓦伦西亚）、第六章 *Reconquista*（1094 年，希梅娜·迪亚斯守住瓦伦西亚，奇迹要在围城结束前建成）。
- **文明切换**：这个战役在章节之间会换文明 —— 第 1、2、5、6 章是西班牙人，第 3、4 章是撒拉逊人。为此地图文件里新增了 ``player_faction <文明名>`` 关键字：``campaign.txt`` 的 ``default_faction`` 对整个战役生效，但某一关需要换文明时，地图自己的 ``player_faction`` 优先。此前引擎只有战役级默认值，无法表达「中途换文明」。
- **触发器比较运算符**：地图解析器此前会把 ``(var x >= 3)`` 里的 ``>=`` 当成未知单位类型而报警告。比较运算符（``==`` ``!=`` ``<=`` ``>=`` ``<`` ``>``）现在被识别为运算符，不再误报。
- **配套文件**：战役专属的 ``rules.txt``（熙德本人、骑马的熙德·坎佩亚多、熙德的遗体、瓦伦西亚城堡等 ``npc_*`` 单位）、``campaign.txt``、``ui/style.txt``（地名与人名）以及 **13 种语言**的 ``ui*/tts.txt``（英文、德文、西班牙文、法文、意大利文、葡萄牙（巴西）文、波兰文、捷克文、斯洛伐克文、俄文、乌克兰文、白俄罗斯文、越南文、中文）。
- **范围**：``mods/aoe2/single/El Cid/``、``soundrts/game.py``、``soundrts/world/world_map.py``、``soundrts/tests/test_el_cid_campaign.py``。
- **验证**：新增 ``soundrts/tests/test_el_cid_campaign.py`` —— 逐章检查地图能被解析、网格尺寸正确、没有环绕路径、目标（主目标 / 次目标）账目自洽、章节文明与决定版原版一致、每个 ``npc_*`` 单位在 ``ui/style.txt`` 里都有名字（否则无法被选中或锁定）、每一个被引用到的 TTS 编号在英文和全部 12 个本地化目录里都存在，以及熙德的 TTS 编号不与另外两个 AoE2 战役冲突。

**修复：文明专属科技泄漏到别的文明的单位上**

- **问题**：不列颠的巨型投石机在属性界面里列出了「第一次十字军东征」—— 那是西西里人的独特科技。``first_crusade`` 由西西里的唐克楼研究，但唐克楼不是任何文明的种族表变体（西西里人靠 ``sicilian_villager`` 的 ``can_build`` 建造它），于是 ``is_tech_researchable_by_player()`` 跳过了种族检查，直接去看 ``donjon.can_research``，结果把这项科技授权给了全部 42 个文明。
- **改进**：兜底逻辑现在还要检查这个文明**能不能真的造出那座建筑** —— 要么种族表把这个建筑映射到这个文明，要么该文明自己的某个单位在 ``can_build`` 里列了它。造不出那座建筑的文明，永远不可能研究那座建筑所研究的东西。
- **实测**：用一份独立从 mod 数据（种族表 + ``can_build`` + ``can_research``）推导出的基准，对全部 42 个文明 × 249 项科技做了比对：修正了 207 处不符，没有引入新的不符。在属性面板这一层，过滤掉 11460 条泄漏条目之后，显示的科技数量与该文明实际可研究的完全一致。
- **范围**：``soundrts/attributes/utils.py``、``soundrts/definitions.py``、``soundrts/tests/test_can_use_tech_civ_filter.py``。

**修复：单人战役菜单里 0.txt 序章不出现，第一关也无法解锁**

- **问题**：单人战役菜单有三个叠加的缺陷，导致玩家根本没法开始战役。其一，菜单循环用 ``continue`` 跳过了所有 ``CutSceneChapter``，序章 0.txt 在菜单里**完全不出现**，玩家没有入口去播放它。其二，「当前可玩」的判断是死代码：菜单用 ``ch_idx <= bookmark`` 判断「已完成」、``ch_idx == bookmark`` 判断「当前可玩」，而 ``chapters[0]`` 正是被跳过的那本序章，于是「当前可玩」永远匹配不到任何任务章节 —— 第一关 1.txt 永远是「未解锁」。其三，``unlock_next()`` 存的是「刚完成章节」的下标，所以刚通关的那一关反而显示成「当前可玩」，真正的下一关落在书签之后变成「未解锁」，战役无法推进。
- **改进**：书签语义统一为「下一个可玩章节在 ``chapters`` 中的下标」，与已有的合作战役路径（``unlock_next_coop`` / ``_available_coop_chapters``）保持一致：下标小于书签 = 已完成，等于书签 = 当前可玩，大于书签 = 未解锁。``unlock_next()`` 会推进到下一个可玩章节并跳过过场章节（过场不占可玩位置）。序章 0.txt 现在会显示出来、也可以选择（过场不参与书签计数，只作为播放入口）。
- **附带修复**：``campaigns.ini`` 的读写有 5 处文件句柄泄漏 —— ``open()`` 返回的文件对象既没有交给 ``configparser`` 关闭也没有自己关闭，在 Windows 上很快耗尽句柄，而且 pytest 会把 ``ResourceWarning`` 升级成错误。改用 ``with`` 之后与 ``campaign_hero.py`` 已有的 ``encoding="utf-8"`` 写法一致。
- **验证**：新增 ``soundrts/tests/test_campaign_chapter_unlock.py`` —— 真实构建战役菜单并逐关核对。全新存档时 8800（序章）可选、1–6 全是「未解锁」；玩过 0.txt 之后 8800 标为「已完成」、第 1 关可选、「继续」指向第 1 关；通关第 1 关之后第 1 关标为「已完成」、第 2 关可选、「继续」推进到第 2 关。6 个战役（Joan of Arc、William Wallace、Raynor、nathan tech、crazyMod、sc_campaign）逐关推进均已核对，含中途过场（nathan 第 13 章）与随机地图关卡（Raynor 第 29 章）。
- **范围**：``soundrts/campaign.py``、``soundrts/tests/test_campaign_chapter_unlock.py``。

**修复：属性界面把「命中加成」念成「伤害加成」**

- **问题**：属性界面的 ``*_vs`` 行标签是用「属性名里含不含 mdg / rdg」猜出来的。``rdg_hit_rate``（远程命中率）里当然含 ``rdg``，于是它的标签被套成了 ``RDG_VS``（``4406`` 远程伤害加成）—— 明明是**命中率**，却念成**伤害加成**。玩家在巨型投石机（``rdg_hit_rate_vs building 65``）的属性界面里听到的是「远程伤害加成 对抗 建筑 65」，而正确说法是「远程命中加成 对抗 建筑 65」。
- **波及范围**：这个猜测把**所有**以 ``rdg_`` / ``mdg_`` 开头、但含义并不是伤害的属性都念错了 —— 命中率、闪避率、攻击间隔、射程、暴击率、穿甲、冲锋伤害…… 30 个标签全部念成了「近战/远程伤害加成」。
- **改进**：标签不再靠猜。``soundrts/attributes/utils.py`` 的 ``STAT_TTS_NAMES`` 里本来就有每一项 ``*_vs`` 属性的权威映射（``mdg_hit_rate_vs`` → ``MDG_COVER_VS``、``rdg_hit_rate_vs`` → ``RDG_COVER_VS``、……），现在 ``VsHandler._vs_msg_for_attr()`` 先查这张表，查不到才退回旧的猜测逻辑。
- **范围**：``soundrts/attributes/vs_handler.py``。
- **验证**：新增 ``soundrts/tests/test_vs_handler_hit_rate_labels.py`` —— 断言命中率 / 闪避率的 ``*_vs`` 标签**不是**伤害标签、伤害本身的标签保持原样、带 ``_bonus`` 的仍然带「加成」二字，并且用真实的 ``res/ui-zh/tts.txt`` 拼出中文朗读文本，确认里面是「远程命中」而不是「远程伤害」。

**改进：测试套件不再受导入顺序影响**

- **问题**：``soundrts/lib/resource.py`` 在**导入时**就构造全局 ``res`` 单例，而这个构造会调用 ``load_rules_and_ai()`` → ``rules.load(<基础 rules>)``。``rules`` 是进程级单例，所以这次导入会把别的测试模块加载好的 mod 规则**整个替换掉**。当这次导入是懒加载（发生在某个 fixture 内部）时，它可能落在某个 module 级 fixture 装好 AoE2 mod 规则**之后**，于是 AoE2 的表被静默地换成了基础表 —— ``scorpion`` 类从规则里消失，``rules.get("scorpion", "can_use_tech")`` 返回空。
- **改进**：把资源栈的导入挪到 ``conftest.py`` 的**导入期**完成，这样基础规则的加载变成收集阶段的一次性事件，早于任何 fixture 安装 mod 规则。测试套件现在对这一次导入的先后顺序不再敏感。
- **范围**：``soundrts/tests/conftest.py``。

1.5.2.1
-------

**变更：移除回滚快照网络协议，回到确定性锁步**

- **问题**：回滚协议是为格斗游戏（以及后来的少数 RTS）设计的架构，实测下来它在本项目里付出的代价比它解决的问题更大。真实服务器 + 真实客户端 + 真实 socket 的对照测量结果：快照开销在 jl1 上是每帧 1.95 毫秒，在大图 cw1 上是**每帧 48.4 毫秒** —— 相当于 300 毫秒帧预算的 16% 常驻占用；保留 64 帧历史要多占 27 MB（jl1）到 **260 MB**（cw1）内存。而它本来要解决的问题（「暂停很久也能回滚」）在 cw1 上**根本走不通**：单个快照约 4.1 MB，窗口开到 256 帧就是约 1 GB 内存，58 秒暂停（193 帧）的重演外推约 **10.9 秒卡死**。回滚深度不是想开多大就能开多大，它被地图大小同时锁在内存和 CPU 上。
- **决策**：回到**确定性锁步**（deterministic lockstep）—— 服务器等所有玩家交齐本回合的指令，再统一广播。经典即时战略游戏（帝国时代 1/2/4、星际争霸 1/2）历来就是这么做的（详见 1.5.1.9 的发行说明）。锁步的「等最慢玩家」代价并没有想象中大：服务器按 ping 自动放大 ``fpct``，200 毫秒 ping 对应 2 帧回合（600 毫秒），300 毫秒以上对应 3 帧（900 毫秒），低延迟下锁步隐藏得相当好。
- **改进**：整个 ``soundrts/net/`` 包（``rollback.py``、``snapshot.py``、``session.py``、``input_stream.py``、``headless.py``）连同协议协商与协议修订号（``negotiate_protocol``）、``input`` 命令、客户端预测与快照回滚循环、``use_rollback_netcode`` 配置项全部删除。多播数据回到 ``Orders`` 屏障 + ``all_orders`` 广播这一条路上。**没有快照、没有历史窗口、没有重演，因此也不存在「回滚不回来导致世界分叉」这种状态** —— 锁步下落后只意味着一起变慢，不会分叉。
- **保留**：回放格式的三个修复（每条指令独占一行、时间戳单调、读取端按时间排序并缓冲）**全部保留** —— 它们与协议无关，锁步对局的回放同样受益。``replay_read_line()`` 能区分空行与文件末尾，多行指令不再让回放半路夭折。1.5.1.9 与 1.5.2.0 的发行说明作为历史记录保持原样。
- **范围**：``soundrts/net/``（整个包）、``soundrts/version.py``、``soundrts/serverroom.py``、``soundrts/serverclient.py``、``soundrts/clientserver.py``、``soundrts/clientservermenu.py``、``soundrts/game.py``、``soundrts/worldclient.py``、``soundrts/clientgame/game_interface_base.py``、``soundrts/clientgame/game_input_handler.py``、``soundrts/config.py``。
- **端到端验证**：新增 ``soundrts/tests/test_net_lockstep_end_to_end.py`` —— 它驱动**真实的服务器**与**真实的客户端**，跑**真实的 loopback socket**：两个客户端用朴素的 ``<version> <login>`` 登录，主建房、客人登记、主机开局，双方从服务器发来的字节重建世界，然后一轮一轮地应答通信回合、接收 ``all_orders``、推进模拟。最后断言两个世界的**摘要相同**（摘要覆盖每个玩家的资源与每个单位的 id 和位置）—— 也就是两次模拟确实一致。这是唯一能证明这次「摘除手术」没有破坏线路格式的测试。

**新增：网络协议回归测试（锁步专用）**

- **改进**：``soundrts/tests/test_net_protocol.py`` 改为覆盖纯锁步链路：登录行仍然按 ``<version> <login>`` 解析；``Orders`` 屏障仍然要等齐**每一个**玩家的指令才会放行。
- **范围**：``soundrts/tests/test_net_protocol.py``。

**修复：属性界面把「命中加成」念成「伤害加成」**

- **问题**：属性界面的 ``*_vs`` 行标签是用「属性名里含不含 mdg / rdg」猜出来的。``rdg_hit_rate``（远程命中率）里当然含 ``rdg``，于是它的标签被套成了 ``RDG_VS``（``4406`` 远程伤害加成）—— 明明是**命中率**，却念成**伤害加成**。玩家在巨型投石机（``rdg_hit_rate_vs building 65``）的属性界面里听到的是「远程伤害加成 对抗 建筑 65」，而正确说法是「远程命中加成 对抗 建筑 65」。
- **波及范围**：这个猜测把**所有**以 ``rdg_`` / ``mdg_`` 开头、但含义并不是伤害的属性都念错了 —— 命中率、闪避率、攻击间隔、射程、暴击率、穿甲、冲锋伤害…… 30 个标签全部念成了「近战/远程伤害加成」。
- **改进**：标签不再靠猜。``soundrts/attributes/utils.py`` 的 ``STAT_TTS_NAMES`` 里本来就有每一项 ``*_vs`` 属性的权威映射（``mdg_hit_rate_vs`` → ``MDG_COVER_VS``、``rdg_hit_rate_vs`` → ``RDG_COVER_VS``、……），现在 ``VsHandler._vs_msg_for_attr()`` 先查这张表，查不到才退回旧的猜测逻辑。
- **范围**：``soundrts/attributes/vs_handler.py``。
- **验证**：新增 ``soundrts/tests/test_vs_handler_hit_rate_labels.py`` —— 断言命中率 / 闪避率的 ``*_vs`` 标签**不是**伤害标签、伤害本身的标签保持原样、带 ``_bonus`` 的仍然带「加成」二字，并且用真实的 ``res/ui-zh/tts.txt`` 拼出中文朗读文本，确认里面是「远程命中」而不是「远程伤害」。

1.5.2.0
-------

**修复：回滚倒回第一帧时游戏会永久卡死**

- **问题**：回滚网络协议每帧都会给世界拍快照，当服务器否定了某个预测时就把世界还原回去。第 0 帧的快照是在模拟**尚未运行过**的时候拍的，所以有几个计数器还不存在 —— 它们是由 ``World.update()`` 按需创建的。快照用的兜底取法（读类属性）对「实例和类上都没有」的属性返回 ``None``，于是就把它们记成了 ``None``。
- **崩溃点**：还原时这个 ``None`` 被写进了世界的实例字典，而实例字典会**遮蔽**类属性，把按需初始化彻底废掉。于是下一次模拟算 ``self.time - None``，抛出 ``TypeError: unsupported operand type(s) for -: 'int' and 'NoneType'``。世界线程只捕获并记录这个异常，于是世界不再前进，而客户端还在继续跑 —— **画面卡死，玩家看不到任何报错**。受影响的计数器是 ``_last_full_terrain_update`` （周期性地形刷新）和 ``_last_perception_cleanup`` （周期性感知清理）。
- **改进**：缺失的属性干脆**不再捕获**，这样还原之后按需初始化会像新世界一样重新跑一遍；还原那一侧也把 ``None`` 过滤掉了，所以旧版本写下的快照同样不会再毒化世界。除此之外，这些按需初始化的计数器现在有了类级默认值（``_last_full_terrain_update = 0``、``_last_perception_cleanup = 0``、``previous_previous_state``），快照与模拟对它们的取值也就一致了。
- **范围**：``soundrts/net/snapshot.py``、``soundrts/world/world_core.py``。

**修复：客户端会悄悄与其他玩家分叉，谁都不知道**

- **问题**：回滚协议只能倒回到历史窗口覆盖的范围（64 帧，即 19.2 秒的虚拟时间）。落后得更多的客户端 —— 比如用 F10 暂停了很久 —— 就再也倒不回去了。它手上的世界于是保存着一个刚被服务器否定的预测，而这个世界在**整局剩余时间里都是可以证明是错的**。
- **缺陷**：回滚管理器其实已经标记了这件事（``unrecoverable_desync``）并做了计数，但**根本没有人读这个标记**。客户端于是拿着错的世界继续打，与其他玩家、与服务器静默地分叉。没有报错，没有提示，什么都没有 —— 只是这局游戏越来越不对劲。
- **改进**：协调器把这个标记暴露出来，游戏界面在每模拟一帧之前都会检查它。一旦触发，就会告诉玩家发生了什么（「与对手不同步：落后太多，无法回滚，已结束本局」），并一并播报统计数字（回滚了多少次、最深的一次回滚了多少帧），然后结束本局，而不是拿着一个毫无意义的世界继续打。
- **范围**：``soundrts/worldclient.py``、``soundrts/clientgame/game_interface_base.py``、``soundrts/clientgame/game_input_handler.py``。

**修复：回滚对局的回放根本放不出来**

- **问题**：回放写入端把一整串多行指令当作**一行**写进文件。一串指令里可能有好几条指令（比如一条 ``control`` 加上它触发的 ``order``），把它们写在一起就会在回放文件里留下裸换行。读取端是按**行**读的，于是它遇到一条既没有时间也没有玩家编号的续行，解析时抛出 ``ValueError: invalid literal for int() with base 10: 'order'``，回放在第一行这样的地方就死了。
- **改进**：现在每条指令独占一行，各带自己的时间与玩家编号。因此回滚对局的回放可以从头放到尾。
- **范围**：``soundrts/worldclient.py``。

**修复：回滚对局的回放会在第一次回滚处卡住**

- **问题**：回放写入端用世界的时间给每条记录盖时间戳。而回滚会把世界倒回去、把倒回去的那些帧重新模拟一遍，于是世界的时间会**往回走**一小段。回放的时间戳因此不是单调的 —— 会出现一条记录写在另一条更晚的记录**后面**的情况；而读取端是等着时间戳与世界的当前时间精确相等的，于是它在第一条倒序的记录上就卡住，后面整段回放再也不会播放。
- **改进**：写入端的时间戳改为由**帧号**推导（``frame * 300`` 毫秒），不再读世界的时间。帧号在构造上就是单调的，所以回放也天然单调。读取端则改为施加所有「时间 **≤** 世界当前时间」的记录（不再等精确匹配），尚未到期的记录放进缓冲区暂存，并且整份文件按时间顺序施加 —— 倒序的记录会被放到正确的时刻，而不是被丢掉。另外，时间戳不是 300 毫秒整数倍的记录，也不会再挡住它后面的记录。
- **向后兼容**：旧写入端产生的回放依然能播放。续行会被识别出来，还原成同一玩家在同一时刻的指令；新增的 ``replay_read_line()`` 也能把空行和文件末尾区分开。
- **范围**：``soundrts/worldclient.py``、``soundrts/game.py``。

**新增：本次发行的回归测试**

- **范围**：``soundrts/tests/test_rollback_defects_regression.py``。


1.5.1.9
-------

**新增：回滚网络协议 —— 对局不再等最慢的玩家**

- **问题**：旧的锁步协议要求服务器等**所有**玩家都到齐才广播一个回合。于是在一条慢连接上，整局游戏都被最慢的那个玩家拖住，哪怕他此刻什么也没干。
- **改进**：新增主机权威协议。服务器不再自己模拟世界，而是给每一个收到的输入盖上一个递增的权威帧号并立即广播。客户端立刻执行自己的命令，并对其他玩家的输入做**预测**；当服务器确认的输入与预测矛盾时，客户端会恢复到第一个分叉帧的快照，再重新模拟到当前帧。「等最慢玩家」这道坎就此消失。
- **默认启用**：回滚协议现在是默认协议。可以在配置文件里关掉（``use_rollback_netcode = 0``）。
- **两种协议仍然共存**：不声明回滚协议的客户端仍然走旧的锁步协议（``lockstep``）；当一局里的玩家并非全都支持回滚（``rollback``）时，服务器也会退回锁步 —— 所以旧客户端依然能和新主机对战。
- **真实网络验证**：整条链路 —— 真实 TCP socket、真实服务器、真实线路格式、两个客户端同时模拟 —— 由 ``soundrts/tests/test_net_rollback_live.py`` 覆盖，包含四个场景：基线收敛（逐位一致、零次回滚）、高延迟（客户端预测、回滚、重演后依然收敛）、中途掉线（幸存者与「没人离开」的参照局保持一致）、中途旁观追帧。
- **范围**：``soundrts/net/input_stream.py``、``soundrts/net/rollback.py``、``soundrts/net/session.py``、``soundrts/net/headless.py``、``soundrts/serverroom.py``、``soundrts/worldclient.py``、``soundrts/game.py``、``soundrts/config.py``、``soundrts/version.py``。

**新增：回滚架构在本品类中的位置**

- **背景**：经典即时战略游戏（帝国时代 1/2/4、星际争霸 1/2）历来采用确定性锁步（deterministic lockstep）：每个客户端各自跑完整模拟，网络上只交换命令，代价是任何一次网络抖动都会让全场一起等最慢的那条连接。回滚（rollback）源自格斗游戏（GGPO 一系），进入即时战略品类只是近年的事：Mushroom Wars 2 在 2016 年上线时已采用锁步加回滚的混合方案，Stormgate 则在 2023 年 10 月的封测中启用了回滚，被广泛报道为第一款使用回滚的即时战略游戏。
- **本项目**：SoundRTS 从 1.5.1.9 起采用主机权威加客户端预测加快照回滚的架构，与上面两例属于同一条技术路线。经典作品遇到不同步只能靠校验和比对后踢掉出问题的玩家；回滚架构下服务器握有权威，可以在历史窗口内自动修复，超出窗口时明确告警并干净地结束本局，而不是留一个悄悄分叉的世界。
- **历史窗口**：回滚必须保留一段可回退的世界快照 —— 这是锁步架构里根本不存在的概念，因为锁步下的「落后」不会造成世界分叉，只会一起变慢。本项目的窗口是 64 帧，每帧 300 毫秒，即 19.2 秒游戏时间；窗口内的落后会被无声地回滚并重演，玩家察觉不到。
- **范围**：仅补充文档说明，代码没有改动。

**新增：分层世界快照与强摘要**

- **问题**：回滚网络协议必须能把模拟倒回任意一帧再重放，这既需要完整捕获并精确还原整个世界的可变状态，也需要一种办法来**证明**这次还原确实复现了原状态。
- **改进**：``soundrts/net/snapshot.py`` 按层捕获世界 —— L0 是标量与随机数状态，L1 是玩家状态，L2 是热点实体的 ``__dict__`` 以及它们所在容器的副本，L3 是结构变化，L4 是碰撞图与调度事件闭包的状态。还原是捕获的精确逆操作，而 ``strong_digest()`` 对结果做哈希（资源、人口、升级、每个单位的 id / 位置 / 朝向 / 血量以及随机数状态 —— 不是浅层哈希），因此还原后的世界可以与重新模拟出来的世界直接比对。测试用这个摘要断言一次往返之后逐位相等。
- **范围**：``soundrts/net/snapshot.py``。

**新增：协议协商与协议修订号**

- **问题**：此前客户端声明的只有协议*名称*，于是没有办法区分「客户端说的是同一套网络代码」与「客户端说的是同一套网络代码的不同版本」。后者才是危险的那一种：两边会对「一帧是什么」或者「输入按什么顺序生效」产生分歧，对局就会静默损坏 —— 不报错，只是世界慢慢分叉。
- **改进**：在协议名旁边加上了*修订号*。客户端在登录行里声明 ``<protocol>/<revision>``，服务器则在 ``start_game`` 与 ``start_spectating`` 之前声明协商出的协议。``negotiate_protocol()`` 只有在所有玩家都支持回滚**且**都说出同一个修订号时才使用回滚；修订号不一致就退回人人皆懂的锁步，并写进日志。只有协议名没有修订号的写法仍然被接受，视为修订号 1，因此旧客户端完全不受影响。
- **范围**：``soundrts/version.py``、``soundrts/serverroom.py``、``soundrts/servermain.py``、``soundrts/clientservermenu.py``、``soundrts/clientserver.py``。

**新增：回滚协议下的实时旁观模式**

- **问题**：锁步协议下，旁观者靠重放服务器保留的通讯回合来重建对局。回滚协议下没有通讯回合：对局是一串帧，每帧是一组每玩家的输入，旁观者根本没有东西可以重放。
- **改进**：中途加入回滚对局的旁观者会收到服务器发来的完整输入历史，服务器也会持续向旁观者广播实时输入 —— 否则旁观者会卡在它追上的那一帧。旁观者会话（``SpectatorSession``）不做预测也不做投机步进：它等当前要重放那一帧的权威输入到达，然后再应用。
- **范围**：``soundrts/net/session.py``、``soundrts/serverroom.py``、``soundrts/worldclient.py``、``soundrts/game.py``、``soundrts/tests/test_net_rollback_spectator.py``。

**修复：玩家退出后客户端与服务器分叉**

- **问题**：三个相关缺陷会让客户端在有人退出或有人旁观加入之后与服务器 —— 以及与每一个旁观者 —— 逐渐分叉。全程不报错，只是世界不再一致。
- **改进**：四处改动。服务器不再为退出者**已经回答过**的那些帧广播空输入 —— 这样的输入与该帧的权威记录相矛盾。退出者被移到「已离开」名单，并保留在它回答过的那些帧的输入向量里，因此重演这些帧时不会比服务器少算一条命令。重传也不能再覆盖某一帧的输入：现在**第一次**确认说了算，即使后来的副本内容不同也一样 —— 内容不同的副本只能来自与权威记录不一致的来源（例如退出时合成的空输入），采信它就会静默损坏那一帧。服务器现在也会把「只答了一半」的帧发给旁观者，而不是丢掉那些在旁观者加入之前就已到达、之后永远不会再发一次的输入。
- **范围**：``soundrts/net/input_stream.py``、``soundrts/net/rollback.py``、``soundrts/serverroom.py``。

**修复：主机建局时提示「与服务器连接错误」**

- **问题**：``soundrts/clientservermenu.py`` 里写的是 ``from ..version import ...``。该文件就在 ``soundrts`` 包的最外层，``..`` 指的是「soundrts 之上的一层」—— 那里并不存在。这条 import 写在函数里，所以只有在服务器真的发出「protocol」那一行时才会求值，也就是主机建局的时候。客户端随即崩溃，报 ``ImportError: attempted relative import beyond top-level package``，菜单显示「与服务器连接错误」。
- **改进**：同样的错误还存在于另外四处，都是潜伏的运行时炸弹（``soundrts/worldaction.py``、``soundrts/attributes/key_bindings.py``、``soundrts/worldunit/world_status_update.py``）。现已全部修好，并新增一条测试：用 AST 扫描整个包，任何越出所在包的相对 import 都会让测试失败，这类 bug 再也回不来了。
- **范围**：``soundrts/clientservermenu.py``、``soundrts/worldaction.py``、``soundrts/attributes/key_bindings.py``、``soundrts/worldunit/world_status_update.py``、``soundrts/tests/test_net_protocol.py``。

**修复：地图文本文件没有被关闭**

- **问题**：``_load_from_text_file`` 读完以后一直留着文件对象，每次加载地图都会泄漏一个 ``ResourceWarning``。
- **改进**：改用上下文管理器，地图一解析完就关掉句柄。这一点现在更要紧：无头多客户端网络测试会反复加载地图，泄漏的句柄会不断累积。
- **范围**：``soundrts/mapfile.py``。

**修复：热键测试的结果取决于本机键盘状态**

- **问题**：``key_event_to_binding_string()`` 会问 Windows 当前按着的是哪个*物理* Shift 键，以便区分 LSHIFT 与 RSHIFT —— 分层热键需要这个区别。而测试断言的是通用的「CTRL SHIFT d」，于是只有在那一刻恰好两个 Shift 都没按着时才会通过。在终端里（文字经常要按住 shift 选中），这就是抛硬币：同一个提交这次绿下次红。
- **改进**：测试现在会屏蔽物理按键查询，于是它检查的是*逻辑*，而不是运行它的那台机器的状态。
- **范围**：``soundrts/tests/test_hotkey_editor.py``。

**新增：AI 同时让多个生产建筑忙起来**

- **问题**：AI 只通过**一个**生产建筑来训练军队：第一个能造这个单位的工厂拿到命令，其余工厂全部闲置。有两座兵营时，这意味着一半产能被浪费，军队只有玩家预期的速度的一半。
- **改进**：``_maintain_multi_queue_production()`` 会开出第二条、第三条……训练队列，每个自己拥有的生产建筑一条，仅限允许这样做的难度。它刻意做成规则驱动的：生产建筑是通过 ``effective_can_train`` 找出来的，而不是按类型名硬编码，于是帝国 2 的兵营、星际争霸的工厂、crazyMod 的车库都能一视同仁；训练的单位是*计划*要求的那些，并且尊重计划的配额，AI 不会造出比建造顺序更多的东西；开销来自规则文件，所以模组自己的经济体系会被尊重；类型比较走 ``equivalent()``，因为模组可能把自己的士兵叫 ``militia`` 而建筑上写的是文明皮肤。订单交给负载最轻的那座建筑，于是生产是被均衡的，而不是永远压在第一座工厂上。
- **难度分级**：``beginner`` / ``timers`` 保持单队列（行为不变），``intermediate`` 可多开一条，``advanced`` 两条，``expert`` 三条，``nightmare`` 四条。
- **范围**：``soundrts/worldplayercomputer.py``、``soundrts/world_ai_economy.py``、``soundrts/tests/test_ai_economy_scheduling.py``。

**新增：AI 把工人分散到各个食物来源**

- **问题**：站在同一个格子上的村民会被派往*同一个*采集目标，于是整个经济跑在一块农田上，而旁边的果园空着。
- **改进**：两处改动。采集目标改为按*工人*记忆化，而不是按格子（候选*扫描*仍在同一回合的工人之间共享，所以分散工人的代价是每人一次廉价的挑选，而不是每人一次完整扫描）。负载均衡则发生在*挑选*环节：候选目标按当前负载分桶，只考虑负载最小的那一桶，再从中挑最近的那个。第一个工人去最近的来源，第二个工人发现已经有人在那儿了，就去下一个来源。负载用引擎通用的单位计数器统计，因此对所有模组都有效。
- **难度分级**：``beginner`` / ``timers`` 让工人保持扎堆（弱的 AI 应当容易被打败），``intermediate`` 把工人分散到「当前所缺资源」的各个来源上，``advanced`` 及以上会分散到所有来源，包括次优的那个。
- **范围**：``soundrts/worldplayercomputer.py``、``soundrts/world_ai_economy.py``、``soundrts/tests/test_ai_economy_scheduling.py``、``soundrts/tests/test_ai_gather_target_determinism.py``。

**新增：AI 自动管理主基地数量**

- **问题**：AI 过去只有在 ``ai.txt`` 写了「expand N」时才会开额外的主基地。大多数地图根本没这么写，于是 AI 死守一个基地直到卡住。
- **改进**：``_maintain_expansions()`` 现在有两个目标数量来源。``ai.txt`` 的「expand N」存在时仍然优先；否则由 ``_automatic_base_target()`` 决定，依据是难度档位（``expansion_headroom()``：初级的 AI 绝不自行扩张，专家可以多开三个基地）、人口压力（住房必须填满 75 %），以及基地自己的规则属性 ``ai_base_worth_expanding`` —— 模组可以为某个基地禁止扩张。两道保险让自动扩张不会打乱建造顺序：基地的造价必须付得起，而且计划为下一座建筑攒下的木头不会被花在基地上。这一切都是规则驱动的：基地类型是通过主工人找到的，因此带孵化场或指挥中心的模组同样适用。
- **范围**：``soundrts/worldplayercomputer.py``、``soundrts/world_ai_economy.py``、``soundrts/tests/test_ai_economy_scheduling.py``。

**新增：规则驱动的 AI 经济策略模块**

- **调整**：``soundrts/world_ai_economy.py`` 是面向电脑玩家的、与模组无关的策略层。它包含难度分级辅助函数（``balancing_tier``、``balances_workers``、``balances_strictly``）、基地扩张策略（``expansion_headroom()``、``population_is_pressured()``、``expansion_is_worthwhile()``）、规则内省辅助函数（``read_bool_attr`` / ``read_int_attr``，可以在不刷屏调试警告的前提下读取规则类上的自定义 ``ai_*`` 属性，以及 ``base_supplies()`` 和 ``base_is_worth_expanding()``），以及多队列策略（``multi_queue_limit()``、``production_queue_depth()``、``can_queue_on_host()``、``balanced_production_key()``、``extra_queue_budget()``）。
- **与模组无关**：这里没有任何地方按名字引用具体的单位或建筑；每一项能力都是从载入的规则推导出来的，因此同一套策略对帝国 2、星际争霸、crazyMod、兽人、武侠、prismalab 都适用。
- **范围**：``soundrts/world_ai_economy.py``。

**修复：人口压力判断从来没有触发过**

- **问题**：自动扩基地会把 AI 的住房与 ``world.population_limit`` 比较。而这个上限是**所有玩家共享**的全局上限（帝国 2 的 cw1 地图用的是 1999），于是 AI 自己的住房 —— cw1 上是 140 —— 永远远远低于它的 75 %，扩张自然从不触发。
- **改进**：玩家自己的住房是 ``player.population``（它的建筑提供多少）和 ``player.used_population``（它的单位吃掉多少），因此 ``population_is_pressured()`` 现在接收这两个数字，在余量见底时报告压力。世界上限被有意弃用了：它说明不了 AI 自己的住房情况。
- **范围**：``soundrts/world_ai_economy.py``、``soundrts/worldplayercomputer.py``。

**修复：多队列上限把「总数」当成了「额外队列数」**

- **问题**：``multi_queue_limit()`` 的文档说的是某个难度可以额外开多少条生产队列，但 ``extra_queue_budget()`` 从上限里减一，好像那个上限是*总数*一样。而 ``_maintain_multi_queue_production()`` 里的调用方又减了一次已经忙着的宿主，于是中等 AI（上限 1）永远开不出第二条队列：常规计划路径的那条队列已经把预算吃光了。
- **改进**：现在上限直接就是额外队列数，预算取 ``min(limit, idle_hosts)``。中等 AI 只要拥有第二座生产建筑，就可以立刻多开一条队列，这正是策略表所承诺的。
- **范围**：``soundrts/world_ai_economy.py``、``soundrts/worldplayercomputer.py``。

**修复：电脑在从未见过敌人时从不进攻**

- **问题**：在 ``res/multi/jl1.txt`` 上，中级电脑在村民探索时约 8 分钟进攻，而在村民不探索时要 13 到 15 分钟。这不是随机性：``constant_attacks 1`` 让 AI 每 tick 都去攻击 ``_enemy_presence``，而那个列表里只有 AI *看见过*敌人的格子。没有斥候时列表一直是空的，``_eventually_attack([])`` 于是把全军都分配去守家，军队就在基地里闲着，直到有东西自己走进它的视野。
- **改进**：``_blind_attack_targets`` 现在会退回到敌方出生点，于是看不见敌人的军队会主动去找它。这些格子按*玩家*（``Player._map_start_square``）而不是按出生槽位解析，因为 ``random_starts`` 打乱之后 ``world.players_starts`` 与 ``world.players`` 并对不上；而且只考虑敌对玩家，因此 AI 绝不会进军盟友的城镇。``_ensure_housing`` 现在也会向工人讨要房子缺的那部分资源：AI 过去会先付钱造好兵营，然后既买不起下一个村民也买不起下一座房子，人口上限被卡住好几分钟而什么也没发生。
- **这是 13 到 15 分钟那一档的主因**：在 jl1 上分别关掉这一个修复与下一个修复实测，关掉它之后「探索 / 不探索」之间会重新出现 3 到 7 分钟的差距，而不关它时差距始终在 1 分钟以内。
- **范围**：``soundrts/worldplayercomputer.py``、``soundrts/worldplayerbase/base.py``、``soundrts/tests/test_ai_jl1_blind_attack.py``、``soundrts/tests/test_ai_jl1_attack_attribution.py``。

**修复：AI 的开局分支被「是否派村民探索」随机重掷**

- **问题**：`goto_random` 原本从 ``world.random`` 这个**共享**模拟流里抽分支。而这时共享流已经消耗了多少次，取决于 AI 在此前几秒钟做了什么：一个被派去 ``auto_explore`` 的村民会多消耗两次随机数（实测 20 个 seed 全部精确等于 2），正好把共享流挪开两位，于是 AI 挑到了*另一个*开局分支 —— ``very_early_rush``（3 村民 + 1 步兵）、``early_rush``（4 + 5 步兵）、``rush``（9 + 5 步兵）或 ``phase2``（9 村民 + 15 弓箭手）。每个分支在走到自己的 ``attack`` 之前需要凑齐的军队都不一样，所以探索与否会实质改变开局强度：一个无关的决策不该决定 AI 开什么局。
- **改进**：分支改从 AI 自己的流里抽取，种子由对局 seed 与玩家身份决定，因此既不取决于探索决策，也不取决于模拟此前做过的任何事。这个流保存为**纯整数**（而不是 ``random.Random`` 对象），这样按值捕获玩家属性的回滚快照机制才能正确地把它倒回去。在 jl1 上跑 20 个 seed 实测：修复前，开启与不开启探索的开局分支只有 5/20 相同；修复后是 20/20 相同。
- **这是独立于上一条的问题**：抽签本身按规则执行，并没有 bug；bug 在于抽签的**时机**会被无关决策挪动。实测把开局分支强制固定后，探索与否对首次进攻时间的影响始终在 1 分钟以内 —— 所以这一条本身**并不是** 13 到 15 分钟那一档的成因，那一档来自上一条的盲攻回退。
- **范围**：``soundrts/worldplayercomputer.py``、``soundrts/tests/test_ai_plan_rng_decoupled.py``、``soundrts/tests/test_ai_jl1_attack_attribution.py``。

**新增：两个无头基准工具**

- **调整**：``bench_ai_features.py`` 会跑一场真实的无头对局（SDL dummy 驱动，不开游戏窗口），测量三项新 AI 特性的实际效果：额外队列下了多少订单、它们分布在哪些生产建筑上；工人用了几个采集目标、最大的那个有多大；以及主基地数量随时间的变化。``--ab`` 会用同一套 AI 跑两遍（其中一遍关掉多队列），以量化多队列的价值。``bench_jl1_sweep.py`` 会扫描 ``res/multi/jl1.txt`` 的各个 seed，报告中级 AI 第一次把军队派出基地是第几分钟，分别在村民探索与不探索两种情况下；``--old-rng`` 可以恢复修复前的行为以便随时复现这个 bug，``--seed-list`` 则可以重放一列指定的 seed，``--force-branch`` 则把开局分支钉死（``very_early_rush`` / ``early_rush`` / ``rush`` / ``phase2``），用来回答「分支本身是不是延迟的主因」这个问题。
- **范围**：``bench_ai_features.py``、``bench_jl1_sweep.py``。

**新增：回滚网络协议的架构文档**

- **调整**：``_NET_ROLLBACK_PLAN.md`` 记录了促成分层设计的实测快照开销、分层快照方案、兼容性策略、阶段划分与风险清单。
- **范围**：``_NET_ROLLBACK_PLAN.md``。

**新增：本次发布的回归测试**

- **范围**：``soundrts/tests/test_net_protocol.py``、``soundrts/tests/test_net_input_stream_server.py``、``soundrts/tests/test_net_rollback.py``、``soundrts/tests/test_net_rollback_session.py``、``soundrts/tests/test_net_rollback_spectator.py``、``soundrts/tests/test_net_rollback_wiring.py``、``soundrts/tests/test_net_rollback_live.py``、``soundrts/tests/test_ai_economy_scheduling.py``、``soundrts/tests/test_ai_jl1_blind_attack.py``、``soundrts/tests/test_ai_plan_rng_decoupled.py``、``soundrts/tests/test_ai_jl1_attack_attribution.py``。

1.5.1.8
-------

**修复：强制攻击时攻城单位不显示「正在拆包」**

- **问题**：用巨型投石机（``ctrl`` + 退格）强制攻击时，投石机会先拆包再开火，但界面完全不提示拆包 —— 既没有「正在拆包」也没有进度条上的状态。只有在命令菜单里手动点「拆包」时才会显示。
- **原因**：手动拆包会在命令队列里排一条 ``unpack`` 命令，界面读命令队列就知道它在拆包；而强制攻击的自动拆包发生在 ``soundrts/combat/attack_action.py`` 里（``ensure_unpacked``），命令队列里始终只有 attack，界面完全无从得知。
- **修复**：界面现在直接读单位的攻城状态（``_siege_mode``），不论拆包是手动命令触发还是攻击自动触发，都会显示并播报**正在拆包**（``siege_unpacking``）。三个显示位置都接上了：选单位时的语音播报（``orders_txt``）、左下角选中属性板的状态行、属性界面的「特殊状态」。
- **不打扰**：状态**只在玩家查询该单位时**播报（例如用热键控制投石机时会说「你控制了 巨型投石机 1 在 a1，正在拆包」）。打包 / 拆包开始或结束时不会主动语音提醒，打包 / 拆包完成也不会播报「已打包 / 已拆包」。
- **去重**：命令队列里若已有对应的 pack / unpack 命令，「正在打包 / 正在拆包」之后不会再重复念一遍「打包 / 拆包」。
- **范围**：``soundrts/clientgameentity/base.py``、``soundrts/clientgameentity/properties.py``、``soundrts/clientgameentity/events.py``、``soundrts/clientgame/game_hud.py``、``soundrts/attributes/unit_detail.py``、``soundrts/tests/test_siege_forced_attack_unpack_status.py``。

**新增：属性界面的采集速率会跟着科技一起变**

- **问题**：采矿场与伐木场的科技（帝国 2 模组的"采金法"、"采石法"、"双刃斧"等）实际上是有效的，但村民属性界面里的"采集速率"始终显示规则文件里的静态底数。升级采金法之后金矿采集速度其实提高了约 15%，界面却还是报 0.38 每秒，玩家无法确认科技到底有没有生效。
- **改进**：属性界面现在显示**实际**采集速率。升级"采金法"后金矿一行会变成 0.44 每秒，升级"双刃斧"后木材一行会变成 0.47 每秒；没有科技时仍显示原始数值。实战模拟与属性界面共用同一套加成解析（``soundrts/gather_rate.py``），因此界面不会再与真实速度脱节。热键播报同样改为播报实际速率。
- **附带修复**：以**资源名**书写的采集加成（``gold`` / ``wood`` / ``food`` / ``stone``）此前完全无法生效 —— 引擎只按资源槽编号（``resource1``）和矿床类型（``goldmine``）查找，所以埃塞俄比亚的"城堡时代金矿采集快 50%"、罗马的"采集全部资源快 5%"、西西里人的"食物快 23%"等文明加成都落到了空处。现在这些加成都能正常生效。
- **规则驱动**：资源名不再由引擎写死。规则文件用 ``parameters resource_names resource1 gold resource2 wood resource3 food resource4 stone`` 声明自己的资源叫什么，引擎据此解析。**资源槽编号**（``gather_time_resource1``）与**矿床类型**（``gather_time_goldmine``）两种写法都受支持 —— 前者适合"整个资源"（采矿场 / 伐木场科技、罗马的全资源加成），后者适合"某一种矿床"（不列颠的牧羊加成）。AoE2 的采矿 / 伐木科技已改用资源槽写法，不再指定单一矿床类型。
- **修复：属性界面与实战对不上号**：加成查找此前有两套顺序 —— 实战模拟先查资源槽，属性界面先查矿床类型。罗马的"全资源快 5%"（``gather_time_resource1``）与采矿场科技（``gather_time_resource1 -13%``）同时生效时，两边会挑中**不同**的加成，界面报出的速率和工人真实的采集速度对不上。现在两边统一为同一套顺序：**更具体的键优先**（矿床类型 → 资源槽 → 资源名 → ``all``）。
- **修复：科技加成与文明时代加成会互相抹掉**：两者此前存在同一个扁平 dict 里，采矿场科技（``gather_time_resource1``）与埃塞俄比亚的"城堡时代起采金快 100%"（``gather_time_resource1``）写的是同一个键，后写入的那个会把先写入的悄悄删掉 —— 于是埃塞俄比亚到了城堡时代采金科技就失效了。现在两者分开存放并**同时生效**：百分比相乘（-13% 的科技加上 -50% 的文明加成 = 采集时间减少 56.5%）。每一路仍各自挑选自己最具体的键，所以一方的窄键（``goldmine``）不会再遮住另一方的宽键（``resource1``）。
- **范围**：``soundrts/gather_rate.py``、``soundrts/worldunit/worldworker.py``、``soundrts/attributes/gather_rate_display.py``、``soundrts/attributes/gather_handler.py``、``soundrts/worldmarket.py``、``soundrts/definitions.py``、``soundrts/worldphase.py``、``soundrts/worldupgrade/attribute_effects.py``、``mods/aoe2/rules.txt``、``res/rules.txt``、``soundrts/tests/test_gather_rate_dynamic_attributes.py``。

**新增：攻击即破隐（帝国 3 风格）**

- **问题**：引擎没有任何办法让隐身的单位自己暴露。一个隐形或被隐身的单位可以永远攻击而始终不被发现，于是"隐身"严格优于"同等属性的可见单位"。
- **改进**：新增两个规则字段与配套引擎支持。``reveal_stealth_on_attack 1``（int，默认 0）让隐身的单位在发动攻击时暴露自己，``stealth_reveal_time N``（精度缩放的秒数，默认 3）规定暴露持续多久（``0`` = 永久）。近战、远程与冲锋攻击都会触发暴露，暴露期间再次攻击会刷新计时。暴露窗口打开期间，单位的 ``is_invisible`` / ``is_cloaked`` / ``is_cloakable`` 会被实例属性覆盖，因此所有人都能看见它，附近的隐身装置也无法把它重新藏起来；窗口关闭后恢复原本的状态。这就是帝国时代 3 的间谍 / 忍者 / 美洲虎潜行武士的行为。
- **范围**：``soundrts/definitions.py``、``soundrts/worldentity.py``、``soundrts/world/world_game.py``、``soundrts/combat/attack_action.py``、``soundrts/combat/damage_effects.py``、``soundrts/tests/test_stealth_reveal_on_attack.py``。

**新增：亡灵骑士 —— 攻击之后就会暴露的单位**

- **问题**：基础版里没有任何单位能演示这套新机制，玩家永远看不到它的实际效果。
- **改进**：``res/rules.txt`` 新增 ``undead_knight``：一个隐形的帝国时代骑士，由死灵城堡训练（20 粮 / 20 金，55 血量，8 点近战伤害）。它平时隐形，每次攻击后暴露 3 秒，因此可以从暗处发动突袭，却必须在下一次攻击前抽身。它在 13 个语言包里都补上了样式定义与 TTS 标题。
- **范围**：``res/rules.txt``、``res/ui/style.txt``、``res/ui*/tts.txt``、``soundrts/tests/test_res_undead_knight.py``。

**修复：只有勃艮第村民才能升级为佛兰德斯民兵**

- **问题**：帝国 2 模组把 ``can_upgrade_to flemish_militia`` 写在了共用的 ``peasant`` 基类上，于是所有继承它的村民 —— 包括越南人 —— 都提供了升级为佛兰德斯民兵的手动操作，尽管"佛兰德斯革命"是勃艮第人的专属研究。
- **改进**：升级线从 ``peasant`` 移到 ``burgundian_villager``。研究完成时仍会按 DE 的规则把勃艮第村民变形，其余 41 个文明不再看到这个按钮。
- **范围**：``mods/aoe2/rules.txt``、``soundrts/tests/test_aoe2_flemish_militia_upgrade.py``。

**修复：马扎尔城堡提供了一个根本不存在的科技**

- **问题**：马扎尔城堡的 ``can_research`` 列表里写了一个叫 ``mercenaries`` 的科技，但规则文件里根本没有 ``def mercenaries``。在科技菜单里选中这一项会崩溃，报 ``AttributeError: 'NoneType' object has no attribute 'cost'``。
- **改进**：删除这个悬空的名字，并新增测试：建筑提供的每一项科技都必须能解析到真实的规则类。
- **范围**：``mods/aoe2/rules.txt``、``soundrts/tests/test_aoe2_castle_research_defs_exist.py``。

**修复：一批没有播报的 DE 单位与科技**

- **问题**：十一个帝国 2 DE 单位与科技在规则里定义了，却没有对应的样式定义，于是既没有名字也没有热键，语音也不会播报它们。
- **改进**：补齐缺失的样式定义（``ordonnance_companies``、``cranequins``、``pirotechnia``、``mounted_crossbowman``、``heavy_mounted_crossbowman``、``flemish_militia``、``flaming_camel``、``warrior_priest``、``dragon_ship``、``savar``、``bulgarian_mill``），并在 9122-9131 号 ID 段补上对应的 TTS 播报，覆盖全部 13 个语言包。
- **范围**：``mods/aoe2/ui/style.txt``、``mods/aoe2/ui*/tts.txt``、``soundrts/tests/test_aoe2_de_unit_announcements.py``。

**修复：电脑现在会拆掉隐身的敌方基地**

- **问题**：在 crazyMod 里，电脑把所有可见单位都清干净了，却始终不攻击玩家的隐身孵化场，对局因此僵住。
- **改进**：四层机制让隐藏的基地变得可打。电脑会招募一名机动侦测器（``is_a_detector`` / ``detection_range``）去扫荡可疑地块，而且它的命令不会被常规战斗流程的 ``cancel_all_orders()`` 打断；单位一旦被侦测到就会留在侦测方玩家的记忆里，因此侦测器离开后仍可继续攻击；升级隐身建筑时，隐藏建筑记录会重新绑定到新实体；攻击指令绑定在单位句柄上，因此隐身的感知闪烁也不会让它丢掉目标。
- **范围**：``soundrts/worldplayercomputer.py``、``soundrts/world/world_game.py``、``soundrts/worldplayerbase/base.py``、``soundrts/worldplayerbase/perception.py``、``soundrts/worldplayerbase/perception_fast.pyx``、``soundrts/combat/targeting.py``、``soundrts/combat/combat_fast.pyx``、``soundrts/worldroom.py``。

**修复：帝国 2 jl3 的电脑始终升不到封建**

- **问题**：在帝国 2 jl3 地图上，三个中等电脑从不进攻：500 粮的升封建点击被拖过了 24 分钟。这是好几个独立缺陷叠加的结果。采集请求在"找食物"与"找木头"两趟之间来回拉扯，两种资源都攒不起来；农田永远没建起来，因为它需要的磨坊本身并不产食物；补种的开销被算进了下一个生产建筑的预留，于是每个伐木工都被钉在树上；而黄金规划器只把建筑当成花钱的地方，没人去挖矿，而 4 个民兵 + 8 个弓箭手需要 440 金。
- **改进**："已经在采集 X"的判断现在知道每一种资源的采集上限，满员的队伍一开始就被跳过，携带货物的工人不会被重新派活，正在同一个目标采集的工人会保留手里的采集命令。磨坊现在会先于农田被建起来。补种算作需求而不是预留，而且任何正数预留都算数。黄金规划器也会给采集线上的士兵计价。
- **范围**：``soundrts/worldplayercomputer.py``、``soundrts/tests/test_ai_aoe2_jl3_no_wood_food_pingpong.py``、``soundrts/tests/test_aoe2_farm_is_not_a_warehouse.py``。

**修复：res jl1 的斥候在两个格子之间来回打转**

- **问题**：电脑斥候探测的是 ``player.strictly_observed_squares`` —— *这一帧* 看见的格子 —— 而不是累计的 ``strictly_observed_before_squares``，于是它永远在反复挑同一个格子。jl1 上的首次发现时间从 8 分 07 秒到 16 分 59 秒不等，而正确值是均匀的约 3 分 32 秒。
- **改进**：斥候改用单调递增的累计集合。城堡时代的单位也拆成单独一波，第一个军事波次不再被它们挡住。
- **范围**：``soundrts/worldunit/worldcreature.py``、``res/ai.txt``、``mods/aoe2/ai.txt``、``soundrts/tests/test_ai_res_jl1_attack_timing.py``、``soundrts/tests/test_ai_aoe2_dark_age_eco.py``。

**修复：单位状态面板没有列出 effect_bonus_targets 的科技**

- **问题**：生效范围由 ``effect_bonus_targets`` 定义的科技（帝国 2 的马轭 / 重犁 / 轮作，目标名是 ``farm``）会作用到目标单位上，哪怕该单位没有在 ``can_use_tech`` 里重复列出它。状态面板（``v`` 键）只列出传统的 ``can_use`` / ``can_use_tech`` 科技，于是磨坊研究完马轭之后，农田的状态里始终没有马轭。
- **改进**：状态面板现在也会列出那些"过滤效果行点名了本单位类型"的研究科技。传统路径仍然是权威来源，同一项科技不会列两次，研究的先后顺序也保持不变。
- **范围**：``soundrts/worldunit/world_attributes.py``、``soundrts/worldupgrade/effect_bonus_parse.py``、``soundrts/tests/test_effect_bonus_targets_status_report.py``。

**修复：观战重建与实战共用感知与 AI 决策缓存**

- **问题**：实战对局与观战重建在同一个进程里跑，会分配到*相同*的玩家 id 与*相同*的单位 id。感知缓存与 AI 决策缓存是按这些 id 索引的类属性，于是两个世界互相读到了对方的状态，模拟结果就此分叉：一个世界里某个单位决定发起攻击，另一个世界命中同一个缓存键直接返回，那个单位根本没有选目标；还有一个缓存下来的威胁值让一个世界选择进攻、另一个世界选择逃跑。
- **改进**：感知缓存移到 world 实例上，通过新增的 ``PerceptionCachesMixin`` 访问；AI 决策缓存也放到 world 上（类属性只作为无 world 的测试桩的后备）。纯观战者既不参战也没有单位，因此不再读取任何单位的 ``.menace``。
- **范围**：``soundrts/worldplayerbase/perception_caches.py``、``soundrts/worldplayerbase/perception.py``、``soundrts/worldplayerbase/perception_fast.pyx``、``soundrts/worldplayerbase/base.py``、``soundrts/world/world_core.py``、``soundrts/worldunit/world_ai_decision.py``。

**修复：战败后没有立刻退出对局**

- **问题**：战败之后游戏不会马上退出：必须等整条语音队列（30 多条排队的战斗播报）全部念完，统计画面才出现。
- **改进**：待播报的语音消息被直接丢弃而不朗读（``Voice.discard_pending()``），因此被动的战斗播报不会再拖延跳转；战败提示本身仍然是同步朗读的。"已保留进度"提示走主语音库，因此能在收尾过程中保留下来。
- **范围**：``soundrts/lib/voice.py``、``soundrts/clientgame/game_interface_base.py``、``soundrts/clientgame/game_resources.py``。

**性能：第 4 到第 7 轮热点路径优化**

- **问题**：40 分钟 cw1 的性能剖析每次都指向同样那几个函数。
- **改进**：八项针对性改动。热点属性的默认值改为声明在 ``Entity`` 基类上，不再用 ``getattr`` 逐次查找。世界里的光环建筑改为登记在册，而不是每帧扫描所有玩家的所有单位（一场对局 1.2 亿次调用）。出口的"另一端"直接持有，并且当两侧都没有阻挡物时立即短路（同一场对局分别 4400 万与 5640 万次调用）。A\* 的阻挡检查与启发函数改为内联，不再经过闭包与 lambda（2.4 亿 + 8200 万 + 5560 万次调用）。网格视图合并了图标尺寸的记忆表，并把只有一行的辅助函数内联。生成的 Cython 源码也重新生成，使提交进仓库的 C 与 ``.pyx`` 保持一致。
- **范围**：``soundrts/worldentity.py``、``soundrts/world_aura.py``、``soundrts/worldexit.py``、``soundrts/worldroom.py``、``soundrts/clientgamegridview.py``、``soundrts/clientgame/game_navigation.py``、``soundrts/worldplayerbase/base.py``、``soundrts/worldplayerbase/perception.py``、``soundrts/worldplayerbase/resources.py``、``soundrts/worldplayercomputer.py``、``soundrts/worldunit/world_ai_decision.py``、``soundrts/worldunit/world_attributes.py``、``soundrts/worldunit/world_status_update.py``、``soundrts/worldunit/worldcreature.py``、``soundrts/world/world_ecs.py``、``soundrts/world_formation.py``、``soundrts/combat/damage_calculation.py``、``PERF_ROUND7_SUMMARY.md``。

**地图：z5 的电脑阵容重新平衡**

- **调整**：z5 上的电脑现在拿到一套真正像样的攻城与魔法阵容，而不是五名骑士与四条龙；人类玩家则在原有的初始部队之外多了一架飞行机器。
- **范围**：``res/multi/z5.txt``。

**新增：模组编写指南里记录了破隐机制**

- **问题**：模组编写指南从未提及整套隐形子系统，模组作者无从了解 ``is_invisible``、``is_cloakable``、``is_a_cloaker``、``cloaking_range``、``is_a_detector``、``detection_range``，更不用说新加的攻击破隐机制。
- **改进**：``doc_src/src/*/mod/modding.rst`` 的五种语言（``en``、``zh``、``es``、``it``、``pt-BR``）都新增了*stealth* 章节，完整讲解整套子系统 —— ``is_invisible``、``is_cloakable``、``is_a_cloaker`` 与 ``cloaking_range``、``is_a_detector`` 与 ``detection_range`` —— 以及新增的*攻击破隐* 机制（``reveal_stealth_on_attack`` 与 ``stealth_reveal_time``），并附了一个间谍单位示例。
- **范围**：``doc_src/src/*/mod/modding.rst``。

**新增：破隐机制的相关字段现在会在属性界面里播报**

- **问题**：属性界面读取了 ``mp.CLOAKING_RANGE`` 与 ``mp.DETECTION_RANGE``，但这两个常量在 ``msgparts.py`` 里从未定义过。抛出的 ``AttributeError`` 又被属性生成流程的 ``try/except`` 吞掉，于是隐身范围与侦测范围从来没有被念出来 —— 无论是隐身装置还是侦测单位。
- **改进**：隐形子系统现在出现在了属性界面里。``cloaking_range`` 与 ``detection_range`` 只会为真正拥有它们的单位播报；新增的破隐字段同样会被念出来：``reveal_stealth_on_attack``（是 / 否）与 ``stealth_reveal_time``（暴露持续的秒数，``0`` 念作「永久暴露」）。这些行只在「本身隐形」或「会破隐」的单位上出现，普通单位不会被这些字段打扰。13 个界面语言都补上了这 5 条新的播报（5869-5873）。
- **范围**：``soundrts/msgparts.py``、``soundrts/attributes/basic_attributes.py``、``soundrts/attributes/display_interface.py``、``res/ui*/tts.txt``、``soundrts/tests/test_stealth_attributes_ui.py``。

**新增：本次发布的回归测试**

- **范围**：``soundrts/tests/test_changelog_1518.py``、``soundrts/tests/test_stealth_reveal_on_attack.py``、``soundrts/tests/test_res_undead_knight.py``、``soundrts/tests/test_aoe2_flemish_militia_upgrade.py``、``soundrts/tests/test_aoe2_castle_research_defs_exist.py``、``soundrts/tests/test_aoe2_de_unit_announcements.py``、``soundrts/tests/test_ai_hidden_enemy_detector.py``、``soundrts/tests/test_ai_gather_target_determinism.py``、``soundrts/tests/test_ai_stalled_plan_fallback.py``、``soundrts/tests/test_ai_aoe2_jl3_no_wood_food_pingpong.py``、``soundrts/tests/test_aoe2_farm_is_not_a_warehouse.py``、``soundrts/tests/test_ai_res_jl1_attack_timing.py``、``soundrts/tests/test_ai_aoe2_dark_age_eco.py``、``soundrts/tests/test_effect_bonus_targets_status_report.py``、``soundrts/tests/test_defeat_immediate_stats_exit.py``、``soundrts/tests/test_end_game_voice_flush.py``、``soundrts/tests/test_resume_saved_voice_notice.py``、``soundrts/tests/test_incremental_buckets.py``。

1.5.1.7
-------

**调整：42 个文明的简介改用帝国 2 DE 官方原文**

- **问题**：`mods/aoe2/ui*/tts.txt` 里的文明简介（独特单位、独特科技、文明奖励、队伍奖励）是手工维护的抄本，与 DE 官方文本越差越远：有的文明漏掉了独特科技，有的把 AoE1 时代的东西写了进去，数字与措辞也和官方对不上。
- **改进**：新增官方 DE 参考数据流水线 `_build_de_civ_data.py` 与 `_build_de_civ_names.py`，直接从 DE 官方字符串表（`_de_strings/`）和 42 个文明的官方科技树（`_de_trees/`）解析文明简介，13 个语言包（`ui.txt` 与 `ui-be/cs/de/es/fr/it/pl/pt-BR/ru/sk/vi/zh.txt`）的简介全部按 DE 原文重写。`_gen_civ_intros.py` 用于重新生成，`_verify_de_civs.py` 用于逐条校验（13 种语言 0 问题）。官方字符串表与科技树来自 SiegeEngineers/aoe2techtree 数据集，已随仓库一起提交，因此在全新克隆的仓库里也能复现。
- **范围**：`mods/aoe2/ui*/tts.txt`、`_build_de_civ_data.py`、`_build_de_civ_names.py`、`_gen_civ_intros.py`、`_verify_de_civs.py`、`_de_strings/`、`_de_trees/`、`_de_civ_data.json`、`_de_civ_names.json`、`_ut_canonical.json`、`soundrts/tests/test_aoe2_civ_intro_de_alignment.py`、`soundrts/tests/test_aoe2_civ_intro_i18n.py`。

**新增：补齐了简介里承诺、却根本没有定义的 DE 独有单位与独有科技**

- **问题**：文明简介宣传了一批单位与科技，规则文件里却查无此物 —— 波希米亚的攻城榴弹炮 `houfnice`（DE 里是攻城武器厂研究的独有升级，不是独立兵种）、西班牙的传教士 `missionary`（骑乘的僧侣，没有精锐形态、不能捡遗物）、亚美尼亚的费雷特斯 `fereters`、高棉的象牙刀、罗马尼亚的弩炮、马来的制海权 `thalassocracy` 与强制征召 `forced_levy`、马来的 Karambit 战士等等。参考表里还混进了 AoE1 与杜撰的科技（`boiling_oil`、`mahouts`、`atikulu`、`obsidian_arrows`、`el_dorado`、`frontier_defense`、`fogarasi_mercenaries`），同时又漏掉了 DE 真实存在的 `citadels`、`kamandaran`、`atheism`、`hulche_javelineers`、`holcans`、`grand_trunk_road`、`recurve_bow`。
- **改进**：按 DE 数据补齐全部缺失的独有单位与独有科技，并为它们补上 `mods/aoe2/ui/style.txt` 的样式定义（没有样式定义就没有名字、没有热键）。参考表里的杜撰项一并删除，真实项补齐。
- **范围**：`mods/aoe2/rules.txt`、`mods/aoe2/ui/style.txt`、`soundrts/tests/test_aoe2_14_civs_full_uu_ut.py`、`soundrts/tests/test_aoe2_tech_effect_engine.py`。

**修复：`can_use_tech` 写在多行时，后一行会覆盖前一行**

- **问题**：`can_use_tech` 之前是普通的字符串列表属性，同一个单位分多行声明时会被当成覆盖而不是追加 —— 文明专属科技写在一行、通用升级线写在另一行时，前一行被静默丢弃，民兵因此失去了 `bagains`、`forced_levy`、`first_crusade`。
- **改进**：`can_use_tech` 改为可累加的字符串列表属性，多行声明会合并。
- **范围**：`soundrts/definitions.py`。

**修复：Citadels 的效果行被静默丢弃，攻城象的训练时间也读不到**

- **问题**：两处都是"警告之后照常丢弃"的静默数据丢失。Citadels 的 `effect bonus mdg_vs siege_ram capped_ram battering_ram 3` 一行写了三个目标，而 `effect bonus <stat> <target> <value>` 每行只能有一个目标，解析器无法判断加成的结尾，于是整行被丢下；而且城堡本来是远程攻击（`rdg 11`、`mdg 0`），就算解析成功这条 `mdg` 也永远不会触发。攻城象的 `train_time` 则从来没有注册成规则属性，解析器警告之后把它丢掉了，于是攻城象按 140 秒的**研究**时间训练，而不是 DE 的 56 秒训练时间。
- **改进**：Citadels 的效果行改成每行一个目标的 `rdg` / `rdg_vs`（一个 `battering_ram` 键即可覆盖整条攻城车系，因为查询会走 `expanded_is_a` 继承链）；DE 的"受到 -25% 额外伤害"改用与西西里同款的护甲约定（`mdf` + `rdf`）建模。`train_time` 现在声明在 `Creature` 基类上并注册为精度属性，攻城象按 DE 的 56 秒训练，其余单位仍回退到所属兵种线的训练时间。
- **范围**：`mods/aoe2/rules.txt`、`soundrts/definitions.py`、`soundrts/worldunit/worldcreature.py`、`soundrts/world_build_rules.py`、`soundrts/tests/test_aoe2_rules_load_warnings.py`。

**新增：帝国 2 DE 的队伍奖励真正生效**

- **问题**：DE 的队伍奖励作用于玩家**和他的所有盟友**，但引擎里这些奖励要么没有实现，要么实现得不对。
- **改进**：新增七个规则字段并配套引擎支持 —— 建筑维修费用 -25%（格鲁吉亚，`team_repair_cost_pct`）、军事建筑（城堡除外）提供 +5 人口（斯拉夫人，`team_military_building_pop`）、哨站不消耗石头（埃塞俄比亚人，`team_free_stone_buildings`）、开局赠送一只羊驼（印加人，`team_start_free_llama`）、遗物额外产出食物（勃艮第人，`team_relic_food`）、开局即可看见遗物（缅甸人，`team_relic_visible`）、骑射手与火枪部队训练快 25%（马扎尔人与土耳其人，`team_train_speed_pct`）。所有辅助函数都取玩家与盟友中**最强**的那一份（负数折扣按最负计算），因此与多个盟友结盟时不会丢失折扣。
- **范围**：`mods/aoe2/rules.txt`、`soundrts/definitions.py`、`soundrts/world_civ_bonuses.py`、`soundrts/worldplayerbase/base.py`、`soundrts/worlditem.py`、`soundrts/worldorders/base.py`、`soundrts/worldorders/production.py`、`soundrts/worldunit/world_attributes.py`、`soundrts/tests/test_aoe2_team_bonuses_alignment.py`。

**修复：`can_train` 效果把目标名当成了可训练单位泄漏出去**

- **问题**：`effect bonus can_train …` 一行的过滤目标名会出现在生产菜单里，仿佛它是一个可以训练的兵种；同时每个匹配的单位都会往 `research_cost_tech_discount_entries` 里再塞一份同样的条目，重复条目在计算研究费用时会被乘法叠加（75 粮变成大约 4 倍）。`can_train` 覆盖表的存储还有一个 `None` 崩溃点。
- **改进**：过滤目标名不再泄漏进生产菜单；重复的研究费用条目只保留一份；覆盖表的存储改为显式处理 `None`。
- **范围**：`soundrts/worldupgrade/effect_bonus_parse.py`、`soundrts/worldupgrade/attribute_effects.py`、`soundrts/world_build_rules.py`。

**修复：研究解锁的可训练单位没有并入宿主建筑**

- **问题**：某项研究解锁的兵种只存在于覆盖表里，而覆盖表在合并时会拿建筑的**基础**训练列表去过滤，于是这个解锁被静默丢掉 —— 哥特人的"混沌"研究出来的胡斯卡尔、西西里的"第一次十字军"研究出来的军士都因此训练不出来。
- **改进**：合并时把覆盖表自身的键也一并纳入训练列表。
- **范围**：`soundrts/world_build_rules.py`。

**修复：贸易奖励的百分比被放大了 250 倍**

- **问题**：`trade_reward_bonus_pct` 之前属于精度属性，加载时会被乘以 1000，于是规则里的 25 变成了 25000，市场结算按 `amount * (1 + bonus / 100)` 计算时把贸易奖励放大了 250 倍。
- **改进**：该字段改为原始百分比（25 就是 +25%），移到整数属性里，同时仍然是合法的 `effect bonus` / `on_phase` 统计项。
- **范围**：`soundrts/definitions.py`、`mods/aoe2/rules.txt`。

**调整：中文科技名对齐 DE 字符串表**

- **问题**：中文语言包里的科技名是手工抄写的，与 DE 官方字符串表不一致，玩家按官方攻略找科技时对不上。
- **改进**：中文科技名按 DE 官方字符串表逐条校正。
- **范围**：`mods/aoe2/ui-zh/tts.txt`。

**修复：独有单位图标与 Monaspa 的单位类别不对**

- **问题**：一批独有单位的图标指向了错误的资源，Monaspa 也被定义成了错误的单位类别。
- **改进**：按 DE 数据修正图标与单位类别。
- **范围**：`mods/aoe2/ui/style.txt`、`mods/aoe2/rules.txt`。

**修复：磨坊科技只对之后新建的农田生效**

- **问题**：马轭、重犁、轮作只提高了**研究之后**新建农田的食物容量，而 DE 规定已建好的农田也要获得按比例缩小的食物加成。
- **改进**：研究完成时刷新玩家已有的农田：满仓的农田拿到完整加成，未满的农田按 DE 的比例规则拿到缩小后的加成，农田上限（`resource_volume_max`）与补种产量保持同步。
- **范围**：`soundrts/worldupgrade/base.py`、`soundrts/world_build_rules.py`、`soundrts/world_extractor.py`、`soundrts/tests/test_aoe2_farm_food_retroactive.py`。

**新增：西西里的 Donjon**

- **问题**：西西里的简介承诺可以在黑暗时代建造 Donjon 并取代箭塔系，但游戏里给的是箭塔系。
- **改进**：新增 `donjon`（2×2，黑暗时代可建，625 HP，175 石，训练军士 / 长矛兵 / 矛兵 / 戟兵，研究第一次十字军 / 锁子甲 / 精锐军士 / 城垛），西西里的村民改为建造 Donjon 而不再建造箭塔系。Donjon 的分时代血量与护甲改成**固定增量**（625 / 1250 / 1500 / 2250），百分比写法会在跨时代时连乘。同时修复了按时代生效的加成对建筑（没有武器与护甲实例）不生效的问题。
- **范围**：`mods/aoe2/rules.txt`、`mods/aoe2/ui/style.txt`、`mods/aoe2/ui*/tts.txt`、`soundrts/worldphase.py`、`soundrts/attributes/utils.py`、`soundrts/tests/test_aoe2_sicilians_donjon.py`。

**新增：9 个缺失的 DE 独有 / 地区建筑，以及数据驱动的建筑光环**

- **问题**：九个 DE 独有 / 地区建筑完全没有实现 —— 保加利亚的 `krepost`、波斯与印度的 `caravanserai`（商队驿站）、波兰的 `folwark`、亚美尼亚与格鲁吉亚的 `mule_cart`（骡车）与 `fortified_church`（加固教堂）、印加的 `settlement`（定居点）。缺少它们，这些文明既没有自己的经济建筑，也没有 DE 里的替代关系。
- **改进**：按 DE 数据补齐全部九个：`krepost` 是带 20 人驻军的堡垒式建筑并训练科尼克与火药筒，`folwark` 继承磨坊（`is_a mill`），`mule_cart` 继承伐木场与采矿场，`fortified_church` 继承修道院，`settlement` 同时继承磨坊 / 伐木场 / 采矿场 —— 多重继承让"需要磨坊"之类的前置条件（农田、市场、磨坊科技）在 `expanded_is_a` 继承链上照样成立。商队驿站的光环是**数据驱动**的：新增 `soundrts/world_aura.py`，读取 `aura_radius`、`aura_heal_level`、`aura_heal_cd`、`aura_speed_bonus_pct`、`aura_target_types` 五个规则字段，在移动、资源与状态更新三处挂接，因此"8 格半径内治疗并加速商队"这条 DE 官方说明是规则数据而不是硬编码。
- **范围**：`mods/aoe2/rules.txt`、`mods/aoe2/ui/style.txt`、`mods/aoe2/ui*/tts.txt`、`soundrts/world_aura.py`、`soundrts/definitions.py`、`soundrts/worldunit/worldcreature.py`、`soundrts/worldunit/world_movement.py`、`soundrts/worldplayerbase/resources.py`、`soundrts/worldunit/world_status_update.py`、`soundrts/tests/test_aoe2_unique_buildings_alignment.py`。

**修复：装甲象的升级线没有接线**

- **问题**：印度斯坦的装甲象虽然写着 `can_upgrade_to elite_armored_elephant`，但精锐形态既没有 `line_upgrade 1` 也没有 `no_auto_upgrade 1`，研究之后既不会解锁训练位，也不会把场上的装甲象变形，队列里的生产单也不会被改写。
- **改进**：精锐形态补上 `line_upgrade 1` 与 `no_auto_upgrade 1`；研究完成时 `apply_unit_line_upgrade` 会解锁训练位、变形场上同线单位并改写队列中的生产单。另外按 DE 科技树，装甲象属于攻城武器厂而不是城堡，城堡只保留古拉姆 / 投石车 / 火药筒。
- **范围**：`mods/aoe2/rules.txt`、`soundrts/world_build_rules.py`、`soundrts/worldorders/production.py`、`soundrts/worldplayerbase/resources.py`。

**调整：过滤效果行的目标列表成为它唯一的授权依据**

- **问题**：带 `effect_bonus_targets` 的效果行有两套彼此独立的"生效范围"判定：单位要么在 `can_use_tech` 里列出这项科技，要么匹配该行的目标列表。两套判定必须手工保持一致，一旦漂移，效果要么不生效、要么泄漏到别的单位身上 —— 哥特人的"混沌"就是因为目标列表里写了基类 `barracks`（它是全部 41 个文明兵营的祖先），结果本该只给哥特兵营的加成都撒到了所有人身上。
- **改进**：过滤行的目标列表成为它唯一的授权依据：匹配目标列表的单位即可享受该效果，不必在 `can_use_tech` 里重复列出。这与带过滤的成本效果行原本的判定方式完全一致。科技应用层、订单层的费用 / 人口 / 时间聚合、属性面板与键盘导航现在共用同一套判定辅助函数，面板显示的科技列表与键盘可选的列表也保持一致。
- **范围**：`soundrts/worldupgrade/effect_bonus_parse.py`、`soundrts/worldupgrade/base.py`、`soundrts/worldorders/base.py`、`soundrts/attributes/utils.py`、`soundrts/attributes/equipment_abilities.py`、`soundrts/attributes/key_bindings.py`、`soundrts/worldunit/world_attributes.py`、`soundrts/tests/test_effect_bonus_self_authorize.py`、`soundrts/tests/test_effect_bonus_target_redundancy.py`。

**新增：本次发布的回归测试**

- **范围**：`soundrts/tests/test_aoe2_civ_intro_de_alignment.py`、`soundrts/tests/test_aoe2_civ_intro_i18n.py`、`soundrts/tests/test_aoe2_rules_de_alignment.py`、`soundrts/tests/test_aoe2_rules_load_warnings.py`、`soundrts/tests/test_aoe2_team_bonuses_alignment.py`、`soundrts/tests/test_aoe2_sicilians_donjon.py`、`soundrts/tests/test_aoe2_unique_buildings_alignment.py`、`soundrts/tests/test_aoe2_unique_unit_marker_alignment.py`、`soundrts/tests/test_aoe2_conscription_target_alignment.py`、`soundrts/tests/test_aoe2_mounted_crossbowman.py`、`soundrts/tests/test_aoe2_goth_anarchy_huskarl.py`、`soundrts/tests/test_aoe2_farm_food_retroactive.py`、`soundrts/tests/test_effect_bonus_self_authorize.py`、`soundrts/tests/test_effect_bonus_target_redundancy.py`。


1.5.1.6
-------

**修复：后加入的帝国 2 文明建筑没有名字，也没有快捷键**

- **问题**：`rules.txt` 给每个文明都起了自己的建筑外壳（`barracks roman_barracks`）和单位皮肤（`knight japanese_knight`），但 `mods/aoe2/ui/style.txt` 只有 `britons`..`turks` 的样式定义。没有样式定义的外壳什么都继承不到：既没有语音播报（建筑是哑的），也没有键盘位（W 键、士兵热键根本选不中它）—— 报上来的 bug 正是罗马（骡马）兵营按 W 不播报。
- **改进**：为全部 142 个缺失的文明外壳补上 `def <外壳>` + `is_a <语义基类>`，让通用建筑名和热键位从基类继承。
- **范围**：`mods/aoe2/ui/style.txt` （新增 142 个样式定义）、`soundrts/tests/test_aoe2_civ_building_shell_titles.py` （8 个回归测试，逐一审计种族表里的每个文明外壳）。

**修复：测试模块之间泄漏 mod / 地图 / 战役状态**

- **问题**：有测试模块把全局资源管理器切到别的 mod 却不还原：`test_aoe2_age_rewards.py` 与 `test_faction_age_cost_discounts.py` 把 `config.mods` 设成 `"aoe2"` 之后就没管了；`test_build_rules.py` 还同时加载了星际争霸的 mod 和它的地图（3 个测试），并把两者留在活动状态。后来一个拿 `config.mods` 当还原基准的 fixture 于是让帝国 2 的规则一直挂着，整个会话后面的模块都读错了规则 —— `test_bridge_terrain.py` 等 28 个测试因此失败。
- **改进**：每个泄漏的测试都改成自己还原自己动过的东西（`try/finally`）；`conftest.py` 的 `_isolate_resource_mods` fixture 另外把 `config.mods`、地图层和战役层一并还原，作为其余会切 mod 的模块的安全网。
- **范围**：`soundrts/tests/conftest.py`、`soundrts/tests/test_aoe2_age_rewards.py`、`soundrts/tests/test_build_rules.py`、`soundrts/tests/test_faction_age_cost_discounts.py`。

**修复：带单位过滤器的成本 / 时间效果泄漏到了所有单位身上**

- **问题**：一条带 `effect_bonus_targets` 过滤器的成本效果被折进了玩家级加成，于是本该只作用于被点名单位（例如 `scorpion`）的折扣或训练时间变化，也作用到了玩家拥有的每一个单位上。
- **改进**：带过滤器的成本效果现在单独存放，并记下它自己的目标列表，由订单层按单位类型逐次匹配之后才生效；不带过滤器的效果仍然照旧作为玩家级加成。
- **范围**：`soundrts/worldupgrade/base.py`、`soundrts/worldupgrade/cost_effects.py`、`soundrts/worldorders/base.py`、`soundrts/worldorders/production.py`。

**修复：一项科技的多行效果只生效了第一行**

- **问题**：去重键只用了 `"<科技>:<等级>"`。一项科技可以声明多行 `effect` （例如 `magyar_raid` 同时有 `kill_resource_vs` 行和 `time_cost` 行），第一行打上标记之后，后面的行全被静默跳过 —— 多行效果因此只剩第一行。
- **改进**：去重键改为 `"<科技>:<等级>:<行号>"`，于是每一行都恰好生效一次。
- **范围**：`soundrts/worldupgrade/base.py`。

**新增：意大利的盟友也能训练佣兵**

- **问题**：意大利原本只有 `race_grants_team_free_unit`，让盟友免费得到佣兵；但盟友自己的兵营根本不提供这个单位，于是这条团队奖励等于没有。
- **改进**：新增规则字段 `team_share_train <单位> <建筑…>` （一行一条），由 `world_civ_bonuses.team_share_train_entries` 读取、由 `world_build_rules.effective_can_train` 提供：与意大利结盟的玩家可以在自己的兵营（帝国时代）训练佣兵，且对盟友同样免费。
- **范围**：`soundrts/definitions.py`、`soundrts/world_civ_bonuses.py`、`soundrts/world_build_rules.py`。

**修复：种族的建造速度加成从未生效**

- **问题**：种族字段 `build_speed_pct N` （帝国 2 DE：罗马 +5%、西班牙 +30%）引擎根本没读。`Building.time_cost` 读的是 `player.build_speed_pct`，而这个属性从来没人赋值，于是整条种族加成是空转的。
- **改进**：玩家创建时读取自己种族的 `build_speed_pct`，存入 `player.build_speed_pct`；没有该字段的种族保持中性值 0。
- **范围**：`soundrts/worldplayerbase/base.py`。

**调整：罗马对标帝国 2 DE《Return of Rome》**

- **问题**：罗马的科技树、单位数值和文明奖励此前与 DE 不符 —— 兵营没有后期兵种，好几个建筑给了 DE 里罗马没有的科技，弓箭手场地没有弩手，城堡没有百夫长，文明奖励还是"所有建筑 -15% 木头"这类错版。
- **改进**：整棵罗马科技树按 DE 数据重做。兵营：`militia → man_at_arms → long_swordsman → legionary` —— 传奇兵在帝国时代从兵营训练，并取代双手剑与冠军剑士，故罗马两者皆无 —— 外加 `pikeman` 与 `halberdier`。弓箭手场地：`aoe_archer → crossbowman`、`skirmisher → elite_skirmisher`、`cavalry_archer → heavy_cavalry_archer`。马厩：`scout_cavalry → light_cavalry → aoe_knight → cavalier`。城堡：`centurion` （城堡时代）与 `elite_centurion` （帝国时代 researched）、`trebuchet`、`conscription`、`sappers`、`spies`。两个独有科技：`ballistas` （城堡时代：弩炮攻击快 33%、战船系 +2 攻击）与 `comitatenses` （帝国时代：剑士系、骑士系与百夫长训练快 50%）。新增 `centurion` （85 金 75 粮、24 秒）与 `elite_centurion` （900 金 1100 粮、60 秒研究）；`legionary` 改为继承 `long_swordsman`，以便沿用剑士线的训练花费与训练时间。文明奖励也按 DE 改写：采集与建造快 5%、铁匠铺护甲对步兵效果翻倍、弩炮 -50% 金币、战船系 +1/+1 护甲，团队奖励为弩炮最小射程 -1。
- **范围**：`mods/aoe2/rules.txt` （罗马科技树、`centurion` / `elite_centurion` / `legionary`、`ballistas` / `comitatenses`、文明与团队奖励）、`mods/aoe2/ui/style.txt`、`mods/aoe2/ui*/tts.txt` （13 种语言）。

**调整：用帝国 2 DE 的科尼克替换了并不存在的"壁垒"**

- **问题**：模组里定义了一个 AoE2 中并不存在的 `bulwark` 兵种，而真正的 DE `konnik` 却被定义成了骑射单位 —— 两边都跟原作对不上。
- **改进**：`bulwark` / `elite_bulwark` 全部删除，改为 DE 的重骑兵科尼克：70 金 60 粮、16 秒、HP 100、攻击 12、护甲 2、速度 1.35；精英科尼克在城堡研究（750 金 1000 粮、70 秒）。科尼克阵亡后转为步兵继续作战的"落马科尼克"未建模。保加利亚城堡改为训练与研究科尼克。
- **范围**：`mods/aoe2/rules.txt`、`mods/aoe2/ai.txt`、`mods/aoe2/ui/style.txt`、`mods/aoe2/ui*/tts.txt` （13 种语言）。

**新增：印度斯坦获得古拉姆**

- **问题**：印度斯坦没有属于自己的独有单位。
- **改进**：新增 `ghulam` （反弓手长矛步兵：45 金 30 粮、12 秒、城堡训练，+5 对弓手、+2 对标准建筑）与 `elite_ghulam` （帝国时代城堡研究：575 金 950 粮、45 秒，+6 对弓手）。同时按 DE《Dynasties of India》移除印度斯坦的象弓手线 —— 那是孟加拉 / 陀罗毗荼 / 古吉拉特的地区单位 —— 马厩改为提供 `imperial_camel_rider`。
- **范围**：`mods/aoe2/rules.txt`、`mods/aoe2/ui/style.txt`、`mods/aoe2/ui*/tts.txt` （13 种语言）。

**调整：印加卡玛尤克与投石手对标 DE**

- **问题**：卡玛尤克（`kamayuk`）与投石手（`slinger`）的数值、成本和解锁位置都与 DE 不符 —— 卡玛尤克是城堡时代单位却挂在弓箭手场地，投石手是城堡时代弓兵却挂在城堡。
- **改进**：卡玛尤克改为 DE 数值（30 金 70 粮、10 秒、HP 70、攻击 7、+8 对骑兵、+6 对骆驼、+20 对战象），在城堡训练，帝国时代研究 `elite_kamayuk` （500 金 900 粮、45 秒）。投石手（`slinger`）改为弓箭手场地的独有单位（25 木 50 粮、25 秒、+4 对步兵、+1 对长矛兵、+4 对僧侣、+3 对攻城单位），并保留"不能近距离攻击"的最小射程 2。
- **范围**：`mods/aoe2/rules.txt`、`mods/aoe2/ui/style.txt`、`mods/aoe2/ui*/tts.txt` （13 种语言）。

**修复：意大利佣兵数值错误**

- **问题**：佣兵（`condottiero`）的攻击被写成 12（DE 为 10），而且只对火枪手有加成，对火炮、机关枪与建筑都没有对应数值。
- **改进**：改用 DE 数值 —— 35 金 50 粮、18 秒、HP 80、攻击 10、近战护甲 1；对火枪手、轰炸炮、战船炮、风琴炮一律 +10，对标准建筑 +2。佣兵没有精英版本。意大利兵营改为可以训练佣兵。
- **范围**：`mods/aoe2/rules.txt`。

**新增：德龙出现在《Return of Rome》的船坞里**

- **问题**：`dromon` 定义了却没有任何文明能从船坞训练它，而且数值也偏了。
- **改进**：德龙按 DE 数据重做（150 金 175 木、65 秒、帝国时代、HP 125、攻击 8、近战护甲 1、穿透护甲 6、射程 12、最小射程 3 —— 一款只能远距离攻城、无法近身作战的爆破船），并补齐对攻城单位、城墙、城门与城堡的加成伤害。亚美尼亚、拜占庭、哥特、匈奴与罗马的船坞现在都能训练它。
- **范围**：`mods/aoe2/rules.txt`。

**修复：萨拉森的建筑槽位指向了并不存在的基类**

- **问题**：萨拉森的种族定义把兵营、弓箭手场地、马厩、铁匠铺、大学、攻城厂、船厂与修道院指向了 `aoe_barracks` / `aoe_archery` / `aoe_stables` / `aoe_blacksmith` / `aoe_university` / `aoe_workshop` / `aoe_dock` / `aoe_monastery`，而这些类在 `rules.txt` 里根本不存在。继承链断掉，这些建筑拿不到基类的任何属性。
- **改进**：全部改指真实基类（`barracks` / `archery_range` / `stables` / `blacksmith` / `university` / `workshop` / `shipyard` / `monastery`），与其它文明保持一致。
- **范围**：`mods/aoe2/rules.txt`。

**新增：帝国 2 文明独有单位、罗马科技树与科技效果引擎的回归测试**

- **问题**：新加入的独有单位与技术（科尼克、佣兵、卡玛尤克、投石手、古拉姆、德龙、整棵罗马科技树、两个罗马独有科技、带过滤器的成本效果、多行科技效果）此前都没有回归测试保护。
- **改进**：新增四个测试模块 —— `test_aoe2_civ_unique_units_alignment.py` （36 个测试）、`test_aoe2_romans_alignment.py` （47 个测试）、`test_aoe2_tech_effect_engine.py` （15 个测试）、`test_aoe2_civ_building_shell_titles.py` （8 个测试）。
- **范围**：`soundrts/tests/test_aoe2_civ_unique_units_alignment.py`、`soundrts/tests/test_aoe2_romans_alignment.py`、`soundrts/tests/test_aoe2_tech_effect_engine.py`、`soundrts/tests/test_aoe2_civ_building_shell_titles.py`。


1.5.1.5
-------

**新增：地图中物品数量前置写法（``<数量> <物品> <坐标…>``）**

- **问题**：地图解析器原本只认 ``<物品> [数量] <坐标…>``，数量必须夹在物品类型和坐标之间。同一种物品要撒到多个格子时读起来别扭，而制图者最自然写出的"数量在前"形式根本不被识别：``4 joan_relic a1 b1 d2`` 会被当成一条名为 ``4`` 的指令，报 ``unknown command: 4``，地图上一个东西都不会放。
- **改进**：在 ``soundrts/lib/map_tokens.py`` 里新增 ``expand_item_qty_first()``，与既有的 ``expand_deposit_plurals()``（把 ``goldmines`` 改写成 ``goldmine`` 的同类改写）放在一起。它在解析前把任何 ``<数字> <物品类型> <其余…>`` 的行改写成引擎原生的 ``<物品类型> <数字> <其余…>``，于是 item 分支一行都不用改就照常处理。每个列出的坐标各得到该数量，所以 ``4 joan_relic a1 b1 d2`` 会在 a1、b1、d2 各放 4 个圣物。物品类型名是运行时从 ``rules`` 读的（``item_names()``，与 ``deposit_plural_names()`` 同一做法）而非写死，因为它随 mod 和战役而不同 —— Joan of Arc 战役定义的是 ``joan_relic``，``mods/aoe2/rules.txt`` 定义的是 ``relic``，``res/rules.txt`` 定义的是 ``treasure_chest`` / ``gold_pile`` / ``gold_coin``。两种顺序都仍然有效、也可以在同一张图里混用；数量依旧可以整个省略（每格 1 个）。只有"以数字开头且紧跟一个已知物品名"的行会被改写，所以现有地图不可能被误伤（扫过 ``mods/`` 未发现此类冲突）。
- **范围**：``soundrts/lib/map_tokens.py`` （新增 ``item_names()`` + ``expand_item_qty_first()``）、``soundrts/world/world_map.py`` （``_parse_map`` 在 ``expand_deposit_plurals`` 之后调用该改写）、``soundrts/tests/test_player_start.py`` （5 个回归测试：改写正确、原生顺序不被二次改写、每格数量正确、数量在前与原生顺序结果一致、省略数量时每格仍为 1 个）。

**修复：帝国 2 单位 ``space`` 容量限制（补完 1.5.0.5 的改动）**

- **问题**：1.5.0.5 曾宣布要把 ``mods/aoe2/rules.txt`` 与 ``res/rules.txt`` 里单位的 ``space`` 全部注释掉，好让大军团能堆在同一格。原版 ``res/rules.txt`` 确实按承诺改了，但 ``mods/aoe2/rules.txt`` 漏掉了 —— 那里 73 行 ``space`` 全部仍在生效。由于单位 ``space`` 是**按同盟**的抽象格子容量（预算是 ``square_width``），庞大的帝国 2 军队会被拒绝进入本可以站下的格子，训练的 ``_max_train_count_for_square_space`` 也会悄悄限制建筑能造出多少单位。
- **改进**：按 1.5.0.5 的原定方案，把 ``mods/aoe2/rules.txt`` 里全部 73 行 ``space`` 注释成 ``;space``。不写 ``space`` 依旧默认 ``0``（不占抽象容量），因此帝国 2 mod 的这项约束被关闭，而其它 mod 仍可使用 —— 取消某一行的注释即可为该单位恢复限制。**物理碰撞与阵型槽位不变**，本次只关掉按同盟的抽象格子容量。审计测试 ``test_changelog_15.py::test_aoe2_and_res_rules_comment_out_unit_space`` 现在对两个规则文件都是绿的。
- **范围**：``mods/aoe2/rules.txt`` （73 行 ``space`` → ``;space``）、``soundrts/tests/test_changelog_15.py`` （既有审计测试转绿）。

**修复：``monk`` / ``missionary`` 报错了一个并不存在的远程攻击**

- **问题**：这两个单位都是 ``rdg 0``（没有远程武器），规则里却仍写着 ``rdg_cd 1.6`` / ``rdg_range 9``（missionary 是 ``rdg_range 7``）。于是单位属性界面会给一个根本不能射击的单位显示"远程冷却 1.6 / 射程 9"这类误导信息，AI 也会把僧侣当作远程单位。missionary 的这些数值还覆盖了它通过 ``is_a monk`` 继承来的值，毫无意义。
- **改进**：把 ``monk`` 和 ``missionary`` 的 ``rdg_cd`` / ``rdg_range`` 设为 ``0``。它们的"远程"操作由各自独立的冷却与射程驱动（``a_conversion`` 的 ``time_cost 6``；``heal_*`` 的 ``heal_cd 0.4`` 与 ``effect_range 9`` / ``heal_range 8``），不受影响。
- **范围**：``mods/aoe2/rules.txt``（``def monk`` 与 ``def missionary``）。

**修复：非运输建筑显示了运输相关属性**

- **问题**：``passenger_attack_types`` 被赋给了共享基类 ``Building`` 而不是各个类本身，因此没有定义它的建筑 —— ``mining_camp``、``lumbermill``、``mill``、``market``、``house`` —— 会通过 MRO 继承到最后被处理的那个建筑（通常是 ``aoe_castle``）的值。采矿场的属性界面于是会列出城镇中心的"容器内可攻击单位：archer_unit、peasant"。
- **改进**：分两层修。根因在 ``CreatureAttributes.interpret``：显式定义的 ``passenger_attack_types`` 现在写回该类自己的 ``d`` 字典，而不是写到 ``cls = Building`` 上，于是每个类由 ``type(name, (base,), v)`` 复制出的副本各自持有。作为双保险，显示层（``DisplayInterface._add_transport_container_attributes``）现在会提前返回，除非单位确实有 ``transport_capacity > 0``。真正的运输容器（城镇中心、城堡、箭塔）属性照常显示。
- **范围**：``soundrts/worldunit/world_attributes.py`` （根因）、``soundrts/attributes/display_interface.py`` （显示守卫）、``soundrts/tests/test_transport_attributes_screen.py`` （2 个回归测试：非运输建筑不显示任何运输属性，真正的运输容器照常显示）。

**修复：单位尚未解析的电脑槽位被误判成野生动物槽位**

- **问题**：``computer_start_is_wildlife_only()`` 会收集 ``computer_only`` 槽位里能解析出的单位类，然后返回 ``all(...)``。当槽位的单位类还是未解析的字符串 token（战役里的 ``npc_dauphin`` / ``npc_baudricourt`` 就是如此）时，收集到的列表是空的 —— 而 Python 里 ``all([])`` 等于 ``True``。于是该槽位被误判成 wildlife-only，跳过 ``init_alliance``，联盟始终为 ``None``，``relation_to`` 一直返回 "neutral" 或 "enemy" —— 该槽位永远拿不到 ``accept_from ally``。
- **改进**：空的 ``unit_classes`` 现在被显式判为"尚未确认为野生动物槽位"并返回 ``False``，让 ``populate_map`` 走正常的 ``alliance = "ai"`` 路径。
- **范围**：``soundrts/worldplayerbase/base.py``。

**修复：敌方威胁（menace）计算可能因未初始化的玩家而报错**

- **问题**：menace 计算会遍历每个敌方玩家的 ``p.units``。在少数路径上敌方 ``Player`` 尚未初始化单位列表，该属性缺失，于是循环抛错。
- **改进**：改用 ``getattr(p, "units", None) or ()`` —— 与 ``worldplayercomputer.py`` 中既有的防御写法一致。
- **范围**：``soundrts/worldplayerbase/perception.py``。

**调整：帝国 2 战役对标 DE 任务重做平衡与标题**

- **圣女贞德**：8802–8807 的章节标题改用帝国 2 DE 官方任务名（An Unlikely Messiah、The Maid of Orleans、The Cleansing of the Loire、The Rising、The Siege of Paris、A Perfect Martyr），13 种界面语言同步更新；第 4 章补上了缺失的任务标题 ``8805``（The Rising），不再回退显示章节编号。三行 ``joan_relic`` 放置改为引擎原生的 ``<物品> <数量> <坐标…>`` 顺序。
- **威廉·华莱士**：逐章重调初始资源（3: 100/200/500/0，4: 250/200/450/200，5: 500/400/500/400，6: 500/500/500/500，7: 200/200/800/200），使每课都能玩通，城堡时代那章也真能攒出城堡。第 5 章现在摧毁英格兰箭塔也能获胜，第 5、7 章在完成目标的同时显式宣告胜利。
- **范围**：``mods/aoe2/single/Joan of Arc/4.txt``；``mods/aoe2/single/Joan of Arc/ui*/tts.txt``（13 种语言）；``mods/aoe2/single/William Wallace/{3,4,5,6,7}.txt``。

**修复：圣女贞德德战役第六章（A Perfect Martyr）整章重做**

- **问题**：这一章原本自相矛盾到无法通关。目标写的是「守住康比涅，直到查理七世完成加冕」，可地图上：(1) 英军围城圈被声明成 ``alliance 1``（**盟友**）而不是敌人，玩家守着一群友军；(2) 地图只有 6x5，玩家据点与英军只隔一格，根本没有回旋余地；(3) 开局没有 ``npc_joan`` 与 ``npc_dauphin``，两个故事主角都不在场上；(4) 没有任何进攻触发器，敌人从不主动进攻，「守住」沦为一句空话；(5) 「等查理七世完成加冕」没有任何机制，只是目标文字。
- **改进**：把这一章重写成一场 **10x8 的康比涅防守战**。玩家是法军守将，据点改为 **e6 的康比涅要塞**（新增城堡、箭塔、10 民兵、6 弓箭手），瓦兹河横贯第 4 行，只有 **e4 一座桥**可以南北通行 —— 英军围城圈（c2）、勃艮第营地（h1）、英军前哨（a1）都在河南岸，必须挤过桥才能打到玩家。开局的 ``npc_joan`` 与 ``npc_dauphin`` 归位，两者都是关键单位，任一被击杀即判负。加冕是一个**具体机制**：``(timer 12)``（``timer_coefficient 30``，即 6 分钟）的倒计时，到点后置 ``crowned`` 标志并完成目标 1；随后目标 2 需要把贞德送上 e4 桥头才触发胜利。为了让等待过程可见可感，途中另有 3 条播报（``8897``/`8898``/`8899``）提示「围城战已过半」「钟声很快就要响了」「钟声马上就要响了」。
- **敌人真的会进攻**：``computer_only`` 槽位默认拿到的是**只触发、不行动**的 AI（见 ``doc_src/src/en/mod/mapmaking.rst`` 的 "Switch to another AI"），所以围城方必须显式写 ``(ai intermediate)`` 才会换成 ``mods/aoe2/ai.txt`` 里带 ``attack`` 行与 ``attack_ratio 120`` 的真实进攻脚本。仅仅这样还不够：围城方还需要**自己的经济** —— 农场（否则打光初始食物后 AI 卡在 get 行上，一波之后再也不动）、兵营/箭塔/马厩/工坊，以及**自己的金矿**（地图上唯一的金矿原本在玩家的 e6，围城方金子永远不涨，练不出骑士）。
- **范围**：``mods/aoe2/single/Joan of Arc/6.txt`` （整章重写）、``mods/aoe2/single/Joan of Arc/ui*/tts.txt`` （13 种语言补齐 8893-8899）、``soundrts/tests/test_joan_ch2_full_flow.py`` （第六章回归测试重写）、``soundrts/tests/test_joan_no_wrap.py`` （配合地图边界路径修正转绿）。

**修复：圣女贞德德战役第五章的主要目标 2 是剧情台词，不是任务目标**

- **问题**：`mods/aoe2/single/Joan of Arc/5.txt` 里写的是 `(add_objective 2 8830)`，而文本 ID `8830` 其实是**第一章的 cut_scene 台词**（「王太子读完信后跪倒在地：『法兰西必将复兴。』这场为国的圣战真正开始，而贞德将身先士卒，冲在最前。」）。于是按 F9 看到的主要目标 2 是一段剧情旁白，而不是一个可以完成的任务目标。根因是文本 ID 冲突：`8830` 原本装的是第五章的目标文字，后来被 `_tools/update_ch1_tts.py` 改写成了第一章的 cut_scene 台词，而 `5.txt` 仍然引用着它。
- **改进**：给任务目标单独分配文本 ID，不再与 cut_scene 台词共用。第五章的三个目标改用 `8856`-`8858`（「攻下默恩」「攻下博让西」「攻下雅兰」），正好对应这一章真正要打的三座英军桥头堡 —— 原来目标 1 / 3 用的 `8829` / `8831` 描述的是另一套目标（「摧毁卢瓦尔下游英军前哨」「摧毁全部英军箭塔与城堡」），与本章的实际玩法对不上。顺带把第二章的四个目标 ID（`8839` / `8853`-`8855`）补进了**全部 13 种界面语言** —— 它们此前只存在于 `ui-zh/tts.txt`，其他语言的玩家读到的第二章目标一直是英文回退文本。
- **范围**：`mods/aoe2/single/Joan of Arc/5.txt` （目标 ID 改为 8856-8858）、``mods/aoe2/single/Joan of Arc/ui*/tts.txt`` （13 种语言补齐目标文本）、`soundrts/tests/test_joan_objective_tts_ids.py` （新增回归测试）。

**修复：中立持有者不再触发胜利倒计时**

- **问题**：把三件圣物交给兰斯大教堂后，中立的电脑玩家（`中立 1`）会拿到全部胜利物品，引擎于是把它当成胜利方，播报「中立 1 的胜利倒计时已开始，还剩 16 分 40 秒」。中立 creep 与战役触发器电脑都不是对局参与者，不该因为捡到胜利物品而通关。
- **改进**：`soundrts/world_inventory_victory.py` 新增 `_holder_can_win` ，由 `controlling_team` 在判定胜利方前逐个检查持有者：中立玩家（`neutral`）、战役 NPC （`is_campaign_npc`）以及战役地图上的非人类玩家一律排除；普通对战地图上的电脑对手不受影响，帝国 2 圣物胜利照常工作。
- **范围**：`soundrts/world_inventory_victory.py` （新增 `_holder_can_win` ，修正 `controlling_team` ）、`soundrts/tests/test_inventory_victory.py` （新增回归测试）。

**新增：任务目标动态进度（`0/3` → `1/3` → `3/3`）**

- **问题**：任务目标只有一段静态描述文字，无法体现「已经完成了一部分」。圣女贞德德战役第四章的目标 1 是「将三件圣物送至兰斯大教堂」，玩家按 F9 只看到一句话，看不出已经送了几件。
- **改进**：引擎会自动反查该目标对应的完成触发器，识别**计数型**条件并实时求值，把进度以字面文本片段追加到目标文字后面。三种可识别的计数型条件是 `npc_has_items` 、`has_item` 与 `has_brought_item` ；只要计数型条件的动作里出现了 `objective_complete` ，该目标就获得进度显示。F9 语音朗读与 HUD 叙事显示同步生效；进度不需要修改任何静态本地化字符串表。同时在 `Objective.progress` 上保留了显式设置进度的入口。
- **范围**：`soundrts/worldplayerbase/triggers.py` （新增 `objective_progress` 与 `_counting_progress` ）、`soundrts/objective_announce.py` （新增 `objective_progress_parts` ）、`soundrts/worldplayerbase/base.py` （`Objective.progress` 字段）、`soundrts/tests/test_objective_progress.py` （新增回归测试）。

**修复：圣女贞德德战役第四章登记了两个不存在的目标**

- **问题**：`mods/aoe2/single/Joan of Arc/4.txt` 里写的是 `register_objective 1 2 3 4` ，但这一章只有两个主要目标，多登记的 3 与 4 会在目标列表里留下空条目。
- **改进**：把登记语句改成 `register_objective 1 2` ，与这一章实际存在的两个目标一致；同时修正了同一张地图上一个指向不存在文本 ID 的 `square_name` 引用。
- **范围**：`mods/aoe2/single/Joan of Arc/4.txt` 。

**改进：帝国 2 建筑套件终于有了各自的颜色**

- **问题**：1.4.9 系列的高清美术环节把**同一张**试用美术装进了每个 ``mods/aoe2/ui/map/<set>/`` 和 ``mods/aoe2/ui/icons/<set>/`` 目录，于是八套 DE 建筑套件（西欧、中欧、东亚、地中海、中亚、东南亚、中美、非洲）渲染出来完全一样，``mods/aoe2/ui/architecture.txt`` 里的调色板根本没有生效。不管地图指定哪一套套件，玩家看到的都是同一套蓝灰美术。
- **改进**：现在按套件给已安装的美术重新调色。新增工具 ``tools/tint_aoe2_arch_sets.py``，把不透明像素的色相转向该套件的主色并略微提升饱和度，于是每套建筑套件都呈现为自己的配色方案，同时保留真正的帝国 2 美术的明暗与细节。八套套件的目标色相分布在色轮上，结果可复现：对调色前的美术重新运行该工具，得到的正是本次提交的美术。
- **范围**：``tools/tint_aoe2_arch_sets.py`` （新增工具）、``mods/aoe2/ui/icons/<set>/*.png`` 与 ``mods/aoe2/ui/map/<set>/*.png`` （八套套件共 4496 个文件重新调色）、``soundrts/tests/test_aoe2_arch_set_art.py`` （新增回归测试：八套套件不再逐像素相同，且各自拥有自己的主色调）。


1.5.1.4
-------

**新增：``research_cost_tech_discount`` 规则字段（per-tech + per-slot 研究费用折扣）**

- **问题**：原 1.5.1.3 引擎里，研究费用只有两个粒度：(1) ``research_cost_discount <phase> <pct>`` —— 按已达最高时代对**所有**研究统一打折（如 Chinese 封建 -5%）；(2) ``research_cost_zero_slot <slot> <tech>…`` —— 把**指定**科技的**指定**资源位清零（如 Vietnamese 经济科技）。要表达"保加利亚 Mills 科技 -50% 食物费"（只对 ``horse_collar / heavy_plow / crop_rotation`` 三个科技，**只**砍食物槽位 0，**不**影响木头/黄金/石头）就得用 hack —— 写 ``research_cost 0 -50% 0`` 之类再 ``can_train`` 二次封装，既绕又对 phase 不友好。
- **改进**：新增 1 个规则字段 ``research_cost_tech_discount``，按"资源槽位 + 百分比 + 平减 + 科技列表"四元组记录，叠加在 ``apply_research_cost_modifiers`` 末尾：每条 entry 在玩家研究 ``tech_name``（或它的某个 ``is_a`` 父类）时把指定 ``slot`` 的费用乘以 ``1 + pct``（``-50%`` ⇒ ×0.5）后**再**减 ``flat``，可与既有 ``research_cost_zero_slot`` 加和。规则格式 ``research_cost_tech_discount <slot> <pct> <flat> <tech>…``，写在任意 ``on_phase`` 链 / ``def <upgrade>`` 块 / 文明 ``def <race>`` 块均可；``pct`` 支持 ``-33%`` 这类百分号串（``pct * 100`` 由 ``effect_bonus_parse`` 解析）。与 ``research_cost_discount``（per-age 全局）**不**冲突：两者各自单独生效，最终费用 = base × (1 + age_discount_pct) × (1 + tech_discount_pct) - zero_slot_value - tech_flat。
- **范围**：``soundrts/definitions.py``（字段声明，可选）、``soundrts/worldupgrade/effect_bonus_parse.py``（``_EXTRA_EFFECT_STATS`` 列表 + ``is_effect_bonus_stat`` 解析路径）、``soundrts/worldupgrade/attribute_effects.py``（``AttributeEffectsMixin`` 解析 + 写入 ``player.research_cost_tech_discount_entries``）、``soundrts/world_civ_bonuses.py``（``apply_research_cost_modifiers`` 消费 entry）；``doc_src/src/zh/mod/modding.rst``（在 ``on_phase`` 字段表后追加该字段说明 + 保加利亚 ``def`` 示例）；``mods/aoe2/rules.txt``（``def bulgarians`` 块 ``on_phase dark_age research_cost_tech_discount 0 -50% 0 horse_collar heavy_plow crop_rotation`` 落地）。

**新增：14 个 AoE2 决定版文明（保加利亚 → 罗马），凑齐 DE 完整 42 个文明**

- **问题**：原 1.5.1.3 在 ``mods/aoe2/rules.txt`` 实现了 14 个 DE 后期文明（Goths、Persians、Slavs、Cumans、Huns、Koreans、Mayans、Hindustanis、Spanish、Magyars、Poles、Italians、Bohemians、Turks），加上原始 13 个 + Saracens 共 28 个文明；剩下 14 个 DE 文明（保加利亚、立陶宛、鞑靼、柏柏尔、埃塞俄比亚、高棉、马来、缅甸、勃艮第、西西里、亚美尼亚、格鲁吉亚、印加、罗马）**只**在 ``res/rules.txt`` 零星字段覆盖 —— 没有完整 ``def`` 块、没有专属兵种、没有专属科技、没有 AI 计划。Saracens 的 ``def`` 块 1.5.1.0 就存在，但 ``mods/aoe2/ai.txt`` 缺全部 5 个难度 AI，玩家选 Saracens 时只能跑默认 AI。
- **改进**：在 ``mods/aoe2/rules.txt`` 补完 14 个文明（保加利亚 / 立陶宛 / 鞑靼 / 柏柏尔 / 埃塞俄比亚 / 高棉 / 马来 / 缅甸 / 勃艮第 / 西西里 / 亚美尼亚 / 格鲁吉亚 / 印加 / 罗马）的完整 ``def`` 块（建筑 / 兵种 / 科技 / 阵营语音），按决定版设定写满 ``on_phase`` 加成（开局 / 封建 / 城堡 / 帝王 / 团队）、``can_research``、``can_train``、``is_a`` 关系；保加利亚的 Mill -50% 食物费用走新增的 ``research_cost_tech_discount`` 字段。``mods/aoe2/ai.txt`` 同步：(1) 删 260 行末尾的 ``incas + romans`` 死重复段；(2) 新增 ``saracens_beginner / intermediate / advanced / expert / nightmare`` 5 个完整难度 AI（Britons 风格，``longbowman`` 替换为 ``mameluke`` 沙骑）；(3) 现有 41 civ × 5 难度 = 205 def + saracens 5 def = 210 def 全部齐全。``soundrts/tests/test_aoe2_ai_get_aliases.py`` 的 ``_VIL`` 集合从 5 个 villager 名补全到 19 个（覆盖所有 21 个 civ 中的 14 个专属 villager 命名），原 fail 的 ``test_aoe2_ai_txt_dark_vil_targets_above_de_start`` 现在 10/10 通过。
- **范围**：``mods/aoe2/rules.txt``（14 civ 完整 ``def`` 块 + Bulgarian Mill ``research_cost_tech_discount`` 落地）、``mods/aoe2/ai.txt``（删 260 行重复 + 加 saracens 5 难度）、``soundrts/tests/test_aoe2_ai_get_aliases.py``（``_VIL`` 5→19 补全）、``soundrts/world_civ_bonuses.py``（``apply_research_cost_modifiers`` 消费 ``research_cost_tech_discount_entries``）、``soundrts/worldupgrade/attribute_effects.py``（解析路径）、``soundrts/worldupgrade/effect_bonus_parse.py``（``_EXTRA_EFFECT_STATS`` 字段声明）、``doc_src/src/zh/mod/modding.rst``（``research_cost_tech_discount`` 字段说明 + Bulgarians ``def`` 示例）。

1.5.1.3
-------

**新增：14 个 AoE2 决定版后期加入的文明**

- **问题**：AoE2 决定版（DE）后期陆续加入的 14 个文明（哥特、波斯、斯拉夫、库曼、匈奴、高丽、玛雅、印度斯坦、西班牙、马扎尔、波兰、意大利、波西米亚、土耳其）在原 1.5.1.2 中只通过 ``res/rules.txt`` 的零星字段覆盖体现，缺少完整的 ``def`` 块、科技树、独特兵种、独特科技、阵营语音；玩家在 DE 风格战役或随机地图中选了这些文明会立刻发现少兵、缺科技、语音空。
- **改进**：在 ``mods/aoe2/rules.txt`` 完整实现这 14 个文明的 ``def`` 块（共 38 个 def：14 个文明身份 + 9 个建筑/科技共享 def），按决定版的设定写满 ``on_phase`` 加成（开局 / 封建 / 城堡 / 帝王 / 团队）、``can_research``、``can_train``、``is_a`` 关系。独特兵种（赫斯卡尔、战象、贵族骑兵、钦察骑射、鞑靼骑兵、战车、羽饰弓手、征服者、马扎尔骠骑、翼骠骑兵、热那亚弩手、胡斯派战车、禁卫军）走 ``mods/aoe2/ui/style.txt`` 的 ``def <unit>`` + ``title 9014+``，与原 13 文明的「兵种 + elite 兵种」共享 ``title 8000+`` 段的设计完全对齐。村民走「``def <civ>_villager`` 独立 def + ``title 8159`` 共享村民标签」—— 14 文明的 ``def`` 块给 ``rules.txt`` 的 ``peasant <civ>_villager`` / ``on_phase`` 引用独立 type_name，播报统一走 8159「村民」。``mods/aoe2/ai.txt`` +2086 行覆盖 14 文明的开局 / 封建 / 城堡 / 帝王各阶段 AI 计划（农民分配、军事编队、研究优先级）。13 个 ``ui-xx/tts.txt`` 同步 14 文明介绍（编号 8700-8713）和独特兵种/科技共享标签（编号 8334-8345）。
- **范围**：``mods/aoe2/rules.txt``、``mods/aoe2/ai.txt``、``mods/aoe2/ui/style.txt``、``mods/aoe2/ui/tts.txt``、13 个 ``mods/aoe2/ui-xx/tts.txt``。

**新增：5 个可由 mod 使用的规则字段（端到端从引擎到 modding 文档）**

- **问题**：在原 1.5.1.2 引擎里，以下 5 个决定版/后期加入的机制没有规则化入口 —— 玩家只能在 ``mods/aoe2/rules.txt`` 写硬编码 workaround（如 ``peasant_mod`` + ``worldaction`` 子类化），既容易坏又难以在其它 mod 复用：(1) 决定版 Kipchak / Conquistador 风格的「移动中持续射击」；(2) 决定版站岗单位发现敌人立即反击（不主动跨格追击）；(3) 库曼佣兵独特科技「封建时代可建第 2 个城镇中心」；(4) 匈奴无神论「寺院被毁后圣物不丢失」；(5) 决定版贸易车奖励加成（丝路、贸易加成等百分比类文明效果）。
- **改进**：5 个新规则字段，全部走「``definitions.py`` 声明 + 对应引擎处消费 + ``mods/aoe2/rules.txt`` 落地 + ``modding.rst`` 同步」的完整链路：
    - ``can_fire_on_move``（``int``，0/1，0=默认）：远程单位在 ``MoveAction.update`` 路上遇到 ``rdg_range`` 内的敌人时不停下来瞄准，继续朝目标推进的同时朝最近的敌对目标 ``aim()``；由 ``world_movement.py`` 走路冲突分支 + ``worldaction.py`` 新增 ``_fire_on_move_if_applicable`` 协同实现。决定版 Kipchak / Conquistador 用此字段。
    - ``agro_on_sight``（``int``，0/1，1=默认）：站岗单位 ``ai_mode == "guard"`` 且 ``formations 1`` 时，发现敌人优先 ``_stand_ground_target()`` 后 ``_attack``，但**不**主动跨格追击；``last_attacker`` 兜底反击路径仍保留。决定版哥特 / 条顿等「发现敌人坚守」的文明用此字段。
    - ``allow_extra_town_center``（``int``，0/1+，0=默认，写在 ``def <upgrade>``）：研究完成后 ``Upgrade.upgrade_player`` 把 ``player.town_center_max`` 加上 N（默认 1）；未来城镇中心建造门槛读 ``player.town_center_max``。决定版 Cuman Mercenaries 用此字段。
    - ``relic_loss_immunity``（``int``，0/1，0=默认，写在 ``def <upgrade>``）：研究完成后 ``Upgrade.upgrade_player`` 把 ``player.relic_loss_immunity = 1``，未来 ``world_relic.py`` 寺院被毁逻辑读此标志，命中则保留圣物。决定版 Huns Atheism 用此字段。
    - ``trade_reward_bonus_pct``（``float``，百分比，写在 ``def <upgrade>`` 或 ``on_phase`` 链）：``attribute_effects.AttributeEffectsMixin`` 解析为 ``player.trade_reward_bonus_pct`` 列表（per-player 累加），市场 / 贸易车结算时读取应用。决定版 Italians Silk Road / 类似贸易加成文明效果用此字段。
- **范围**：``soundrts/definitions.py``（字段声明）、``soundrts/worldunit/world_movement.py``、``soundrts/worldunit/world_ai_decision.py``、``soundrts/worldaction.py``、``soundrts/worldupgrade/base.py``、``soundrts/worldupgrade/attribute_effects.py``、``soundrts/worldupgrade/effect_bonus_parse.py``；``doc_src/src/zh/mod/modding.rst``（新字段说明已同步到 5 个 ``def`` 示例）；``mods/aoe2/rules.txt``（14 文明字段落地）。

**修复：条约开局「条约 X 分钟 / 条约进行中，禁止攻击」提示会被打断**

- **问题**：原 1.5.1.2 中，``srv_quit`` 在退出游戏时调用 ``voice.silent_flush()``，而 ``silent_flush`` 语义是「清空队列但**不**等剩余语音播完」——这导致 (1) 条约模式开局的「条约 5 分钟 / 条约进行中，禁止攻击」在 ``objective`` / 阵营播报后还没播就被 ``srv_quit`` 路径上的 silent flush 静默吞掉，玩家完全听不到条约提示就进入了游戏；(2) 玩家取消游戏（保留进度）时，"已保留进度"提示同样被 silent flush 吞掉，紧接着的统计信息（`_record_stats` 后）则在 world 已经 tear down 时才到嘴边，播报顺序错乱。
- **改进**：(1) ``srv_quit`` 改用 ``voice.flush()`` 同步排空队列再退出（保留进度时让"已保留进度"播报完整）；(2) 条约模式开局的 ``srv_start_game`` 在 ``objective`` / 阵营播报后、``world.loop`` 启动前同步入队条约提示 ``TREATY + minutes + MINUTES + TREATY_ACTIVE`` 并 ``voice.flush(interruptible=True)``，玩家可按任意键跳过但默认能完整听到条约时长和「禁止攻击」一句；(3) ``game._record_stats`` 后、``game.post_run()`` 前 ``voice.flush()``，让最后一段（"已保留进度"或退场提示）播完再走 world tear down。
- **范围**：``soundrts/clientgame/game_interface_base.py``（``srv_quit``、``srv_start_game`、``post_run`` 路径）。

1.5.1.2
-------

**改进：升级 Python 到 3.12.8，性能小幅提升**

- **问题**：此前发布版基于 Python 3.11.8。CPython 3.12 引入了特化自适应解释器，会对频繁执行的内联调用点做特化编译，正好契合 SoundRTS 每 tick 热循环（perception、AI 决策、targeting 等）。继续跑在 3.11 解释器上等于把几个百分点的性能留在桌上，长局 cw1（~1500 单位）尤其明显 —— tick p95 和大兵团长局 TPS 本身就是最先顶到的瓶颈。
- **改进**：官方支持的 Python 运行时升级到 3.12.8。Windows 打包版与 CI 已经跑在 3.12（``.github/workflows/build-game.yml``），``README.txt``、``soundrts.bat`` 与 MSVC 编译脚本统一指向 3.12。cx_Freeze 打包版本在 3.12.8 上重打，端用户直接拿到新解释器，无需额外安装。在 cw1 20 分钟无头跑局中，单 tick 中位由 3.11.8 的 ~44 ms 降到 3.12.8 的 ~41 ms（约 7 % 提速），p95 由 ~135 ms 降到 ~95 ms（约 30 % 提速）；长局大兵团的 TPS 大约提升 30 %。源码未做任何改动，提速完全来自解释器本身。
- **范围**：``README.txt``、``soundrts.bat``、``build_msvc.cmd``、``.github/workflows/build-game.yml`` 以及 1.5.1.2 的 cx_Freeze 打包版本。


1.5.1.1
-------

**改进：Ctrl+F2 俯视图在极大地图上不再卡顿**

- **问题**：在 ``ms1000`` (1000×1000) 这类极大地图上按 Ctrl+F2 打开俯视图后游戏卡顿急剧恶化，单 tick 平均从 9 ms 飙升到 635 ms（p95 高达 1746 ms）。``cProfile`` 定位到两个热点：``clientgamegridview._display()`` 每帧 ``for xc in range(cols): for yc in range(rows)`` 遍历全部 100 万格（含 ``grid[(xc,yc)]`` 与 ``pygame.draw.rect`` 100 万次/帧）；``_draw_minimap`` 的地形缓存 key 含 ``len(obs)/len(before)``，迷雾集合每 tick 增长 1 格就失效一次，触发全量 100 万格重建。
- **改进**：将俯视图改为「两阶段显示」：地形底图（依赖 ``square.type_name`` + ``high_ground``，地图加载后完全不变）独立缓存，只在 ``(cols, rows, cell)`` 变化时重建；小地图迷雾层用 ``id(obs)/id(before)`` 作快照，集合引用未变时直接复用，仅在 ``update_perception`` 替换集合（实测每 4 tick 一次）时按差集 ``prev_obs ^ obs`` 仅重绘状态发生翻转的少数格；主地图 ``_display()`` 与网格线绘制改为只迭代当前相机可视区域内的 ``xc/yc`` 范围，不再扫整张地图。ms1000 上 Ctrl+F2 单 tick 平均从 635 ms 降到 3.5 ms（提速约 180 倍），p95 从 1746 ms 降到 5 ms，ms500、cw1 等小地图无回归。
- **范围**：``soundrts/clientgamegridview.py``（``_display``、``_draw_minimap``、``__init__``）。


1.5.1.0
-------

**改进：极大地图保存不再耗尽 C 栈**

- **问题**：保存游戏使用 ``cloudpickle`` 序列化整个 ``World`` 对象图。在极大地图（如 500×500、1000×1000）上，``World.g`` 路径图、``Square.neighbors`` 邻居缓存、战斗 ``last_attacker`` 引用链等形成数万层深的对象递归，cloudpickle 深度优先遍历耗尽 C 栈导致保存失败或程序崩溃。
- **改进**：新增 ``soundrts/save_pickle.py`` 模块，在 ``__getstate__`` 中主动剥离可重建的索引与瞬态引用（``World.g``、``Square.neighbors``、``last_attacker``、ECS buckets 等），仅保存必要的游戏状态数据，读档后通过 ``__setstate__`` 统一重建。现在 500×500 及 1000×1000 地图均可正常保存与加载。
- **范围**：``soundrts/save_pickle.py``；``soundrts/worldroom.py``；``soundrts/world/world_core.py``；``soundrts/worldaction.py``；``soundrts/worldplayerbase/base.py``；``soundrts/tests/test_save_resume_pickle.py``。

**改进：极大地图不再首尾相连形成绕边捷径**

- **问题**：`ms200`、`ms500`、`ms1000` 三个程序生成地图的 `west_east_paths` / `south_north_paths` 包含 1-based 的 `(N, row)` / `(col, N)` 边界项。引擎 ``_normalize_square_token`` 把 1-based 转成 0-based 后，这些项变成 0-based 的 ``(N-1, row)``，正好命中 ``_create_we_passage`` 中 ``cx+1 == nb_columns`` 的 portal 分支，被当成 portal 自动 wrap 回 ``(0, row)``。结果左边界与右边界、上边界与下边界直接打通，玩家可以沿地图边沿以 1~2 步到达对家，绕过中部地形，原本被阻隔的基地之间出现了绕地图捷径。
- **改进**：从三张地图的所有 `west_east_paths` / `south_north_paths` 行中删除 ``(N, row)`` / ``(col, N)`` / ``(0, row)`` / ``(col, 0)`` 这类边界项（这些是 engine wrap 唯一能触发的坐标）。``tools/gen_ms500.py`` 主走廊改用 ``range(1, n)`` 而非 ``range(1, n+1)``，并过滤次级路径中落在 0 / N 边界上的随机点，防止重新生成时复发。地图加载后玩家起点之间的最短路径变回"穿越地图"（邻角约 160 / 400 / 800 步，对角约 320 / 800 / 1600 步），不再有边沿环线捷径。
- **范围**：`res/multi/ms200.txt`；`res/multi/ms500.txt`；`res/multi/ms1000.txt`；`tools/gen_ms500.py`；`soundrts/tests/test_ms_maps_no_wrap.py`。

**改进：感知热路径性能（perception hot-path performance）**

- **问题**：``_update_perception_and_memory`` 每 tick 都无条件重建完整的 ``current_unit_positions`` 字典并覆盖 ``_last_unit_positions``，即使所有单位位置都没变。在 ``ms500`` 这类极大地图上每秒调用数万次，字典分配和拷贝白白吃掉主线程预算。
- **改进**：先做一次聚合 fold 扫描（单位位置 ``pos_hash`` 之和），与上一次的值比较后才真正填充 ``current_unit_positions`` 字典；只有当聚合 fold 真的变化时才把新字典赋给 ``self._last_unit_positions = current_unit_positions``。``position_changed`` 守卫保证未变化时跳过整个赋值。这一改写使 ``_update_perception_and_memory`` 在 ms500 等大地图上的耗时显著下降。
- **范围**：``soundrts/worldplayerbase/perception.py``（``_update_perception_and_memory``、``_last_unit_positions``、``current_unit_positions``、``position_changed``）。


1.5.0.9
-------

**改进：Tab 优先定位动物尸体**

- **问题**：击杀动物后落下的 ``food_carcass`` / ``food_livestock`` 是一次性的食物矿床，但 ``_priority`` 按 ``resource_id`` 排序（gold→stone→food），导致尸体落点在金矿/石矿附近时，Tab 一次定位不到尸体，找起来别扭。
- **改进**：在 ``_priority`` 的拾取（0.25）/ 敌方（0.5）之后、其他矿床（≥1.0）之前插入尸体分支，固定优先级 ``p = 0.75``。Tab 现在可直接落到食物尸体上，无论同格还有什么矿床。
- **范围**：`soundrts/clientgame/game_unit_control.py`；`soundrts/tests/test_tab_target_carcass_priority.py`。

1.5.0.8
-------

**改进：条约期所有 AI 模式均禁止主动攻击**

- **问题**：之前 ``AttackOrder.execute`` 加过条约拦截，但 AI 决策 (``_attack()``) 与正在进行的 ``AttackAction.update()`` 仍可下达/维持对敌对单位的攻击。结果站岗模式修好后，农民一旦切到追击/防御/攻击模式又会被自动打中并击杀敌人。
- **改进**：在 ``AttackActionMixin._attack()`` 入口与 ``AttackAction.update()`` 顶部都加 ``treaty_until_time`` 检查，遇敌方玩家单位（野生动物豁免）直接拦截/停止 ``AttackAction``。所有 AI 模式（站岗/追击/防御/攻击）现在条约期都不能主动攻击任何敌人。
- **范围**：`soundrts/combat/attack_action.py`；`soundrts/worldaction.py`。

**改进：条约期防御模式不撤退**

- **问题**：防御模式下战力不平衡时会下 ``go`` 逃跑命令。条约期本应是全面和平，敌人靠近时己方单位自动逃走不符合帝国 2 决定版 Treaty 模式的设计。
- **改进**：``decide()`` 的防御模式撤退条件里追加条约豁免，``treaty_until_time`` 内禁止任何 AI 单位因威胁逃跑。
- **范围**：`soundrts/worldunit/world_ai_decision.py`。

1.5.0.7
-------

**改进：条约期内可狩猎野生动物**

- **问题**：帝国 2 决定版 Treaty 模式允许狩猎，但 ``treaty_until_time`` 检查在 5 个敌对拦截点都拦截了攻击命令、伤害结算、AOE、单体瞄准与 AI 攻击目标选择，导致条约期打不到鹿。
- **改进**：5 个 treaty 拦截点都加 ``is_wildlife_unit`` 豁免。attack 命令、``receive_hit``、AOE、单体瞄准伤害、``can_attack`` 中，攻击方或被攻击方只要有一方是 ``is_huntable`` / ``herdable`` 野生动物，都按非敌对放行。真正的玩家对玩家敌对攻击仍被拦截。
- **范围**：`worldorders/movement.py`；`combat/damage_effects.py`；`worldunit/world_status_update.py`；`worldunit/world_ai_decision.py`；`test_changelog_1422_treaty_coop.py`。

**改进：Ctrl+F2 方格信息显示盟友占用**

- **问题**：方格信息面板（Ctrl+F2）会显示玩家自己单位在该格的方格占用，但不会单独显示盟友的占用。玩家无法一眼判断"为什么这格拒收命令"——是自己塞满了，还是盟友塞满了？
- **改进**：当所查格子上有盟友单位占用方格空间时，在原有"自己单位占用"行下方追加一行 ``Space (ally): X / Y``。分母 ``Y`` 是格子的 ``square_space`` 总容量；分子 ``X`` 是盟友占用的部分（向上取整到整数单位）。盟友占用为 0 的格子跳过此行，保持面板安静。该行仅视觉显示，TTS 不朗读。
- **范围**：`soundrts/clientgamegridview.py`。

**改进：巡逻路径上目的格与邻居格满员时播报"空间不足"**

- **问题**：``_on_square_space_blocked`` 只在单位抵达"目的格"并发现该格满员时触发。在巡逻路径（如 1 → 2 → 3 → 1）中，如果单位已经站在目的格上、而路径上的"邻居格"满了，订单会静默卡住、毫无提示，玩家不知道为什么单位停了。
- **改进**：在 ``_on_square_space_blocked`` 增加第二个分支：当单位已位于目的格，且路径上任意相邻 ``new_place`` 方格空间不足时，同样把订单标记为不可能并停止，标记为 ``not_enough_space``。沿用原有的单次播报节流（``_notified_square_space``），无论有几格被阻塞，每个订单仍只播报一次。
- **范围**：`soundrts/worldunit/world_movement.py`；`soundrts/tests/test_unit_square_space.py`。

1.5.0.6
-------

**改进：城镇钟只量所点建筑的范围**

- **问题**：点任何一座 ``town_bell`` 建筑都会并上所有钟的 ``town_bell_range``。a1 敲钟会把只在 b3 两格内的村民召进 b3。
- **改进**：``ring_town_bell`` 只按所点建筑量 ``town_bell_range``（帝国 2 模组仍为 ``24`` 米，对应原版约 25 格的本地换算）。范围内工人仍进最近能装下的可驻扎建筑。``workers_to_garrison`` 必须传入该建筑。
- **范围**：``world_town_bell.py``；``worldorders/immediate.py``；``test_town_bell.py``；``test_changelog_15.py``。

1.5.0.5
-------

**改进：无界面对局热点路径**

- **问题**：多人 AI 时 ``known_enemies`` 每格扫描全部舱内部队并调用 ``container_visible_from_place``；野猪引诱、水路/两栖与 ``can_reach`` 每拍重复计算；``update`` 内反复导入 ``VIRTUAL_TIME_INTERVAL``。
- **改进**：``index_inside_units_visible_from_places`` 按格索引舱内可见单位。``known_enemies`` 用 ``_enemy_inside_index``。野猪引诱与水路/空运/``can_reach`` 用 ``_play_memo_get``。陆图跳过水路工人与两栖登陆。``menace_versus`` 用 ``getattr``。``VIRTUAL_TIME_INTERVAL`` 提到模块顶层。
- **范围**：``open_container.py``；``worldplayerbase/perception.py``；``worldplayerbase/base.py``；``save_pickle.py``；``combat/targeting.py``；``worldplayercomputer.py``；``world/world_game.py``；``worldunit/world_ai_decision.py``；``test_attack_inside_chance.py``；``test_ai_naval_skip.py``；``test_changelog_15.py``。

**改进：帝国 2 与原版规则注释掉单位 space**

- **问题**：单位 ``space`` 按同盟占用格子抽象容量，大军团同格会挤不下。
- **改进**：``mods/aoe2/rules.txt`` 与 ``res/rules.txt`` 中单位的 ``space`` 均改为 ``;space`` 注释。未写时默认 ``space 0``（不占抽象容量）。物理碰撞与阵型槽位不变。需要容量限制时可取消注释。
- **范围**：``mods/aoe2/rules.txt``；``res/rules.txt``；``test_changelog_15.py``。

**改进：召唤物到期消失不计入阵亡**

- **问题**：``time_limit`` 到期后，效果物走 ``die()`` 会记 ``lost``。普通召唤虽走 ``on_disappear``，``lang_add_units`` 仍把他们记进 ``produced``，存活率和敌方产量都被临时兵扭曲。
- **改进**：到期 ``on_disappear``：不记 ``lost``，用 ``uncount_expired_unit_produced`` 扣回 ``produced``。效果物超时也走 ``on_disappear``。被打死仍记 ``lost`` / ``killed``。
- **范围**：``worldplayerstats.py``；``worldunit/world_status_update.py``；``worldunit/worldeffect.py``；``worldunit/world_attributes.py``；``worldunit/worldcreature.py``；``test_score_breakdown.py``；``test_changelog_15.py``；五语 ``score-grading-system.rst``；五语 ``score-and-grades.rst``。

1.5.0.4
-------

**改进：命中率字段改名为 mdg_hit_rate / rdg_hit_rate**

- **问题**：规则里的命中率写成 ``mdg_cover`` / ``rdg_cover``（0 为 100%），英文 cover 易与地形隐蔽 ``cover`` / ``cover_vs`` 混淆。
- **改进**：改为 ``mdg_hit_rate`` / ``rdg_hit_rate``，以及 ``*_hit_rate_vs``、``*_hit_rate_on_terrain``、``*_hit_rate_bonus``。不保留 ``*_cover`` 别名。地形 ``cover`` / ``cover_vs`` 不变。语音编号仍是 ``MDG_COVER``；gettext ``msgid`` 改为 ``mdg_hit_rate_vs`` / ``*_hit_rate_on_terrain``。
- **范围**：``combat/hit_miss.py``；``definitions.py``；``worldunit``；``mods/aoe2/rules.txt``；``i18n/tts.pot``；``tts-*.po``；``test_unit_vs_params_runtime.py``；``test_changelog_15.py``；五语 ``modding.rst``。

**改进：闪避率字段改名为 mdg_dodge_rate / rdg_dodge_rate**

- **问题**：规则里的闪避率写成 ``mdg_dodge`` / ``rdg_dodge``，英文 dodge 易与 style 闪避音效 ``mdg_dodge`` / ``rdg_dodge`` 及地形 ``dodge_vs`` 混淆。
- **改进**：改为 ``mdg_dodge_rate`` / ``rdg_dodge_rate``，以及 ``*_dodge_rate_vs``、``*_dodge_rate_on_terrain``、``*_dodge_rate_bonus``。不保留属性别名。地形 ``dodge_vs`` 与 style 闪避音效不变。语音编号仍是 ``MDG_DODGE``；gettext ``msgid`` 改为 ``mdg_dodge_rate_vs`` / ``*_dodge_rate_on_terrain``。
- **范围**：``combat/hit_miss.py``；``definitions.py``；``worldunit``；``worldweapon.py``；``i18n/tts.pot``；``tts-*.po``；``test_unit_vs_params_runtime.py``；``test_changelog_15.py``；五语 ``modding.rst``。

**改进：阵型排面完全由规则定义**

- **问题**：排面名写死为 ``melee`` / ``ranged`` / ``siege``。``formation_rank_*`` 查找、射程回退、接敌先锋和语音标签都不能换名或加第四排。
- **改进**：``def parameters`` 写 ``formation_ranks`` 列出排面（省略时从已有 ``formation_rank_<名>`` 推断）。每个名字对应 ``formation_rank_<名>`` 的 ``is_a`` 表。可选 ``formation_default_rank``、``formation_range_rank``（``rdg_range`` 大于 ``mdg_range`` 时）、``formation_front_rank``。接敌先锋用当前阵型 ``ranks`` 的第一排。``class formation`` 未写 ``ranks`` 则用 ``formation_ranks``。自定义名用 style ``title``；``melee`` / ``ranged`` / ``siege`` 仍可用内置语音。帝国 2 模组显式写出 ``formation_ranks melee ranged siege``。
- **范围**：``world_formation.py``；``definitions.py``；``mods/aoe2/rules.txt``；``test_world_formation.py``；``test_changelog_15.py``；五语 ``modding.rst``。

1.5.0.3
-------

**改进：阵型攻防与克制须走到槽位才生效**

- **问题**：换阵立刻绑定 ``_formation_combat_spec``。人还在走去新落点，``mdg`` / ``speed`` 与阵型 ``mdg_vs`` 已经按新阵型算，等于无缝切加成。
- **改进**：``formation_ranks_formed``：与战斗站住同一到达半径（``FORMATION_SLOT_ARRIVE_MM``，或 ``radius + 50`` 取大）。走到槽位后才加算阵型攻防、移速与阵型名克制；走位途中没有。齐步 ``keep_pace`` 仍在走位时生效。散开、追击、集火仍无加成。
- **范围**：``world_formation.py``；``worldunit/world_attributes.py``；``worldunit/world_movement.py``；``test_world_formation.py``；``test_changelog_15.py``。

**改进：野猪仇恨规则 ``agro_on_sight``（对齐决定版）**

- **问题**：``formations 1`` 时 ``guard`` 走站岗，射程内见到敌人就开火。野猪因此会在同格未挨打就咬人；挨打后邻猪也会连坐。
- **改进**：规则整数 ``agro_on_sight``（默认 ``1``）。``0`` 时不走 ``formation_stand_ground`` / ``unit_agro_on_sight``，只对 ``last_attacker`` 反击，且 ``_notify_units_in_place`` 不把仇恨传给该单位。鹿/羊/野猪写 ``agro_on_sight 0``；狼等掠食者写 ``1`` 或不写。被打后仍可用 ``pursue_attacker`` 诱到城镇中心。
- **范围**：``definitions.py``；``world_formation.py``；``worldunit/world_ai_decision.py``；``worldunit/worldcreature.py``；``res/rules.txt``；``test_hunting.py``；``test_world_formation.py``；``test_changelog_15.py``。

**改进：阵型 mdg_vs–rdf_vs 可克制对方阵型**

- **问题**：阵型上的 ``mdg_vs`` / ``rdg_vs`` / ``mdf_vs`` / ``rdf_vs`` 只按单位类型查找，无法写横排克制锥形这类阵型相克。
- **改进**：保持槽位时，也可匹配对方当前阵型的 ``class formation`` 名（如 ``formation_wedge``）与形状（``cone`` / ``wedge`` / ``arc`` 等）。单位类型克制与阵型克制叠加；多名形状键只取最具体的一条（先类型名，再别名，再规范 ``shape``）。规则写标识符，不写译文标题。对方散开、追击或集火则不计入。帝国 2 四种阵型仍无克制。
- **范围**：``world_formation.py``；``damage_calculation.py``；``formation_detail.py``；``test_world_formation.py``；``test_changelog_15.py``。

1.5.0.2
-------

**改进：条约时长对齐帝国 2 决定版，并支持自定义**

- **问题**：开战前条约只有 0/5/10/15/20 分钟，最长 20 分钟，慢热局不够用。预设档之外也无法输入 12、75 这类中间值。
- **改进**：档位与帝国 2 决定版一致：``TREATY_MINUTE_CHOICES`` 为 5–60 每 5 分钟一档，另加 90。预设列表下方增加「条约 自定义」，回车后输入 5–90 的整数（``parse_custom_treaty_minutes``）；超出范围或非整数会提示音并回到条约菜单，Esc 取消同样回到条约菜单。协议仍按分钟转毫秒；超过 90 的值钳到 90。
- **范围**：``treaty.py``；``clientservermenu.py``；``clientmain.py``；``randommap_menu.py``；``game.py``；``serverroom.py``；``msgparts.py`` ``ENTER_TREATY_MINUTES``；``test_changelog_1422_treaty_coop.py``；``test_changelog_15.py``。

**改进：规则驱动阵型（class formation 通用）**

- **问题**：多选军事单位移动时各走各的，没有横排 / 方阵 / 交错 / 两翼，也无法按近战、远程、攻城分排。新几何若写死在引擎里，玩家自定义阵型不方便。
- **改进**：``def parameters`` 写 ``formations 1`` 开启。菜单列出规则里每一个 ``class formation``（帝国 2 模组的 ``formation_line`` / ``formation_box`` / ``formation_staggered`` / ``formation_flank`` 只是示例，玩家可改可增）。``shape`` 为直角坐标 line / box / staggered / flank，或极坐标 ``ring`` / ``arc``（别名 ``circle`` / ``round``、``wedge`` / ``cone``）。未知名若写了 ``radius`` / ``arc_span`` / ``rings`` 也按极坐标排，不必改引擎。``spacing`` / ``rank_gap`` / ``flank_gap`` / ``radius`` 为米；``arc_span`` 为度。``ranks`` 为排面顺序。``formation_units`` 与 ``formation_rank_melee`` / ``formation_rank_ranged`` / ``formation_rank_siege`` 用 ``is_a`` 决定谁入列、谁在前排；单位也可写 ``use_formation 1`` 或 ``formation_rank``。编队 ``go`` 按朝向把落点写进同一格的 ``ZoomTarget``；``keep_pace`` 跟最慢单位。菜单只列 ``set_formation`` 的具名阵型（再选当前阵型会就地重整）；``cycle_formation`` 不进语音菜单，默认可绑热键 ``CTRL SHIFT f``。站住改阵型会重整。帝国 2 模组默认横排队形。
- **范围**：``world_formation.py``；``worldorders/immediate.py``；``definitions.py``；``mods/aoe2/rules.txt``；``hotkey_catalogs.py``；``test_world_formation.py``。

**改进：交火时保持排面**

- **问题**：阵型只在 ``go`` 时排槽。``offensive`` 一接敌就各自 ``AttackAction`` 贴脸，后排弓箭手走进近战，横排相对叠团几乎没有优势。``keep_pace`` 只写了 ``_formation_speed_cap``，走动读的 ``actual_speed`` 没套上限，快的骑兵仍会先到。
- **改进**：编队 ``attack`` 或点到敌人时，按威胁朝向把近战排在前面、远程/攻城在后（``apply_combat_formation``）。够得着就地开火，不够走自己的槽，不再挤向同一个目标。追击模式（``chase``）仍贴脸。``actual_speed`` / ``current_speed`` 读取时套上齐步上限。
- **范围**：``world_formation.py``；``worldunit/world_movement.py``；``worldunit/world_attributes.py``；``combat/attack_action.py``；``worldorders/movement.py``；``test_formation_combat.py``；``test_world_formation.py``。

**改进：阵型挡路、点选集火与站岗**

- **问题**：排面没有碰撞墙，单位会穿过敌方横排打后排。点到具体敌人仍保持槽位，不会像右键那样挤上去集火。``guard`` 在阵型开启时既不主动开火，接敌时还会被 ``apply_combat_formation`` 往前压。
- **改进**：有阵型槽的敌人挡在走位线段上时，改打/走近挡路者（``formation_blocker``）。编队 ``go`` 到格子保持阵型；``go`` / ``attack`` 点到敌人则 ``break_formation_hold`` 集火。空闲 ``offensive`` 接敌仍保持排面。``guard`` 在 ``formations 1`` 时对齐站岗：射程内开火（``_near_enough_to_aim``）、绝不走近。
- **范围**：``world_formation.py``；``worldunit/world_movement.py``；``worldunit/world_ai_decision.py``；``worldorders/movement.py``；``test_world_formation.py``；``test_formation_combat.py``。

**改进：全选后切阵型按格就地列队**

- **问题**：Ctrl+S 全选后再选横排等阵型，``apply_idle_rearrange`` 用整军坐标中心当锚点，把散在各格的人收到同一格。
- **改进**：改阵型时按人所在格子分别排槽（``_units_grouped_by_place``）。一格里的人就地列队；别的格不受影响。正在 ``go`` 的单位按目的地分簇，不把去往不同格子的命令并成一队。
- **范围**：``world_formation.py``；``test_world_formation.py``。

**改进：class formation 可写攻防与移速（绝对值或百分比）**

- **问题**：阵型只有落点，没有近战/远程攻防与移速取舍。``mdg 2`` / ``speed -1.5`` 是绝对值，步兵和骑兵加到同一点数。
- **改进**：``class formation`` 可写 ``mdg`` / ``rdg`` / ``mdf`` / ``rdf`` 与 ``mdg_vs`` / ``rdg_vs`` / ``mdf_vs`` / ``rdf_vs``，以及 ``speed``（可负）。绝对值如 ``mdg 2``、``speed -1.5``，或百分比如 ``mdg 20%``、``speed -30%``（按该单位自己的对应属性）。仅在保持槽位时加算（``speed`` 加在齐步 ``keep_pace`` 之后，再进 ``actual_speed``）；``break_formation_hold`` 或集火后失效。默认 0。
- **范围**：``world_formation.py``；``combat/damage_calculation.py``；``worldunit/world_attributes.py``；``test_world_formation.py``。

**改进：属性界面可查看阵型与效果**

- **问题**：Alt+V 属性界面看不到当前阵型、可用阵型，也看不到 ``class formation`` 的形状与攻防/移速效果。
- **改进**：能列队的单位显示当前阵型、可左右浏览的可用阵型（回车进详情）以及该单位的阵型排面。详情列出形状、间距、齐步，以及 ``mdg`` / ``speed`` 等绝对值或百分比效果。
- **范围**：``formation_detail.py``；``AVAILABLE_FORMATIONS``；``class formation``；``test_formation_attributes_ui.py``。

**改进：文明时代生命加成同时提高当前生命**

- **问题**：法兰克封建 ``on_phase feudal_age hp_max 20% cavalry`` 只抬上限。满血斥候 45/45 升封建后变成 45/54；新训的骑兵也是半格血。
- **改进**：单位生命文明加成改用 ``hp 20% cavalry``（与血统 ``effect bonus hp 20``、长城 ``hp 30%`` 相同）：上限与当前生命加同一差值。满血斥候 45/45 → 54/54。同样修正蒙古斥候、维京步兵、越南弓兵、葡萄牙船只、日本渔船。
- **范围**：``mods/aoe2/rules.txt``；``test_hp_max_bonus_current_hp.py``。

1.5.0.1
-------

**改进：触发器变量、if/else、循环与可重复触发**

- **问题**：战役触发器只能一次性开火；``if`` / ``do`` 不够写计数、分支波次。没有第二种语言时作者只能拆很多条 trigger。
- **改进**：整数变量 ``set_var`` / ``add_var`` / ``var``（玩家）与 ``set_global`` / ``add_global`` / ``global``（世界）。``or``、``true``、``false``；``repeat N``、``while``（``trigger_loop_limit``，默认 32）。``trigger … repeat`` 上升沿可重复；``repeat 30`` 为冷却秒。规则关键字 ``on_death_add_var`` 等与技能 ``effect add_var`` 可改同一套变量。
- **范围**：``trigger_script.py``；``worldplayerbase/triggers.py``；``world/world_map.py``；``worldskill.py``；``definitions.py``；``test_trigger_script.py``。

**改进：默认热键方案改为经典**

- **问题**：选项「切换热键方案」默认勾在分层热键，老玩家更习惯经典单文件。
- **改进**：``layered_hotkeys`` 默认改为 ``0``（经典）；未单独配置的 mod 也默认经典。仍可在选项里切回分层（``1``）。
- **范围**：``config.py``；``hotkey_editor.py``；``user/SoundRTS.ini``。

1.5
---

**问题：野兽袭击警报与决定版不一致**

- **问题**：``attack_warning_wild_animal`` 写在鹿 / 羊 / 野猪自己的 ``alert`` 上。引擎只在**你的单位**受伤时播受害者的 ``alert``，所以野猪咬村民时响的是 ``attack_warning_general``。
- **改进**：受害者 style 写 ``alert_<攻击者类型>``，并沿攻击者 ``is_a`` 向上找（先具体后祖先）。帝国 2：``def animal``，野猪 / 鹿 / 羊 ``is_a animal``，农民 ``alert_animal attack_warning_wild_animal``；也可写 ``alert_boar`` / ``alert_wolf``。文明村民 ``is_a peasant`` 会继承。建筑仍用 ``alert``（``attack_warning_base``）。全图仍 10 秒冷却。
- **范围**：``clientgameentity/combat.py``；``mods/aoe2/ui/style.txt``；``test_wild_attack_alert.py``。

**改进：信号弹快捷键、语音与规则驱动名称/音效**

- **问题**：帝国 2 覆盖热键后 ``CTRL+SHIFT+N`` 无效，方案里没有 ``flare``；只有 ``parameters.signal_flare`` 立体声，听不清格子；名称和音效写死，别的模组不能关或换。
- **改进**：``rules.txt`` ``def parameters`` 写 ``signal_flare 1`` 才启用。style ``parameters.signal_flare`` 是音效，``signal_flare_title`` 是名称（缺省 TTS ``SIGNAL_FLARE`` / 5842）。盟友听到「信号弹 在 <格子>」（别人打的先报名）。帝国 2 分层 / 经典 / RPG 绑定 ``CTRL SHIFT n: flare``；地图浏览仍可用 ``N``。热键方案仅在启用时列出。
- **范围**：``flare_announce.py``；``hotkey_editor.py``；``hotkey_catalogs.py``；``mods/aoe2/rules.txt``；``mods/aoe2/ui/style.txt``；``mods/aoe2/ui/*_bindings.txt``；``test_flare_announce.py``；``test_changelog_15.py``。

**问题：没有背包的单位仍会报背包为空 / 装备栏为空**

- **问题**：未写 ``inventory_capacity`` 的单位没有背包和装备栏。分层 ``F3`` 或经典 ``Shift+V`` 仍会播「背包为空」等提示。
- **改进**：``inventory_capacity`` 为 0（默认、未写）时只短鸣，不打开界面、不报空背包/空装备栏。有容量但格子空时仍报 ``EMPTY_BACKPACK`` / 装备栏为空。
- **范围**：``attributes/inventory_screen.py`` ``unit_has_inventory``；``equipment_screen.py``；``game_gear_hud.py``；``test_inventory_backpack.py``。

1.4.9.9
---------

**问题：升级时代听不到 age_advance**

- **问题**：帝国 2 把 ``age_advance.mp3`` 放在 ``ui/music/``。升级时代走 ``upgrade_complete`` 音效缓存，原先只收录 ``ui/`` 下的 ``.ogg``，并且不会从 ``ui/music/`` 取短音效，所以号角不响。
- **改进**：音效缓存收录 ``.ogg`` / ``.wav``（同 stem 优先 ogg），仍跳过 ``ui/music/``（循环 BGM，可用 mp3）。短音效放 ``ui/sounds/``。已将 ``age_advance`` / ``wolf`` 转为 ``.ogg``。城镇中心 ``upgrade_complete age_advance`` 不变。
- **范围**：``sound_cache.py``；``mods/aoe2/ui/sounds/age_advance.ogg``；``test_ui_sfx_stem.py``；``test_changelog_1499.py``。


1.4.9.8
---------

**新增：规则驱动的城镇钟**

- **问题**：帝国 2 城镇中心可以把周围村民赶进建筑、再放他们回去干活，引擎没有对应命令，``town_bell1`` / ``town_bell2`` 也没处可挂。
- **改进**：建筑写 ``town_bell 1`` 后菜单出现敲钟 / 回去干活。范围是欧氏距离米（``town_bell_range``，内部 PRECISION 毫米；``0`` = 全图），不是格子 BFS。默认召集陆地工人（排除船），可用 ``town_bell_units`` 过滤类型。第一次把范围内工人赶进最近能装下的可驻扎建筑并记住先前命令；已经在建筑里的村民也会被标记。第二次放出这些村民并恢复采集 / 建造（手动进驻的士兵不动）。手动把村民装进城镇中心后仍可敲钟；再点回去干活会把他们放出来。帝国 2 城镇中心默认 ``24`` 米（约两格）。音效 ``town_bell1`` / ``town_bell2``。
- **范围**：``world_town_bell.py``；``worldorders/immediate.py``；``definitions.py``；``worldunit/worldcreature.py``；``mods/aoe2/rules.txt``；``test_town_bell.py``。

**新增：别人被淘汰、外交、目标、信号弹、集结、人口满音效**

- **问题**：界面包里的 ``playerdefeated``、``diplomacy_change``、``objective_change``、``signal_flare``、``gather_point``、``population_limit`` 没有事件可挂；人口满一直走通用 ``error``。
- **改进**：别人认输或被灭播 ``parameters.player_defeated``（自己仍用 ``victory`` / ``defeat``）。结盟成立或退盟播 ``diplomacy_change``。战役目标增加、完成或放弃播 ``objective_change``。当前格 ``CTRL+SHIFT+N``（地图浏览里 ``N``）给盟友打信号弹。设集结点播 ``rallying_point``（帝国 2 为 ``gather_point``）。人口满播 ``population_limit``。各模组在 ``style`` 的 ``parameters`` 里自己挂文件，不和 res 基础包冲突。
- **范围**：``worldplayerbase``；``clientgame``；``mods/aoe2/ui/style.txt``；``test_changelog_1498.py``。


1.4.9.7
---------

**改进：飞行农民仍算电脑的陆地工人**

- **问题**：疯狂模组元素阵营的 ``fee`` 是飞行农民。电脑只把地面农民算进 ``_workers``，结果把规则里第一个地面农民 ``serf`` 当成主工人，``get`` 递归追 ``keep`` / ``castle``，日志出现 ``AI has trouble getting: 1 ['castle']``。
- **改进**：陆地经济工人包括地面和飞行农民，仍排除船。没有活着的农民时，优先选已有大厅能训练的那种工人。
- **范围**：``worldplayercomputer.py`` ``is_land_economy_worker`` / ``_primary_worker_type_name``；``test_crazymod_pra1_ai.py``。

**改进：电脑造好当前训练建筑后仍会出兵**

- **问题**：土塔造好后，电脑为后面剧本里的 ``tour_du_feu`` 一直卡住 ``get elemental_de_terre``，塔空闲、资源堆着也不训练。
- **改进**：只有当前 ``get`` 行还缺生产建筑时才一律存金木（帝国时代同行攻城器）。后面行的建筑只在这一训会把金木花到造不起时才暂缓。
- **范围**：``worldplayercomputer.py`` ``_current_get_line_has_unpaid_production_building`` / ``_defer_plan_get_token``；``test_crazymod_pra1_ai.py``。

**改进：穿墙传送不再因已在目标格的友军崩溃**

- **问题**：暗黑 ``a_passe_muraille``（``effect teleportation``）会对范围内友军 ``move_to(目标格, None, None)``。已在目标格的单位走冲锋距离计算时变成 ``None - int``，整段技能失败。
- **改进**：同格且坐标为 ``None`` 时跳过冲锋距离；传送跳过已经在目标格的单位。
- **范围**：``worldunit/worldcreature.py`` ``move_to``；``worldskill.py`` ``_execute_teleportation``；``test_teleport_skill.py``。

**改进：单机被击败后不再误报房主警告**

- **问题**：单机被击败后本地玩家会从 ``world.players`` 里摘掉（或 ``client.player`` 被清空）。界面再查 ``is_admin`` 会踩空，打出 ``couldn't be sure if this client is the admin of the game``。
- **改进**：玩家已不在列表或客户端已清空时按房主处理，不再警告。
- **范围**：``clientgame/game_interface_base.py`` ``is_admin``；``test_is_admin_after_defeat.py``。

**新增：帝国2僧侣转化按间隔掷骰（规则驱动）**

- **问题**：转化读条结束必定成功，没有决定版那种热身后每拍可能失败、直到上限才保证转成。
- **改进**：技能写 ``conversion_interval`` 后按间隔掷 ``conversion_chance``；未到 ``conversion_max_intervals`` 可失败并继续（``conversion_miss`` 音效）。上限默认必成；``conversion_fail_at_max 1`` 时上限也可整段失败（``conversion_fail``）。目标可覆盖间隔、概率、抗性；信念与条顿组队加间隔。未写 ``conversion_interval`` 的模组仍是读完必成。
- **范围**：``world_conversion.py`` ``conversion_roll_params`` / ``conversion_roll_after_interval``；``worldorders/skills.py``；``mods/aoe2/rules.txt``；``test_conversion_interval_roll.py``。

**改进：多阵营模组的电脑不再去造别族大厅**

- **问题**：疯狂模组虫族工人 ``ouvriere_marcheuse`` 没有 ``can_build``（建筑靠孵化室技能）。电脑把全模组农民的建造列表拼在一起，去造技术族 ``elevage`` / ``mairie``，日志出现 ``AI has trouble getting: 1 ['point_de_depart', 'townhall', 'travailleur']``。
- **改进**：场上有本族工人时只认他们的 ``can_build``（空也保持空）。工人死光时只认阵营表里的 ``peasant``，不再扫全种族。
- **范围**：``worldplayercomputer.py`` ``_worker_buildable_type_names`` / ``_faction_peasant_type_name``；``test_crazymod_pra1_ai.py``。


1.4.9.6
---------

**新增：电脑剧本可换自适应大脑**

- **问题**：电脑只会按 ``ai.txt`` 从上到下念 ``get``，看见对方出骑士也不会先造克制兵；作者无法按侦察结果跳转剧本。
- **改进**：``brain plan|adaptive``。``adaptive`` 仍完成当前 ``get`` 行的全部目标，但按侦察到的敌人把克制更好的兵种提前训练。新增 ``if_enemy`` / ``if_not_enemy`` / ``if_attacked`` 条件跳转。原版专家、噩梦默认 ``brain adaptive``。初级到高级仍是 ``plan``。
- **范围**：``soundrts/ai_brain.py``；``worldplayercomputer.py`` ``_follow_plan``；``res/ai.txt``；``mod/aimaking.rst``。

**新增：自适应大脑会补训克制兵；专家默认开启**

- **问题**：``adaptive`` 只能重排剧本里已写的兵种。帝国时代专家封建行只有民兵和弓箭手，看见骑兵也不会补枪兵；多数模组的专家档没有写 ``brain adaptive``。
- **改进**：当前 ``get`` 行已经在造兵时，从已有兵营/靶场的 ``can_train`` 里最多补 1 个克制兵种（纯农民开局行不补）。专家、噩梦在 ``set_ai`` 时默认 ``adaptive``，剧本仍可 ``brain plan`` 关掉。原版 ``res/ai.txt`` 专家/噩梦在第一波后用 ``if_attacked`` / ``if_enemy dragon|flyingmachine|knight`` 跳转。
- **范围**：``soundrts/ai_brain.py`` ``inject_counter_pairs``；``worldplayercomputer.py`` ``set_ai`` / ``_follow_plan``；``res/ai.txt``；``mod/aimaking.rst``。

**新增：自适应大脑按效用选用手**

- **问题**：专家即使开了 ``adaptive``，每拍仍同时念剧本、推进攻、点时代；家里被打时仍可能按 ``constant_attacks`` 往外冲，缺农民时仍先造兵。
- **改进**：``adaptive`` / ``utility`` 每拍给回防、进时代、补农、造兵、进攻打分，只动该用的那只手（采集逻辑不动）。被打或出生点有敌人则回防，存粮进时代则龟着点时代，农民太少则先补农。``brain plan`` 仍是旧的全开。
- **范围**：``soundrts/ai_brain.py`` ``choose_utility_goal``；``worldplayercomputer.py`` ``_play_body``；``mod/aimaking.rst``。

**新增：电脑只在第二路也够兵力时才分兵**

- **问题**：进攻把全部空闲兵一次打向排序后的第一格就返回，第二处威胁没人理；若硬拆成两路又容易两边都不够 ``attack_ratio``。
- **改进**：``assign_attack_groups``：每一路的威胁值必须严格大于敌方威胁 × ``attack_ratio`` 才开线；剩下来不够打第二路的兵并回第一路。最多两路。同一单位不会派去两处。
- **范围**：``soundrts/ai_brain.py`` ``assign_attack_groups``；``worldplayercomputer.py`` ``_eventually_attack``；``test_ai_attack_split.py``。

**新增：电脑用手选树决定这一拍干什么**

- **问题**：效用分只是五个数字取最大，回防和开局补农的优先级不好读、也不好往下加「先侦察再出兵」这类顺序。
- **改进**：``tick_behavior_tree`` 是固定选择器：被打或家门口有敌人 → 回防；农民不足 6 → 补农；存粮进时代 → 进时代；农民未达标 → 补农；``constant_attacks`` 且看见敌人 → 进攻；否则造兵。``brain tree`` 与 ``adaptive`` 共用这棵树。采集逻辑仍不动。
- **范围**：``soundrts/ai_brain.py`` ``BEHAVIOR_TREE``；``worldplayercomputer.py`` ``brain``；``mod/aimaking.rst``。

**新增：进攻时先留家里驻军**

- **问题**：树选进攻后，空闲兵先打威胁最高的敌人格；家里威胁为 0 排到最后，剩兵并进出征，基地被掏空。回防要等家里已经挨打才触发。
- **改进**：``peel_home_guard`` 在有主城时先剥一队守家，威胁值必须大于家里敌方威胁 × ``attack_ratio``（家里安静时留 1 个有威胁的兵当哨）。守不住则全员回家、不出征。有守军时最多再开 1 路出征（家里 + 出征 = 两路），出征剩兵并回出征队、不抽守军。
- **范围**：``soundrts/ai_brain.py`` ``peel_home_guard`` / ``assign_attack_groups_with_home``；``worldplayercomputer.py`` ``_home_base_places`` / ``_eventually_attack``；``test_ai_attack_split.py``。

**改进：守家哨兵下一拍不再被新兵顶进出征**

- **问题**：驻军每拍按空闲兵 id 重剥。刚造出来、id 更小的兵会当新哨，已经站在主城的人被编进出征，家里空到新兵走回去。
- **改进**：``_sticky_guard_order`` 先留已经在家或正在回家的人，再留上一拍 ``_home_guard_ids``，最后才轮到其余空闲兵。家里够守之后，多出来的驻军仍可出门。
- **范围**：``soundrts/ai_brain.py`` ``_sticky_guard_order`` / ``peel_home_guard``；``worldplayercomputer.py`` ``_home_guard_ids``；``test_ai_attack_split.py``。

**新增：自适应大脑先侦察再出兵**

- **问题**：树会在没看见敌方战斗单位时就念军事 ``get``。克制补训和 ``if_enemy`` 要先侦察；斥候每拍都会派，但造兵不等它。
- **改进**：农民满 6 之后，若还没见过敌方战斗单位，选择器走 ``scout``：继续补农和派斥候，不念剧本 ``get``、不往外打。看见敌人，或等满 ``SCOUT_THEN_PRODUCE_MS``（60 秒）后，再回到补农 / 进攻 / 造兵。回防、开局补农、进时代仍优先。
- **范围**：``soundrts/ai_brain.py`` ``_tree_scout`` / ``SCOUT_THEN_PRODUCE_MS``；``worldplayercomputer.py`` ``_scout_sequence_started`` / ``_play_body``；``mod/aimaking.rst``。

**新增：帝国2专家/噩梦剧本按侦察跳转**

- **问题**：引擎已有 ``if_enemy`` / ``if_attacked``，原版 ``res/ai.txt`` 专家/噩梦会跳；``mods/aoe2/ai.txt`` 仍是一条时代线，看见骑兵或弓也不会改封建造兵。
- **改进**：各文明专家、噩梦在第一波封建 ``attack`` 之后：``if_attacked`` 去造警戒塔和枪兵；``if_enemy cavalry`` 去造枪兵；``if_enemy archer_unit`` 去造矛兵。然后回到城堡时代那一行。初级到高级仍是直线剧本。
- **范围**：``mods/aoe2/ai.txt``；``mod/aimaking.rst``。

1.4.9.5
---------

**改进：自动探索不再是强制命令**

- **问题**：探索标成强制队首后，普通移动/攻击往往只能排队、到不了队首；和「空闲再接着探」的设计打架。
- **改进**：``AutoExploreOrder`` 改为非强制，其它命令立刻接手。开关 ``auto_explore`` 仍保持；空闲后 ``decide()`` 再下一道探索。电脑 AI 的先 stop 再征用逻辑保留。
- **范围**：``worldorders/computer.py``；命令队列注释。

**改进：回车普通探索，Ctrl+回车强制探索**

- **问题**：探索一律非强制后，无法再让斥候「先探完再说」。
- **改进**：在「启用自动探索」上回车为普通探索（可被立刻顶掉，空闲再探）；Ctrl+回车为强制探索（普通命令排在后面，直到停止、禁用或另一强制命令）。空闲后再下达时沿用该模式（``auto_explore_imperative``）。
- **范围**：``enable_auto_explore`` / ``disable_auto_explore``；``decide()`` 再下达；命令队列。

**修复：aoe2 自动探索对齐决定版侦察单位**

- **问题**：鹰斥候线没有 Auto Scout；蒙古突骑误开了自动探索。
- **改进**：``eagle_scout`` 线（含阿兹特克开局鹰）``can_auto_explore 1``；``mangudai`` ``can_auto_explore 0``。斥候骑兵线保持开启。模组无骆驼斥候单位，骆驼兵不开。
- **范围**：``mods/aoe2/rules.txt``。

**修复：aoe2 法兰克/不列颠把靶场升级误写在马厩**

- **问题**：弩手、劲弩手、精锐掷矛手（以及误带的重型骑兵射手）出现在马厩 ``can_research``，靶场列表被清空。
- **改进**：改回靶场；马厩只保留畜牧业与骑兵线。法兰克/不列颠仍无扳指、无重型骑射（对齐决定版）。
- **范围**：``mods/aoe2/rules.txt`` 法兰克、不列颠靶场与马厩。


1.4.9.4
---------

**修复：选项里改默认速度，开局仍用启动时的旧值**

- **问题**：``Game.run(speed=config.speed)`` 在导入时就把速度写死。选项里从自定义 6 改成 1 会写入 ``SoundRTS.ini``，单人/战役 ``run()`` 仍用进程启动时的 6。
- **改进**：开局再读 ``current_game_speed()``。
- **范围**：``game.py`` ``run``；``game_interface_base.py`` ``GameInterface``。

**修复：开局后再点加入只会蜂鸣**

- **问题**：点进等待房间的动作菜单后不选，等到房主开局再点「加入」，客户端仍按进入时的快照发 ``register``。服务器因 ``can_register()`` 失败只回 ``register_error``，客户端只蜂鸣。
- **改进**：该局已经 ``started`` 时，服务器改发 ``game_already_started``，客户端播报「游戏已开始，无法加入」。旁观不受影响。
- **范围**：``serverclient.py`` ``cmd_register``；``clientservermenu.py`` ``srv_game_already_started``；``GAME_ALREADY_STARTED``（5834）。

**修复：房间列表里大厅刷新会报警 maps / invitations**

- **问题**：人在房间列表（或动作子菜单）时，房主开局仍按大厅协议发 ``maps``、``invitations``、``update_menu``。房间列表不是 ``ServerMenu``，前两条会 WARNING；``update_menu`` 还按旧快照重画，已开打的房间仍显示「加入」。
- **改进**：嵌套菜单忽略 ``maps`` / ``invitations``；房间列表收到 ``update_menu`` 时重新 ``list_rooms``。
- **范围**：``clientservermenu.py`` ``_ServerMenu`` ``srv_maps`` / ``srv_invitations``；``RoomListMenu.srv_update_menu``。

**新增：选项菜单设置默认游戏速度**

- **问题**：单人/战役开局用 ``SoundRTS.ini`` 的 ``speed``，但选项里改不了，只能保持 1。
- **改进**：选项 → **默认游戏速度**：1、1.5、2、2.5、3、3.5、4，最下方「自定义」可输入 0.1–10。写入 ``speed``，单人/战役开局使用。联机建房仍在创建时选速度。
- **范围**：``config.py`` ``game_speed_type``；``clientmain.py`` ``default_game_speed_menu``；``DEFAULT_GAME_SPEED``（5835–5837）。

**新增：选项菜单开关无障碍语音与图像显示**

- **问题**：无障碍语音只在游戏菜单 / 菜单 F4，图像显示只靠 Ctrl+F2，主菜单选项里没有。
- **改进**：选项里增加「无障碍语音」「图像显示」，回车切换，状态与原来相同（``speech_enabled``、``display_enabled``）。Ctrl+F2 与菜单 F4 仍可用。
- **范围**：``clientmain.py`` ``options_menu``；``DISPLAY_TOGGLE``（5838）。


1.4.9.3
---------

**修复：联机旁观占用实体 id 导致指令打偏**

- **问题**：创建旁观玩家时会消耗 ``world.get_next_id()``，之后训练/建造的单位在旁观世界里 id 比实况多 1。人类指令按 id 选单位，重放历史 ``all_orders`` 会点到错误目标；``active_objects`` 按 id 排序时也可能分叉。
- **改进**：创建旁观者后把数字 id 还给后续实体，旁观者改用稳定标记 ``pure_spectator``。仍不消耗 ``world.random``、不占玩家槽。
- **范围**：``game.py`` ``_create_spectator_player``；无头测试 ``test_multiplayer_spectate.py``。

**修复：旁观反复播报「您正在旁观」，随后整场无语音**

- **问题**：追帧积压在阈值附近抖动时会反复播 ``YOU_ARE_SPECTATING``；曾改成队列降到 1 才恢复音量，实况旁观队列常停在 2–3 条，语音和主音量整场关死（方向键/Tab/F10 听起来没反应，退回大厅才恢复）。
- **改进**：追上实时进度（积压不超过追帧阈值）后只播一次并恢复音量；大厅迟到的 ``spectate_success`` 静默忽略。对局里的 ``spectator_joined`` / ``spectator_left`` 改为播报，不再打 WARNING。
- **范围**：``game_interface_base.py``、``worldclient.py``。

**修复：刚进旁观方向键动不了、镜头不在格子上**

- **问题**：纯旁观者没有单位，开局 ``interface.place`` 一直是空的，方向键不生效，只能 PageUp / PageDown 才落到格子。
- **改进**：旁观开局把镜头放到一名真实玩家的出生格。
- **范围**：``game_navigation._initial_observer_place``。

**改进：大厅「房间列表」+ 可选密码（加入和旁观都要）**

- **问题**：公开/私人两套入口不好懂；旁观又是另一个菜单。所谓公开房曾经靠自动邀请，私人房只靠邀请。
- **改进**：建房不再分公开/私人，建完可选「不设密码」或「设置密码」。大厅只保留「房间列表」：等待中的房间可加入或旁观（旁观也等房主开局），已开打的可旁观，点进去再选。设了密码的房间仍出现在列表里（播报「需要密码」），加入和旁观都要输入密码；房主邀请过的人加入时不用再输。邀请仍可用来拉指定玩家。
- **范围**：``serverroom.py``、``serverclient.py``、``clientservermenu.py``、``room_password.py``；无头测试 ``test_open_rooms_lobby.py``。

**修复：旁观等待开局没有退出项，Esc 无效**

- **问题**：等待房主开局的旁观界面没有套上 ``make_menu()``，选项是空的；Esc 只确认最后一项，因此既没有退出，Esc 也不走。
- **改进**：进入等待界面时立刻套上「退出 / 离开此游戏」，Esc 与客队等待菜单一样会选中并确认该项。
- **范围**：``clientservermenu.py`` ``WaitingToSpectateMenu``。

**修复：「您正在旁观」被格子播报打断**

- **问题**：追上进度后用 ``voice.info()`` 排队播 ``YOU_ARE_SPECTATING``，下一句格子/操作 ``voice.item()`` 会立刻抢播，听不全「您正在旁观」。
- **改进**：改用 ``voice.alert()``（播完才继续），整场仍只说一次。
- **范围**：``game_interface_base.py`` ``_update_catch_up_audio``。


1.4.9.2
---------

**改进：规则驱动弹跳（星际飞龙飞镰虫）**

- **问题**：引擎只有圆形溅射和沿线穿透，没有「命中后再跳到附近敌军、伤害递减」的关键字，星际飞龙只能单体输出。
- **改进**：新增 ``rdg_bounce`` / ``mdg_bounce``（额外跃次数）、``*_bounce_range``（跃距；0 用攻击射程）、``*_bounce_decay``（每跃保留百分比；0 默认 33，即 9→3→1）。主目标命中后才弹跳，不伤友军，同一链不打同一单位两次，目标过滤跟 ``rdg_targets``。
- **范围**：``combat/bounce.py``、战斗结算；星际模组飞龙 ``rdg_bounce 2``、跃距 3、衰减 33。

**改进：星际补潜伏者与巨像直线穿透**

- **问题**：帝国 2 弩炮式沿线穿透已有关键字，但星际模组没有潜伏者（脊刺）和巨像（热能射线）。
- **改进**：虫族潜伏者巢穴 + 潜伏者 / 潜地潜伏者（``rdg_pierce_line``，半宽 0.5）；神族机械台 / 机械支援站 + 巨像（半宽 0.6）。刺蛇可变形，幼虫可升级；专家 / 噩梦 AI 会造。
- **范围**：``mods/starcraft/rules.txt``、UI、AI。

**改进：帝国 2 弩炮沿线额外命中 50%**

- **问题**：穿透额外命中与主目标同额，和原版「瞄准单位满伤、其余单位护甲后再打一半（射偏箭）」不符。
- **改进**：``rdg_pierce_decay`` / ``mdg_pierce_decay`` 为额外命中在护甲之后保留的百分比；0 = 100%。弩炮 / 重型弩炮写 50。潜伏者 / 巨像不写，沿线仍满伤。
- **范围**：``combat/pierce_line.py``、``receive_hit`` 的 ``hit_scale``；``mods/aoe2/rules.txt``。

**改进：属性界面显示沿线穿透、弹跳、草场参数**

- **问题**：沿线穿透、弹跳和帝国 2 草场刷羊只在规则里生效，玩家打开属性界面看不到。
- **改进**：有对应规则时列出参数（没有则不显示空项）：

  - 穿透：``rdg_pierce_line`` / ``mdg_pierce_line``、``*_pierce_width``、``*_pierce_max``、``*_pierce_decay``（0 显示 100%）
  - 弹跳：``rdg_bounce`` / ``mdg_bounce``、``*_bounce_range``、``*_bounce_decay``（0 显示 33%）
  - 草场 / 刷单位：``spawns_unit``、``larva_spawn_time``、``larva_cap``、``spawn_player_cap``、``spawn_immediate``；可存放 ``storable_resource_types``；羊 ``claimable``；牧民 ``can_herd``

- **范围**：属性界面、``msgparts`` 5800–5821。

**改进：线升级同时改写训练队列（对齐帝国 2 DE）**

- **问题**：研究中型投石车只变形场上轻型；攻城器厂队列里还在造的轻型出营后仍是轻型。
- **改进**：研究完成时把同线 ``train`` 队列改成新形态；出营时再按已解锁最高阶解析。已付费用与剩余时间不变。
- **范围**：``apply_unit_line_upgrade``、``TrainOrder.complete``。

**修复：阿兹特克鹰斥候研究鹰勇士后不变形**

- **问题**：兵营剑士线写了 ``can_upgrade_to man_at_arms``，鹰斥候的 ``can_upgrade_to`` 是空的。研究鹰勇士只解锁科技，场上 ``aztec_eagle_scout`` 不变成鹰勇士。
- **改进**：``eagle_scout`` → ``eagle_warrior`` → ``elite_eagle_warrior``；美洲豹武士 → 精锐。阿兹特克黑暗时代鹰 ``is_a eagle_scout``，会继承这条链。
- **范围**：``mods/aoe2/rules.txt``。


1.4.9.1
---------

**修复：疯狂模组 pra1 电脑大厅开局卡住**

- **问题**：``get chatelet 10 serf`` 这类大厅开局一直占着当前行：已有大厅仍被当成「留给兵营的士兵」，工人造大厅也被当成已有兵营，电脑只打 ``vermine_nm_loop`` 之类标签、什么都不造。
- **改进**：已有建筑的 ``get`` 行会走完；工人造的大厅不算兵营；兵营冻结不再套到建筑上。树桩召唤（``can_use_skill`` 招 ``termitiere``）算制造者。
- **范围**：电脑计划解析、制造者查找；疯狂模组虫族 AI 去掉多余 ``get larve``（幼虫由孵化场刷）。

**修复：无目标技能（幼虫）点了没效果**

- **问题**：``effect_target`` 为空时 ``UseOrder`` 不设目标，疯狂模组 ``a_larve`` 等技能空转。
- **改进**：无目标 / ``self`` 都作用在施法单位上。
- **范围**：``worldorders/skills.py``。

**改进：疯狂模组远程单位补弹道速度**

- **问题**：远射程单位/建筑没有 ``rdg_projectile_speed``，弹立刻命中。
- **改进**：按射程补 ``rdg_projectile`` / ``rdg_projectile_speed``。
- **范围**：``mods/crazyMod9beta10/rules.txt``。

**改进：星际争霸 AI 改用本模组单位名**

- **问题**：``ai.txt`` 仍写基础包 ``peasant`` / ``footman`` / ``townhall``，电脑造不出来。
- **改进**：人族/神族/异虫脚本改用 SCV、探针、工蜂、机枪兵等本模组名；附加建筑 ``addon_grants_train`` 算制造者，``get tank`` 会先造工厂。
- **范围**：``mods/starcraft/ai.txt``、制造者查找。

**改进：星际地图改为矿物/瓦斯，起始农民能建出来**

- **问题**：地图仍写 ``goldmines`` / ``woods``；起始 ``peasant`` 在本模组没有定义，报 ``couldn't create an initial unit``。
- **改进**：联机图改 ``mineral_field`` / ``geyser``；阵营表把地图上的 ``peasant`` 映射成 SCV / 探针 / 工蜂（即使当前规则里没有 peasant 类）。
- **范围**：星际联机地图、``equivalent_type``、开局解析。

**改进：星际训练/研究/采集对齐星际 2 快速**

- **问题**：训练、升级、科技时间和采集量仍偏星际 1。
- **改进**：时间与采集对齐 SC2 Faster（矿物 5、瓦斯 4/枯竭 2、气矿储量 2250）；远程单位补 ``rdg_projectile_speed``。
- **范围**：``mods/starcraft/rules.txt``。

**修复：基础包 jl1 初级电脑金木来回抽调**

- **问题**：封建要金又要木时，每回合把同一批农民从金矿抽到木头再抽回来，采集走不完，初级电脑一直发呆。
- **改进**：某资源还缺且未超上限时，不再把正在采它的农民抢走。
- **范围**：电脑 ``_send_workers_toward_resources``。

**修复：封建 ``time_cost -5`` 训练进度跳过 2、8**

- **问题**：时代 ``time_cost -5`` 既写进玩家加成又进 ``_phase_bonus_pool``，步兵 12 秒被减两次变成 2 秒；300ms 心跳下进度条变成 ``0 1 3 4 5 6 7 9 10``。
- **改进**：池子只留战斗属性；训练时长快照后补齐跳过的 ``completeness`` 0–10。
- **范围**：时代池、``ProductionOrder`` 进度。

**修复：首次解锁成就同时报「重复完成」**

- **问题**：先 ``evaluate_new_unlocks`` 写入 ``once_keys``，紧接着 ``evaluate_repeat_completions`` 把刚解锁的当成重复。
- **改进**：先结算重复，再结算新解锁。上等兵卡牌栏仍为 0（中尉才 1 格），这是设计不是这次的 bug。
- **范围**：``process_game_end_achievements``。

**修复：控制台地形调色板涂格子**

- **问题**：森林缺 ``is_dynamic 1``，画上去锁成固定地貌，砍树不会变回平原。金矿笔刷一格矿占住格子后木头放不进去。先画湖再画森林时还按水面找空位，树刷不出来。
- **改进**：森林改为动态地貌；调色板先改水陆再放资源；矿和树都按无碰撞排布。
- **范围**：``editor_palette.txt`` 应用、``ensure_resources``；基础包 / 帝国2 / 星际 / 疯狂模组的 ``forest``。


1.4.9.0
---------

**改进：溅射 ``*_vs`` 按被命中单位结算**

- **问题**：``mdg_splash_vs`` / ``mdg_splash_decay_min_vs`` 看瞄准目标，用来改整池大小和衰减；瞄弓箭手时旁边骑士也会分到弓箭手加成。
- **改进**：基础 ``mdg_splash`` / ``rdg_splash`` 仍随机分摊；``*_splash_vs`` 与 ``*_splash_decay_min_vs`` 按**被溅到的单位**加减。冲锋溅射同样。
- **范围**：``combat/splash.py``、冲锋溅射。

**平衡：投石车系恢复决定版伤害**

- **问题**：1.4.8.7 按「无友伤 + 每人满额溅射」砍了约 25%；实际溅射是一池分摊，再削基础等于削两次。
- **改进**：轻型 / 中型 / 重型改回 40 / 50 / 75，``mdg_splash`` 与主伤害相同。
- **范围**：``mods/aoe2/rules.txt`` 投石车线。

**平衡：帝国2溅射池与主伤害对齐**

- **问题**：投石车已改成 ``mdg_splash`` = 主伤害；手推炮、炮舰、罗马炮舰、龟船、战狼号、象兵/冲车践踏、炮塔仍把溅射写成 ``1``（当开关），溅射池几乎空。
- **改进**：溅射池改成与主 ``mdg`` / ``rdg`` 相同；后勤学践踏 9/12；炮塔补 120 溅射与 0.5 半径。爆破兵/爆破船本来就对。
- **范围**：``mods/aoe2/rules.txt``。


1.4.8.9
--------

**修复：电脑征用渔船修陆地工地崩溃（``KeyError: deep_fish()``）**

- **问题**：遗忘工地征用 ``Worker`` 时会抽到正在采 ``deep_fish`` 的渔船；``_gathered_deposits`` 只统计陆地农民，减计数时崩溃。
- **改进**：陆地脚手架不再抽水面工人；采集计数仅在命令真正下达后、且目标已登记时才减 1。
- **范围**：电脑 ``order()`` 征用修理。

**修复：弩炮穿透规则加载时被丢掉**

- **问题**：``rdg_pierce_line`` / ``rdg_pierce_width`` 已写进规则与解析表，但 ``Soldier``/``Creature`` 没有同名类属性，加载警告并删除，穿透不生效。
- **改进**：在 ``Creature`` 上补齐穿透字段并拷到实例；规则能挂到弩炮 / 重型弩炮。
- **范围**：单位属性与 aoe2 弩炮。

**修复：采迷雾记忆中的岸边鱼时警告搬真实对象**

- **问题**：看不见水格时采集目标变成 ``shore_fish`` 记忆体，采空对副本 ``delete()``，刷 ``Will move the real object instead of its memorized version``。
- **改进**：``extract_resource`` 对记忆体改为扣真实矿床储量。
- **范围**：矿床采集（岸边鱼等）。

**修复：法师等单位命令菜单因 ``player`` 为 None 崩溃**

- **问题**：``EnableAutoExplore.is_allowed`` 直接读 ``unit.player.is_human``；迷雾记忆、尸体、无归属单位 ``player`` 为 ``None`` 时抛 ``AttributeError``，``_menu`` 整段循环中断，后面的命令一并丢失。
- **改进**：``player`` 为 ``None`` 时按非人类处理，不抛异常；禁用自动探索与电脑自动探索同样防护。
- **范围**：单位命令菜单。

**修复：法师等单位打开命令菜单时 EnableAutoExplore 崩溃（``player`` 为 None）**

- **问题**：``EnableAutoExplore.is_allowed`` 直接读 ``unit.player.is_human``；迷雾记忆、尸体、无归属单位 ``player`` 为 None 时抛 ``AttributeError``。``_menu`` 一次捕获整段循环，后面的命令一并丢失。
- **改进**：``player`` 为 None 或非人类时返回 False；禁用自动探索与电脑自动探索同样防护。
- **范围**：命令菜单（自动探索开关）。


1.4.8.8
--------

**调整：撤回「0 近战攻击可打负护甲」**

- **问题**：``mdg 0`` 仍能对负 ``mdf`` 发起近战，属性「攻击力 0」与实际行为不符，体感怪异。
- **改进**：恢复为 ``mdg == 0``（且非自爆）时不能发起近战；结算公式 ``max(1, 攻击−护甲)`` 不变，但不对 0 攻放开门控。aoe2 弓系不再补近战 ``mdg_range``。
- **范围**：攻击判定 / AI 攻击能力缓存 / aoe2 弓系。1.4.8.7 的弩炮穿透与投石车降伤保留。

**改进：属性「可使用的科技」按文明可研究过滤**

- **问题**：单位 ``can_use_tech`` 常写入效果目标用的外族特色科技，属性界面会读出火箭术等非本文明科技。
- **改进**：列表只显示本文明能研究的（含同盟 ``team_share_research``、已研究）；科技实际生效与同盟 ``_update_allied_upgrades`` 共享不受影响。基础包 / crazyMod 挂在通用锯木厂上的弓箭科技仍正常列出。
- **范围**：属性列表与左右导航索引。


1.4.8.7
--------

**改进：规则驱动的投射物沿线穿透（弩炮）**

- **问题**：帝国 2 弩炮应穿透射线上的单位；引擎此前只有溅射圆，没有线段穿透。
- **改进**：新增 ``rdg_pierce_line`` / ``mdg_pierce_line``、``*_pierce_width``、``*_pierce_max``。投射物沿瞄准线段对敌方额外结算（不含主目标；主目标未命中仍可穿透）。aoe2 弩炮 / 重型弩炮开启 ``rdg_pierce_line 1``。
- **范围**：战斗结算与 ``mods/aoe2`` 弩炮；溅射仍只伤敌方。

**平衡：投石车系降低伤害（不引入友军溅射）**

- **问题**：引擎溅射本就不伤友军；若按决定版保留高基础伤，投石车过强。
- **改进**：轻型 / 中型 / 重型投石车近战伤害约降 25%（40→30、50→38、75→56）。
- **范围**：``mods/aoe2/rules.txt`` 投石车线。

**改进：0 近战攻击可打负护甲目标（冲车）**

- **问题**：``mdg 0`` 在伤害门控处被拦下，无法对冲车 ``mdf -3`` 打出 ``max(1, 0−(−3))=3``。
- **改进**：有 ``mdg_range``（或自爆）时，按护甲后结算伤害 > 0 仍允许近战；无近战射程的单位（如僧侣）不误触发。弓 / 投矛 / 骑射补 ``mdg_range 1``。0 攻对 0 甲仍为保底 1（与帝国 2 一致）。
- **范围**：攻击判定 / 近战射程 / aoe2 弓系与冲车。


1.4.8.6
--------

**修复：aoe2 火枪兵（Hand Cannoneer）可在靶场训练**

- **问题**：火枪兵未正确出现在靶场生产列表；部分文明误写进 ``can_research``，且单位只要求帝王时代、未要求化学。
- **改进**：``hand_cannoneer`` 要求 ``imperial_age chemistry``；通用靶场与有该单位的文明壳写入 ``can_train``（拜占庭、日本、法兰克、条顿、葡萄牙、马里等）。不列颠、中国、蒙古、维京、越南、阿兹特克、凯尔特仍无火枪（对齐决定版科技树）。
- **范围**：``mods/aoe2/rules.txt`` 靶场与火枪兵定义。

**修复：村民属性「可建造」钻入建筑详情时按文明解析建筑壳**

- **问题**：建造菜单保留通用名（如 ``aoe_castle``）；钻进详情时只读通用壳，不列颠城堡预览只有巨型投石机，建成后才有长弓兵。
- **改进**：``_show_unit_detail`` 用 ``resolve_buildable_type`` 解析当前文明壳（``aoe_castle`` → ``briton_castle`` 等），详情中的可训练/可研究与实建一致。
- **范围**：属性界面从可建造/可训练等入口钻入的类型详情。

**修复：单位类型详情叠上时代/文明加成**

- **问题**：从可训练列表查看民兵、弓兵等类型时只显示 rules 底数，看不到马里穿甲、不列颠弓兵射程等 ``on_phase`` / 研究堆叠加成。
- **改进**：详情临时单位复用 ``Player._phase_bonus_pool``（与 ``Player.add`` 相同的 ``Phase.apply_pool_*``），预览数值与造出后一致。
- **范围**：属性类型详情（非科技/技能条目）。


1.4.8.5
--------

**改进：框选优先军事单位；贴图挤在一起时缩小并加点**

- **问题**：鼠标拖框会把工人、士兵和建筑一起选上，和帝国 2 决定版不同。``ui/map`` 贴图比碰撞圆大，同一格单位一多就会互相挡住。
- **改进**：框选按帝国 2：框里有军事单位（``class soldier``）就只留军事；没有军事、有工人（``class worker``，含渔船）就只留工人；否则才选建筑。单击仍点谁选谁。俯视图同一格单位变多时缩小贴图，并在精确坐标叠阵营色圆点。
- **范围**：Ctrl+F2 / F8 鼠标框选与俯视图绘制。键盘选人与 TTS 不变。

**改进：起步单位序列帧动画（可选 Spine）**

- **问题**：``ui/anims/`` 只有说明没有实际包，Ctrl+F2 俯视图一直落到静态 ``ui/map`` PNG；``go`` 命令也不会切到 ``walk`` 动画。
- **改进**：``python tools/gen_unit_anims.py`` 生成主包与 aoe2 常见单位的 4 向精灵表（idle/walk/attack/gather）。``go``/``use`` 走步态；``meta.json`` 支持 ``dirs: 4``；``backend: spine`` 无运行库时静默回退同目录精灵表。
- **范围**：``game_unit_anim.py``、``res/ui/anims/``、``mods/aoe2/ui/anims/``。TTS / 盲玩不变；无动画包时仍回退 map PNG / 色块。

**修复：农田自动补种后命令卡多出一个「开始自动耕种」**

- **问题**：农田已在自动耕种模式（含自动补种等待期间）时，命令卡同时出现「开始自动耕种」与「停止耕种」。
- **改进**：``current_production_mode`` 已是 ``auto`` 时不再显示「开始自动耕种/生产」，只保留「停止耕种」。手动模式同理。
- **范围**：``AutoCultivateOrder`` / ``StopCultivateOrder`` 及对应 ``auto_produce`` / ``manual_produce`` 菜单。

**修复：工人对农田右键默认命令应为 gather 而非 go**

- **问题**：选中工人对农田右键时，默认命令是 ``go`` 而不是 ``gather``。
- **改进**：``Worker.get_default_order`` 将可采集矿床/建筑（含 ``can_gather_building`` 的农田）判断提前于「活着的单位 → go``。
- **范围**：工人默认右键命令；资源采空或无权采集时仍为 ``go``。

**修复：aoe2 法兰克免费农田科技别名不满足父科技前置**

- **问题**：法兰克磨坊研究 ``frank_horse_collar``（``is_a horse_collar``，0 费）后，重犁/轮作仍提示需要 ``horse_collar`` / ``heavy_plow``。其他文明直接研究父科技名则正常。
- **改进**：``player.has()`` 对已研究科技检查 ``is_a`` / ``expanded_is_a``，别名满足父科技要求。农田科技免费（法兰克文明加成）不变。
- **范围**：科技前置判定（含文明科技别名）。


1.4.8.4
--------

**性能：Ctrl+F2 俯视图与世界模拟**

- **问题**：开着 Ctrl+F2、多电脑对战时，俯视图绘制和世界更新都跟不上实时。热路径反复走 EntityView 的 ``__getattr__``、每 tick 全量同步迷雾、对每个对象重复分类与贴图查找；单位 ``decide`` 与格子占用计算也过频。
- **改进**：俯视图用 world model 做种类与坐标（``stamp_map_view_cache``、``_map_kind``），``display_objects`` 图层分桶后绘制；资源不走单位动画与血条。迷雾跳过未变对象，缓存 ``is_memory``、贴图与标签；``memory_for_display`` 按 tick 缓存。世界侧：空闲单位推迟 ``decide``（``_next_decide_time``）；格子 ``used_square_space`` 缓存；无战斗状态廉价跳过。镜头格子裁剪（``visible_cell_range``）试过，物体循环更慢，未保留。
- **范围**：Ctrl+F2 俯视图、客户端迷雾、电脑玩家更新。TTS 与规则玩法不变。


1.4.8.3
--------

**aoe2：命令卡 / 地图图与决定版建筑风格套**

- **问题**：帝国时代2决定版模组没有自己的命令卡和俯视图 PNG，Ctrl+F2 会落到主包农民/步兵图。各文明共用 ``militia`` 等类型名；若按文明各做一套民兵图，也不符合决定版（决定版是区域建筑风格，不是每文明独立单位 ID）。
- **改进**：模组 PNG 后加载层覆盖主包同名文件。aoe2 自带 ``mods/aoe2/ui/icons``（命令卡/队列）与 ``ui/map``（俯视图）；起步几何图用 ``python tools/gen_aoe2_hud_icons.py``，自己换 PNG 不必跑脚本。``ui/architecture.txt`` 把文明分到 ``western_european`` / ``east_asian`` 等套；运行时先找 ``ui/map/<套名>/<类型>.png``。同套文明同图（英/法民兵一样）。中立矿与野兽只放顶层。``rim`` 等颜色只影响生成器。星际争霸模组类型名按种族分开（``marine`` / ``zergling`` / ``zealot``），一张 PNG 对应一个类型即可，不需要 architecture 子目录。
- **范围**：引擎 HUD/地图 PNG 加载；aoe2 贴图与 ``architecture.txt``。TTS / 盲玩不变。


1.4.8.2
--------

**aoe2：规则驱动的钓鱼（岸边鱼 / 深海鱼）**

- **问题**：决定版模组只有渔船建造的养鱼场，没有原版岸边鱼、深海鱼；渔船 ``can_gather`` 也不含天然鱼群。村民无法在岸边捞鱼。船坞与养鱼场卡在封建时代，黑暗时代无法像决定版那样开码头。
- **改进**：矿床 ``gather_from_shore 1`` 时，地面工人站在相邻陆格采集水路矿床（引擎通用，不写死类型名）。aoe2：``shore_fish``（200 食物，村民+渔船）、``deep_fish``（225 食物，仅渔船）。刺网与日本渔船加速覆盖三种鱼源。有水地图与随机湖/河会放置鱼群。船坞与养鱼场改为黑暗时代（运输船 / 战舰 / 贸易船仍封建）。电脑在有水地图上会先造码头，再训练渔船。
- **范围**：引擎采集/AI/随机地图；aoe2 规则与含水多人图。

**修复：采集/建造/修理/入库音在目标上播放，不跟工人**

- **问题**：采矿、砍树、岸边钓鱼、建造、修理的循环音绑在工人身上，立体声也在农民处。岸边捞鱼从陆地响；修建筑锤子声在农民身上而不是建筑上。
- **改进**：采集/建造/修理活动音仍可写在工人 style（``noise_when_exploiting_*`` / ``noise_when_building``，修理可另写 ``noise_when_repairing``），立体声坐标改到矿床或建筑。工地有农民施工时不再叠播工地自己的锤子声（无人自建仍在工地播）。入库音 ``store_resource1`` …可写在农民/渔船 **或** 仓库；两边都写时用工人那条，立体声仍从仓库播出。废弃 ``store_resource_0``。
- **范围**：所有模组的采集/建造/修理循环音与入库一击音。

**修复：只写 starting_squares 的地图出生点总是固定**

- **问题**：帝国时代2决定版模组多人图只列 ``starting_squares``，起始单位来自阵营规则。空槽丢掉格子后，阵营默认的城镇中心/农民总是按「第几个加入的玩家」落到列表里的固定格，``random_starts 1`` 也不洗牌。
- **改进**：每个出生槽记住自己的格子；默认随机开局在这些格子之间洗牌，再把阵营起始单位放到抽中的格。``random_starts 0`` 仍按列表顺序。
- **范围**：所有只写 ``starting_squares``、没有逐槽 ``starting_units`` 的地图（含 aoe2）。


1.4.8.1
--------

**改进：领羊距离对齐帝国 2 决定版（4 米 + 碰撞半径）**

- **问题**：羊 ``claim_range 12000``（整格 12 米）过远。决定版搜索半径约 4 格；本引擎 12 米一格只是盲人导航分区，连续坐标仍约 1 米一格。归属只比中心点，没有双方碰撞半径。
- **改进**：羊改为 ``claim_range 4000``（约 4 米）。领羊/抢羊按贴边：中心距 ≤ ``claim_range`` + 双方 ``radius``（会挡路时各 175 毫米）。
- **范围**：基础规则与 aoe2 羊；所有写了 ``claim_range`` 的 ``claimable`` 牲畜。

**修复：数字存档/回放名被当成 tts.txt 编号朗读**

- **问题**：把存档重命名为 ``1`` 时读成「你在」（tts.txt 编号 1），而不是数字 1。回放同样。
- **改进**：玩家自定义的存档名、回放名（含删除确认）用 ``literal_text_msg`` 按字面读。自动 ``replayN_时间戳`` 与旧的长纯时间戳文件名仍读时间和序号。
- **范围**：读档菜单与回放菜单。


1.4.8.0
--------

**修复：拾取增益播报把毫生命值当成显示伤害**

- **问题**：td2 农民捡剑时，近战伤害读成 +7000000。规则写 ``stat mdg`` / ``v 7000``，内部按毫生命值存成 7_000_000，播报误把内部量当显示值。
- **改进**：临时增益里 hp、mdg 等 precision 属性再除以 ``PRECISION`` 再读；生产类累加器仍用显示单位。
- **范围**：所有模组的增益获得播报。

**电脑：把会反击的猎物诱到食物存放点再杀**

- **问题**：空闲工人会就地打 ``is_huntable`` 动物。带 ``pursue_attacker`` 的野猪在野外硬刚容易死人；没有「打一下再拖回存放点」的行为。
- **改进**：``is_huntable`` 且不是 ``herdable`` / ``claimable``、带 ``pursue_attacker`` 的（aoe2 野猪）由一名工人打一下，再跑到能存资源3的建筑（城镇中心、磨坊等），到了再杀。鹿等不会反击的仍就地猎。羊仍赶到存放点屠宰。不按类型名写死。诱赶途中工人不转身互殴。
- **范围**：电脑玩家；使用这些规则旗标的模组（含 aoe2）。

**按键映射：资源4状态**

- **问题**：aoe2 石料热键已是 Shift+X，改键目录只有资源1–3，映射界面没有「查看资源4」。
- **改进**：全局层与经典方案列出资源4状态。aoe2 默认仍是 Shift+X。
- **范围**：按键映射；TTS 编号 5508。

**经典热键：右 Shift+C / B 复制副语音**

- **问题**：分层热键可把副语音复制到剪贴板，经典 ``legacy_bindings.txt`` 没有对应键。
- **改进**：``res/ui`` 与 ``mods/aoe2/ui`` 的 ``legacy_bindings.txt`` 增加右 Shift+C 复制、右 Shift+B 追加复制副语音。
- **范围**：经典热键方案。


1.4.7.9
--------

**改进：领羊 / 抢羊播报对方文明与敌我**

- **问题**：领羊与抢羊一律读「羊 , 已归属」，听不出是哪个文明拿走的。
- **改进**：己方仍读短句。敌人拿走（能看见领羊者）时读「羊 已归属 拜占庭 ， 敌人」；盟友拿走读文明与「盟友」。单阵营模组没有文明名时仍读「敌人 / 盟友」。迷雾里看不见领羊单位则不报。
- **范围**：客户端语音；所有带 ``claimable`` 牲畜的模组（含 aoe2 羊）。

**改进：占领建筑播报名称与数量（与阵亡同一套）**

- **问题**：占领只有音效，听不出被占或占到的是哪座建筑。
- **改进**：己方被占读「1 市政厅被占领」；己方占到敌方读「1 城镇中心已占领」。同一拍同类型多座合成「2 兵营被占领 / 已占领」。数量规则与阵亡相同：默认单位读数量；``no_number`` 且只剩一座时不读「1」。对面占别人的建筑只播音效。
- **范围**：客户端语音；所有可夺取建筑（含 aoe2 城墙、城门、城镇中心等）。


1.4.7.8
--------

**修复：对局结束后服务器仍显示游戏进行中**

- **问题**：多人局结束后，客户端有时没能向服务器发出 ``quit_game``（战报朗读出错、读图失败，或命令发在结算之后）。大厅里只要还有人在线，房间就会一直留在「进行中 / 可旁观」列表里。
- **改进**：结算音效之前就注销房间；离开对局界面时若尚未注销会再发一次。大厅指令或无人在打时，服务器会清掉残留房间。重复的 ``quit_game`` 在大厅里忽略，不再警告。
- **范围**：多人服务器与客户端。

**打包：Windows 安装目录不再重复拷贝 Tcl/Tk**

- **问题**：``tcl8`` / ``tcl8.6`` / ``tk8.6`` 既在安装根目录又在 ``share/``，内容相同，大约多占 5 MB。
- **改进**：只保留 cx_Freeze 放到 ``share/`` 的那一套；更新窗口优先用 ``share/``。
- **范围**：Windows 打包。


1.4.7.7
--------

**引擎：建筑驻军齐射（规则驱动，与弹种无关）**

- **问题**：aoe2 空城镇中心也会开火（写成建筑远程伤害），与决定版不符；条顿空中心 +5 发、马里提圭 +8 发无法用规则表达。字段若叫 arrows，打炮的建筑也对不上。
- **改进**：``garrison_shots 1`` 时发数 = ``base_shots`` + 驻军中可开火单位，上限 ``max_garrison_shots``（未写则 10）。空建筑 ``base_shots 0`` 不打；条顿 ``base_shots 5``；提圭用已有 ``effect bonus base_shots 8``。伤害类型仍是建筑自己的 ``rdg``（箭、炮弹或别的远程）。齐射是建筑打的，不是乘客各自射击。引擎不检查文明名。
- **范围**：全部模组；aoe2 城镇中心启用。城堡、箭塔仍可空建筑开火。

**aoe2：马里（Malians）**

- **问题**：模组没有马里文明。
- **改进**：第十三文明。建筑除农田外木费 −15%；兵营民兵/枪兵线封建/城堡/帝王 +1/+2/+3 远程护甲（不含女卫兵）；村民金矿卸货 +10%；组队大学科技研究快 80%（``team_on_phase`` + ``time_cost -44%``）。特色单位女卫兵；城堡科技提圭（200 食物 300 木材，城镇中心 ``base_shots`` +8）；帝王科技法林巴（骑兵近战 +5）。选文明简介 ``8532``。
- **范围**：aoe2 模组。

**aoe2：文明专用建筑壳缺少样式标题**

- **问题**：规则里的 ``malian_barracks`` 等壳不继承标题，建成后无名。条顿农田/城镇中心、拜占庭修道院同样缺 ``style.txt`` 的 ``is_a``。
- **改进**：为这些壳补 ``is_a`` 指向通用建筑；测试约束后续文明壳必须有标题。
- **范围**：aoe2 UI 样式。


1.4.7.6
--------

**aoe2：十二文明特色与组队奖励对齐当前 Definitive Edition**

- **问题**：模组文明奖励仍停留在约 2022 年的快照（例如中国科技 10/15/20%、城镇中心 10 人口），与当前 DE 不符；引擎也无法表达组队共享科技、无视看守抢羊、时代费用池等条目。
- **改进**：十二文明（不列颠、法兰克、中国、蒙古、拜占庭、日本、条顿、维京、越南、葡萄牙、阿兹特克、凯尔特）的特色与组队奖励按当前 DE 落地。规则写不出的部分补引擎字段，不写死文明名：``team_on_phase``、``grant_tech_on_phase``、``team_share_research``（可指定科技与建筑，如越南组队帝王掷矛手）、``team_farm_food_pct``、``reveal_enemy_town_centers``、``research_cost_zero_slot`` / ``research_time_percent``、采集副产 ``gather_byproduct``、组队抗转化等。
- **范围**：aoe2 模组；新规则字段可供其他模组使用。

**引擎：领羊 / 抢羊（规则驱动）**

- **问题**：``claimable`` 靠近归属未接到主循环；帝国 2「旁边有人看不住羊 / 仍能抢未受保护的羊」无法用规则表达。
- **改进**：中立 ``claimable`` 动物靠近即归属。已有主的羊可被敌方抢走：无人看守时任何人可抢；有人看守时默认抢不走；种族 ``herdable_steal_ignore_guards 1`` 可无视看守；``herdable_steal_protected 1``（默认 0）则自己的羊不受「无视看守」影响。引擎不检查文明名。
- **范围**：全部模组；aoe2 凯尔特已开启这两项。

**aoe2：黑暗时代开局对齐帝国 2（含中国）**

- **问题**：默认只有 1 村民、1 座房子、没有斥候；中国写成 4 村民（相对 1 人 +3），不是 DE 的 6 村民 + 斥候。
- **改进**：标准文明城镇中心 + 3 村民 + 斥候骑兵；中国 6 村民 + 斥候（−50 木、−200 食物，城镇中心 15 人口）；阿兹特克 3 村民 + 鹰斥候、+50 金。去掉开局房子（人口靠城镇中心）。战役关卡脚本开局与电脑难度额外村民不变。
- **范围**：aoe2 阵营默认 ``starting_units`` / ``starting_resources``。

**aoe2：选文明简介补全各语言**

- **问题**：文明 G 键简介只写了中英。
- **改进**：``8520``–``8531`` 写入模组全部语言包（英、中、德、法、西、意、俄、白、波、捷、斯、葡巴西、越）。


1.4.7.5
--------

**修复：工人对损坏建筑的默认命令不是修理**

- **问题**：狩猎改动把「有主、仍有生命值」的目标一律默认成 ``go``，损坏的己方/友方建筑（以及未完成的工地）也落在此分支，工人点到它们会走过去而不是修理。
- **改进**：在该分支之前，对工地和 ``is_repairable`` 且 ``hp < hp_max`` 的目标解析默认修理（仍要求 ``can_repair`` / ``can_build``，敌方除外）。完好建筑、野生动物、敌方单位仍默认 ``go``。
- **范围**：全部模组的工人默认命令。


1.4.7.4
--------

**性能：开局 F 键速度（客户端循环）**

- **问题**：开局单位多、脚步/环境音首次解码 OGG 时，客户端一帧卡住过久，来不及向世界要下一拍，F 键相对速度掉下去。
- **改进**：服务器通知按短时间预算连抽（``voila`` 留到下一帧）；单位动画分摊到多帧；脚步/环境音（优先级 ≤ −10）后台解码，且不抢混音通道。
- **范围**：全部模组的本地客户端。

**音效限流：开火 / 命中、命令确认、脚步、循环 noise**

- **问题**：混战或同格大量单位时，主线程仍为混音器叠不上的音效逐条跑 notify / 动画。
- **改进**：开火/命中每拍最多 16 条（同一格 8）；``order_ok`` / ``order_impossible`` 每拍 2 条；脚步每轮动画 8 步（同一格 4）；循环 noise 每种单位或建筑最多 3 路（不同类型互不影响，无全局种类上限）。死亡、倒地、掉血比例音、己方挨打提示不限流。
- **范围**：全部模组的本地客户端。

**修复：命中、掉血比例音、死亡有时不播**

- **问题**：为避免主线程解 OGG 卡顿，战斗音效曾禁止当场解码；尚未进缓存时直接静音。
- **改进**：播放路径不再当场解码；单位出现时后台预加载命中 / ``proportion_*`` / 死亡等；尚未解完则短队列补播。事件连抽保留。

**修复：目标播完后不报出生格坐标与详情**

- **问题**：开局镜头刷新为避开语音解码卡顿，只移动到出生格，播报记下后没有再播。
- **改进**：事件抽完后补播一次（坐标、地形、农民 / 房屋 / 市政厅 / 金矿等摘要）。

**修复：原版兵营菜单变成训练暗黑弓箭手**

- **问题**：帝国 2 式训练线把任意 ``can_upgrade_to`` 当成兵营应训练的更高形态；原版弓箭手升级为暗黑弓箭手（需法师塔）被误当成训练线。
- **改进**：只有带 ``line_upgrade`` / ``no_auto_upgrade`` 的形态才会改训练项（aoe2 民兵→剑士等写在模组自己的规则里）。原版兵营仍训练弓箭手；暗黑弓箭手仍是已有弓箭手的升级。模组玩法不改写基础版或其他模组的菜单。

**修复：选项进入副语音库念出 5762、5778**

- **问题**：选项 → 副语音库时，把文案 ID ``5762`` / ``5778`` 当成字面文本朗读（本应是「副语音库」与操作说明）。
- **改进**：先按 msgparts 解析再播；编辑器改为可见菜单列表，反馈走菜单语音，避免副通道静音时像进了空菜单。


1.4.7.3
--------

**性能：电脑 AI 回合计数与计划缓存**

- **问题**：多电脑同局时，``Computer.play`` 反复全表扫描 ``nb`` / ``future_nb``，并在同一回合内重复计算 get 线厂房与木头储备，墙钟几乎跟不上游戏时间。
- **改进**：每个 AI 回合建立单位类型索引；``check_type`` 去掉昂贵的类检查；计划相关查询（待建厂房、木头储备等）按回合 memo，下达训练/建造后失效。不改动接战节流与感知语义。
- **范围**：全部模组的电脑玩家。

**aoe2：电脑 AI 按时代拆波，能出兵、能进攻**

- **问题**：``mods/aoe2/ai.txt`` 仍按原版 res 的「一条 get 混多时代兵种」写法；引擎为攒粮升级会把当前行军队一并推迟，watchdog 再跳过未完成的 get，电脑几乎不出兵、不进攻。
- **改进**：aoe2 脚本按黑暗 / 封建 / 城堡拆开 get 波次；黑暗时代 watchdog 不再提前跳过攒粮；封建当前行军队不被后续城堡时代卡住；城堡后可为攻城车间攒木（不误伤农田与当前时代该出的兵）。文明脚本与难度参数同步调整。
- **说明**：时代推进可与其他模组共用引擎机制，但 aoe2 的攒资源 / 拆波玩法按自身规则走，不要求其它「有时代」的模组行为一致。

**修复：原版 res 电脑造了兵营却不练兵**

- **问题**：为 aoe2 攻城车间攒木的「未付厂房」逻辑，把 ``darkarcher`` 的单位→单位制造链、以及陆地图上的船坞也当成要先攒的厂房，导致兵营已建成却 defer 步兵/弓箭手。
- **改进**：未付厂房只认真正建筑；陆地图忽略需水单位/船坞。原版 res 兵营建成后正常练兵、进攻；aoe2 城堡后攒车间木头的行为保持不变。

**修复：电脑卡在封建出兵线，升不了城堡 / 造不出冲车**

- **问题**：计划故意让「当前封建兵波」先练兵、不抢点城堡；兵在敌家送掉后永远凑不齐 get 数量。与此同时，``_watchdog_should_wait`` 把后续攻城车间木头、以及持续练兵的粮/木需求当成「还在推进」，不断重置卡住行计时器，watchdog 永远跳不过封建 get，后面的城堡波（铁匠、城堡时代、工坊、冲车）到不了。
- **改进**：当当前 get 行自身已不缺时代、但后续计划仍需要城堡时，只为本线未建完的兵营/靶场等厂房暂停计时；不再被后续车间木或练兵粮/木拖住。冲车行在车间已建、仍缺木头时仍会正常暂停（不会误跳过）。
- **范围**：全部模组的电脑玩家（不限 aoe2 某一文明）；aoe2 各难度脚本凡「封建兵 → 城堡兵/器械」结构均受益。

**修复：电脑不把己方羊赶回城镇中心再宰杀采集**

- **问题**：aoe2 等模组村民常为 ``can_herd 0``（靠 ``claimable`` 靠近归属即可）。电脑既不把已归属的羊当可控单位派去食物仓库格，又常把羊编进 ``auto_explore`` / 进攻编制，导致野外乱走或就地砍杀，无法在城镇中心留下 ``food_livestock`` 再采集。
- **改进**：己方牲畜（``herdable`` / ``claimable``）自行 ``go`` 到城镇中心等食物存放建筑；到站后再由村民宰杀并采集。中立可归属羊先 ``go`` 靠近领羊。牲畜不再当探索者或空闲战斗单位。不依赖 ``can_herd``；原有驱赶跟随路径仍保留。
- **范围**：全部模组的电脑玩家；aoe2 羊与蒙古草场刷羊均受益。


1.4.7.2
--------

**aoe2 / 引擎：巨型投石机打包 / 拆包（规则驱动）+ 进度条**

- **问题**：可打包攻城单位原先只是移动后首次开火多等一会儿，没有真正的打包/拆包形态，也没有对齐帝国 2 的用语与 ``proportion_*`` 进度。
- **改进**：规则 ``packable``、``unpack_time`` / ``pack_time``，可选 ``packed_mdf`` / ``packed_rdf``、``spawn_packed``。打包可走不可打，拆包可打不可走；移动自动打包、攻击自动拆包；停止可立刻取消。进度走 ``completeness`` → ``proportion_*``。界面：**打包** / **拆包**。
- **文档**：各语言 ``mod/modding.htm``。

**aoe2：蒙古去掉磨坊（帝国 4 式放牧食物）**

- **问题**：蒙古牧民仍能建磨坊，属性里还挂着马轭/重犁/轮作，与草场替农田不一致。
- **改进**：``mongol_herdsman`` 不能建 ``mill``，也不研究农田磨坊科技。``pasture`` 只需 ``town_center``，并可存放食物（``resource3``）。
- **文档**：``player/hunting.htm``、``mods/aoe2/SOURCES.md``。

**aoe2 修复：村民属性里马轭 / 重犁 / 轮作重复**

- **问题**：农民 ``can_use_tech`` 同时挂了普通农田科技和法兰克 0 费别名（``frank_horse_collar`` 等），别名与正牌共用标题，属性界面会把马轭、重犁、轮作各念两遍。
- **改进**：非法兰克村民只保留 ``horse_collar`` / ``heavy_plow`` / ``crop_rotation``；法兰克用 ``frank_villager``，农田科技只用免费别名。

**修复：采集副产 ``gather_byproduct``（如纸币）不在属性界面显示**

- **问题**：效果是三元组（矿床、速率），界面按二元组解析，把矿床名当成数值、丢掉速率，整行不出现。
- **改进**：按矿床名、副产资源和每秒速率显示（纸币：木材矿床、黄金、+0.014/秒）。规则仍写矿床类型（如 ``wood``）。

**新增：选阵营时可听文明特色**

- 方向键只朗读阵营名称；有 ``intro`` 时按 **G** 打开简介子菜单，上下键逐句听（回车可再听当前句，Esc 返回）。没有 ``intro`` 的模组行为不变。
- aoe2 十二个文明已写好中英特色文本；``tts.txt`` 可用缩进续行排版，G 菜单按行朗读。

**aoe2：牧羊与打猎分矿床（规则驱动）**

- **问题**：羊与鹿/野猪共用 ``food_carcass``，不列颠「牧羊更快」与蒙古「猎人效率」会互相加成到对方工作。
- **改进**：可驱赶动物死后生成 ``food_livestock``；野生狩猎仍用 ``food_carcass``。不列颠：``gather_time_food_livestock -20%``；蒙古：``gather_time_food_carcass -29%``。引擎按 ``gather_time_<矿床>`` 匹配，AI 狩猎能力由规则的 ``food_deposit`` / ``is_huntable`` 推导，不硬编码文明名。
- **文档**：``player/hunting.htm``、``mod/modding.htm``（狩猎概要）。

**新增：``pursue_attacker`` — 野猪跨格追击（帝国 2 式拖野猪）**

- **问题**：野猪在 ``guard`` 下会反击，但 ``AttackAction`` 只在 ``chase`` 模式跨格跟随，村民一离开当前格追击就断，无法拖到城镇中心。
- **改进**：规则属性 ``pursue_attacker 1`` 让攻击动作跨格持续跟随（不要求外交敌对）。原版与 aoe2 野猪已开启；鹿/羊仍用 ``flee_on_hit``。
- **文档**：``player/hunting.htm``、``mod/modding.htm``。

**新增：``pursue_leash_range`` — 拉开距离后脱仇**

- **问题**：仅有 ``pursue_attacker`` 时，靠 ``last_attacker`` 会一直追，拉开很远也不脱仇（不像帝国 2 的视野脱仇）。
- **改进**：规则整数 ``pursue_leash_range``（毫米；``0``=不限制）。超过则忘仇、停攻并走回出生点。野猪用 ``48000``（约 4 格）。
- **文档**：``player/hunting.htm``、``mod/modding.htm``。

**新增：``claimable`` + 草场刷羊（帝国 2 领羊 / 帝国 4 草场，规则驱动）**

- **问题**：驱赶只跟随不改归属，模组无法选用帝国 2 式靠近领羊，也无法做帝国 4 式草场繁殖。
- **改进**：中立 ``claimable`` 动物被任意附近非中立单位靠近即 ``set_player``（``claim_range``；保留独立的 ``can_herd``）。建筑可用 ``spawns_unit`` + ``spawn_player_cap`` / ``spawn_immediate``（aoe2：羊 ``claimable``；蒙古 ``pasture``）。
- **文档**：``player/hunting.htm``、``mod/modding.htm``。


1.4.7.1
--------

**修复：未完工建筑不能训练单位**

- **问题**：施工占位（``BuildingSite``）会露出目标建筑的训练/研究菜单，兵营等还没建成就能训练。
- **改进**：未完工工地训练/研究列表为空，也不能作为可运转建筑接生产指令。
- **范围**：全部模组（含 aoe2）。
- **实现 / 测试**：``world_build_rules.py``（``is_unfinished_building``、``effective_can_train`` / ``effective_can_research`` / ``building_can_operate``）；``test_can_train_upgrade.py``。

**修复：建筑完工时按文明/时代加成满血，而不是先缺再修**

- **问题**：完工时用规则类的 ``hp_max`` 写当前生命（如兵营 1200），实例上限已含加成（拜占庭黑暗时代 +10% → 1320），农民会自动把「缺口」修满。
- **改进**：完工按实例 ``hp_max`` 设血（再减去施工中受伤）。与帝国 2 一致：建完就是加成后的满血，不是再修一截。
- **范围**：全部模组。
- **实现 / 测试**：``worldcreature.py``（``BuildingSite._complete_construction``）；``test_z5_byzantine_barracks_hp.py``。

**aoe2：新增凯尔特文明；威廉·华莱士战役玩家为凯尔特**

- 凯尔特：独特单位靛蓝突袭者，独特科技堡垒 / 凯尔特狂暴，以及步兵移速、伐木、攻城射速等文明加成。
- 华莱士战役：玩家 ``default_faction celts``；英格兰电脑 ``faction britons``（不列颠），不再把玩家写成英格兰。
- 地图：``computer_only … faction <文明名> …`` 可为每台电脑指定文明。文档见 ``mod/mapmaking``。


1.4.7.0
--------

**改进：地图浏览时通行/阻挡音效与坐标播报同时进行**

- **问题**：方向键浏览地图时，地形通行音（如过桥）或阻挡音先进入语音队列，播完后才报坐标/地名，手感偏慢、不跟手。
- **改进**：通行/阻挡音效改走音效通道立刻播放，坐标与地名仍走语音队列，两者同时开始，不再排队等待。
- **范围**：普通地图浏览、缩放跨格、第一人称阻挡反馈。
- **实现**：``clientgame/game_navigation.py``（``_play_movement_sfx``）、``clientgamefocus.py``、``clientgame/game_audio.py``。


**新增：规则驱动击杀资源奖励 ``kill_resource_vs``（不写死黄金）**

- **用途**：击杀匹配类型单位时，杀手获得**指定资源槽**奖励（如酋长杀村民得金）；引擎不硬编码「黄金」或 ``resource1``。
- **语法**：``effect bonus kill_resource_vs <单位类型> <资源> <数量>``，例如 ``kill_resource_vs peasant resource1 5``；资源可为 ``resourceN`` 或 ``gold`` / ``wood`` / ``food`` / ``stone`` 别名（规范为 ``resourceN``）。类型按 ``type_name`` / ``is_a`` 匹配。
- **存储**：``victim_type → { resourceN: 显示数量 }``；击杀时 ``store`` 对应资源并播报 ``resourceN_reward``。
- **aoe2**：酋长科技改为 ``kill_resource_vs … resource1 5``（村民 / 贸易车 / 贸易船 / 僧侣）。
- **TTS / UI**：``击杀资源加成``（不再读出裸键 ``kill_gold``）；科技详情带目标类型与资源名。
- **文档**：各语言 ``mod/modding``。
- **实现 / 测试**：``worldmarket.canonical_resource_name``、``effect_bonus_parse``、``attribute_effects``、``worldcreature``；``test_aoe2_full_unique_techs.py``、``test_stat_tts_names.py``。


1.4.6.9
--------

**新增：规则驱动驻军治疗 ``heal_garrisoned``**

- **用途**：城镇中心 / 城堡 / 箭塔等只治疗载具内单位（帝国 2 式），僧侣等仍用范围光环；引擎**不按建筑名硬编码**。
- **属性**：``heal_garrisoned 1`` 时 ``heal_nearby_units`` 只治疗 ``self.inside`` 乘客；默认 ``0`` 行为不变（``heal_range`` 单体或 ``heal_radius`` 范围）。
- **aoe2 数值（贴 DE）**：TC/箭塔 ``heal_level 1`` + ``heal_cd 10`` → 0.1 HP/s；城堡 ``heal_level 1`` + ``heal_cd 5`` → 0.2 HP/s；草药学 ``heal_level +5``（×6）→ 0.6 / 1.2 HP/s，目标含 ``keeptower``。
- **文档**：`技能 / 治疗 / 效果 <mod/skills-and-effects.htm>`_、``mod/modding``。
- **测试**：``test_heal_garrisoned.py``。

**新增：规则驱动投射物预判 ``projectile_lead`` 与分路飞行速度**

- **飞行**：``rdg_projectile_speed`` / ``mdg_projectile_speed`` 是**速度**（格/秒），不是「飞了多少秒」；仅当对应 ``*_projectile`` 时生效。命中时刻 = 距离÷速度。共用 ``projectile_speed`` 与旧 ``*_delay`` 已弃用（加载时迁到分路速度）。
- **预判**：``projectile_lead 0|1``（仅远程投射物）。引擎不写死 ``ballistics``。
- **科技 / UI**：``effect bonus projectile_lead 1``；``effect info``。
- **文档**：`投射物预判与飞行速度 <mod/projectile-lead.htm>`_；``mod/modding``。
- **测试**：``test_projectile_speed.py``。

**新增：规则驱动市场机制（买卖 / 进贡 / 路线贸易）**

- **用途**：模组自定可买卖资源、货币、税率、进贡列表，以及贸易单位赚什么资源、停靠哪些枢纽；引擎**不硬编码**木/粮/石或「只赚黄金」。
- **参数**（``def parameters``）：``market_currency``、``market_commodities``、``market_menu_labels``、``market_batch`` / 税率 / ``tribute_*``、``trade_tile_scale`` / ``trade_shrink`` / ``trade_reward_cap`` 等。
- **单位属性**：``is_market``、``is_trade_unit``、``trade_hubs``、``trade_rewards``（可多个 → 菜单选贸易类型）；科技 ``market_tax_guilds``、``tribute_fee_permille``。
- **命令**：``market_buy`` / ``market_sell`` / ``tribute`` / ``trade``；路程按**格距**结算，过近可为 0。
- **aoe2**：黄金货币 + 木/粮/石商品；马车对市场赚金，贸易船对码头赚金。
- **文档**：``mod/market-system``（中/英）、``mod/modding``、``player/market-and-trade``；``mods/aoe2/SOURCES.md``。
- **实现 / 测试**：``worldmarket.py``、``worldorders/market.py``；``test_aoe2_market.py``、``test_aoe2_dock_economy.py``。

**改进：加成目标字段更名 ``phase_bonus_targets`` / ``effect_bonus_targets``**

- **主名**：与 ``phase bonus`` / ``effect bonus`` 成对——``phase_bonus_targets``、``effect_bonus_targets``。
- **别名仍可用**：``phase_targets``、``tech_effect_targets``、``effect_targets``。
- **文档**：``mod/modding``（中/英）。
- **测试**：``test_phase_bonus_groups.py``、``test_effect_bonus_unit_filter.py``。

**新增：双采集机制 ``gather_mode trip|continuous``**

- 默认 ``trip``：一趟采 ``gather_qty`` 后送回（原行为）。
- ``continuous``：按速率灌满 ``carry_capacity`` 再送回（帝国2/4 式）。
- 规则字段：``gather_mode``、``carry_capacity``、``carry_capacity_<类型>``、``gather_rate``；详见模组文档。
- ``mods/aoe2`` 已启用 continuous（运载 10，猎物尸体 35）。

**新增：阵营时代奖励 ``on_phase`` 与 ``research_cost_discount`` / ``advance_cost_discount``**

- **用途**：文明专属时代奖励写在 ``class race`` / ``class faction`` 上，**不写死文明名**；共享 ``phase bonus`` 可留空，避免全体文明吃到同一套演示加成。
- **``on_phase <phase> <属性> <值> … [单位…]``**：该 phase 进入 ``player.upgrades`` 时，对匹配单位施加类似 ``effect bonus`` 的属性。开局与推进 phase 后都会应用；写入 ``_phase_bonus_pool``。
- **``research_cost_discount <时代> <百分比> …``**：按已达最高匹配时代**替换**科技费用百分比；只影响 ``ResearchOrder`` / ``UpgradeToOrder``，不影响训练/建造/时代推进。
- **``advance_cost_discount <时代> <百分比> …``**：按正在购买的时代查表，只影响 ``AdvanceOrder``。
- **辅助**：裸 ``phase bonus`` / ``phase bonus clear`` 清空合并加成；``no_auto_upgrade 1`` 跳过自动变形。
- **实现**：``definitions.py``、``worldphase.py``、``worldorders/*``、``worldplayerbase/base.py``、``worldcreature.py``。
- **测试**：``test_faction_age_cost_discounts.py``、``test_aoe2_age_rewards.py``、``test_phase_bonus_clear.py``。

**新增：单位线 ``line_upgrade`` 与最高阶训练（帝国 DE 式）**

- **用途**：``can_train`` 写线根（如民兵），实际训练当前已研究解锁的最高形态；线升级在建筑 ``can_research`` 中研究，不靠时代 alone 变形。
- **``line_upgrade 1``**：该形态须研究后写入 ``player.upgrades``；``ResearchOrder`` 完成时 ``apply_unit_line_upgrade``（解锁 + 变形 ``can_upgrade_to`` 含该形态的场上单位）。时代 ``units_auto_upgrade`` 跳过此类目标。
- **训练费用**：默认按线根 ``cost``/``time_cost``（``unit_train_cost`` / ``unit_train_time``）；可用 ``train_cost``/``train_time`` 覆盖。
- **可选**：科技 ``effect unit_line_upgrade <形态>``。引擎不硬编码单位名。
- **文档**：`单位线升级与最高阶训练 <mod/unit-line-upgrade.htm>`_、``mod/modding``；aoe2 见 ``mods/aoe2/SOURCES.md``。
- **实现**：``world_build_rules.py``、``worldorders/production.py``、``worldupgrade/attribute_effects.py``、``worldphase.py``、``definitions.py``、``worldcreature.py``。
- **测试**：``test_train_line_resolve.py``。

**改进：随机文明开局播报已确定的阵营**

- **问题**：选「随机」后城镇中心/村民等名称常共用，听不出是哪一文明（明眼人 DE 靠旗帜识别）。
- **改进**：仅当大厅选了「随机」且模组有多个可选阵营时，开场目标播完后再播报一次「你是：某某文明」（避免被 objective 打断）；手选阵营、或模组只有一个阵营（如基础 ``res``）不播报。局内 ``Alt+C``（``faction_status``）同样只在上述情况下可再听。
- **实现**：``faction_announce.py``、``worldplayerbase/base.py``（``faction_was_random``）、``clientgame/game_resources.py``、``game_interface_base.py``；``res/ui/global_bindings.txt``、``mods/aoe2/ui/global_bindings.txt``。
- **测试**：``test_faction_status_announce.py``。

**改进：多文明模组中可听出敌方文明**

- **问题**：敌方通用单位名称相同（如民兵），不遇到特色单位时无法判断对方是哪个文明。
- **改进**：模组有多个阵营时，查看敌方/友方单位会读出文明名（如「民兵，敌人，不列颠，电脑1」）；``F11`` 玩家列表与外交候选人选择也会在玩家名后读出文明（如「拓海，不列颠」）。单阵营模组不变。
- **实现**：``faction_announce.py``、``clientgameentity/properties.py``、``clientgame/game_audio.py``。
- **测试**：``test_faction_status_announce.py``。

**新增：阵营 ``abstract`` 模板与 ``is_a`` 继承初始资源/单位**

- **用途**：在 ``rules.txt`` 里用抽象父阵营（如 ``Civilization``）写默认 ``starting_resources`` / ``starting_units``；各文明 ``is_a`` 该父类。子文明写了的字段覆盖父类，没写的继承默认值。这样地图未写开局单位时，每个文明仍有默认开局，不会因缺单位立刻结束。
- **``abstract 1``**：仅作继承模板，**不出现在选人列表**；``abstract`` 本身不向下继承。
- **继承**：``class race`` 与 ``class faction`` 相同；``is_a`` 可多层。地图若显式写了 ``starting_units`` / ``starting_resources``，仍优先地图。
- **实现**：``definitions.py``（``apply_inheritance`` 跳过 ``abstract``；``factions`` 过滤抽象模板）。
- **测试**：``test_faction_starting_inheritance.py``。

**改进：启用模组后隔离地图与战役（不再回退显示 ``res`` 内容）**

- **问题**：模组若没有自己的 ``multi/`` 地图或 ``single/`` 战役，菜单仍会列出基础包 ``res`` 下的地图与战役，未真正隔离。
- **改进**：只要启用了模组，只显示 ``mods/<模组>/multi`` 与 ``mods/<模组>/single``；没有专属内容时列表为空，**不再**回退到 ``res/multi``、``res/single`` 或下载目录。无模组时行为不变。
- **实现**：``lib/resource.py``（``_get_multi_maps`` / ``_add_custom_multi`` / ``_campaigns``）；旁观回退避免空列表下标（``game.py``）。
- **测试**：``test_mod_map_campaign_isolation.py``。

**修复：地图未写 ``starting_resources`` 时种族默认初始资源不生效（显示为 0）**

- **问题**：规则里种族已设 ``starting_resources``（如 ``100 200 200 200``），但地图未写该行时开局仍为 0。
- **原因**：``_parse_map`` 把未定义的起始资源预填成 ``[0, 0, …]``；``populate_map`` 只在资源列表为空时才回退到种族默认，全 0 不算空。
- **修复**：地图未显式定义时改为空列表 ``[]``，再正确套用种族 / 阵营 ``starting_resources``；地图写了该行（含故意写 ``0``）仍优先用地图值。
- **实现**：``world/world_map.py``。
- **测试**：``test_race_starting_resources.py``。

**修复：注释掉 ``LSHIFT C`` / ``LSHIFT B`` 后局内仍能复制语音**

- **问题**：``global_bindings.txt`` 默认注释了左 Shift+C/B（主语音库复制 / 追加），但局内按键仍生效。
- **原因**：``game_input_handler`` 在走 bindings 之前硬编码调用 ``voice_libs.handle_hotkey``，绕过热键表。
- **修复**：局内 Shift+C/B **只认 bindings**；行首加 ``;`` 注释后即不生效。菜单仍保留硬编码，左/右 Shift+C/B 照常可用。右 Shift+C/B（副库）默认仍启用。
- **实现**：``clientgame/game_input_handler.py``；菜单侧 ``clientmenu.py`` / ``voice_libs.handle_hotkey``。
- **测试**：``test_lshift_rshift_bindings.py``。

**改进：星际气矿对齐母巢之战（工人行程 + ``gather_slots``）**

- **机制**：气矿不再用 ``auto_production`` 自灌仓；建成后工人对建筑行程采集，每趟 ``extraction_qty``（默认 8），耗尽后 ``depleted_production_qty``（默认 2），并从 ``source_qty`` 扣减。
- **``gather_slots 3``**：同时真正在采的工人最多 3 个（第 4 个起等待）；派更多人仍可出气（轮流），但效率约等于 3 人。实操建议每气矿挂 **3** 个工人。
- **建造场**：水晶塔 / 吸收塔 ``requires_build_field 0``；光子炮须在灵能场内，断电不能攻击。
- **文档**：``player/starcraft-resources``（中/英/西/意/巴葡）、``mod/modding``（矿床与气矿）、``mods/starcraft/readme.txt``。
- **实现**：``world_extractor.py``、``worldorders/gathering.py``、``definitions.py``、``worldplayercomputer.py``、``mods/starcraft/rules.txt``。

**改进：帝国修道院转化科技改为规则驱动（不再硬编码科技名）**

- **问题**：救赎 / 赎罪 / 异教 / 信念 / 神权在引擎里写死 ``"redemption"`` 等类型名。
- **做法**：科技与单位用通用属性（``conversion_allows_*``、``conversion_victim_dies``、``conversion_channel_*``、``conversion_rest_only_success``、``conversion_tech_gated``、``conversion_cleric``、``conversion_immune``）；引擎只读属性。
- **aoe2**：上述科技与僧侣 / 不可转化建筑已接线；属性界面仍用 ``effect info`` 播报说明。
- **实现**：``world_conversion.py``、``worldskill.py``、``definitions.py``、``mods/aoe2/rules.txt``。
- **测试**：``test_aoe2_monastery_techs.py``。


1.4.6.8
--------

**新增：死亡/摧毁时自动释放技能（``trigger_timing on_death``）**

- **用途**：单位或建筑死亡时可触发额外效果，例如炸药库被摧毁后爆炸造成范围伤害；也可用于死亡召唤、部署 ``class effect`` 等。
- **配置**：在 ``class skill`` 上设 ``auto_trigger 1``、``manual_use 0``、``trigger_timing on_death``，再用 ``can_use_skill``（或旧字段 ``death_trigger_skills``）挂到单位/建筑上。示例：``effect harm_area 40 6``（固定伤害 40、半径 6）；也可用 ``effect deploy`` / ``summon`` / ``buffs`` 等已有效果类型。
- **行为**：在 ``die()`` 删除实体前触发；允许 HP 已为 0；**不检查、不消耗**法力与冷却，无前摇；以自身为中心（范围伤害建议 ``effect_target self``）；连锁击杀会继续触发对方的 ``on_death``。与攻击自爆 ``mdg_explode`` / ``rdg_explode`` 不同（后者仅在主动攻击时触发）。同一技能可 ``manual_use 1`` + ``on_death``（如炸药库手动引爆）：手动成功释放后记为已引爆，随后自我摧毁时**不会再炸一次**；被敌人摧毁仍触发一次。
- **实现**：``worldunit/world_attributes.py``、``worldunit/worldcreature.py``、``worldskill.py``。
- **文档 / 测试**：``GENERIC_SKILL_SYSTEM.md``；``test_death_skills.py``、``test_level_skills.py``。


1.4.6.7
--------

**修复：攻击中立剧情 NPC 后关系不变敌对，己方单位不自动还击**

- **问题**：例如雷诺传第 25 章，攻击亲卫骑士后对方会反击，但 ``neutral`` 标记未清除，己方进攻/追击单位仍把他们当中立 creep，不会自动攻击。
- **原因**：中立电脑开战时只切了 ``set_ai_mode offensive``，引擎没有清掉 ``Player.neutral``；战斗 AI 用 ``player_is_a_hostile_enemy`` / ``can_attack`` 刻意忽略中立目标。
- **修复**：新增触发器 ``(set_neutral 0|1 [player])``；中立与站岗绑定，切到进攻/防御/追击（UI 或 ``set_ai_mode``）自动解除中立；中立 creep 遭到非中立攻击时也会解除中立；第 25 章决斗开始 ``set_neutral 0``，拒绝结盟后 ``set_neutral 1 computer1`` 恢复中立并切回 guard。
- **实现**：``worldplayerbase/base.py``、``triggers.py``、``worldorders/immediate.py``、``combat/damage_effects.py``、``res/single/The Legend of Raynor/25.txt``。
- **测试**：``test_campaign_alliance_transfer_triggers.py``、``test_neutral_no_auto_attack.py``。

**修复：第 27 章与马尔科比武时护卫会攻击雷诺**

- **问题**：决斗开始后护卫本应离场让出阵前，却会因 ``_notify_guard_units`` 被拉进反击；且离场命令原先只点到 8 个，实际有 12 个护卫。
- **修复**：新增 ``(set_counterattack 0|1 …)``；决斗开场先关闭全部 12 名护卫反击并清空 ``last_attacker``，再让马尔科进攻，护卫 ``imperative go`` 撤往 o1。
- **实现**：``worldplayerbase/triggers.py``、``res/single/The Legend of Raynor/27.txt``。
- **测试**：``test_campaign_alliance_transfer_triggers.py``。

**修复：作弊模式下方向键浏览地图会一次连跳多格**

- **问题**：第 28 章等大地图开作弊后，按一下右键会 a1→b1→c1→d1 连续跳格，而不是只到相邻一格。
- **原因**：作弊全图感知使 ``select_square`` 变慢；pygame key-repeat 在处理期间往队列塞入多个 KEYDOWN；游戏循环（不像菜单）未折叠/清除重复按键。
- **修复**：同一批次同键 KEYDOWN 只保留第一次；处理完后 ``pygame.event.clear([KEYDOWN])``。
- **实现**：``clientgame/game_input_handler.py``。
- **测试**：``test_game_keydown_repeat_collapse.py``。


1.4.6.6
--------

**修复：启动时「检查更新」有时发现不了新版本（必须点选项里的立即更新才行）**

- **问题**：开启启动检查时，有新版本也可能进主菜单后毫无提示；到选项里点「立即更新」却能正确发现。
- **原因**：后台请求 GitHub 的超时约 20 秒，主线程却只等约 8 秒；超时后把「尚未查完」当成「没有更新」，后台稍后查到结果也不会再提示。
- **修复**：更早启动后台检查（与媒体初始化并行）；等到检查真正结束（约 30 秒）；若仍未完成则回退为与「立即更新」相同的同步检查。
- **实现**：``auto_update.py``、``clientversion.py``、``clientmain.py``。
- **测试**：``test_auto_update.py``（超时与同步回退用例）。

**改进：更新提示可视化（明眼人可见）**

- **问题**：发现新版本时只有语音播报，游戏窗口无文字/按钮，明眼人不易察觉。
- **改进**：确认框在画面上显示提示文案与 Yes/No 按钮（可鼠标点击）；更新日志也会显示在窗口中；检查中/已是最新等状态有横幅；并尝试把游戏窗口提到前台。
- **实现**：``pygame_ui.py``（``show_confirm`` / ``draw_confirm``）、``clientmenu.py``（``confirm_yes_no``）、``clientversion.py``。

**修复：确认更新后选择「听更新日志」却读不出发行说明**

- **问题**：检查到新版本并确认更新后，若选择听更新日志，语音无内容或几乎立刻被「按回车继续更新」打断；GitHub Release 里的发行说明其实已正确拉取。
- **原因**：``literal_text_msg`` 返回的列表又被多包了一层，TTS 无法解析；且用非阻塞的 ``voice.item`` 播报后立刻弹出继续提示，会抢占语音。
- **修复**：改为 ``voice.menu(literal_text_msg(...))`` 阻塞播报发行说明（可读完或按键跳过），再进入继续更新确认。
- **实现**：``clientversion.py``。
- **测试**：``test_auto_update.py``（``test_offer_update_speaks_changelog_body``）。

**修复：多语言 TTS 条目错位（键 ``5750``）**

- **问题**：德 / 西 / 法 / 意 / 巴葡界面里，``5750``（语言）被错写成「一人对多人」类文案，与英文串位。
- **修复**：同步更正 ``res/ui-de``、``ui-es``、``ui-fr``、``ui-it``、``ui-pt-BR`` 的 ``tts.txt``，使 ``5750`` 对应「语言 / Sprache / idioma / langue / lingua / linguagem」。

**修复：多语言 TTS 对照英文查漏与错译**

- **问题**：多种界面语言相对英文 ``tts.txt`` 缺约 27 条较新编号（如地面/空中不可通行、威胁属性、胜利倒计时、无障碍语音、系统默认语言等）；另有明确错译或撞词（如意语步兵写成雇农、潜行与隐形不分、集结写成重组；西/葡语潜行写成「被偷」；德语集结写成「你在指挥」；人口与食物共用一词；语速与单位速度撞词；语音库长说明仍为英文等）。
- **修复**：为 ``ui-it``、``ui-fr``、``ui-es``、``ui-de``、``ui-pt-BR``、``ui-ru``、``ui-pl``、``ui-cs``、``ui-sk``、``ui-be``、``ui-vi`` 补全缺失编号（中文原本已齐全）；修正上述明确错译；将仍为英文的语音库/更新说明等译出。
- **i18n 对齐**：已运行 ``python tools/i18n/extract_pot.py``，使 ``i18n/tts.pot`` 与各 ``i18n/tts-*.po`` 与 ``res/ui-*/tts.txt`` 一致；之后再跑 ``build_tts.py`` 不会冲掉这批补译。
- **文件**：``res/ui-*/tts.txt``、``i18n/tts.pot``、``i18n/tts-*.po``。


1.4.6.5
--------

**修复 / 新增：星际模组气矿可耗尽（通用萃取建筑机制）**

- **问题**：同化炉 / 萃取器 / 精炼厂建在气泉上后，按 ``production_qty``（默认 8）无限产出瓦斯，与原版星际不符。
- **规则**：气泉有储量（默认 ``deposit_volume 5000``，地图 ``geyser 1`` 为建造标记并采用该默认值，也可写 ``geyser 5000``）；建成萃取建筑后每周期产出从储量扣除；储量归零后产量降为 ``depleted_production_qty``（默认 2）。
- **通用关键字**（可供其他模组复用，例如黄金矿脉萃取）：
  - ``is_an_extractor 1`` — 建成时吞并矿床储量，生产时扣减
  - ``deposit_volume N`` — 矿床默认储量
  - ``depleted_production_qty N`` — 耗尽后的每周期产量（``0`` = 完全停止）
  - 仍用已有 ``requires_deposit``、``production_type`` / ``resource_type``、``is_gather``、``auto_production``
- **实现**：``world_extractor.py``、``worldcreature.py``、``world_status_update.py``、``worldorders/production.py``、``definitions.py``、``randommap.py``、``mods/starcraft/rules.txt``。
- **测试**：``test_extractor_depletion.py``、``test_build_rules.py``。
- **文档**：玩家手册（星际资源）、模组手册（矿床与气矿）、``mods/starcraft/readme.txt``、发行说明。

**改善：幼虫/主巢生成改为通用 ``spawns_unit``（不再写死类型名）**

- **问题**：引擎按 ``type_name == "hatchery"`` / ``"larva"`` 硬编码产卵与注卵加速，其他模组无法复用。
- **做法**：建筑用 ``spawns_unit \<类型\>`` + ``larva_cap`` + ``larva_spawn_time``；注卵类 buff 作用于「生成该单位的同格宿主」。星际 ``hatchery`` 增加 ``spawns_unit larva``。仅有 ``larva_cap`` 时仍默认生成 ``larva``（兼容）。
- **实现**：``world_build_rules.py``、``worldorders/production.py``、``world/world_game.py``、``worldplayerbase/base.py``、``mods/starcraft/rules.txt``。
- **测试**：``test_starcraft_larva.py``、``test_build_rules.py``。
- **文档**：模组手册（单位生成点）、发行说明。

**修复：Ctrl+F2 俯视图刷屏 ``X.place is None`` 警告**

- **原因**：工地完工、气泉被吞并、单位删除后，实体仍短暂留在感知/记忆里，俯视图每帧告警。
- **修复**：雾战同步时清除无格子实体；俯视图不再绘制/告警 ``place is None`` 对象。
- **实现**：``clientgame/game_navigation.py``、``clientgamegridview.py``。
- **测试**：``test_purge_placeless_fow.py``。


1.4.6.4
--------

**新增：选项菜单「立即检查更新」**

- 关掉「运行游戏时检查更新」后，仍可在选项中手动检查 GitHub 是否有新版本；有则走与启动检查相同的更新确认流程。
- 已是最新或检查失败时会播报提示。

**改善 / 修复：Windows 打包版改用独立更新窗口（带进度条）**

- **问题**：原先在游戏界面内下载会导致窗口「未响应」；早期外部更新进程若加载整套 ``auto_update``（连带 ``config`` / ``resource``）会卡在「正在加载更新模块」；安装脚本里 ``tasklist | find "pid"`` 在装有 Git 的机器上会被 GNU ``find`` 抢走，控制台反复出现 ``find "xxxxx"``、安装卡住。
- **做法**：确认更新后游戏退出，由 ``soundrts.exe --soundrts-update`` 打开独立 ``SoundRTS Update`` 窗口下载/解压并显示进度；下载逻辑放在仅用标准库的 ``update_core.py``，不导入游戏配置与资源。完成后由 ``apply.bat`` 用 ``tasklist`` 判断进程退出（**不再调用** ``find``），``robocopy`` 覆盖安装并重启；覆盖时跳过 ``user``。暂存仍在 ``user/tmp/``（或 ``%APPDATA%\\SoundRTS\\tmp/``）。
- **实现**：``update_window.py``、``update_core.py``、``auto_update.py``、``clientversion.py``、``clientmain.py``、``soundrts.py``、``msgparts.py``、各语言 ``tts.txt``（``5794``–``5798``）。
- **测试**：``test_auto_update.py``。
- **文档**：各语言玩家手册、入门指南、发行说明。

**修复：语音库设置菜单上下浏览卡顿**

- **现象**：选项 → 语音库设置中，用上下光标切换条目时明显卡顿（即使选中短标题，只要列表里有长帮助文也会慢）。
- **原因**：每次重绘菜单都会对可见长文本做线性截断（反复 ``font.size``），帮助行约数百字时开销很大。
- **修复**：菜单文本适配改为二分查找并缓存结果，上下浏览恢复流畅。
- **实现**：``lib/pygame_ui.py``（``_fit_menu_text``）。
- **测试**：``test_voice_libs_menu_arrow_profile.py``。

**改善：语音库 / 检查更新等相关文案改为多语言 TTS 条目**

- 原先部分文案只在 ``msgparts.py`` 中写死中文（如「语音库设置」「主语音库」「副语音库」「启用或禁用副语音」、帮助说明、「运行游戏时检查更新」等），切换界面语言时不会走各语言 ``tts.txt``。
- 现已改为数字条目（约 ``5760``–``5793``），并写入 ``res/ui`` 与各 ``ui-*`` 的 ``tts.txt``（中英完整；其他语言短标签有译，长帮助多为英文兜底）。
- **实现**：``msgparts.py``、各语言 ``tts.txt``。


1.4.6.3
--------

**新增：启动时检查 GitHub 更新并一键安装（Windows 打包版）**

- 启动游戏时后台查询 GitHub Release（``tuohai/soundrts-ultimate-version``）；若线上版本高于本地，提示「有新版本」：**回车**开始更新，**Esc** 取消。
- 可选朗读 Release 更新说明后再下载。
- **Windows 打包版**：在游戏内下载并解压到配置目录的 ``tmp``（便携版 ``user/tmp/``，安装版 ``%APPDATA%\\SoundRTS\\tmp/``），退出后由短脚本覆盖安装文件并重启；覆盖时**跳过** ``user`` 文件夹，避免冲掉本地存档/设置。成功后清理 ``tmp`` 中的更新临时文件。
- **源码运行**：仅打开 Release 下载页，不覆盖工程目录。
- 选项菜单新增「运行游戏时检查更新」（默认开启，回车切换开/关）；配置项 ``check_updates_on_start`` 写入 ``SoundRTS.ini``。
- **实现**：``auto_update.py``、``clientversion.py``、``clientmain.py``、``config.py``。
- **测试**：``test_auto_update.py``。
- **文档**：各语言玩家手册、入门指南、发行说明。

**改善：Ctrl+F2 大地图边缘滚屏与滚轮缩放（帝国式）**

- **问题**：大地图（如 cw1）上鼠标划过格子时镜头跟着跳，难以用画面操作。
- **边缘滚屏**：仅当鼠标移到**主地图视口边缘**时才滚动镜头（类似帝国时代）；划过格子仍可选格/读目标，但**不再跳屏**。
- **滚轮缩放**：滚轮向上放大、向下缩小（以鼠标位置为锚）；缩到整图能装下时恢复居中。
- **跳格居中**：小地图点击、方向键等键盘跳格仍会把镜头对准目标格；命令条 / 小地图上不触发边缘滚屏。
- **实现**：``clientgamegridview.py``、``clientgame/game_input_handler.py``、``clientgame/game_navigation.py``。
- **测试**：``test_gridview_viewport.py``、``test_zoom_mouse.py``。
- **文档**：各语言玩家手册、发行说明。


1.4.6.2
--------

**新增：选项菜单切换界面语言**

- 主菜单 → **选项** → **语言**：可选手动语言或「系统默认」，无需再改安装目录下的配置文件。
- 偏好写入用户目录 ``language.txt``（便携版 ``user/language.txt``，安装版 ``%APPDATA%\\SoundRTS\\language.txt``）；安装目录 ``cfg/language.txt`` 仍可作为只读回退。
- 用户文件优先于 ``cfg/language.txt``；菜单中选「系统默认」会写入空的用户文件并覆盖 cfg 中的强制语言。
- **实现**：``clientmain.py``、``lib/resource.py``、``paths.py``。
- **文档**：各语言玩家手册、入门指南、模组多语言说明、发行说明。

**改善：Ctrl+F2 选中栏 / 背包装备 / 大地图视口**

- **选中属性板**：左下角常驻头像与生命/攻防/射程/速度等（对齐帝国/星际；完整属性仍用 Alt+V TTS）。
- **背包 / 装备栏画面**：Ctrl+F2 下可选中单位旁按钮打开；中央物品格 + 使用/卸下/丢弃等鼠标操作（键盘 Shift+V / Ctrl+V 仍可用）。
- **大地图视口**：cw1 等大图不再整图缩小塞进窗口；格子保持与小地图相近的可读大小，多余部分伸出屏幕外，画面跟随当前焦点格（帝国式）。
- 右上角小地图仍显示全局，并标出当前主画面视口；左键跳格、右键跳格并下默认命令。小地图（格数少、能铺满时）仍整图居中。
- **实现**：``clientgame/game_hud.py``、``clientgame/game_gear_hud.py``、``clientgamegridview.py``、``clientgame/game_input_handler.py``。
- **文档**：各语言玩家手册、发行说明。

**修复：大地图中途退出时自动续玩存档失败**

- **现象**：在 ``cw1-mm``（100×100）等大图对局中退出时，日志出现 ``auto save resume skipped: world too large (10000 squares)``，主菜单无法「继续未完成的游戏」。
- **原因**：存档会经 ``local_client.interface`` 误带入界面对象（pygame 字体、锁等），序列化失败；任意异常又被统一标成「地图过大」，掩盖真实原因。
- **修复**：客户端 ``__getstate__`` 不再写入 ``interface``（读档时重建界面）；仅 ``RecursionError`` / ``MemoryError`` 才报「地图过大」。
- **实现**：``worldclient.py``、``game.py``、``clientgame/game_resources.py``。
- **测试**：``test_save_resume_pickle.py``（含带界面对象的 cw1-mm 存档往返）。


1.4.6.1
--------

**修复 / 改善：Ctrl+F2 俯视图单位显示与资源分层**

- **修复**：主地图单位/建筑因世界坐标换算错误几乎挤在屏幕顶边（小地图仍可见点）；已与格子 Y 轴方向对齐。
- **鼠标（仅画面开启时）**：单击选中；双击全选可见同类型；Shift+单击加选/减选；Shift+框选并入；单击空地跳格并清空选择；右键默认命令（Shift/Ctrl 队列不变）。
- **命令卡 HUD**：右下角 5×3 图标命令格；生产队列；可选 ``res/ui/icons/<类型或命令名>.png``。
- **地图静态图**：俯视图使用独立目录 ``res/ui/map/<类型名>.png``（与命令卡分离）；无图仍用色块。
- **可选单位动画**：``res/ui/anims/<类型>/`` 精灵表或可选 Spine；回退顺序：动画 → ``ui/map`` → 色块（``clientgame/game_unit_anim.py``）。
- **起步图包**：``res/ui/icons/``（HUD）与 ``res/ui/map/``（地图）已含常见扁平 PNG；同名覆盖即可换图；``python tools/gen_hud_icons.py`` 可重生成。
- **F8 缩放 + 画面**：当前大方格放大并画子格网格；鼠标可切换子格、点选单位、框选、右键对子格下命令。
- **实现**：``clientgamegridview.py``、``clientgame/game_visual_fx.py``、``clientgame/game_input_handler.py``、``clientgame/game_unit_control.py``、``clientgame/game_hud.py``、``clientgame/game_unit_anim.py``。
- **文档**：各语言玩家手册、模组手册、分层热键说明。


1.4.6.0
--------

**新增 / 改善：Ctrl+F2 画面品质提升（明眼人俯视图）**

相对早期调试俯视图（单调色块 + 黑线 + 小点），本版显著提升可读性与信息密度：

- **地形与氛围**：style 无 color 时使用可读默认色（平原/森林/水域/山地等）；高地提亮并略偏暖（避免过曝）；迷雾记忆压暗但保留色相（避免糊成灰块）；地图在窗口内居中并留边。
- **结构提示**：格线；墙（无出口边）与通路/出口区分绘制。
- **单位与资源**：单位/建筑/资源形状区分；阵营色；选中高亮；血条；空中单位标识。
- **标注与信息板**：数字坐标（1 基，如 2,7）、地名与资源数量（格够大时）；左侧悬停信息板显示当前格地形属性与指向单位/建筑要点（生命、攻防等）。
- **可读性增强**：迷雾交界柔边；选中脉冲高亮；目标十字与行军线；受伤/开火闪光与短粒子；建造/训练进度环；单位移动插值（仅画面）。
- **战斗 / 采集特效**：远程弹道光点、近战挥砍弧；采矿飞屑、入库飞货。
- **小地图**：右上角全局缩略图（缩放模式下隐藏）；左键跳格，右键跳格并下默认命令。
- **任务目标按钮**：左上角「目标」；左键下一条，Shift+左键上一条（同目标热键）；Esc 关闭字幕。
- **实现**：``clientgamegridview.py``、``clientgame/game_visual_fx.py``、``clientgame/game_display.py``。
- **文档**：各语言玩家手册、分层热键说明。

**新增：菜单内 F4 无障碍语音开关**

- 在**任意菜单**（含游戏暂停菜单）按 **F4**，或游戏菜单中的「开关无障碍语音」项，可关闭/开启全部 TTS。
- **关闭后**：不再播报语音；音效与音乐仍可用，便于明眼人开 Ctrl+F2 用画面操作。
- **默认开启**（盲玩）；状态写入 ``SoundRTS.ini``（``speech_enabled``）。
- **对局内 F4 不变**（分层热键下仍为「帮助与查询」）；本开关仅在菜单内生效。
- **实现**：``config.py``、``lib/voice.py``、``lib/voice_libs.py`` / ``lib/speech_accessibility.py``、``clientmenu.py``、``clientgame/game_resources.py``、``msgparts.py``；TTS 5740–5743（中英）。
- **文档**：各语言 ``player/voice-libraries.rst``、玩家手册。

**新增：pygame 菜单可视化与鼠标（无 wxPython）**

- 主菜单、子菜单、暂停菜单等在 SDL 窗口绘制可选列表（窗口默认约 960×640）。
- **鼠标**：悬停高亮；单击选中并播报；再点同一项或双击确认。键盘原有逻辑不变。
- 盲玩仍以 TTS + 键盘为主；画面文字为像素绘制，**读屏/盲文显示器通常读不到**（与对局俯视图同类限制）。
- **实现**：``lib/pygame_ui.py``、``clientmenu.py``、``lib/screen.py``。

**新增：过场 / 战役简介 / 任务目标上屏**

- 战役简介（campaign.txt 的 synopsis）、过场 sequence、地图 intro、开场目标与对局内查目标（热键或左上角「目标」按钮）等，在窗口显示字幕。
- **开场目标**：一律滚动（播完即过；任意键可跳过）；对局内可点「目标」再查。
- **过场 / 简介 / intro**：本地单人 / 训练 / 只与电脑对战仍用 Enter / Esc；服务器联机（两名及以上真人）滚动，避免一人卡住全场。
- **实现**：``lib/voice.py``（play_cutscene_line / play_scrolling_line / play_narrative_line）、``clientmedia.play_sequence``、``campaign.py``、``game_interface_base.py``、``game_resources.py``、``game_display.py``。

**改善：Ctrl+F2 画面开关持久化**

- 开关状态写入 SoundRTS.ini 的 general.display_enabled；下次启动自动恢复。
- **实现**：``config.py``、``clientmedia.py``。

**修复：地图列表按首字母跳转卡顿**

- **现象**：发起游戏后选地图，按首字母约延迟 0.8 秒才跳转。
- **原因**：菜单重绘对每个地图名走全局战役 TTS 扫描。
- **修复**：菜单显示用本地快速标签并缓存；去掉按键后多余重绘。
- **实现**：``lib/pygame_ui.py``、``clientmenu.py``。


1.4.5.9
--------

**改善：格子 ``space`` 按同盟分别计容量**

- **原规则**：同层容量敌我共享；对方投石车等占满一格后，己方近战/骑兵无法进入接战。
- **现规则**：容量按同盟分别累计（各方上限仍为 ``square_width``）；敌军占用不占己方名额。例如 ``square_width 12`` 时双方可各塞 12 个 ``space 1``。同盟共享同一份名额。
- **实现**：``worldroom.py``（``used_square_space`` / ``have_enough_square_space``）、训练与出生点调用处传入玩家。
- **文档**：``res/rules.txt``、各语言 ``mod/modding.rst``、玩家手册、发行说明。
- **测试**：``test_unit_square_space.py``、``test_train_square_space.py``。

**修复：没有市政厅/仓库时开采资源仍会入库**

- **现象**：工人采到资源后，即使场上没有可存储该资源的建筑（市政厅、伐木场等），资源仍会直接进入库存。
- **原因**：陆地工人 ``bring_back`` 找不到仓库时仍调用 ``_store_cargo()``；1.3.8.1 原为清空货物并判定订单失败，迭代后误改成直接入库。
- **修复**：无仓库时不入库，保留手上货物，提示一次 ``order_impossible`` 并停下；建成仓库后可继续送回。
- **实现**：``worldorders/gathering.py``。
- **测试**：``test_gather_requires_warehouse.py``。


1.4.5.8
--------

**新增：格子抽象占地（``space``）**

- 单位属性 ``space``（精度属性，可写小数）与地图 ``square_width`` **同单位**。``square_width 12`` 表示每格（如 a1）大小为 12；``space 1`` 占用其中的 1（最多 12）；``space 0.5`` → 最多 24。仅为**抽象容量**，不改变物理碰撞大小。
- 默认 ``space 0`` = 不占抽象容量（兼容旧行为）。容量按同盟分别累计（见 1.4.5.9）；格子已满时，本方同层不能再进入或在此训练。语音：``not_enough_space``（TTS 5338）；属性名 TTS 5733（占地体积）。
- 原版示例：农民/步兵 ``space 0.25``；投石车 ``space 1``。
- **实现**：``definitions.py``、``worldentity.py``、``worldroom.py``、``worldunit/world_movement.py``、``worldorders/production.py``、``worldplayercomputer_water.py``、``msgparts.py``；``res/rules.txt``、``res/ui/style.txt``、``res/ui*/tts.txt``。
- **文档**：各语言 ``mod/modding.rst``、``mod/mapmaking.rst``、玩家手册。
- **测试**：``test_unit_square_space.py``、``test_train_square_space.py``。

**新增：建筑胜利倒计时（victory_time）与奇观**

- 任意已建成建筑若带有 victory_time N（秒），会开始倒计时；到期且该建筑仍在，则其拥有者（及同盟胜利阵营）获胜。建筑被摧毁则取消倒计时并播报。
- 原版奇观建筑 wonder（需帝国时代）：昂贵后期建筑；victory_time 为 300（建成后 5 分钟）。快捷键 o。
- 语音编号 5720–5722（倒计时开始 / 取消 / 剩余）；剩余时间在 120/60/30/10 秒以及 5…1 秒播报。
- **实现**：building_victory.py、worldunit/worldcreature.py、world/world_core.py、world/world_game.py、definitions.py、msgparts.py；res/rules.txt、res/ui/style.txt、res/ui/tts.txt、res/ui-zh/tts.txt。
- **文档**：模组手册 mod/modding.rst（victory_time）、玩家手册。
- **测试**：test_building_victory.py。

**新增：``any_buildings`` 建筑分组要求**

- ``requirements`` 可写 ``any_buildings <n> <group>_buildings``：玩家须拥有该分组中任意 ``<n>`` 种不同建筑（可与同一行上的普通类型名 AND 混用）。
- 分组成员：简单 ``requirements`` 含该键的建筑（去掉 ``_buildings`` 后缀得到键）。例如写 ``requirements castle_age`` 即进入 ``castle_age_buildings``。
- 原版：``imperial_age`` 与 ``castle``（要塞→城堡）均使用 ``any_buildings 2 castle_age_buildings``。
- 语音：style ``parameters.any`` / ``parameters.buildings_of``（TTS 5730–5731）；属性界面「所属时代」（TTS 5732）由简单 ``requirements`` 中的 phase 名推断。
- **实现**：``worldrequirements.py``、``worldplayerbase/base.py``、``worldphase.py``、``worldplayercomputer.py``、``clientgameorder.py``、``attributes/display_interface.py``、``attributes/basic_attributes.py``、``definitions.py``、``msgparts.py``；``res/rules.txt``、``res/ui/style.txt``、``res/ui/tts.txt``、``res/ui-zh/tts.txt``。
- **文档**：各语言 ``mod/modding.rst``。
- **测试**：``test_any_buildings_requirements.py``、``test_tech_detail_attributes.py``。


1.4.5.7
--------

**修复：攻击无威胁建筑时不会切换到敌方作战单位**

- **现象**：单位在打农庄、市政厅等建筑时，敌方单位冲过来攻击，己方仍砸建筑而不还击，容易被打死。
- **原因**：1.4 为性能做了「已交战则跳过重选目标」；建筑也算存活敌人，因而粘在农庄等目标上。1.3.8.1 仅对有威胁（``menace > 0``）的目标粘住，无威胁目标会重选。
- **修复**：恢复 1.3.8.1 语义——仅对 ``menace > 0`` 的目标粘住/决策缓存；威胁为 0 的建筑允许重选，优先打作战单位。打有威胁单位时仍提前返回，不影响性能热点。
- **实现**：``worldunit/world_ai_decision.py``。
- **测试**：``test_retarget_zero_menace.py``。

**改善：bindings 支持区分左/右 Shift（``LSHIFT`` / ``RSHIFT``）**

- 热键文件除统一 ``SHIFT`` 外，可写 ``LSHIFT``、``RSHIFT`` 作为修饰键（不可与 ``SHIFT`` 混写在同一行）。
- 匹配时优先左右专用绑定，再回退到通用 ``SHIFT``（例如 ``SHIFT F9`` 调节副语音库仍可用任意一侧 Shift）。
- 默认启用：``RSHIFT C`` / ``RSHIFT B``（复制/追加**副库**最近播报）。
- ``LSHIFT C`` / ``LSHIFT B``（主库）在 ``res/ui/global_bindings.txt`` 中**默认注释**；需要时去掉行首 ``;`` 即可启用。
- **建议**：尽量用读屏软件 / 屏幕阅读器作主语音（读屏会接管主库），可少占 ``F9``–``F12``；本游戏热键几乎饱和，能省则省。详见 ``player/voice-libraries.rst``。
- **实现**：``lib/bindings.py``、``res/ui/global_bindings.txt``、``hotkey_editor.py``。
- **测试**：``test_lshift_rshift_bindings.py``。

**改善：对局方向播报远端格子音量下限**

- **现象**：带格子的被动播报（副库等）对很远的格子距离衰减过强，操作中几乎听不清。
- **改善**：文字方向定位的距离衰减封顶在约「相邻一格」音量（可略弱一点）；无论多远都保留该下限。左右方位与后方衰减仍保留。小地图警报音效仍按完整距离衰减。
- **实现**：``lib/sound.py``（``distance_cap``）、``clientgame/game_resources.py``、``clientgame/game_unit_control.py``。
- **文档**：``player/voice-libraries.rst``。
- **测试**：``test_spatial_voice_alerts.py``。

**改善：``ai.txt`` 可调建造时间 ``build_time``**

- 新增一次性指令 ``build_time <pct>``（开局生效，不进脚本循环）：建造建筑时长百分比（``100`` = 正常，``50`` = 建造快一倍）。与 ``train_time`` / ``research_time`` 并列。
- 原版示例：高级/专家 ``build_time 50``；噩梦 ``build_time 40``。
- **实现**：``definitions.py``、``worldplayercomputer.py``、``worldorders/base.py``、``worldunit/worldcreature.py``；``res/ai.txt``。
- **文档**：``mod/aimaking.rst``。
- **测试**：``test_ai_start_settings.py``、``test_ai_train_research_hp.py``。

**改善：``ai.txt`` 可调开采时间 ``gather_time``**

- 新增一次性指令 ``gather_time <pct>``：电脑开采资源时长百分比（``100`` = 正常，``50`` = 快一倍）。作用于工人 ``get_gather_time``（与 ``rules.txt`` 工人字段 ``gather_time`` 不同）。
- 原版示例：高级/专家 ``gather_time 50``；噩梦 ``gather_time 40``。
- **实现**：``definitions.py``、``worldplayercomputer.py``、``worldunit/worldworker.py``；``res/ai.txt``。
- **文档**：``mod/aimaking.rst``。
- **测试**：``test_ai_start_settings.py``、``test_ai_train_research_hp.py``。


1.4.5.6
--------

**修复：Alt+Z 重复训练只能再排队一次**

- **现象**：市政厅等建筑确认训练农民后，按 Alt+Z（``do_again now``）只能再往队列加一次；继续按不会继续加长队列（只会顶掉已排队的那一条）。
- **原因**：1.4 为保护 ``auto_explore`` 等强制队首，限制「强制命令后只允许再排 1 个普通命令」。训练/研究等生产命令本身也标为 ``is_imperative``，因而被误伤。1.3.8.1 无此限制，可连续排队。
- **修复**：``never_forget_previous`` 的生产类命令（train/research 等）不受该单槽限制，可连续排队；探索等强制命令后的普通跟进仍保持单槽行为。
- **实现**：``worldunit/world_order.py``。
- **测试**：``test_train_queue_repeat.py``。

**修复：首次 Alt+Z（或同类命令播报）卡顿约 0.6 秒**

- **现象**：开局后第一次用 Alt+Z 重复训练等命令时，游戏会顿一下约半秒到一秒；之后再按通常正常。1.3.8.1 的 Alt+G（同功能）无此问题。
- **原因**：Alt+Z / Alt+G 都会先收到单独的 ``LALT`` 键（``history_stop_primary`` → ``game_tts.stop``）。``stop`` 里对当前主语音调用 ``needs_sapi32``；在 Nuance 语音下仍会去探测 32 位 SAPI 助手（冷启动 PowerShell），首次约 1 秒，主线程被堵住。
- **修复**：Nuance 语音直接判定不需要 sapi32，并缓存探测结果；``stop`` 对 Nuance 跳过该探测。
- **实现**：``lib/game_tts.py``。
- **测试**：``test_nuance_skip_sapi32_probe.py``。


1.4.5.5
--------

**改善：对局内位置播报立体声方向（随视角跟新）**

- 发现敌人、伤亡、侦察情报、战斗格警报等**带格子**的被动播报，按该格相对当前视角的方位做左右声道定位（与小地图警报音效一致）。
- **播报中途换格会跟新**：例如在 b1 听左边 a1 有敌人，切到 a1 后声道收到中间，不必等下一条消息。
- Nuance：合成 PCM 时按左右增益播放，并支持 ``set_pan`` 实时改增益；SAPI：合成到缓冲后在 pygame 声道上 pan。
- Nuance helper 须以 **Java 7** 字节码构建（运行时为 ``user/voices/nuance/jre``）；详见 ``tools/nuance_ve/README.md``。
- **实现**：``lib/voicechannel.py``、``lib/message.py``、``lib/game_tts.py``、``lib/nuance_tts.py``、``clientgame/game_unit_control.py``、``clientgame/game_navigation.py``、``tools/nuance_ve``、``tools/sapi32``。
- **文档**：``player/voice-libraries.rst``。
- **测试**：``test_spatial_voice_alerts.py``。

**改善：副语音库职责收窄（生产/经济反馈改走主库）**

- 单位/建筑完成（如「农民已就绪」「房屋完成」）、科技研究完成、时代升级完成、资源库存变化、菜单已改变等改由**主语音库**播报。
- 副语音库专注战场被动事件（发现敌人、伤亡、侦察、战斗警报等）。
- **实现**：``lib/message.py``（``tts_channel``）、``lib/voice.py``、``clientgameentity/events.py``、``clientgame/game_resources.py``、``clientgame/game_unit_control.py``。
- **文档**：``player/voice-libraries.rst``。
- **测试**：``test_primary_economy_voice.py``。

**改善：左 Alt / 右 Alt 分别过滤主库与副库**

- **左 Alt**：跳过或停止主语音库当前播报；**右 Alt**：跳过或停止副语音库当前播报（不再共用同一个 Alt）。
- **禁用副语音时**：左右 Alt 均可跳过当前播报（此时全部走主库，没有副库可过滤）。
- 绑定：``LALT: history_stop_primary``，``RALT: history_stop_secondary``。
- **实现**：``lib/voice.py``、``clientgame/game_audio.py``、``clientmenu.py``、``res/ui/*_bindings.txt``。
- **文档**：``player/voice-libraries.rst``。
- **测试**：``test_secondary_alt_interrupt.py``。

**改善：Mixer 缓冲与采样率可配置（缓解对局音效卡顿）**

- ``SoundRTS.ini`` 的 ``[audio]`` 新增 ``mixer_buffer``（默认 ``2048``）与 ``mixer_frequency``（默认 ``44100``）；启动时读入 ``pygame.mixer.pre_init``。
- 缓冲越大越稳、延迟略增：``1024``≈23ms（易卡）、``2048``≈46ms（默认）、``4096``≈93ms（仍卡再试）。非法值会靠到最近的 ``512/1024/2048/4096/8192``。
- 音效通道数仍由 ``[general] num_channels`` 控制（默认 ``16``；对局很挤时可试 ``32``）。
- 改配置后须**重启游戏**才生效。旧 ini 缺少这两项时，下次启动会自动补上默认值。
- **实现**：``config.py``、``lib/sound.py``、``clientmedia.py``。
- **文档**：``mod/audio-management.rst``、``player/getting-started.rst``。


1.4.5.4
--------

**改善：主语音 / 副语音双库与开关**

- 对局内：玩家操作走**主语音库**，伤亡/发现等被动事件走**副语音库**（可并行；仅 Alt 打断副库）。
- 选项 → 语音库设置：分别调节主/副库的音量、音调、语速、音色、声卡；可启用或禁用副语音。
- **菜单内 F3** 切换副语音开/关（对局内无效）；禁用后主语音接管全部播报。
- 可在 ``user/voices`` 安装 SAPI 语音或 ``voice.ini`` 语音包；读屏激活时主语音职责可由读屏接管。
- **实现**：``lib/voice.py``、``lib/voicechannel.py``、``lib/game_tts.py``、``lib/voice_libs.py``、``lib/voice_packs.py``、``clientmenu.py``、``clientmain.py``、``config.py``。
- **文档**：``player/voice-libraries.rst``。
- **测试**：``test_secondary_voice_toggle.py``、``test_secondary_alt_interrupt.py``。

**改善：卡牌增援与 AI ``starting_units`` 占用人口**

- 战前卡牌 ``spawn`` / ``train_bonus`` 生成的单位按正常 ``population_cost`` 占用人口（不再免费占位）。
- ``ai.txt`` 的 ``starting_units`` 加成单位同样占用人口（与地图开局单位一致）；可用 ``starting_population`` 提高上限。
- **实现**：``card_loadout.py``、``worldplayercomputer.py``。
- **文档**：``player/loadout-cards.rst``、``mod/aimaking.rst``、``mod/delayed-card-loadout.rst``、``mod/achievement-system.rst``。
- **测试**：``test_card_loadout.py``、``test_ai_start_settings.py``。

**改善：``ai.txt`` 可调训练时间、研究时间与单位血量**

- 新增一次性指令（开局生效，不进脚本循环）：
  - ``train_time <pct>`` — 训练时长百分比（``100`` = 正常，``50`` = 时间减半）
  - ``research_time <pct>`` — 科技/时代研究时长百分比（``80`` = 快 20%）
  - ``unit_hp <pct>`` — 该电脑单位血量百分比（``120`` = +20% HP）
- 原版 ``res/ai.txt`` 示例：高级 ``train_time 50`` / ``research_time 80``；专家另加 ``unit_hp 120``；噩梦 ``train_time 40`` / ``research_time 60`` / ``unit_hp 140``。
- **实现**：``definitions.py``、``worldplayercomputer.py``、``worldorders/base.py``、``worldorders/production.py``、``worldunit/worldcreature.py``；``res/ai.txt``。
- **文档**：``mod/aimaking.rst``。
- **测试**：``test_ai_start_settings.py``、``test_ai_train_research_hp.py``。


1.4.5.3
--------

**修复：中级电脑士兵卡在自动探索导致进攻严重延迟或不稳定**

- **现象**：对战小图（如 ``jl1``）邀请中级电脑、人类挂机时，中级开打时间极不稳定——短约 6 分，长可拖到 16–22 分才进攻；而 1.3.8.1 攻击型电脑在同样场景下约 7–9 分稳定开打。
- **原因**：1.4 起 ``take_order`` 会保护队首强制命令（``auto_explore`` 为 imperative）：普通 ``go`` 只能排队、无法顶掉探索。AI 的 ``_send_explorer`` 仍用 ``go`` 召回旧探索者，召回失败后反复指派新人，士兵几乎全部卡在 ``auto_explore``，``constant_attacks`` 找不到空闲战斗单位。
- **修复**：``_send_explorer`` 召回前先 ``stop``，并清理多余探索者，保证通常只有一名探索单位。
- **实现**：``worldplayercomputer.py``（``_send_explorer``）。
- **验证**：无头多 seed 对照 1.3.8.1；修复后 jl1 中级首次掉血约 5–7 分、跨度约 1.5 分（不再出现十余分钟拖延）。

**修复：菜单按首字母跳地图会跳过第一项，且换字母时明显卡顿**

- **现象**：单人 → 发起一个游戏选地图时，按一次首字母常落到该字母的第二张图（如 ``m`` → ``m2`` 而非 ``m1``，``p`` → ``pm2`` 而非 ``pm1``）；再按另一个字母时会停顿约 0.7–1 秒才跳转。
- **原因**：标题播报 ``keep_key`` 把键盘自动重复的多个 ``KEYDOWN`` 全部放回队列，一次按键被处理两次；记忆上次地图在列表最前插入副本，与当前字母相同时会先命中副本。``_first_letter`` 对地图文件名走 ``translate_sound_number`` → ``_global_lookup_text``，在百级地图列表上扫一圈约需 1 秒。
- **修复**：打断标题只保留第一个 ``KEYDOWN``，字母跳转后清除重复事件；尚未选中时从列表头找第一个匹配；记忆改为设置 ``default_choice_index``；地图名直接取首字符，数字 TTS id 只查本地层。
- **实现**：``clientmenu.py``、``lib/voice.py``。
- **测试**：``test_menu_first_letter_jump.py``。


1.4.5.2
--------

**改善：多维自动威胁度（menace）与 rules 可选覆盖**

- 默认 ``menace`` 不再等于伤害：按伤害、命中（cover）、冷却、前摇（``*_ready``）、HP、防御、闪避、射程、移速综合评分，用于自动选敌与格内威胁求和。
- 单位可选：``menace`` / ``menace_vs``（绝对固定）、``menace_mult`` / ``menace_mult_vs``（乘在自动多维底分上，随升级仍变化）。
- ``def parameters`` 可调：``menace_armor_weight``、``menace_dodge_weight``、``menace_range_weight``、``menace_speed_weight``、``menace_hp_ref``。
- **实现**：``worldunit/world_attributes.py``、``combat/targeting.py``、``definitions.py``；``res/rules.txt`` parameters；``res/ui/rules_doc.txt``。
- **文档**：``mod/modding.rst``、``mod/aimaking.rst``。
- **测试**：``test_rules_menace_targeting.py``、``test_ai_counter_targeting.py``。

**改善：追击模式跨格连续跟随（真正的追击）**

- **以前**：追击模式在敌人离开当前格后，由 AI 自动下达 ``go`` 跳邻格再重新攻击——仍是一格一格下命令，单位易停在「攻击中」却无法离格。
- **现在**：``chase`` 锁定敌人后保持同一个 ``AttackAction``，经出口路径跨格持续跟随，不再自动下 ``go``。
- **驻守**：出生自带的 ``position_to_hold`` 会限制擅自离格。进攻 / 站岗仍受该限制；防御 / 追击不受限（追击跨格时会清 hold）。普通 ``go`` / ``attack`` 仍会先 ``stop()`` 清 hold。
- **实现**：``worldaction.py``（``AttackAction._chase_toward``）、``worldunit/world_ai_decision.py``、``worldunit/world_movement.py``（``_must_hold``）。
- **文档**：``player/unit-default-behavior.rst``。
- **测试**：``test_chase_continuous_pursuit.py``。

**改善：属性界面反映当前地形上的实时数值**

- Alt+V 属性界面展示单位 ``mdg_on_terrain`` / ``rdg_on_terrain`` / ``mdg_cd_on_terrain`` / ``rdg_cd_on_terrain`` 及冲锋类地形修正。
- 当前格地形的 ``mdg_vs`` / ``rdg_vs`` 等与 ``*_on_terrain`` 一并计入界面上的伤害、冷却、移速等读数（地形 ``*_vs`` 为小数百分比，如 ``.25`` = +25%%；单位 ``speed_on_terrain`` 仍为绝对移速）。
- **实现**：``attributes/terrain_effective.py``、``attributes/combat_attributes.py``、``attributes/basic_attributes.py``、``attributes/bonus_handler.py``。
- **测试**：``test_terrain_attributes_ui.py``、``test_terrain_effective_attributes.py``。

**修复：从未踏足的方格 Tab 不再“找到”出路**

- **现象**：从未侦查过的方格（静态迷雾、无访问记录）用 Tab 循环目标时，仍可能读到远侧出口等路径信息。
- **原因**：迷雾逻辑在未真正踩入前就记忆了对侧出口。
- **修复**：方格既不在 ``scouted_squares`` 也不在 ``scouted_before_squares`` 时，``is_visible`` / 摘要视为空白；曾访问后离开形成的静态迷雾仍可 Tab。
- **实现**：``clientgame/game_unit_control.py``。
- **测试**：``test_unknown_square_tab_blank.py``。

**修复：退格击杀动物后误播 ``order_impossible``**

- **现象**：对可狩猎动物下达默认攻击并击杀后，会滴一声 ``order_impossible``。
- **原因**：目标死亡后 ``AttackOrder`` 把「目标消失」当成失败。
- **修复**：目标消失或 ``hp <= 0`` 时标记命令完成，不再播失败音。
- **实现**：``worldorders/movement.py``。
- **测试**：``test_hunting.py``（``test_attack_order_completes_when_huntable_target_gone``）。

**修复：中立默认命令与狩猎伤害**

- 对**所有中立单位**（含可狩猎动物）默认命令是 ``go``（靠近 / 归属），不挂攻击动作。
- 攻击中立须强制命令（Ctrl+退格，或选 ``go`` 后 Ctrl+回车）。已归属的 ``is_huntable`` 默认仍是 ``attack``（屠宰）；普通攻击可正常造成伤害。
- 仅强制攻击才能让 AI 把中立当作自动交战目标。
- **实现**：``worldunit/world_ai_decision.py``、``worldunit/worldcreature.py``、``worldunit/worldworker.py``、``worldunit/world_order.py``。
- **文档**：``player/hunting.rst``、``player/unit-default-behavior.rst``。
- **测试**：``test_neutral_no_auto_attack.py``、``test_neutral_go_and_hunt_attack.py``、``test_claimable_pasture.py``、``test_hunting.py``。

**修复：Computer 玩家感知更新崩溃（``_buckets`` 缺失）**

- **现象**：对局进行中（尤其含 ``computer_only`` 地图 AI、同盟 AI 队友或读档后）可能在主循环感知阶段崩溃，报错 ``AttributeError: 'Computer' object has no attribute '_buckets'``。
- **原因**：玩家空间网格索引 ``_buckets`` 仅在包装类 ``Player.__init__`` 中初始化；存档读档会剥离该缓存字段；同盟视野批量可见性检查（``bulk_visibility_check``）会调用盟友 ``_potential_neighbors``，若某 ``Computer`` 尚未持有 ``_buckets`` 即触发异常。
- **修复**：在 ``BasePlayer.__init__`` 中与其它感知缓存一并预初始化 ``_buckets``；``_potential_neighbors`` 增加缺失时的空字典兜底；``update_alliance`` 时清除 ``allied_vision`` 实例缓存，避免联盟变更后仍引用陈旧盟友列表。
- **实现**：``worldplayerbase/base.py``、``worldplayerbase/perception.py``、``worldplayerbase/__init__.py``。
- **测试**：``test_meteors_computer_only.py``、``test_phase3_parity.py``、``test_neutral_passive_creep.py``。


1.4.5.1
--------

**改善：地形掩护、按单位修正与百分比写法**

- ``rules.txt`` 的 ``class terrain`` 现支持 ``cover <地面> <空中>``，与 ``speed`` 相同：地图只写 ``terrain marsh h8`` 即可继承默认掩护；地图 ``cover`` 行可覆盖单格。
- 地形可按**单位类型**修正：``speed_vs``、``cover_vs``、``dodge_vs``、``mdg_vs``、``rdg_vs``、``mdg_cd_vs``、``rdg_cd_vs``（如 ``speed_vs knight .25 archer .5``）。可只写 ``*_vs``、不必写全体 ``speed``/``cover``。
- 上述 ``*_vs`` 与单位 ``mdg_on_terrain`` / ``rdg_on_terrain`` / ``mdg_cd_on_terrain`` / ``rdg_cd_on_terrain``（及 ``charge_*_terrain``）统一使用 **0~1 小数百分比**（``.5`` = ±50%%，``.1`` = ±10%%），相对该单位当前基础伤害/冷却计算。
- ``speed_on_terrain`` 仍为**绝对移速**替换（与百分比 ``speed_vs`` 不同）。
- 地图 ``speed`` / ``cover`` 仍只作用于格子上**全体**单位；按单位区分请在 ``rules.txt`` 地形或单位 def 中配置。
- **实现**：``worldterrain.py``、``lib/square_terrain_rules.py``、``world/world_map.py``、``combat/hit_miss.py``、``combat/damage_calculation.py``、``combat/attack_action.py``、``worldunit/world_movement.py``；随机地图输出 ``cover`` 行（``rmg_templates.terrain_cover_line``）。
- **文档**：``mod/building-land-terrain.rst``；``res/ui/editor_palette.txt`` 注释。
- **测试**：``test_terrain_cover_defaults.py``、``test_terrain_unit_vs.py``、``test_unit_on_terrain_percent.py``；``test_combat_terrain_modifiers.py`` 已改为百分比用例。

Bug 修复与语音/音频体验改善：

**修复：近战/远程攻击冷却（``mdg_cd`` / ``rdg_cd``）偏慢**

- **现象**：rules 中配置 1 秒冷却（如农民 ``mdg_cd 1``）时，实际攻击间隔明显长于 1.3.8.1（约 1.5 秒对约 1.2 秒；后者仅为 300ms 游戏 tick 取整误差）。
- **原因**：（1）``mdg_ready`` / ``rdg_ready`` 为 0 时前摇分支仍多占一个 tick 才出手；（2）``mdg_delay`` / ``rdg_delay`` 为 0 的即时命中也被 ``_schedule_ballistic_hit`` 强制 100ms 最小延迟；（3）``attack_action.aim()`` 与 ``damage_effects._schedule_ballistic_hit`` 重复设置冷却，后者在延迟后再写 ``next_attack_time``，额外拉长间隔。
- **修复**：``ready=0`` 时跳过前摇直接攻击；即时命中不再 clamp 100ms；冷却仅在 ``attack_action.aim()`` 发起攻击时设置一次。
- **说明**：``charge_mdg_cd`` / ``charge_rdg_cd`` 冲锋冷却走独立路径（即时 ``receive_hit``、无前摇/弹道调度），不受上述三问题影响；普攻 CD 修复后「冲锋 + 普攻」交替节奏一并恢复正常。
- **实现**：``combat/attack_action.py``、``combat/damage_effects.py``。
- **测试**：``test_attack_cooldown_timing.py``。

**改善：不可通行地形的 go 命令拦截与语音提示**

- 地面单位对 ``is_ground 0`` 方格、空中单位对 ``is_air 0`` 方格下达 ``go`` / ``patrol`` 时，命令在入队阶段即被拒绝，并播报「地面无法通行」或「空中无法通行」（``order_impossible`` + ``ground_impassable`` / ``air_impassable``）。
- 配置了 ``passable_units`` 白名单的地形：不在名单内的单位 ``go`` 时被拒绝，并播报「\<单位类型名\>，无法通行」（如「步兵，无法通行」「骑士，无法通行」）；白名单内单位（含 ``is_a`` 继承链）仍可正常 ``go``。
- 纯水路（``is_water`` 且非 ``is_ground``）、水上单位进陆地、脚手架未完工等原有拦截与提示不变。
- **实现**：``worldorders/base.py``（``_ground_air_impassable_reason``、``_terrain_impassable_reason``）；``lib/square_terrain_rules.py``（``terrain_name_at_square``、``passable_units_denied_reason``）；``clientgameentity/events.py``（``on_order_impossible`` 播报单位名 + 「无法通行」）。
- **语音**：``res/ui/style.txt`` ``messages`` — ``ground_impassable`` 4979、``air_impassable`` 5700、``passable_units_denied`` 5701；中英文 ``tts.txt`` 已配套。
- **文档**：``mod/building-land-terrain.rst`` 通行与寻路章节。
- **测试**：``test_water_impassable_order.py``。

**修复：单位自杀后雾中残留无名对象**

- **现象**：单位自杀后，在同一方格用 Tab 循环目标时，仍会出现一个读不出名字的对象。
- **原因**：死亡后 ``place is None``，战争迷雾记忆未及时清除；记忆对象可能有 ``title``（战云）但 ``short_title`` 为空，Tab 仍将其当作可选目标。
- **修复**：``perception.py`` 记忆清理条件含 ``initial_model.place is None``；离开感知写入记忆时过滤 ``place is None`` 及己方已死亡单位；``game_unit_control.py`` 的 ``is_visible`` 要求 ``short_title`` 非空。
- **测试**：``test_suicide_fog_ghost.py``（尸体雾中记忆与蝇鸣等环境音路径仍保留）。

**修复：攻击城墙等建筑时血量反复增减**

- **现象**：攻击 ``wall`` 等 ``is_repairable`` 建筑时，血量或生命音效一会儿升、一会儿降。
- **原因**：城墙继承建筑 ``is_repairable=True``，攻击 / 修理 / 夺取阈值逻辑可能交织；雾战 HP 同步（``_sync_memory_hp_from_live``）在感知与记忆视图切换时若未延续 ``previous_hp``，会产生虚假生命变化反馈。
- **修复**：``world_order.py`` / ``worldcreature.py`` / ``worldworker.py`` — 敌方可修理建筑默认 ``go``，强制默认 ``attack``；修理路径统一 ``not is_an_enemy(target)`` 守卫；``game_navigation.py`` 雾战更新时保留 HP 追踪（``_take_hp_tracking`` / ``_apply_hp_tracking``）。
- **测试**：``test_imperative_attack.py``（城墙强制攻击用例）。

**修复：强制攻击时普通 go 命令错误打断攻击**

- **现象**：单位强制攻击目标（如市政厅）时，若再下达普通 go 命令，攻击会停止，但按 F 等仍播报「攻击市政厅，去到某某」，行为与显示不一致。
- **原因**：``take_order`` 在 ``forget_previous=True`` 时会 ``cancel_all_orders()``，取消强制攻击并加入 go，但 ``AttackAction`` 可能仍残留在单位上。
- **修复**：强制命令进行中时，普通命令（``stop`` 除外）自动改为排队（``forget_previous=False``），不取消队首强制命令；单位会先完成强制攻击，再执行排队命令。强制命令后只允许排队**一个**后续命令；再下普通命令时**替换**已有排队项（与 1.3.8.1 一致）。
- **实现**：``worldunit/world_order.py`` ``take_order``。
- **测试**：``test_imperative_attack.py``（``test_normal_go_queues_behind_imperative_attack``、``test_only_one_queued_order_behind_imperative_attack`` 等）。

**改善：单位行为语音描述**

- Tab 选目标后 Ctrl+退格、选择 go 后 Ctrl+回车：对敌方目标播报「攻击某某」而非「移动」。
- 热键选编组（如 F 选步兵）：播报「你控制了 N 步兵攻击市政厅」；途中接敌且仍有移动命令时附「去往 c6」。
- **实现**：``clientgameentity/base.py`` ``_attack_action_title_msg``；``properties.py`` ``orders_txt``；``game_orders.py`` ``_say_validate_confirmation`` / ``_say_default_confirmation``；``game_unit_control.py`` ``say_group``。
- **测试**：``test_attack_orders_txt.py``、``test_imperative_attack.py``。

**改善：喊杀声分层（shouts）**

- 接战喊杀分 ``shout_bg``（战场背景）、``shout_unit``（单位音色）、``shout_event``（接战高光 / 冲锋 / 暴击）三层；全局与同格冷却，``formation_sound_queue`` 错开 burst，避免与砍杀音效同帧齐射。
- **实现**：``battle_shout_audio.py``、``combat.py``、``formation_sound_queue.py``。
- **文档**：``mod/battle-shouts.rst``。
- **测试**：``test_battle_shout_audio.py``。

**改善：音频管理系统 P0–P2 分阶段重构**

- **更正**：此前草稿曾将 P0–P2 误写为「环境层 / 战斗层 / 提示层」的通道优先级方案；实际为**音频引擎重构的三阶段**，与上文「喊杀声分层」及 ``psounds.play(..., priority=…)`` 的数值抢占无关。详见 ``mod/audio-management.rst``。
- **P0 结构性**：抽出 ``lib/music_resolver.py`` 统一菜单/对局/战斗/胜负音乐查找；``sound_cache.clear_decoded()`` 在切换 mod/地图时回收已解码 SFX；修复 ``SoundSource`` / ``SoundManager`` 类级可变状态。
- **P1 体验**：独立 ``audio/sfx_volume``（游戏音效与 ``main_volume`` 语音分离）；语音等待改为事件泵（不再 ``time.sleep`` 阻塞主循环）；菜单音乐 fallback 合并。
- **P2 打磨**：环境音 LFO 平滑（``ambient_stereo_volume``）；战斗音乐状态机 ``lib/battle_music.py``；``music_resolver`` 死代码清理；``ui/`` 游戏音效支持 ``.ogg`` / ``.wav`` / ``.mp3``（同 stem 优先 ogg）及热音效预加载（``preload_sounds`` / ``tick_preload``）。
- **音量热键**：Home / End 调节游戏音效；Alt+Home / Alt+End 调节背景音乐。
- **测试**：``test_music_resolver.py``、``test_audio_settings.py``、``test_voice_pump.py``、``test_ambient_stereo_volume.py``、``test_battle_music.py``、``test_sfx_formats.py``。

1.4.5.0
--------

可配置方格地形、运输容器、``attack_inside_chance`` 与随机地图：

**可配置方格地形**

- 地形统一为 ``rules.txt`` 的 ``class terrain`` + ``style.txt`` 同名样式；引擎不再给每格自动赋默认地形。
- 地图 ``terrain <名>`` 写入通行、水域、速度与高地等；``class building_land`` 可扩展草地 / 建造用地。
- 地图编辑器与子格 ``square/x,y`` 地形见 ``mod/building-land-terrain.rst``。

**运输容器**

- ``passenger_attack_types``：容器内可攻击外部目标的单位类型。
- ``load_bonus``：每装载一名单位，给容器累加属性。
- ``passenger_bonus``：进入容器后给乘客（被装载单位）加属性；卸载时自动回滚。写法与 ``load_bonus`` 相同，例如 ``passenger_bonus rdg_range 1 mdg 2``；可与 ``load_bonus`` 同时使用。

**``attack_inside_chance``**

- 开放式容器新属性：外部攻击时按 0–100% 几率命中内部乘客（如城墙 ``attack_inside_chance 40``）。

**随机地图**

- 内置模板地形菜单自动列出 rules 中全部 ``rmg_terrain 1`` 地形；放置规则读 ``rules.txt``。
- 玩家 / 模组可在 ``cfg/randommap/`` 或 ``mods/.../randommap/`` 写 ``random_map_template`` 自定义模板。
- 分享码 ``RMG1``（内置）/ ``RMG2``（自定义全名）。

详见 ``mod/building-land-terrain.rst``、``mod/randommap.rst``、``mod/modding.rst`` 运输容器章节；测试 ``test_transport_bonus.py``、``test_attack_inside_chance.py``、``test_randommap.py``。

**水上铺桥**

- 工人可在河流 / 湖泊 / 海洋上逐格建造 ``wooden_bridge``（``is_buildable_on_water_only`` + ``bridge_terrain bridge_deck``）。
- 脚手架阶段可走上施工、未完工不可偷渡；完工后与相邻陆地 / 桥段连通，全阵营可走。
- 工地播报与其它 ``buildingsite`` 一致（「木桥桥段 在建筑」）；脚步与完工桥面共用 ``bridge_deck`` / ``big_bridge`` 的 ``ground wood``。
- 文档：``mod/water-bridge-building.rst``；测试：``test_bridge_terrain.py``。

**单位在地形上的战斗修正**

- ``mdg_on_terrain`` / ``rdg_on_terrain``、``mdg_cd_on_terrain`` / ``rdg_cd_on_terrain``、``charge_mdg_terrain`` / ``charge_rdg_terrain``、``charge_mdg_cd_on_terrain`` / ``charge_rdg_cd_on_terrain``：按**攻击者当前格**地形修正攻击、冷却与冲锋（写法同 ``speed_on_terrain``）。
- 负值削弱伤害；``*_cd_on_terrain`` 正值表示冷却更长。
- 文档：``mod/building-land-terrain.rst``；测试：``test_combat_terrain_modifiers.py``。

**地形脚步声与倒地音效**

- ``move_on_<键>`` / ``falling_on_<键>`` 现支持**地形类型名**（如 ``ocean``）与 ``style.txt`` 的 ``ground`` 类别（如 ``water``、``grass``）；优先匹配地形名。
- 修复：不带 ``ground`` 的地形（如 ``ocean``）上 ``falling_on_ocean`` 以前无效，只会播放通用 ``falling``。
- 文档：``mod/modding.rst`` 战斗音效章节；测试：``test_falling_terrain_sound.py``。

**战斗喊杀（分层播放）**

- 接战时分**战场背景**、**单位音色**、**事件高光**三层播放，带全局/同格冷却，避免与砍杀音效同帧齐射。
- ``ui/style.txt``：在 ``def walking_unit`` 定义 ``shouts``；同格任一方 ≥5 战斗单位触发。
- 实现：``battle_shout_audio.py``、``combat.py``、``formation_sound_queue.py``；测试：``test_battle_shout_audio.py``。
- 文档：``mod/battle-shouts.rst``。

1.4.4.9
--------

修复了冲锋最小有效距离不起作用的bug

更新了文档

1.4.4.8
--------

面向地图作者与地图编辑器的子格地形：

大格子内部的子格地形

- 地形命令现在可以用 ``square/x,y`` 语法指定一个大格子内部的子区域，例如 ``high_grounds a1/1,1 a1/1,2``。
- ``subcell_precision N`` 控制子格划分；默认 ``3``，允许范围 ``2`` 到 ``20``。
- 支持的命令：``terrain``、``high_grounds``、``speed``、``cover``、``water``、``ground`` 和 ``no_air``。
- 战斗、移动、地形速度、掩护与高地判定可按单位实际所在子格计算。

缩放浏览与编辑器行为

- 缩放模式浏览地图时会播报当前子格地形，包括只覆盖局部的高地。
- 实验性地图编辑器中，开启缩放模式时按 Enter 会把选中的地形应用到当前子格。
- 保存地图时，子格覆盖会写回为 ``square/x,y`` 语法。

1.4.4.7
--------

英雄经验门槛公式（``xp_threshold_growth``）与升级后经验清零（``level_up_reset_xp``）：

``英雄经验门槛公式（``xp_threshold_growth``）``

- 英雄 def 可写 ``max_level`` + ``xp_threshold_growth``，加载 ``rules.txt`` 时自动生成 ``xp_thresholds``，无需手写几十上百个累计经验数。
- 曲线类型：``linear``、``quadratic``、``polynomial``、``geometric`` （见 ``modding.rst`` 英雄章节）。
- 与手写 ``xp_thresholds`` 兼容：两者同时存在时以手写列表为准；子 def 可 ``is_a`` 继承 ``xp_threshold_growth`` 并只改 ``max_level``。
- 实现：``soundrts/xp_threshold_growth.py``、``soundrts/definitions.py``；测试：``test_xp_threshold_growth.py``。

``升级后经验清零（``level_up_reset_xp``）``

- 英雄 def 可选 ``level_up_reset_xp 1``：战斗升级后当前经验归零；默认 ``0`` 保留累计经验。
- 开启时 ``xp_thresholds`` 宜写每级所需经验，而非累计总值。
- 实现：``soundrts/worldunit/world_status_update.py``；测试：``test_level_up_combat_stats.py``。

1.4.4.6
--------

模组音效命名统一、统一技能系统、通用技能效果、技能目标类型与 -tag 排除、升级属性成长、升级解锁技能、战役跨章携带、背包物品使用音效、前摇自定义音效、背包/装备栏热键、英雄开局等级与 0 级经验显示：

攻击音效字段改名

- ``ui/style.txt`` 中攻击音效推荐使用 ``mdg`` / ``rdg`` 命名：
  ``launch_mdg`` / ``launch_rdg``、``mdg_hit`` / ``rdg_hit``、``mdg_hit_vs`` / ``rdg_hit_vs``、
  ``mdg_missed`` / ``rdg_missed``、``mdg_dodge`` / ``rdg_dodge``。
- 冲锋音效使用 ``launch_charge_mdg`` / ``launch_charge_rdg``、
  ``charge_mdg_hit`` / ``charge_rdg_hit``。
- 内置 ``style.txt`` 已迁移；旧 ``matk`` / ``ratk`` 字段仍作为兼容 fallback。

前摇自定义音效

- 技能 ``ready \<秒\>`` 可在技能 style 上配置 ``ready \<sound\>``；手动释放和自动触发技能都会在前摇开始时播放。
- 普通攻击 ``mdg_ready`` / ``rdg_ready`` 前摇开始时会播放单位 style 中同名音效。

统一技能系统

- 同一 ``class skill`` 可同时配置 手动释放 与 自动触发，不再拆成两套列表。
- 技能字段：``auto_trigger 1``、``manual_use 1`` （默认 1）、``trigger_timing``。
- ``trigger_timing`` 取值：``on_hit`` （命中后）、``on_attack`` （出手附加，普攻继续）、
  ``on_attack_replace`` （替代本次普攻）、``on_damaged`` （受击时）。
- 学会的技能统一进入 ``can_use_skill``；菜单只显示 ``manual_use 1`` 的技能。
- 旧写法仍兼容：``active_trigger_skills``、``attack_trigger_skills``、
  ``attack_replace_skills``、``passive_trigger_skills`` 继续有效，与新字段并存时以
  ``can_use_skill`` + 技能上的 ``auto_trigger`` / ``trigger_timing`` 为准。

通用技能效果

- 固定伤害 ``harm_target N`` / ``harm_area N R``；战斗伤害 ``harm_target mdg`` / ``harm_area mdg R`` （完整战斗管线）。
- 连击 ``burst mdg N (interval X)`` 或 `` (delays …)``；击退 ``push``；``buffs`` / ``debuffs``；部署 ``deploy``；召唤 ``summon``。
- 旧效果 ``teleportation`` / ``recall`` / ``conversion`` / ``raise_dead`` / ``resurrection`` 仍可用。
- 触发率与条件、攻击发起 buff/debuff 列表仍兼容；详见 ``mod/skills-and-effects.htm``。

``目标类型过滤与排除语法（``-tag``）``

- ``class skill`` 支持 ``harm_target_type`` （``burst`` / ``harm_target`` / ``harm_area`` / ``push``）；未配置时默认仅对敌人生效。
- 标签前加 ``-`` 表示排除，如 ``-building``；适用于 ``harm_target_type``、``heal_target_type``、``mdg_targets`` / ``rdg_targets``、buff/debuff ``target_type``。
- 外交标签支持 ``-enemy`` / ``-allied`` / ``-neutral``。
- 示例：``harm_target_type enemy unit -building``；``heal_target_type unit -undead``；``mdg_targets -building``。

**升级属性成长（``*_per_level``）**

- 单位可在 ``rules.txt`` 为绝大多数战斗、生命、法力、治疗/伤害、回复类属性配置 ``\<属性\>\_per_level``，每次升级累加一档。
- 示例：``hp_max_per_level``、``mdg_per_level``、``charge_mdg_per_level``、``mdg_crit_rate_per_level``、``mana_max_per_level``、``heal_cd_per_level`` 等。
- 战役跨章恢复英雄时按存档等级补回累计成长。

英雄开局等级与状态显示

- ``level`` / ``xp``：在 ``rules.txt`` 英雄 def 上配置开局等级与累计经验（需 ``xp_thresholds``）；``level \> 1`` 时生成单位逐级应用 ``*_per_level``。
- ``level 0``：从 0 级开局；Tab 状态显示「等级 0，经验 0/首个 xp_thresholds」。
- 定义了 ``xp_thresholds`` 的英雄在 Tab 状态中始终播报等级（含 1 级与 0 级）。

``升级回满（``level_up_heal_full``）``

- 英雄 def 可选 ``level_up_heal_full 1``：每次升级后生命与法力回满；默认 ``0`` 为仅加上限增量。

升级解锁技能与技能书

- 单位 ``level_skills \<等级\> \<技能\> …``：升到对应等级自动加入 ``can_use_skill`` （带语音提示）。
- 单位 ``learn_level_skills``：技能书学习的额外等级门槛（与物品 ``learn_level`` 取较高）。
- 技能书：背包 Enter 使用（``use_item``）永久学会；有 ``learn_level`` 时拾取不自动学会。
- 同一技能勿在 ``level_skills`` 与技能书上重复配置。

战役跨章英雄携带

- 英雄 def：``campaign_carryover 1`` （可选 ``campaign_carryover_stats``、``campaign_carryover_inventory``、``campaign_carryover_id``）。
- 通关写入 ``user/campaigns.ini`` （``hero_\<id\>\_xp`` / ``\_level`` / ``\_inventory``）；下一关恢复；合作战役不持久化。
- ``campaign.txt`` 可选 ``hero_min_level 13:2 …`` 章节最低等级。

背包物品使用音效（style.txt）

- 与拾取/丢弃相同的三级查找：物品 ``use`` / ``on_use`` → 单位 ``use_\<物品type\>`` → 全局 ``item_used`` （``def thing``）。
- 服务端确认使用成功后才播放；不再在按 Enter 时乐观朗读「已使用」。
- 技能书成功：使用音效 + 「技能名，已学会」（``skill_learned``）；普通消耗品：「物品名，已使用」。
- 成功使用后消耗品从背包移除；技能书 ``unequip`` 不再撤销已永久学会的技能。

背包与装备栏热键

- Shift+V 在背包与装备栏之间循环切换（经典与分层方案）；Ctrl+V 已移除；分层 F3 仍可用。

文档：``mod/modding.rst``、``mod/modding.rst``、``mod/skills-and-effects.htm``、``mod/战役跨章英雄携带说明.htm``
测试：``test_level_skills.py``、``test_level_up_combat_stats.py``、``test_campaign_hero.py``、``test_wuxia_skills.py``、``test_worldskill_deploy.py``、``test_target_type_exclusions.py``、``test_hit_vs_buff_sounds.py``、``test_damage_seq_burst.py``、
``test_changelog_138x.py``、``test_skill_trigger_sounds.py``、``test_inventory_backpack.py``


1.4.4.5
--------

随机地图：英雄无敌 / 文明 5 风格

- 胜利模式：征服 / 经济 / 探索 / 生存（TTS 5425–5430）
- 地图兴趣点：古代遗迹、可占领兵营、中央野怪、可选宝箱
- 分享码第 11 段胜利字段；``res/rules.txt`` 新增 ``ancient_ruin``、``captured_barracks``
- 文档：``player/英雄无敌与文明5玩法说明.htm``；``randommap.rst``
- 测试：``test_randommap.py``

默认占领命令（can_capture）

- 敌方 ``capture_hp_threshold`` 为 100 时：``can_capture 1`` （默认）单位默认 占领；``can_capture 0`` 默认攻击/移动
- 低于 100 的阈值仍须战斗打到夺取线，不走默认占领
- 文档：``mod/modding.rst``；玩家 ``player/单位默认模式与自动状态配置说明.htm`` §5
- 测试：``test_capture_default_order.py``

AI 跨水域作战

- 对岸矿床两栖采集、运输船/空中运输登陆、船坞与战舰维护
- ``worldplayercomputer_water.py``、``\_try_transport_assaults`` / ``\_try_amphibious_landings``
- 测试：``test_worldplayercomputer_water.py``、``test_ai_naval_m3.py`` 等

训练：人口不足时按剩余人口训满

- 批量训练时剩余人口不足：按可用人口 尽可能多训（例：训 5 步兵只剩 3 人口 → 训 3）；人口为 0 仍失败
- ``worldorders/production.py`` （``TrainOrder._max_train_count_for_population``）
- 测试：``test_train_population.py``

修复：Ctrl+Shift+F4 切换视角与结算

- 局初固定计分真人；切视角不再把 AI 胜负/奖章/卡牌/成就算到玩家头上
- 首次切视角之后新倒下的计分对手（如 NPC 打掉所观察 AI）不计入胜利与击败分；切视角前已击败的对手仍算
- ``scoring_player`` / ``scoring_victory``；首次切换时记录已击败计分对手基线
- 测试：``test_change_player_scoring.py``

按键映射编辑器

- 主菜单 选项 → 按键映射（与热键方案同级）；``hotkey_remapping_menu.py``、``hotkey_editor.py``、``hotkey_catalogs.py``
- 分层 8 层 + 经典约 179 项；按 mod 存 ``user/hotkey_overrides/{mod_key}.json``；下次开局生效
- 搜索、高级变体、别名键（``binding_id@默认键``）、剪贴板导入导出
- Catalog TTS 5500–5684；classic 高级变体全覆盖；编组语义修正
- 标签：Alt+Space → 第一人称模式；Ctrl+F2 → 画面开关
- 文档：``mod/hotkey-mapping-editor.htm``、``player/分层热键方案说明.htm``
- 测试：``test_hotkey_editor*.py``、``test_hotkey_catalog_tts.py``、``test_hotkey_editor_mod_isolation.py``

1.4.4.4
--------

延迟卡牌、结算评分与评级、按阵营成就与元进度、CrazyMod 内容与体验修复：

延迟战前卡牌

- ``cards.txt`` 新增 ``delay \<秒\>``、``delay_minutes \<分\>``：进局预约效果，到点再生效（``world.schedule_after``，受 ``timer_coefficient`` 影响）
- 新增 ``tech \<upgrade_id\>``：卡牌可授予科技；可与 ``spawn`` / ``resource`` 组合，共用同一延迟
- 进局播报「效果将在 N 分钟/秒后生效」；到点播报「携带卡牌效果生效」（TTS 5387–5393）
- 基础版示例：``card_reinforcements_delayed`` （10 分钟后 3 步兵）、``card_delayed_melee_weapon`` （8 分钟后近战武器科技）
- 成就：``reinforcement_contract`` （5309 援军合约）→ 延迟增援卡；``defeat_expert`` → 延迟近战武器卡
- 文档：``mod/delayed-card-loadout.htm`` （玩家：``player/loadout-cards.htm``）
- 测试：``test_cards.py``、``test_card_loadout.py`` （``-k delay`` / ``-k delayed``）

结算评分与字母评级

- 多维度评分文档：``mod/score-grading-system.htm`` （玩家：``player/score-and-grades.htm``）
- 基础七项满分 800；击败电脑奖励另计，不计入百分比分母
- 败局字母评级最高 D（``grade_total`` 封顶 479，无法评 C 及以上）
- 胜利且资源利用率 < 50% 时，效率维度改为 节约效率（TTS 5251），按低消耗计分
- 无地图矿储量时，采集分按参照采集量（1000 单位 = 100 分）比例计算；战役无矿图仍按胜/败给满/零
- 未生产单位时存活分为 0；建筑损失/拆迁各 5 分/座（原 10）
- 移除 ``worldplayerbase/resources.py`` 中未使用的旧版结算分接口
- 测试：``test_score_breakdown.py``

成就与军衔数据

- 少尉（``rank_lieutenant``）门槛调整为 200 奖章、1 个战前栏位
- ``defeat_beginner`` 重复完成奖章 8；``perfect_survival`` 条件为存活 ≥90 且建筑保全 ≥90

修复

- 工人 ``can_gather all`` 在矿床与建筑均为 ``all`` 时，属性界面不再重复播报两个「全部」
- 测试：切换 crazyMod 后自动恢复 ``res.mods``，避免污染基础 ``titles.txt`` 测试
- 随机阵营开局与战前选卡体验；狩猎等 NPC 击败播报受 ``broadcasts_defeat_and_quit`` 控制

按阵营成就（方案 D）

- ``achievements_per_faction 1``、``faction_progress.py``；战役不计成就与结算分数

跨阵营元进度

- ``\_meta.json``、``scope meta``、``meta_progress.py``；主菜单「跨阵营进度」

CrazyMod 9

- 分阵营地图里程碑、四档元成就、``rules.txt`` / ``ai.txt`` 平衡微调

文档（玩家 / 开发者两套）

- 索引：``help-index.htm``、``player/README.htm``、``mod/README.htm``

战役跨章英雄携带（规则驱动）

- ``rules.txt``：``campaign_carryover 1`` （可选 ``campaign_carryover_id``、``campaign_carryover_stats``、``campaign_carryover_inventory``）
- ``campaign.txt``：``hero_min_level 13:2 …`` 指定进入某章后的最低等级
- 通关写入 ``user/campaigns.ini`` （``hero_\<id\>\_xp`` / ``\_level`` / ``\_inventory``）；下一关恢复；合作战役不持久化
- 与 ``campaign_flag`` / ``add_inventory_item`` 独立；详见 ``modding.rst``、``mapmaking.rst``、``mod/战役跨章英雄携带说明.htm``
- 实现：``soundrts/campaign_hero.py``；测试：``test_campaign_hero.py``

修复与语音

- 通道图 ``has_entered`` 使用 1 基坐标（如 ``8,2``）时不再与 0 基 grid 键冲突，遗迹触发正常
- 分享码/种子等文本输入框 Ctrl+V 粘贴（pygame-ce 剪贴板 API）
- HoMM/Civ5 与战役支线 TTS 从 5107–5123 迁至 5425–5441，避免与既有条目冲突

1.4.4.3
--------

成就与军械库（第二、三期：奖章、军衔、卡牌、战前携带）：

- 主菜单新增 成就：成就列表 + 军械库（当前军衔、荣誉、奖章总数、卡牌充能）
- 单机对战电脑或随机地图结算后，按 ``achievements.txt`` 判定解锁；语音播报成就、奖章、卡牌、军衔晋升、战前携带栏位增加
- 进度按 当前模组 分别存档：``user/achievements/\<模组\>.json``
- 战前携带卡：主菜单 → 单人游戏 → 在地图上开始 → 点「开始」后，按军衔选择最多 N 张卡（少尉 1 栏、上尉 2 栏…，见 ``titles.txt``）；仅 自定义图 / 随机图 + 邀请电脑（不含 战役、联机）
- 进局后立即生效：额外资源或在起始位置附近生成单位；每张使用的卡消耗 1 点充能
- 卡牌生成的单位不占人口；随机阵营会按阵营等价表生成对应单位
- 修复：此前战前携带的卡在进局时未生效（界面创建前无法识别本地玩家）；已改为开局加载地图后、进入界面前正确应用
- 军械库浏览卡牌时会朗读效果说明（开局加成、生成单位、所需军衔等）
- 重复完成：同一地图 / 难度再次达成已解锁成就时，若配置了 ``repeat_medal \<n\>``，仅再获得少量奖章（不再发卡、荣誉或「成就解锁」）；奖章仍计入军衔
- 模组可关闭整套系统：``rules.txt`` 中 ``achievements_enabled 0`` —— 隐藏主菜单入口，跳过结算与战前选卡
- ``电脑 ``ai.txt`` 的 ``starting_units`` 加成单位不占人口`` （地图开局单位仍占人口）；``starting_population`` 仍为额外人口上限
- 数据文件：``res/achievements.txt``、``res/cards.txt``、``res/titles.txt``；语音 ID 5244–5367 等
- 文档：``achievement-system.htm`` （英文：``achievement-system.htm``）
- 测试：``test_achievements.py``、``test_cards.py``、``test_titles.py``、``test_card_loadout.py``

1.4.4.2
--------

AI 单位克制（``ai.txt`` 中的 ``counter_skill``）：

- 电脑单位选目标与派兵时会参考 ``mdg_vs`` / ``rdg_vs`` 及 ``is_a`` 继承
- 新增脚本命令 ``counter_skill \<0-100\>``：``0`` 忽略克制（只看 ``menace``），``100`` 始终选最佳克制；中间值为两者加权
- 原版 ``res/ai.txt`` 五档：初级 ``25``、中级 ``50``、高级 ``75``、专家 ``90``、噩梦 ``100``；mod 脚本未写则默认 ``100``
- 新增 ``starting_resources`` / ``starting_units``：邀请的电脑在地图正常开局之上额外获得资源与单位（语法同地图；仅开局生效，不参与脚本循环）
- 新增 ``starting_population`` （``ai.txt`` 与地图）：在农舍等单位提供的人口上限之上额外增加人口上限（普通整数，非 ×1000）；仍受 ``global_population_limit`` 限制
- 原版额外开局：中级 +50/+50；高级 +100/+100 与 2 步兵 2 弓；专家 +200/+200 与 5/4/2；噩梦 +400/+400 与 8/6/4
- 文档：``doc_src/src/en/aimaking.rst``、``doc_src/src/zh/aimaking.rst``
- 测试：``test_ai_counter_targeting.py``、``test_ai_loader_and_menu.py``、``test_ai_start_settings.py``

1.4.3.9
--------

分层界面热键（全局层 + 界面层）：

- 原单一 ``bindings.txt`` 拆分为 ``global_bindings.txt`` 与 7 个界面文件（单位/建筑/命令/技能/帮助/地图/外交）；加载顺序：全局 → 当前界面 → ``cfg/bindings.txt`` → Mod 追加
- F 键切换：F1 单位↔建筑、F2 命令↔技能、F3 背包↔装备栏、F4 帮助与查询、F12 外交、ESC 进入/退出地图浏览；切换时播报界面名称
- 全局层保留资源（z/x/SHIFT z/c）、方向移动、方格跳转、确认命令、F9/F11 等；原 F1/F4 帮助、F12 直接外交改为进入对应界面后再操作
- 单位界面：农民 ``s``/``w`` （原 ``d``/``e``）；士兵 1–7 映射 ``d/e``…``;``/``p``；建筑界面 16 槽 ``building1``–``building16`` （``d/f/g/h/j/k/l/;`` + ``e/r/t/y/u/i/o/p``）
- 命令界面 30 槽序号热键；地图界面 ``f/g/m/p`` 在当前方格内循环矿点/草地/通道（不再跳格）；ESC 回地图播报方格概况并静默恢复上次地图焦点
- Mod ``style.txt`` 支持 ``keyboard worker``、``keyboard soldier1``–``7``、``keyboard building1``–``16``；``bindings.txt`` 正文改为兼容说明 stub
- 背包/装备/属性子界面退出时 ``restore_active_bindings`` 恢复分层绑定；编辑器热键不受影响
- 切回经典单文件热键：配置文件 ``user/SoundRTS.ini`` 中 ``layered_hotkeys``：``0`` = 经典单文件（默认 ``1`` = 分层）；亦可在主菜单「选项 → 热键方案」切换（下次开始对局生效）。经典模式加载 ``legacy_bindings.txt``，无 F 键界面层，ESC 不进入地图浏览
- Mod 可分别定制：分层用 ``ui/*_bindings.txt`` 或追加 ``ui/bindings.txt``；经典用 ``ui/legacy_bindings.txt`` 或追加 ``ui/bindings.txt``
- 文档：``../player/layered-hotkeys.htm``、``../player/layered-hotkeys.htm``
- 测试：``test_layered_bindings.py``、``test_map_browse_target_persist.py``

帝国时代决定版风格战役（单机 + 合作）：

- 单机：任务浏览器（``synopsis`` 简介、五档难度持久化、已完成/未解锁、重试本关）；敌方 hp/伤害按难度缩放（标准+单人=100%）
- 合作：剧情关卡式多人战役（玩家位 + 同盟 AI 补位、共享 intro/过场/目标、无条约）；难度与参战人数控敌强度；合作地图自动加载战役 TTS 本地化地名
- 详见 ``../player/campaign-menu.htm`` （``../player/campaign-menu.htm``）
- 测试：``test_changelog_1429_coop_campaign_difficulty.py``、``test_changelog_1429b_campaign_browser_difficulty.py``、``test_changelog_1429c_coop_story_mission.py``、``test_changelog_1429d_coop_player_slots.py``、``test_coop_campaign_place_names.py``

1.4.3.8
--------

建造场、渐进式目标与异虫菌毯肿瘤：

- ``build_field_radius`` （格 BFS）与 ``build_field_radius_m`` （从 `` (x,y)`` 计米）；米制提供者在 ``build_field_persists`` / ``build_field_spreads`` 时也会绘制格标记——修复主巢仅写米制半径时的建造判定
- 触发器 ``register_objective``：登记通关所需主要编号但不显示/不播报；胜利判定改为 ``\_required_objective_numbers`` 与 ``\_completed_objective_numbers`` 比较，避免分步 ``add_objective`` 提前胜利
- F9 / ``add_objective``：多个主要目标时播报「主要目标 N：」（序号后带冒号）；仅一个目标时不读序号
- 星际 mod：女王 生成菌毯肿瘤/ 肿瘤  延伸菌毯肿瘤；技能属性 ``summon_requires_build_field``、``summon_requires_marked_field``
- 文档：``campaign/progressive-objectives.htm``、``../player/starcraft-zerg-creep.htm``；``modding.rst``、``mapmaking.rst``
- 测试：``test_build_rules.py`` （菌毯肿瘤）、``test_campaign_alliance_transfer_triggers.py`` （register_objective）、``test_objective_announce.py``

1.4.3.7
--------

狩猎系统与动物播报：

- 帝国时代式狩猎：击杀 ``is_huntable`` 动物后生成 ``food_carcass`` 尸体矿床；村民可采集；鹿/羊受击逃跑；羊可驱赶（``can_herd`` / ``herdable``\ ）
- 野生动物语音标识为「动物」（如「鹿 , 动物」），不再播报「中立 , NPC」；方格摘要单独归类为动物
- 仅含野生动物的 ``computer_only`` 槽位不进 ``ai`` 联盟，不与玩家、敌对 creep、其它动物群结盟（混编槽位除外）
- Ctrl+Shift+F4 切到仅含野生动物的玩家时播报「你是动物」；混合 NPC 与动物的玩家仍播报「你是中立 NPC」
- 随机地图出生点附近生成野生动物与浆果丛；科技 ``hunting_techniques`` 提升尸体采集
- 文档：``../player/hunting.htm``\ ；``modding.rst`` 狩猎系统一节
- 测试：``soundrts/tests/test_hunting.py``\ 、``test_hunting_herd.py``\ 、``test_wildlife_identification.py``\ 、``test_wildlife_alliance.py``

1.4.3.6
--------

连发 / 序列攻击（``damage_seq``）：

- 修复连发间隔：rules 中的 ``(interval …)`` 现已生效（此前被硬编码为 0.4 秒）
- 省略 ``(damage …)`` 时可自动均分 ``mdg`` / ``rdg`` 基础伤害（支持小数伤害）
- 连发每一发都会触发 ``launch_mdg`` / ``launch_rdg``\ ；可在 ``style.txt`` 配置多个音效 ID
- 基础规则新增 ``repeating_crossbowman`` （诸葛弩手，由弓箭手升级；帝国时代诸葛弩式连发）
- 测试：``soundrts/tests/test_damage_seq_burst.py``
- 文档：``../player/burst-attacks.htm``\ ；``modding.rst`` 战斗系统一节

1.4.3.5
--------

战斗 AI 与中立单位：

- 玩家单位在 ``offensive``\ / ``defensive``\ / ``chase``\ 模式下不会主动攻击中立单位（``computer_only ... neutral``\ ）
- 防御模式仅因中立者存在不会触发撤退
- 强制攻击（``imperative``\ 的 go/attack，如 Ctrl+点击单位）仍可开战
- 中立 creep 自身仍为 guard + 被动反击；详见 ``../player/unit-default-behavior.htm``

1.4.3.4
--------

新增程序化随机地图（RMG）：

- 入口：主菜单「开始游戏」→「随机地图」；联机建房地图列表中的「随机地图」
- 可配置：模板（标准/快速/宏观/通道）、尺寸、人数、2v2 组队、野怪、资源布局、地形、水域、宝箱、种子、停火条约
- 生成后播报种子与分享码；可用 F5/F6 在历史中回听（进入邀请电脑菜单后仍有效）
- 导入分享码 可跳过逐步菜单；分享码格式 ``RMG1:…``\ ，详见 `随机地图指南 <randommap.htm>`_
- 菜单文本输入框（分享码、种子、登录名等）支持 Ctrl+A/C/V/X 全选、复制、粘贴、剪切
- 实现：``soundrts/randommap.py``\ 、``soundrts/randommap_menu.py``\ ；测试 ``soundrts/tests/test_randommap.py``

1.4.3.3
--------

序号条件扩展（``killed_target`` / ``npc_has_item`` / ``unit_lost`` / ``building_lost`` / ``key_unit_killed``）：

- 全局序号（不限方格）：``(killed_target \<序号\> \<类型\> [enemy|ally])``\ 、`` (npc_has_item \<序号\> \<类型\> \<物品\>)``\ 、`` (unit_lost \<序号\> \<类型\>)``\ 、`` (building_lost \<序号\> \<类型\>)``\ 、`` (key_unit_killed \<序号\> \<类型\>)``
- 方格序号：``(killed_target \<方格\> \<序号\> \<类型\>)``\ 、`` (npc_has_item \<方格\> \<序号\> \<类型\> \<物品\>)``\ 等
- 与 ``killed_target`` / ``npc_has_item`` 序号规则一致；仅指定刷出序号单位/建筑丢失时成立
- 示例：``(building_lost 1 townhall) (defeat)`` 仅第 1 个刷出的市政厅被毁失败（不限方格）；`` (building_lost a1 1 townhall)`` 限定 a1 格；`` (unit_lost 3 footman) (defeat)`` 仅第 3 个步兵阵亡失败
- The Legend of Raynor 第 1 章演示初始 townhall 保护；详见 ``campaign/unit-index.htm``
- 测试：``soundrts/tests/test_map_select_loss_triggers.py``

1.4.3.2
--------

新增无序号单位（rules.txt，``no_number 1``）：

- 仅对配置了 ``no_number 1`` 的单位类型生效；默认单位（如农民）仍始终报序号（「农民1在 a1」）
- ``no_number 1`` 且同类型仅 1 个存活：不报序号（「关羽在 a1」「骑士首领在 a1」）
- ``no_number 1`` 且同类型有 2 个及以上：播报序号（「关羽1」「关羽2」）
- 编组、方格、战报摘要同样遵循上述规则（如「你控制了关羽和2护卫骑士」）
- 配置说明见 ``modding.rst``；战役示例 ``raynor``、``npc_knight_leader`` （``The Legend of Raynor/rules.txt``）

1.4.3.1
--------

新增背包与装备栏系统：

- Shift+V 打开背包，Ctrl+V 打开装备栏，与 Alt+V 属性界面互斥，需单独选中一个己方单位
- 背包管理全部库存物品；装备栏专门浏览武器与护甲（含内置武器/护甲与背包中的可装备物品）
- 界面内：方向键浏览，Enter 装备/使用，Shift+Enter 卸下，Delete/Shift+Delete 丢弃，g 朗读简介
- 支持同型物品模型：同一 type_name 可定义为 ``class item``\ 并设置 ``equippable_as_weapon 1``\ / ``equippable_as_armor 1``\ ，数值在装备时套用、卸下后还原
- 出厂 ``weapons``\ / ``armor``\ 若对应类型为可装备 item，则自动创建物品实例放入背包；若无同类型内置装备且 ``spawn_weapons_equipped``\ / ``spawn_armor_equipped``\ 为 1（默认），则静默装备（需 ``inventory_capacity``\ > 0）
- 传统 ``class weapon``\ / ``class armor``\ 仍为内置装备，在装备栏显示为「内置武器/内置护甲」，不可卸下或丢弃
- 混合内置与背包装备时：内置优先出厂装备；``spawn_weapons_equipped 1``\ 时 item 武器留在背包且无法装备；内置装备只能与内置装备切换，item 装备只能与 item 装备切换，二者不可互相切换（护甲同理）

新增单位默认模式与自动状态配置（rules.txt）：

- ``ai_mode``\ ：开局默认 AI 模式，取值 ``offensive``\ / ``defensive``\ / ``guard``\ / ``chase``
- ``auto_gather``\ 、``auto_repair``\ ：工人开局是否自动采集、自动修理（默认均为 1）
- ``auto_explore``\ ：可移动单位开局是否自动探索（默认 0）
- ``can_auto_explore 1``\ ：该单位命令菜单提供「启用/禁用自动探索」选项

新增给 NPC 物品功能：

- ``give``\ 指令：携带物品时右键非敌对单位、命令菜单或快捷键 g，将物品交给目标
- 目标须 ``receive_items 1``\ （默认 0）；可用 ``accepted_items``\ 限制物品白名单，``accept_from``\ 限制给予者关系（self/ally/neutral/enemy）
- ``npc_has_item`` 触发器：判断某 NPC 是否已收到指定物品，支持方格参数区分同名 NPC
- ``npc_has_item`` / ``killed_target`` 序号格式（``\<方格\> \<序号\> \<类型\>``）；The Legend of Raynor 第 28 章演示；详见 ``campaign/unit-index.htm``
- 示例：联机 ``res/multi/give_demo.txt``\ ；战役 ``The Legend of Raynor`` 第 14–16 章（``14.txt``\ / ``15.txt``\ / ``16.txt``\ ）演示 ally/neutral/enemy 三种交付关系

新增寻找物品通关功能：

- ``has_item``\ 触发器：判断当前玩家是否在任意存活单位库存中持有指定物品（可选数量参数）
- 物品须为 ``class item``\ 且 ``consume_on_pickup``\ 不为 1，拾取后进入 inventory 方可检测
- The Legend of Raynor 第 17 章（17.txt）为示例：找到 ``lost_amulet``\ 即完成目标并通关

新增携带物品到达与剧情交付：

- ``has_brought_item``\ 触发器：玩家单位携带指定物品到达某方格即成立（无需丢弃）
- ``remove_item``\ 触发器动作：从玩家库存移除并销毁物品，配合 ``cut_scene``\ 实现剧情上交
- ``do``\ 触发器动作：按顺序执行多个子动作（``if``\ 不能代替）
- The Legend of Raynor 第 18 章（18.txt）为示例：携带 ``mana_potion``\ 到 c3 祭坛，过场后物品消失

新增地面物品与复合条件：

- ``remove_ground_item``\ 触发器动作：删除某方格地面上的指定物品（如开箱后移除秘宝）
- ``and``\ 触发器条件：所有子条件均成立时返回真
- ``find``\ 须方格在前、类型在后（``not``\ 内嵌套亦然）；错误顺序会导致条件恒真
- The Legend of Raynor 第 20 章（20.txt）为示例：丢弃秘宝开箱 → 拾取全部金币

战役外交与单位归属触发器：

- ``alliance_request``\ 触发器动作：某方向玩家发起结盟申请；战役中玩家用 Ctrl+F4 同意（无需 F12 选目标）
- ``alliance_with``\ / ``alliance_request_pending``\ 触发器条件：检测是否已结盟 / 是否有待处理申请
- ``transfer_units``\ （别名 ``convert_units``\ 、``change_owner``\ ）：把某玩家的单位改归属给另一玩家
- ``allied_assist``\ 触发器动作：让盟友自主参战（站岗→追击）；支持单位选择符仅让部分单位切追击
- ``allied_control``\ 触发器动作：让玩家直接指挥盟友部队（可全盟友或按单位选择符仅移交部分单位）；未移交单位自动切追击
- ``add_inventory_item``\ 触发器动作：把物品放入单位背包（跨章携带、剧情奖励）
- ``set_ai_mode``\ / ``set_yield_on_defeat``\ 触发器动作：运行时切换 AI 模式与比武认输
- ``units_yielded``\ / ``units_yielded_by``\ 条件、``has_entered``\ 条件、``stop_all_units``\ / ``release_yielded_units``\ 动作：认输计数（可按攻击者筛选）、进入方格、停火与恢复可战
- The Legend of Raynor 第 24–27 章（北方联军线：密信/信物/王旗/比武）；说明见 ``../player/campaign-northern-arc.htm``

``phase_targets``\ 排除写法：

- 前缀 ``-``\ 表示排除，例如 ``phase_targets -building``\ 表示除建筑外的所有单位
- 可与正向项混用，例如 ``phase_targets soldier -footman``

``is_a``\ 排除继承 ``-``\ 前缀：

- 例如 ``is_a footman(-hp_max)``\ 与 ``is_a footman(apart hp_max)``\ 等价
- 可写多个排除项，例如 ``is_a footman(-hp_max -mdg)``

修复的 bug：

- 修复单位升级（``can_upgrade_to``\ ）或切换形态（``can_change_to``\ ）后丢失选中状态的问题：例如用 g 选中弓箭手后升级为暗黑弓箭手，升级完成后仍保持选中，无需重新选中。


1.4.3.0
--------

修复的 bug：

- 修复战役胜负判定的一个严重 bug：当一张战役地图里有两个（及以上）敌方电脑时，完成任务目标后游戏不会结束，必须再手动消灭剩下的电脑才会宣布胜利。根源是胜利结算时一边遍历玩家列表一边删除被击败的玩家，导致紧随其后的那个电脑被跳过。现已修正，完成任务目标即可正常胜利。
- 修复了当单位离开当前 square 后，该 square 的对象会消失 4–5 秒钟才会重新出现的 bug
- 修复战役里 F12（动态结盟）会误切到电脑的问题：战役里没有真正的对手玩家，电脑只是触发器脚本，F12 不应能切到任何目标；此前被 ``(ai ...)``\ 触发器升格的电脑会漏进候选并被读成内部名 ``ai_timers``\ 。现在战役内 F12 不再选中任何目标。
- 战役里被 ``(ai easy)``\ 等触发器升格的电脑同样视为无身份的 NPC：其单位归属、切换玩家等播报统一为「NPC」，而不再读出内部名 ``ai_timers``\ ；并且不再播报任何战役电脑「被击败/退出了游戏」（含被升格的电脑）。
- Ctrl+Shift+F4 现在会将触发器电脑播报为「NPC」。


1.4.2.9
--------

- 从服务器下载的地图将保留原始名称
- 与本地地图内容相同的地图不会再次下载
- 多人录像以 ``replay1``\ 、``replay2``\ 、``replay3``\ 等名称存储


1.4.2.8
--------

- 用 Cython 优化了引擎的部分模块，带来小幅性能提升
- 新增中立电脑。中立电脑除非先被攻击，否则不会攻击任何人。要让某个 ``computer_only``\ AI 中立，在其所在行加上 ``neutral``\ 关键词，例如：``computer_only 0 0 neutral \<单位与建筑\>``\ 。不加 ``neutral``\ 关键词时，电脑保持敌对
- 新增为特定玩家定义固定出生格子的功能（``player_start \<N\> \<square\>``\ ）。详见地图制作指南


1.4.2.7
--------

- 你现在可以重命名存档和录像文件（支持英文、中文或任何其他字符）。方法：在 ``user/saves``\ 或 ``user/replays``\ 文件夹中重命名；或在游戏内的读取/录像菜单中选中文件，按 Shift+Enter 输入新名称
- 按 Delete 删除存档或录像（带确认）；按 Shift+Delete 立即删除


1.4.2.6
--------

- 每个模组最多 10 个存档槽位；各模组的存档、记忆点和录像相互独立
- 取消一局游戏会创建记忆点；主菜单出现「继续未完成的游戏」
- 录像文件同样按模组区分


1.4.2.5
--------

- 新增 ``can_advance``\ 用于阶段升级（与 ``can_research``\ 区分）；在属性界面中显示
- 游戏开始时显示建筑的默认起始阶段（当建筑具有 ``can_advance``\ 时）
- ``def parameters``\ 中的 ``hide_locked_commands``\ 可隐藏未满足要求的命令


1.4.2.4
--------

- 新增 ``class phase``\ （年代式进度）：``phase_targets``\ 、``phase bonus``\ 、``units_auto_upgrade``
- 动态结盟：每个结盟请求现在有各自独立的冷却时间


1.4.2.3
--------

- 游戏过程中动态结盟（F12 / Shift+F12 选择目标；F4 发送请求；Ctrl+F4 接受；Shift+F4 取消/拒绝/离开）；游戏开始前已固定的联盟无法在游戏中更改
- 合作战役 bug 修复


1.4.2.2
--------

- 条约模式：在选定持续时间内（最长 20 分钟）保持和平，之后进入战争
- 服务器上的合作战役：任何玩家完成目标都会为队伍做出贡献


1.4.2.1
--------

修复的 bug：

- 通行音效不再延迟地名和坐标的播报
- 单位每次复活不再获得速度加成
- 升级对 ``cost``\ 、``time_cost``\ 、``population_cost``\ 的更改现在会持久保存
- heal 和 harm 升级不再应用到任意单位类型
- 空中单位海拔恢复为 1.3.8.1 的行为


1.4.2.0
--------

修复的 bug：

- 复活的单位可以再次接收命令
- 自攻击不再触发冲锋伤害
- 折扣升级不再影响没有该折扣科技的单位
- 地面冲锋溅射不再击中空中单位
- 运载量 ≥ 99 的运输工具不再装载自己


1.4.1.9
--------

- ``square_name``\ 层级最多 3 级（省 / 市 / 区）；从其他区域进入时 TTS 播报名称
- 进一步的性能优化


1.4.1.8
--------

- 地图坐标使用 ``x,y``\ （例如 ``1,1``\ ）代替字母+数字；旧记法仍被接受
- ``square_name``\ 用于命名方格；翻译在 ``tts.txt``\ 中
- 阵营起始单位和资源可在 ``rules.txt``\ 中定义（地图定义优先）


1.4.1.7
--------

- 统一技能系统（``class skill``\ ）及 ``effect_target``\ 、``effect_range``
- 多属性增益、光环增益（``buff_radius``\ ）、扩展的 harm/heal/regen 参数


1.4.1.6
--------

- 武器上可定义 debuff
- 修复存档加载失败


1.4.1.5
--------

- ``style.txt``\ 中的 ``intro``\ 关键词用于单位描述
- 恢复对角感知
- 修复非生产建筑上的生产界面


1.4.1.4
--------

- 1.3.5.2 触发器已迁移；td1–td3 地图可玩


1.4.1.3
--------

- 武器与护甲系统；手动换武器（A / Shift+A / B+X）；``auto_weapon_switch``
- 物品系统从 1.3.5.2 迁移
- 墙和大门可再次建造


1.4.1.2
--------

- 工人上的 ``can_repair``\ ；改进水上单位寻路和岸边采矿
- 属性界面中更多属性


1.4.1.1
--------

- 增强的属性界面，支持交互式浏览（``can_train``\ 、技能、研究、``can_build``\ ）
- 工人的 ``can_repair_ships``\ ；岸边修船（距离 6）和建筑自动修船（距离 8）


1.4.1
------

- 第一人称 RPG 视角为 360°；改进移动精度


1.4.0.9
--------

- 第一人称 RPG 模式指南；F8 动态缩放 3×3 至 15×15；路径感知浏览


1.4.0.8
--------

- ``minimal_mdg``\ / ``minimal_rdg``\ 改回 ``minimal_damage``
- 第一人称模式中的 RPG 技能热键（1–0）


1.4.0.7
--------

- 修复暴击率
- crazy-Mod 可玩


1.4.0.6
--------

- 服务器观战模式；修复多人胜/负音效


1.4.0.5
--------

- ``food``\ 关键词替换为 ``population``\ （例如 ``population_cost``\ ）
- 更丰富的经济：资源建筑、自动/手动耕种与生产
- ``rpg_bindings.txt``\ 预留给未来 RPG 热键自定义


1.4.0.4
--------

- ``auto_production``\ / ``manual_production``\ ；``is_gather``\ / ``is_create``\ ；``class resource``\ 与 ``class deposit``\ 分离


1.4.0.3
--------

- 阵营背景和战斗音乐（``\<faction\>\_music``\ 、``\<faction\>\_battle_music``\ ）


1.4.0.2
--------

- 菜单选择/确认/返回音效；各菜单背景音乐和战斗音乐


1.4.0.1
--------

- 冲锋与反冲锋机制；扩展增益触发率
- 新失败条件：``unit_lost``\ 、``key_unit_killed``\ 、``key_units_killed``\ 、``units_lost``\ 、``buildings_lost``\ 、``has_killed``\ ；``killed_target``\ 和 ``has_killed``\ 支持 ``enemy``\ / ``ally``


1.4
----

- 战斗重做：``mdg``\ + ``mdg_vs``\ （加法）、暴击、破甲、爆炸
- 整合 1.3.5.2 的英雄与 XP 系统
- ``title``\ / 战役 / 地图参数接受引号字符串；``tts.txt``\ 翻译格式
- 支持 ``multi/``\ 中未压缩的高级地图
- 修复在输入框中输入匹配名称时播放音效


1.3.9.8
--------

- 整合 1.3.5.2 的增益/减益系统
- 进入敌方所在方格时敌人立即出现


1.3.9.7
--------

- 带数量的 ``can_train``\ ；``can_change_to``\ ；``can_use_tech``\ / ``can_use_skill``\ 菜单修复


1.3.9.6
--------

- 升级上的百分比 ``cost``\ / ``time_cost``\ / ``population_cost``\ ；小数资源显示


1.3.9.5
--------

- 对象筛选（M / N 键）；``cfg/language.txt``\ 语言选择


1.3.9.3
--------

- 地形掩护/闪避修复；研究应用于未来单位；暂时移除溅射命中音效


1.3.9.2
--------

- 升级对 cost/time/population 的效果；溅射命中音效；属性界面中的浮点属性


1.3.9.1
--------

- 溅射 ``\_vs``\ 属性；延迟 ``falling``\ 音效；抛射物高度攻击规则


1.3.9.0
--------

- 恢复 ``extraction_time``\ / ``extraction_qty``\ ；Alt+V 属性界面及 ``attributes_bindings.txt``


1.3.8.8
--------

- 工人上的 ``can_gather``\ / ``gather_time``\ / ``gather_qty``\ ；``is_rewards``\ / ``rewards_resource``


1.3.8.7
--------

- 击杀/摧毁资源奖励；自拆返还


1.3.8.5
--------

- 通过 ``mods/\<mod\>/multi/``\ 实现模组专属地图


1.3.8.4
--------

- 建筑资源生产（``is_production``\ 、``production_type``\ 等）


1.3.8.3
--------

- 灵活的 ``is_a``\ 继承（选择性、排除、多父级）


1.3.8.2
--------

- 夺取归属；``mdg_projectile``\ / 地形掩护/闪避；改进离开容器
- 重大战斗重做：``mdg``\ /``rdg``\ /``mdf``\ /``rdf``\ 系统；伤害序列；``class skill``\ ；guard/chase 模式；音效系统重构


1.3.8.1
--------

对于多人游戏，本版本需要：

- 客户端：1.3.8 或更高
- 服务器：1.2-c12 或更高

相对 1.3.8 的主要变化：

修复的 bug：

- 在已读取的游戏中，R 键会选中任意士兵（感谢 Marco Oros 报告该 bug）
- 当构建菜单耗时过长时，重复的按键会累积
- 希望能避免创建声源时出现的任何音量故障
- 自定义地图会出现在官方地图之后
- 运行 server.py 不再需要任何包


1.3.8
------

对于多人游戏，本版本需要：

- 客户端：1.3.8 或更高
- 服务器：1.2-c12 或更高

相对 1.3.7 的主要变化：

- 在 cfg/parameters.toml 中新增了 tts_digit_coefficient

修复的 bug：

- 如果地面与水域两个格子都是地面，则它们之间的通路会被保留
- 单位更经常地逃回上一个格子
- 正确处理并非时间戳的录像文件（感谢 dnl-nash）
- 仅当客户端为可执行文件时才发送 bug 报告

翻译：

- 新增白俄罗斯语翻译（感谢 Uladzimir）
- 更新斯洛伐克语翻译（感谢 Marco Oros）


1.3.7
------

对于多人游戏，本版本需要：

- 客户端：1.3.7 或更高
- 服务器：1.2-c12 或更高

相对 1.3.6 的变化：

现在单位可以从载具或建筑内部发动攻击：

- 远程单位可以照常攻击
- 近战单位只能从地面攻击，且没有任何额外射程
- 近战单位无法从空中载具攻击
- 在默认游戏中：单位可以进入墙、大门和塔楼

修复了对相邻格子进行反击时的问题：

- 无法反击的单位将保持沉默
- 防御性单位不会反击

其他：

- 恢复了「进攻！」提示
- bug 修复：如果命令是从另一个格子下达的，单位将不会进入建筑
- 修复：读取游戏
- 跨格攻击可能更好用了

模组制作：

- 新增了 armor_vs
- 现在 ``damage_vs``\ 可与 ``is_a``\ 配合（包括多级继承和多重继承）

地图制作：

- 官方 ``multi``\ 地图移至 res/multi
- 多人「文件夹地图」必须打包压缩才能在线游玩
- 移除了 ``maperror.txt``\ 文件（相关信息已包含在游戏内的错误消息中）

战役格式的变化：

- mods.txt 被 campaign.txt 中的 ``mods``\ 关键词取代
- campaign.txt 中的 ``title``\ 关键词
- 新约束：复杂的任务地图必须以 zip 文件形式存储


1.3.6
------

对于多人游戏，本版本需要：

- 客户端：1.3.6 或更高
- 服务器：1.2-c12 或更高

相对 1.3.5 的变化：

单位行为：

- bug 修复：附近的攻击性单位会再次自动反击（它们会移动到攻击者的格子，然后返回起始位置）
- bug 修复：防御性单位会再次逃跑

界面：

- 被控单位的描述将不那么令人困惑
- 改进了编组跟随（空格键）：界面通常会跟随编组的前部
- bug 修复：在 style.txt 中，noise_if_very_damaged 从不播放
- bug 修复：SAPI 无法工作

水域：

- 从现在起，游戏不会创建两栖通路（解决了以下问题：如果到目的地的最短路径包含一个水域格子，陆地单位会走进水里并死亡）
- 问题修复：法师可以把水上单位召回到非水域格子（现在法师会把水上单位召回到最近的相邻水域格子）

多人游戏：

- 启动非私人服务器会自动配置路由器（仅当路由器启用 UPnP 时有效；该配置会在路由器闲置 20 分钟后被自动移除）
- 更简便的独立服务器配置
- 通过 UDP 广播自动发现本地服务器（本地服务器会出现在「从列表中选择服务器」菜单中）
- bug 修复：在多人游戏中，非管理员玩家可以设置更慢的速度

翻译：

- 更新了巴西葡萄牙语、中文、捷克语、意大利语和斯洛伐克语翻译

地图制作：

- 在可能的情况下，发出警告而非地图错误
- bug 修复：在某些情况下，触发器选中的单位多于指定数量。例如，如果 a1 中有 3 条巨龙和许多步兵，``(a1 10 dragon footman)``\ 会选中 3 条巨龙和 7 个步兵。


1.3.5
------

对于多人游戏，本版本需要：

- 客户端：1.3.5 或更高
- 服务器：1.2-c12 或更高

相对 1.3.4 的变化：

- bug 修复：无法保存带地形的游戏
- 修复：如果命中击杀了目标，则命中音效不会播放
- 修复：如果格子中没有足够空间创建单位，游戏会卡死

国际化：

- 将所有 tts.txt 文件转换为带 BOM 签名的 UTF-8。编码仍在第一行显式定义为 UTF-8。BOM 签名可能有助于某些文本编辑器自动选择 UTF-8。
- 对于 tts.txt 以外的文本文件（rules.txt、style.txt 等）将始终使用 UTF-8（或 ASCII）
- 更新了西班牙语翻译（感谢 Oscar Corona）


1.3.4
------

对于多人游戏，本版本需要：

- 客户端：1.3.4 或更高
- 服务器：1.2-c12 或更高

相对 1.3.3 的变化：

- 可能修复了更多情况下的语音问题（如果你仍无法启动客户端，请报告）
- 恢复了存档与读档（似乎可以工作，但请务必小心）
- 为「aggressive computer 2」恢复了无限资源和科技（更有趣）

多人游戏：

- 客户端会记住此前下载的服务器列表，并在元服务器暂时宕机时使用它
- 在「输入服务器的 IP 地址」中，输入空 IP 地址会选择你自己的电脑（无需输入「localhost」）
- 独立服务器：移除了 pygame 依赖

界面：

- 控制台命令：「a u_recall」会为当前玩家添加召回升级
- 小 bug 修复：界面不会跟随运输工具内的单位（如果该单位在被运输前处于跟随模式）

国际化：

- 更新了意大利语翻译（感谢 Luigi Russo）

主线战役：

- 新增了第 12 章，一张展示密林如何运作的小地图（规则是：「两片密林之间的任何通路都被封锁」）

提示：要快速检查你已经玩过的战役中某一章的改进：

- 按 Escape 下方的「控制台」键，再按「v」和 Enter 立即取胜
- 或编辑 user/campaigns.ini：例如在 [single_campaign] 中写「chapter = 12」


1.3.3
------

对于多人游戏，本版本需要：

- 客户端：1.3.3 或更高（如果兼容）
- 服务器：1.2-c12、1.3.0、1.3.1、1.3.2、1.3.3 或更高（如果兼容）

相对 1.3.2 的变化：

- bug 修复：单位在使用需要靠近的能力（致命迷雾、驱魔……）后不会停下，会继续移向敌人……
- bug 修复：游戏会为以施法者为中心的能力（例如：扶起亡灵）要求一个目标
- bug 修复：无法从低地看到水（例如在地图 jl7 中）

地图界面应该感觉更自然：

- 如果你控制的是飞行单位，在地图上移动不会引发碰撞
- 如果你正在定义召回（例如）命令的目标，在地图上移动不会引发碰撞
- 移除了水域与低地之间的碰撞

密林：

- bug 修复：密林被清除时会创建通路（即使之前并没有任何通路）
- 现在森林只要拥有至少 7 棵树木就算密林（原为 3 棵）
- 多人地图 8：更新（7 棵树木）并改进（更快的经济）
- 编辑器：更新了地形调色板（至少 7 棵树木即为密林）

国际化：

- bug 修复：含非 US-ASCII 字符的地图在默认使用 GBK 或 UTF-8 的平台上无法读取（现在地图始终按 UTF-8 读取，错误以「?」替换）
- 将以下地图转换为 UTF-8：bs2、can1、qc1、qc2 和 qc3
- 更新了波兰语翻译（感谢 Patryk Mojsiewicz）

主线战役中的微小变化：

- 第 9 章：随着「致命迷雾」bug 的修复，死灵法师应该更容易应付了
- 略微改进了第 5 章和第 10 章

提示：要快速检查你已经玩过的战役中某一章的改进：

- 按 Escape 下方的「控制台」键，再按「v」和 Enter 立即取胜
- 或编辑 user/campaigns.ini：例如在 [single_campaign] 中写「chapter = 11」


1.3.2
------

相对 1.3.1 的变化：

主要变化：

- 「选择服务器」菜单将包含任何具有兼容服务器版本的服务器（不仅是相同版本），这样服务器就不必那么频繁地更新
- 允许版本不同但兼容的客户端一起游玩
- 「最近的」服务器会在「选择服务器」菜单中优先显示（响应延迟最小的服务器）
- 检查服务器是否可用所花的时间会在「选择服务器」菜单中标明（以毫秒表示）以便比较
- 不可用的服务器不会出现在「选择服务器」菜单中

次要变化：

- 略微降低了 server.log 的冗长程度
- 改进了独立服务器指南（不过仍不完美）
- 在文档中加入了「版本说明」


1.3.1
------

相对 1.3.0 的变化：

- 可能已修复：游戏在 Windows 7 上无法启动（ImportError: DLL load failed while importing _socket）
- 修复：有时在删除「appdata\\local\\Temp」中的「gen_py」文件夹之前游戏无法启动（AttributeError: module 'win32com.gen_py...' has no attribute 'CLSIDToClassMap'）
- 修复：vcruntime140.dll 可能缺失
- 修复：无法获取服务器列表
- 修复：按 A 会像以前一样工作，按 Control+A 则只选择未激活的命令


1.3.0
------

相对 1.2-c12 的变化：

主要变化：

- 只有墙和大门可以建在出口上（或任何「仅可建在出口上」的建筑）
- 现在塔楼只能建在子格子的中心，且每个子格子只能有一座塔楼。塔楼的位置可以通过几种方式选择：

  - 在缩放模式下：选择当前子格子（必须空闲）
  - 在格子模式下：选择任意空闲子格子，从中央那个开始
  - 如果选中了任何对象：选择其所在的子格子（必须空闲）

- 现在屏幕阅读器是默认的 TTS

技术变化：

- 迁移到 Python 3
- 用 accessible_output2 替换了所有 TTS（已打补丁以支持 Linux）

修复的 bug：

- 无法控制编组中被复活的单位
- 一个为消灭入侵者而推迟建造或采集的工人不会回到其任务，而是就地完成
- 单位能从下方看到高台
- 单位无法对角看到
- 无法选择一个格子作为建造大门的目标（会改选一个空闲出口）

界面改进：

- 缩放模式：在未选择特定目标的情况下确认建墙（或建门）命令，会自动选择本地出口（如果它未被封锁）
- Tab 会优先选择任意敌人
- 在选中目标时按 Escape 会选择当前格子
- bug 修复：现在进入或退出缩放模式会把子格子或格子选为目标（而非保留已选目标）
- 在一些消息中加入了逗号（以提高清晰度）
- 更简短的敌情摘要
- bug 修复：会说「建筑工地」而不说建筑类型
- bug 修复：在缩放模式下，建筑的默认命令没有把集结点设到子格子，而是设到了格子
- bug 修复：暂停的游戏无法退出
- bug 修复：按空格键会告知确切的命令，即使一些单位有不同的命令（这对于检查有多少工人在采集黄金、木材等非常有用（按 D）。也可用于了解编组中有多少单位在移动、有多少已到达。按 Control + Shift + S 会给出士兵和工人命令的完整摘要。）
- 在建造模式下，Tab 会在出口之前先选择草地
- 巡逻命令的描述会概述所有途经点
- bug 修复：按 Tab 会选中被封锁的出口
- bug 修复：不再可能在同一出口上建造另一堵墙
- 缩放模式：如果在某个子格子上确认了建造命令却找不到可建造的土地，将抛出错误（而不是去其所在格子中搜索可建造的土地）
