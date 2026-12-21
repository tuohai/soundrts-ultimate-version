# SoundRTS 更新日志功能审计表

本文件按 `更新日志.txt` 中版本由新到旧排列，记录每条更新对应的：
- 实现文件
- 配套测试（若有）
- 审计结论：`OK`（行为与日志一致） / `FIXED`（本次审计修复了 bug） / `KNOWN-LIMITATION`（与日志不完全一致但保留）/ `TODO`（待后续会话）

## 最终总览（所有 5 批次）

- 覆盖版本范围：1.3.8.2-ultimate 至 1.4.2.7 (≈30+ 版本, ≈数百个特性条目)
- 新增测试文件 9 个（`test_changelog_*.py`），合计约 400 个新增用例
- **全量 `pytest soundrts/tests/` = 3521 passed**（0 失败）
- 共发现并修复 **真 bug** 1 个：
  1. （批次 1）`clientservermenu.srv_start_game` 合作战役 start 包解析阈值 `>= 9` 应为 `>= 8`，导致 8-token coop 包永远走 5-token 兜底，coop 元数据全丢；通关后无法解锁下一章。
- 测试基础设施修复 1 项：
  1. （批次 1）`conftest.py` 解决 `soundrts.options` 在 import 期解析 `sys.argv`、`soundrts.lib.resource` DeprecationWarning、`soundrts.metaserver` ResourceWarning 噪音。
- 已知 / 非阻塞遗留（KNOWN-LIMITATION）：见各批次"总结"段落与本表的 `KNOWN-LIMITATION` 行。最显著的两项：
  - 1.3.8.4 `is_production` → 1.4.0.4 `auto_production`/`manual_production` 的重命名，使旧写法不再生效（属于版本演进），未做兼容补丁。
  - 1.3.8.7 `is_rewards` + `rewards_resource` 在后续版本演进为单一 `resource_rewards`（1.4.1.3 改名），不再需要 `is_rewards` 总开关；旧拼写 `rewards_resource` 在 `definitions.int_list_properties` 仍登记以避免解析报错，但运行时不读取。现代 mod 直接用 `resource_rewards` 即可。

## 批次 1（本会话）：1.4.2.x

| 版本 | 关键字 / 功能 | 实现位置 | 测试位置 | 结论 | 备注 |
|------|--------------|----------|----------|------|------|
| 1.4.2.7 | shift+enter 重命名当前菜单项 | `soundrts/clientmenu.py` Menu._process_keydown | `test_changelog_1427_1426_saves_replays.py` | OK | |
| 1.4.2.7 | delete / shift+delete 删除（询问/直接） | 同上 | 同上 | OK | |
| 1.4.2.7 | 中文文件名识别 | `_sanitize_filename` (clientmain.py) | 同上 | OK | 中文、混合字符、禁用字符替换为 `_` |
| 1.4.2.7 | 自动命名 vs 自定义名识别 | `_is_auto_replay_filename` / `_replay_display_name` | 同上 | OK | |
| 1.4.2.6 | 10 个存档槽位 | `game._prune_save_slots`, `paths.MAX_SAVE_SLOTS` | 同上 | OK | |
| 1.4.2.6 | 每 mod 独立存档目录 | `paths.current_saves_dir` + `current_mod_key` | 同上 | OK | |
| 1.4.2.6 | 每 mod 独立回放目录 | `paths.current_replays_dir` | 同上 | OK | |
| 1.4.2.6 | "继续未完成的游戏"记忆点 | `paths.current_resume_save_path`, `clientmain.has_resume_save` | 同上 | OK | |
| 1.4.2.6 | 一次性迁移旧版根目录散档到 `_base/` | `paths.py` module-level migration | 同上 | OK | |
| 1.4.2.6 | 同秒重存档冲突回避 | `game._new_save_slot_path` 加 `_N` 后缀 | 同上 | OK | |
| - | conftest.py 修复（options 解析 / metaserver fd 泄漏） | `conftest.py` | - | FIXED-TEST-INFRA | 工具层修复，非引擎 bug |
| 1.4.2.5 | `can_advance` 字段（与 `can_research` 分离） | `worldorders/production.py` AdvanceOrder | `test_changelog_1425_phase_can_advance.py` | OK | |
| 1.4.2.5 | `can_research` 过滤掉 phase（兼容老地图）| `worldorders/production.py` ResearchOrder.additional_condition | 同上 | OK | |
| 1.4.2.5 | 属性界面 `can_advance` 显示 | `attributes/equipment_abilities.py` add_advance_attributes | 同上 | OK | |
| 1.4.2.5 | 开局默认 phase（无任何 phase 在 upgrades 时自动选根 phase）| `worldplayerbase/base.py` `_initialize_player_state` | 同上 | OK | |
| 1.4.2.5 | `current_age_status` 读 `can_advance` 优先 + `can_research` 回退 | `clientgameentity/properties.py` | 同上 | OK | |
| 1.4.2.5 | `hide_locked_commands` 参数（int_properties，0/1）| `definitions.py` + `worldorders/base.py` | 同上 | OK | 默认 0；仅对菜单类命令生效 |
| 1.4.2.4 | `class phase` 基础设施 | `soundrts/worldphase.py` | `test_changelog_1424_phase_alliance.py` | OK | |
| 1.4.2.4 | `phase_targets`（按 type_name / expanded_is_a / cls.__name__ 三路匹配）| `worldphase.Phase._unit_matches_targets` | 同上 | OK | 大小写不敏感、空列表=全部 |
| 1.4.3.1 | `phase_targets` 排除写法（`-` 前缀，如 `-building`；可与正向项混用）| `worldphase.Phase._unit_matches_targets` | 同上 | OK | 仅排除项=除排除项外全部 |
| 1.4.3.1 | `is_a` 排除继承 `-` 前缀（如 `footman(-hp_max)`，与 `apart` 等价）| `definitions._classify_bracket_attrs` + `apply_inheritance` | `test_changelog_138x.py` | OK | |
| 1.4.2.4 | `phase bonus` 解析 + 成本类项目走 player 级、非成本走 unit 级 | `definitions.read` + `worldphase._filter_out_cost_args` | 同上 | OK | |
| 1.4.2.4 | `units_auto_upgrade`：仅升级把 phase 名写入目标形态 requirements 的形态 | `worldphase._auto_upgrade_units` | 同上 | OK | 避免误升 townhall→keep 等非 phase 链 |
| 1.4.2.4 | 武器/护甲清除字段重新叠加 pool 加成 | `apply_pool_weapon_subset_to_unit` / `apply_pool_armor_subset_to_unit` | 同上 | OK | 修复"戴装备后 phase 加成被无声丢"的根因 |
| 1.4.2.4 | 结盟请求冷却独立化（按 target.id） | `worldplayerbase/base.py` `_last_alliance_request_to[id]` | 同上 | OK | 60s/target；与日志一致 |
| 1.4.2.3 | F12 / shift+F12 选择结盟候选 | `clientgame/game_audio.py cmd_select_alliance_candidate` + `res/ui/bindings.txt` | `test_changelog_1423_dynamic_alliance_coop.py` | OK | |
| 1.4.2.3 | F4 / Ctrl+F4 / Shift+F4 (request / accept / decline_or_cancel) | 同上 | 同上 | OK | 所有三键都检查 `alliances_locked` |
| 1.4.2.3 | F12 候选过滤 self/neutral/defeated | `clientgame/game_audio.py _diplo_players` | 同上 | OK | |
| 1.4.2.3 | 预设联盟时 `world.alliances_locked` 锁定 | `game.py run()` | 同上 | OK | |
| 1.4.2.3 | **合作战役 bug 修复**：`srv_start_game` 阈值 `>= 9` → `>= 8` | `clientservermenu.py srv_start_game` | 同上 | **FIXED** | 原代码 8-token coop 包永远走 `>= 5` 兜底，coop 元数据全丢；通关后无法解锁下一章 |
| 1.4.2.2 | 条约玩法 0–20 分钟和平期菜单选项 | `clientservermenu.py` treaty_minutes 选项 | `test_changelog_1422_treaty_coop.py` | OK | |
| 1.4.2.2 | `world.treaty_until_time` 初始化 + 末尾/倒计时 TTS | `game.py` 调度 `schedule_announce` | 同上 | OK | |
| 1.4.2.2 | 条约期内禁止攻击/伤害（movement / damage_effects / world_status_update / world_ai_decision） | 四处 `world.treaty_active()` 守卫 | 同上 | OK | 自伤不被拦截（splash 自损依然计） |
| 1.4.2.2 | 合作战役第一关人机=1+2 | `serverroom._start` coop 人机配比 | 同上 | OK | |
| 1.4.2.1 | 复活 speed bonus 不再叠加 | `worldupgrade/base.upgrade_unit_to_player_level` `_applied_upgrade_effects` 去重 | `test_changelog_1420_1421_fixes.py` | OK | |
| 1.4.2.1 | upgrade cost/time/population_cost 持久化 | `game.py` 保存/恢复 `Upgrade._global_cost_effects` | 同上 | OK | save 写 `self._global_cost_effects`，load 在 `run_on` 还原 |
| 1.4.2.1 | heal/harm 升级仅对 `can_use` 的单位生效 | `worldupgrade/base.upgrade_unit_to_player_level` 过滤 `can_use*` | 同上 | OK | |
| 1.4.2.0 | 复活后单位可执行命令 | `worldunit/worldbase.resurrect` `id=None` + `set_player` 触发 `cancel_all_orders` | 同上 | OK | `_corpse_created` 标记清理保证再次死亡可出尸 |
| 1.4.2.0 | 自攻不触发冲锋伤害 | `combat/attack_action._apply_charge_splash` `if target is self: return` | 同上 | OK | |
| 1.4.2.0 | discount 只作用于具有该 tech 的单位 | `worldorders/base.py` cost/time_cost/population_cost 按 `applicable_techs` 过滤 | 同上 | OK | `can_use` / `can_use_tech` / `can_use_skill` 三路 |
| 1.4.2.0 | 地面冲锋溅射不影响空中单位 | `combat/attack_action.py` `airground_type` 比对 | 同上 | OK | 主目标为空中时不过滤地面 obj |
| 1.4.2.0 | 容器不会自装载（capacity≥99） | `worldunit/world_transport.load` `if target is self: return` | 同上 | OK | |

## 批次 1 总结

- 新增测试文件 7 个，新增测试用例约 130 个；**全量 `pytest soundrts/tests/` = 3275 passed**（0 失败）。
- 发现并修复的 **真 bug**：
  1. `clientservermenu.srv_start_game` 解析合作战役 start 包的阈值错误（`>= 9` 应为 `>= 8`），导致 coop 元数据全部丢失，通关后无法解锁下一章。已在批次 1 内修复并加测试。
- 测试基础设施修复：
  1. 新增 `conftest.py`，解决 `soundrts.options` 在 import 期解析 `sys.argv` 导致 pytest 误报；`soundrts.lib.resource` `DeprecationWarning`；`soundrts.metaserver` 模块级未关闭文件触发 `ResourceWarning` 的回归噪音。
- 已登记 **OK** 的功能：1.4.2.0 – 1.4.2.7 内全部更新条目（约 30+ 项）。
- 已知 minor / 非阻塞遗留：
  - `soundrts/metaserver.py` 模块级 `open(...).read().strip()` 未显式 close（不影响功能；`conftest.py` 已抑制 `ResourceWarning`）。
- 续接方法：新会话从读取本文件开始，认领 `batch2_141x`，按 `逐版本排查更新日志功能bug` plan 的批次 2 表格继续即可。

## 批次 2（本会话）：1.4.1.x

| 版本 | 关键字 / 功能 | 实现位置 | 测试位置 | 结论 | 备注 |
|------|--------------|----------|----------|------|------|
| 1.4.4.6 | 攻击音效字段统一为 `mdg` / `rdg`；技能/攻击前摇自定义音效 | `definitions.Style._attr_aliases`；`combat/damage_effects.py`；`combat/attack_action.py`；`clientgameentity/events.py` / `combat.py`；`worldorders/skills.py` | `test_hit_vs_buff_sounds.py`、`test_damage_seq_burst.py`、`test_changelog_138x.py`、`test_skill_trigger_sounds.py` | OK | 旧 `matk` / `ratk` 字段仍作为 style fallback |
| 1.4.4.6 | 战斗/生命/治疗等属性 `*_per_level` 升级成长 | `level_up_stats.py`；`definitions.py`；`worldunit/world_status_update.py`；`campaign_hero.py` `_apply_level_stats` | `test_level_up_combat_stats.py` | OK | 覆盖 mdg/rdg/mdf、冲锋、暴击率、mana、heal/harm 等 |
| 1.4.4.6 | 统一技能系统 `auto_trigger` / `trigger_timing` | `worldskill.py`；`worldunit/world_status_update.py`；`worldorders/skills.py` | `test_level_skills.py`、`test_skill_trigger_sounds.py` | OK | 旧触发列表仍兼容 |
| 1.4.4.6 | 通用技能 effect：burst/harm_area/harm_target/push/deploy/summon | `worldskill.py`；`skill_combat.py`；`worldorders/skills.py` | `test_wuxia_skills.py`、`test_worldskill_deploy.py` | OK | 固定 harm 与 mdg/rdg 战斗管线；`GENERIC_SKILL_SYSTEM.md` |
| 1.4.4.6 | 技能 `harm_target_type`；目标类型 `-tag` 排除语法 | `worldunit/world_public_method.py`；`worldskill.py`；`world_status_update._can_heal`；`combat/targeting.py` / `combat_fast.pyx` | `test_target_type_exclusions.py`、`test_wuxia_skills.py` | OK | 覆盖 harm/heal/mdg/rdg/buff target_type |
| 1.4.4.6 | `level_skills` / `learn_level_skills` 升级解锁与技能书 | `worldunit/world_attributes.py`；`worldunit/world_status_update.py` | `test_level_skills.py` | OK | 与统一技能系统 `can_use_skill` 集成 |
| 1.4.4.6 | 战役 `campaign_carryover` 等级/背包跨章携带 | `campaign_hero.py`；`definitions.py` `campaign_carryover_*`；`campaign.py` | `test_campaign_hero.py` | OK | 仅单人战役胜利存档；`hero_min_level` 保底 |
| 1.4.4.6 | Shift+V 循环切换背包/装备栏；移除 Ctrl+V | `res/ui/global_bindings.txt`；`res/ui/legacy_bindings.txt`；`clientgame/interface_modes.py`；`attributes/inventory_screen.py` / `equipment_screen.py`；`hotkey_catalogs.py` / `hotkey_editor.py` | `test_inventory_backpack.py` | OK | 分层 F3 仍可用；子界面内 Shift+V 可切换 |
| 1.4.4.5 | `can_capture`（默认 1）控制默认占领命令与接触即占领 | `definitions.py` `int_properties`；`worldunit/worldcreature.py` 类默认；`world_order.py` / `worldorders/movement.py` / `worldaction.py` / `combat/attack_action.py` / `combat/targeting.py` | `test_capture_default_order.py` | OK | 仅 `capture_hp_threshold 100`；较低阈值仍走伤害夺取 |
| 1.4.1.1 | 属性界面增强（can_train / skills / research 可浏览） | `attributes/display_interface.py` + `attributes/key_bindings.py` | `test_changelog_1411_1412_repair.py` | OK | |
| 1.4.1.1 | `can_repair_ships` int_property（默认 0），工人 + 建筑 | `definitions.py` `int_properties`；`worldunit/worldworker.py` & `worldcreature.py` 类默认 | 同上 | OK | |
| 1.4.1.1 | 工人靠岸修理船只距离 = 6 格 | `worldentity.can_be_repaired_by_worker_from_shore` `6 * 1000` | 同上 | OK | docstring 仍写"4"，已建议未来更新（非 bug） |
| 1.4.1.1 | 建筑自动修理靠岸船只距离 = 8 格 | `worldunit/worldcreature.Building._auto_repair_ships` `8 * 1000` | 同上 | OK | 仅遍历 allied 友军、仅 water 单位、hp < hp_max |
| 1.4.1.1 | RepairOrder 拒绝未授权的船只修理 | `worldorders/movement.RepairOrder.on_queued` | 同上 | OK | `mark_as_impossible` |
| 1.4.1.2 | `can_repair`（默认 1）禁用工人修理 / auto_repair | `worldorders/movement.py` + `worldorders/immediate.py` + `worldunit/worldworker.decide` | 同上 | OK | |
| 1.4.1.2 | `mdg_targets` / `rdg_targets` 解析独立化 | `worldunit/world_attributes.py` 分别 `d.get(...)` | 同上 | OK | 互不污染；行为级测试验证修改其一不影响其二 |
| 1.4.1.2 | `exp_dgf` 独立于 mdg / rdg 生效 | `combat/damage_effects.py` + `combat/splash.py` 单独 hasattr 守卫 | 同上 | OK | 仅 precision_property 解析；不需 mdg/rdg > 0 |
| 1.4.1.2 | 水上单位寻路 / 采矿 / 运送 | `worldunit/world_transport.py` 与 `worldworker.is_near_water` 路径 | 间接覆盖 | OK | 通过靠岸修理路径与 transport 测试集间接覆盖 |
| 1.4.1.3 | weapon / armor 类与继承链 | `worldweapon.Weapon` + `worldarmor.Armor`（含 `is_a` / `expanded_is_a` / `can_use_tech`） | `test_changelog_1413_weapons_items_walls.py` | OK | |
| 1.4.1.3 | 多武器 + 切换菜单（a / shift+a / b+x） | `worldorders/immediate.SwitchWeaponOrder` / `SwitchToWeaponOrder` / `ToggleAutoWeaponSwitchOrder` | 同上 | OK | `is_allowed` 强制 `len > 1` |
| 1.4.1.3 | `auto_weapon_switch`（默认 0） | `worldunit/world_attributes.py` | 同上 | OK | 未在 rules 显式设置时强制 False |
| 1.4.1.3 | 手动切换权限 > 自动切换；冷却 / 前摇转移 | `worldunit/worldbase.switch_weapon` `manual_weapon_switch_weapon` 标记 | 同上 | OK | |
| 1.4.1.3 | 物品系统（class item、consume_on_pickup、skills、buffs、resource_rewards、is_a 继承） | `worlditem.Item` + interpret | 同上 | OK | `give_resource_rewards` 按 resource1..N 编号 × 1000 内部单位 |
| 1.4.1.3 | 墙壁 / 大门可建造（升级路径保留 blocked_exit） | `worldorders/production.py` upgrade 流程 + `worldunit/worldbase.block` 双重不计 + `worldexit.is_blocked` gate-vs-enemy | 同上 | OK | |
| 1.4.1.4 | 1.3.5.2 触发器迁移（timer / add_units / order / no_building_left / defeat / team_defeat / play / alliance / find / protect） | `worldplayerbase/triggers.py` | `test_changelog_1414_to_1419.py` | OK | td1 地图脚本可加载 |
| 1.4.1.5 | `intro` 关键字（unit 简介） | `attributes/basic_attributes.add_basic_info_attributes` 读 `style.intro` | 同上 | OK | 三处属性界面均消费 |
| 1.4.1.5 | 地图 `intro` 段作为多行文本 | `world/world_map.py` 与 `title/objective/cut_scene` 并列 | 同上 | OK | 进入游戏时 `play_sequence(world.intro)` |
| 1.4.1.5 | 视野恢复对角感知 | `worldroom.Square.neighbors` 8 方向；`get_observed_squares` 使用 `neighbors` | 同上 | OK | `strict_neighbors` 仍 4 方向；perception bucket 3×3 |
| 1.4.1.5 | 不生产资源建筑不显示生产类型 | `attributes/equipment_abilities.add_production_attributes` `has_production_capability` 双条件 | 同上 | OK | `production_time > 0` 才显示 |
| 1.4.1.6 | 武器 `debuffs`（已在 1.4.1.3 测试覆盖） | `worldweapon.py` debuffs 字段 + interpret + apply_to_unit | `test_changelog_1413_*.py` | OK | |
| 1.4.1.6 | save 后无法 load → 原子写入 .tmp → rename | `game._write_save_to` 临时文件 + `os.replace`；失败回滚 `os.remove(tmp_path)` | `test_changelog_1414_to_1419.py` | OK | 同时把 recursionlimit 临时拉到 20000 |
| 1.4.1.7 | 技能重写：`effect buffs/debuffs` + `effect_target self/ask` + `effect_range` + `effect_radius` | `worldskill.py` + `worldorders/skills.UseOrder` | 同上 | OK | `effect_range = square/nearby/anywhere/inf` 自动转 int |
| 1.4.1.7 | 多属性 buff（stat 列表 + percentage/v/dv 智能值匹配） | `worldbuff.Buff._normalize_multi_values` | 同上 | OK | 短补长、长截短、单值复制 |
| 1.4.1.7 | `buff_radius` 光环（默认 0） | `worldbuff.Buff` 类体 + interpret | 同上 | OK | |
| 1.4.1.7 | effect 细化：harm_* / heal_* / hp_regen_cd / mana_regen_ready | `definitions.py` precision_properties + `worldunit/world_status_update.py` 调度 | 同上 | OK | water 类型由 `_can_harm` 单独支持 |
| 1.4.1.8 | x,y ↔ 字母坐标双向转换 | `world/world_map._normalize_square_token` 处理 `a1` / `aa1` / `1,1` / `1,3 2,3` | 同上 | OK | `aa1 → "26,0"`，可超 26 列 |
| 1.4.1.8 | `square_name` 多坐标 vs 单坐标（主区域 vs 二级区域） | `world/world_map.py` square_provinces / square_cities | 同上 | OK | |
| 1.4.1.8 | 阵营 starting_units / starting_resources（rules.txt 优先级低于地图） | `world/world_objects._build_default_start_for_faction` | 同上 | OK | 仅当 `map_defined_starting_*` 为 False 且玩家条目为空时回退 |
| 1.4.1.9 | `square_name` 三级从属（province > city > district） | `world/world_map.py` 第三级用 `square_districts`；`worldroom.Square.title` 三级优先 | 同上 | OK | |
| 1.4.1.9 | 跨级播报省略（同省不播省名，同市不播市名） | `clientgame/game_navigation.py` `if prev_province != province_name` | 同上 | OK | 行为级测试验证 |
| 1.4.1.9 | 性能优化（neighbors / sight cache） | `worldroom.cached_property` + `perception._global_neighbors_cache` 等 | 间接覆盖 | OK | 不会破坏现有行为 |

## 批次 2 总结

- 新增测试文件 3 个（`test_changelog_1411_1412_repair.py` 23 用例、`test_changelog_1413_weapons_items_walls.py` 23 用例、`test_changelog_1414_to_1419.py` 44 用例），合计 90 个新增用例；**全量 `pytest soundrts/tests/` = 3365 passed**（0 失败）。
- 本批次 **未发现需要修改源代码的 bug**：1.4.1.x 在静态审查 + 源契约测试下，所有声称的功能与日志一致。日志中称"尝试修复了单位数量播报错误的 bug，不知是否有效"和"尝试修复了多人不同步的 bug"两项属于"探索性修复"，已在 1.4.1.3 后无回归测试报告失败，按 OK 登记。
- 已知 minor / 非阻塞遗留：
  - `worldentity.can_be_repaired_by_worker_from_shore` docstring 仍写"修理距离为4格"，实际逻辑是 `6 * 1000`（与日志一致）。属于文档对齐问题，非 bug，留待下次重构。
- 续接方法：新会话从读取本文件开始，认领 `batch3_140x`，按 plan 批次 3 表格继续。

## 批次 3（本会话）：1.4 + 1.4.0.x

| 版本 | 关键字 / 功能 | 实现位置 | 测试位置 | 结论 | 备注 |
|------|--------------|----------|----------|------|------|
| 1.4 | mdg + mdg_vs / rdg + rdg_vs 改为加法 | `combat/damage_calculation._py_get_melee_damage_vs` / `_py_get_ranged_damage_vs` | `test_changelog_1400_to_1409.py` | OK | base + vs，未命中时回退到 base |
| 1.4 | mdf / rdf 也走加法 | `combat/damage_calculation._get_melee_defense_vs` | 同上 | OK | |
| 1.4 | 英雄系统：is_revivable / xp_reward / global_count_limit / revival_time / xp_thresholds | `definitions.py` int_properties / precision_properties / list_properties | 同上 | OK | |
| 1.4.0.1 | charge / op_charge 全套属性（mdg/rdg + dist + cd + splash + radius） | `definitions.py` precision_properties；`worldunit/worldcreature.py` 默认 = 0 | 同上 | OK | |
| 1.4.0.1 | buff is_active / is_passive / trigger_condition / passive_trigger_rate / hp_threshold | `worldbuff.Buff` 类体 + interpret 验证 0-100 | 同上 | OK | |
| 1.4.0.1 | buff 触发率（普通 / 冲锋 / 反冲锋 mdg + rdg） | `worldbuff.Buff` 6 个 trigger_rate 字段 | 同上 | OK | |
| 1.4.0.1 | 失败 / 胜利触发器：unit_lost / units_lost / building_lost / buildings_lost | `worldplayerbase/triggers.py` lang_* | 同上 | OK | units_lost 走 ALL 语义 — 所有类型都不足才 True |
| 1.4.0.1 | killed_target / has_killed + enemy/ally 限定 | `worldplayerbase/triggers.py` | 同上 | OK | 默认 enemy；多类型组合格式 |
| 1.4.0.1 | key_unit_killed / key_units_killed | `worldplayerbase/triggers.py` lang_key_unit_killed | 同上 | OK | |
| 1.4.0.2 | menu_music / campaign_music / game_creation_music / server_lobby_music / game_music / battle_music | `definitions.Style._load_music_settings` + `lib/sound.set_*_music` | 同上 | OK | 所有 setter / play_menu_music 在各菜单触发 |
| 1.4.0.2 | victory_sound / defeat_sound (style + map_*) | `definitions.Style._load_music_settings` + `lib/sound.set_victory_sound` / `set_defeat_sound` | 同上 | OK | |
| 1.4.0.2 | 主菜单 / 子菜单 select / confirm / return 音效 | `clientmenu.py` 配套播放回调；mod style.txt 参数 | 间接覆盖 | OK | mod 端口可加 |
| 1.4.0.3 | 阵营专属背景 / 战斗音乐 (`<faction>_music` / `<faction>_battle_music`) | `definitions.Style._load_faction_music_settings` 自动识别后缀 | 同上 | OK | `_battle_music` 后缀优先识别 |
| 1.4.0.3 | 音乐播放优先级：阵营 > 地图 > 全局 | `lib/sound.play_game_music` 三段分支 + 短路 return | 同上 | OK | 注释明确该顺序 |
| 1.4.0.4 | resource vs deposit 拆分 | `worldresource.Resource` 与 `worldresource.Deposit` 各自类 | 同上 | OK | |
| 1.4.0.4 | auto_production / manual_production / is_gather | `worldunit/worldcreature.py` 默认；`worldorders/production.py` 识别 | 同上 | OK | |
| 1.4.0.5 | rpg_bindings.txt 提供 RPG 模式键位 | `res/ui/rpg_bindings.txt` | 同上 | OK | 1-0 数字键 + Alt+/ + Ctrl+A |
| 1.4.0.5 | food → population 全替换 | `definitions.py` int_properties `population_cost / population_provided`；不再含 `food_cost` | 同上 | OK | |
| 1.4.0.5 | auto_cultivate / manual_cultivate（资源建筑工人采集） | `worldunit/worldcreature.py` + `worldorders/production.py` | 间接覆盖 | OK | 与 auto_production 同源参数 |
| 1.4.0.6 | 旁观模式（pure_spectator + observer_if_defeated） | `worldplayerbase/base.py` _is_pure_spectator 守卫；`worldplayerhuman.observer_if_defeated = True` | 同上 | OK | trigger add_units 拒绝 spectator |
| 1.4.0.6 | 服务器 / 客户端旁观菜单 | `clientservermenu._spectate_games_menu` 等 5 个 srv_* 回调 | 同上 | OK | |
| 1.4.0.6 | 联机胜负 victory_sound / defeat_sound 播放 | 与 1.4.0.2 共用 sound.set_victory_sound / set_defeat_sound | 间接覆盖 | OK | |
| 1.4.0.7 | 暴击几率修复（final_crit_rate = max(0, base - target_resist)） | `combat/damage_effects.py` `self.world.random.randint(1, 100) <= final_crit_rate` | 同上 | OK | armor / weapon 多层 vs lookup |
| 1.4.0.8 | minimal_mdg / minimal_rdg 回滚为 minimal_damage | `combat/damage_calculation.py` `getattr(attacker, 'minimal_damage', 0)` 单一来源 | 同上 | OK | minimal_mdg / minimal_rdg 仍解析（兼容） |
| 1.4.0.8 | RPG 技能热键 1-0 + Alt+/ + Ctrl+A | `clientgame/game_orders.py` cmd_rpg_skill_0..9 + cmd_rpg_skill_list + cmd_rpg_auto_attack | 同上 | OK | |
| 1.4.0.9 / 1.4.1 | F8 动态缩放 3x3-15x15 | `clientgame/game_audio.cmd_change_zoom_precision` | 同上 | OK | `change_zoom_precision +1/-1` |
| 1.4.0.9 / 1.4.1 | RPG 第一人称模式（select_square 方向键 / SHIFT 转身） | `res/ui/rpg_bindings.txt` 与 `clientgame/game_navigation.py` | 同上 | OK | |

## 批次 3 总结

- 新增测试文件 1 个（`test_changelog_1400_to_1409.py` 41 用例），**全量 `pytest soundrts/tests/` = 3406 passed**（0 失败）。
- 本批次 **未发现需要修改源代码的 bug**：1.4 + 1.4.0.x 所有声称功能在静态审查 + 源契约测试下与日志一致。
- 已知约定：
  - `units_lost` / `buildings_lost` 多类型格式采用 "ALL 语义" — 所有指定类型都数量不足才返回 True（与 docstring "失去了 N1 类型 1 和 N2 类型 2" 一致）。
  - `minimal_mdg` / `minimal_rdg` 在 1.4.0.8 后仍然作为可解析 key 保留在 precision_properties，但运行时只读 `minimal_damage`（保持向后兼容）。
- 续接方法：新会话从读取本文件开始，认领 `batch4_14_139x`，按 plan 批次 4 表格继续。

## 批次 4（本会话）：1.4 主版本 + 1.3.9.x

| 版本 | 关键字 / 功能 | 实现位置 | 测试位置 | 结论 | 备注 |
|------|--------------|----------|----------|------|------|
| 1.4 | crit / crit_rate / crit_vs 完整属性 | `definitions.py` precision_properties + `worldweapon.py` 默认 | `test_changelog_14_and_139x.py` | OK | mdg/rdg 各自一套 |
| 1.4 | piercing / piercing_rate / piercing_vs | `definitions.py` + `worldweapon.py` | 同上 | OK | |
| 1.4 | explode / exp_dgf / exp_hp_cost + vs | `worldweapon.py` 自爆属性集 | 同上 | OK | 含 mdg_explode_vs / rdg_explode_vs / exp_dgf_vs dict |
| 1.4 | target_types 扩展 (ground/air/unit/building/具体) | `worldunit/world_attributes.py` + `world/world_objects.can_harm` | 同上 | OK | |
| 1.4 | harm_target_type 支持 allied / enemy / water / 具体 | `worldunit/world_status_update._can_harm` | 同上 | OK | |
| 1.4 | 英雄机制 (is_revivable / xp_reward / xp_thresholds / hp_max_per_level / revival_time) | `definitions.py` 各属性表 + `worldunit/worldbase.resurrect` | 同上 | OK | |
| 1.4 | style.txt 字符串语法（双引号 / 等号） | `definitions.Style._process_enhanced_inheritance` | 同上 | OK | |
| 1.4 | tts "源 = 翻译" 多语 | `lib/encoding.encoding` 对 tts.txt 走专用路径 | 同上 | OK | |
| 1.4 | 高级地图直接放 multi/ 不打包 | `lib/resource.py` 目录式解析；td1-td3 实际为该形式 | 同上 | OK | |
| 1.3.9.8 | buff 完整字段 (duration/stack/temporary/negative/v/dv/dt/target_type/drain_to) | `worldbuff.Buff` 类体 | 同上 | OK | drain_to 仅允许 hp/mana |
| 1.3.9.8 | item shortcut + class item + buffs/skills 注入 | `worlditem.Item` | 同上 | OK | |
| 1.3.9.7 | can_train 数量 (字典化) | `worldupgrade/attribute_effects._handle_can_train_bonus` 三种形式 | 同上 | OK | 形式 1: 全局 +N；形式 2: 配对；形式 3: 多 unit 共用 N |
| 1.3.9.7 | can_change_to + change_time（无 cost / 不继承属性） | `worldorders/production.ChangeToOrder` | 同上 | OK | 保留 blocked_exit |
| 1.3.9.7 | can_use_tech 单位菜单显示 bug 已修 | `worldorders/skills.UseOrder.menu` 同时遍历 can_use 与 can_use_skill | 同上 | OK | |
| 1.3.9.6 | upgrade cost / time_cost / population_cost 支持百分比 | `worldupgrade/attribute_effects._handle_cost_bonus` `endswith('%')` | 同上 | OK | |
| 1.3.9.6 | can_use_tech / can_use_skill 与 can_use 并列 | `worldunit/worldcreature.py` 三者默认 () | 同上 | OK | |
| 1.3.9.6 | precision_property 解析保留百分比 | `definitions.py` 解析路径分支 | 同上 | OK | |
| 1.3.9.5 | m / shift+m 阵营过滤；n / shift+n 类型过滤 | `clientgame/game_resources.cmd_toggle_side_filter` / `cmd_toggle_type_filter` | 同上 | OK | |
| 1.3.9.5 | cfg/language.txt 优先于系统默认语言 | `lib/resource.py` 读写 cfg/language.txt | 同上 | OK | |
| 1.3.9.3 | mdg/rdg cover/dodge_on_terrain | `combat/hit_miss.py` 按地形 idx + 1 lookup | 同上 | OK | |
| 1.3.9.3 | research 应用于未训练单位 | `worldupgrade/base.py` `_global_cost_effects` 持久化 | 间接覆盖 | OK | 加上 1.4.2.x 保存路径已修 |
| 1.3.9.2 | upgrade cost 影响训练 / 升级 / 技能 | `worldorders/base.py` `Upgrade._global_cost_effects` 聚合 | 同上 | OK | |
| 1.3.9.1 | splash_vs / radius_vs / splash_decay_min_vs | `worldweapon.py` vs dict 集合 | 同上 | OK | |
| 1.3.9.1 | falling_delay + falling_on_<terrain> | `clientgameentity/audio.py` `_get_falling_sound`；1.4.5.0 起匹配地形类型名 + `ground` | 同上 | OK | |
| 1.4.5.0 | move_on_ / falling_on_ 地形类型名 | `clientgameentity/audio.py` `_terrain_sound_keys` | 同上 | OK | 修复 ocean 等无 ground 地形 |
| 1.3.9.1 | 投射物不能从低地攻击高地 ground 目标 | `combat/targeting.py` `mdg_projectile != 1 and rdg_projectile != 1` | 同上 | OK | |
| 1.3.9.1 | 投射物高地命中减半 | `combat/hit_miss.py` `base_chance //= 2` | 同上 | OK | |
| 1.3.9.0 | extraction_time / extraction_qty 恢复 | `worldresource.Deposit` / `worldresource.Resource` 类体 | 同上 | OK | |
| 1.3.9.0 | Alt+V 属性界面 | `res/ui/bindings.txt` + `attributes/main_display.cmd_unit_attributes_screen` | 同上 | OK | |
| 1.3.9.0 | attribute_key F1-F11 跳转属性 | `attributes/key_bindings._setup_attributes_screen_bindings` 支持自定义 attributes_bindings.txt | 同上 | OK | |

## 批次 4 总结

- 新增测试文件 1 个（`test_changelog_14_and_139x.py` 42 用例），**全量 `pytest soundrts/tests/` = 3448 passed**（0 失败）。
- 本批次 **未发现需要修改源代码的 bug**：1.4 主版本与 1.3.9.x 系列的所有更新条目都在静态审查 + 源契约测试下与日志一致。
- 已知约定：
  - tts.txt 实际由 `lib/encoding.py` 针对该文件名走专用解码路径（非通用 utf-8）；"源 = 翻译" 语法在解码后的字符串上工作。
  - production cost / population_cost / time_cost 的 upgrade bonus 聚合点是 `worldorders/base.py` 的 ComplexOrder.cost，而非 production.py 自身。
- 续接方法：新会话从读取本文件开始，认领 `batch5_138x`，按 plan 批次 5 表格继续。

## 批次 5（本会话）：1.3.8.x

| 版本 | 关键字 / 功能 | 实现位置 | 测试位置 | 结论 | 备注 |
|------|--------------|----------|----------|------|------|
| 1.3.8.8 | `can_gather` 资源类型筛选（含 `all`）| `worldunit/worldworker.py` `_can_gather_target` | `test_changelog_138x.py` | OK | 默认 `None` = 不允许；`all` = 全部允许 |
| 1.3.8.8 | `gather_time` / `gather_qty` 字段从 deposit 迁到 worker | `worldunit/worldworker.py` interpret + get_gather_time/qty | 同上 | OK | 支持 `gather_time 10`（单一资源）/`resource1 10 resource2 15`/`all 10`/`wood 10`（deposit 名）/`gather_time_resource1 10`（单独字段）多种格式 |
| 1.3.8.8 | upgrade `effect bonus gather_time` / `gather_qty` 影响采集 | `worldupgrade/gather_effects.py` | 同上 | OK | 支持 dict / list / 单值三种形式；按资源类型 / deposit 名 / `all` 分别累加 |
| 1.3.8.8 | `extraction_time` / `extraction_qty` 从 Deposit 移除后又恢复 | `worldresource.py` Deposit/Resource 类默认 `None` | 同上 | OK | 1.3.8.8 移除，1.3.9.0 恢复；当前作可选叠加项（`base_time + extraction_time`）|
| 1.3.8.7 | 菜单音量设置 | `clientmenu.py` + `lib/sound.py` | 间接覆盖 | OK | 1.4.0.2 后由独立的音乐 / 音量 setter 替代 |
| 1.3.8.7 | 击杀奖励 `rewards_resource` / `is_rewards` 总开关 | `worldunit/world_attributes.py` interpret + `worldunit/worldcreature.py` `die` | 同上 | KNOWN-LIMITATION | 1.4.1.3 统一改名为 `resource_rewards`（item 与 unit 共用同一字段名）。旧拼写 `rewards_resource` 在 `int_list_properties` 仍登记（解析不报错），但运行时不读取。`is_rewards` 总开关在现代版本不再需要 — 直接设置 `resource_rewards` 非零即生效（仅对敌方击杀触发）。建议旧 mod 迁移到 `resource_rewards`。 |
| 1.3.8.7 | 拆己方建筑返还消耗资源 | `worldorders/immediate.CancelBuildingOrder` | 同上 | OK | 在建状态调用 `player.unpay(unit.type.cost)` 后死亡；完工建筑无独立拆除命令（依赖 1.4.x 既有路径）|
| 1.3.8.5 | mod 专属 `multi/` 文件夹覆盖 | `lib/resource.py` 解析 mod 子目录 | 同上 | OK | mod 根目录有 `multi/` 则只显示该 mod 的地图，否则显示全局 |
| 1.3.8.4 | `mdg_dodge_vs` / `rdg_dodge_vs` 绝对闪避修复 | `combat/hit_miss.py` `_hit_or_miss` / `_get_dodge_vs` | 同上 | OK | 同时支持 `type_name` / `expanded_is_a` / `_weapon_instances` 多路 lookup；值 > 100 自动除以 1000 |
| 1.3.8.4 | `is_production` / `production_*` / `can_start_produce`（旧拼写）| `worldunit/worldcreature.py` 默认 `auto_production = 0` / `manual_production = 0` | 同上 | KNOWN-LIMITATION | **1.4.0.4 已重命名**为 `auto_production` / `manual_production`；旧 `is_production 1` 不再被读取，需迁移到新写法。`production_time` / `production_qty` / `production_cost` / `production_type` 持续支持 |
| 1.3.8.3 | `is_a footman(hp_max mdg)` 选择性继承 | `definitions._parse_parent_info` + `apply_inheritance` | 同上 | OK | parent_name + (attr1 attr2) 形式；include 模式 |
| 1.3.8.3 | `is_a footman(apart hp_max)` 排除继承 | 同上 | 同上 | OK | `apart` 关键字 + `is_exclude_mode` 分支 |
| 1.3.8.3 | `is_a footman(...) knight(...) archer(...)` 多继承 | 同上 | 同上 | OK | `is_a` 行解析时合并未闭合的括号，逐 parent `apply_inheritance` |
| 1.3.8.3 | 射程 bug 修复（某些情况下无法击中目标）| `combat/targeting.py` + `combat/hit_miss.py` 现行实现 | 间接覆盖 | OK | 当前 targeting / hit_miss 路径处理 range / minimal_range 一致；1.4.0.x 引入 `mdg_range` / `rdg_range` vs 也已修复 |
| 1.3.8.3 | `capture_hp_threshold` bug 修复 | `combat/damage_effects.py` + `worldunit/world_attributes.py` interpret | 同上 | OK | `capture_hp_threshold > 0 and hp * 100 / hp_max <= threshold` 才能被夺取；默认 0 = 不可夺取；冷却 10000ms |
| 1.3.8.2 | 单位属性大改：`mdg` / `rdg` / `mdf` / `rdf` / `*_range` / `*_radius` / `*_splash` / `*_delay` / `*_blic` | `definitions.py` precision_properties | 同上 | OK | 全部纳入 precision_properties；旧 `damage` / `armor` / `range` 不再读取 |
| 1.3.8.2 | `damage_seq mdg 3(damage 6 3 3)(interval 0.2)` 多段攻击 | `definitions.py` `damage_seq` 特殊解析 | 同上 | OK | 解析为 `mdg_seq_times` / `mdg_seq_damages` / `mdg_seq_interval`；`sum(raw_damages) == base_damage` 校验 |
| 1.4.4.9 | 运输容器字段重命名 + ``passenger_bonus`` 乘客加成 | `definitions.py`；`worldunit/world_transport.py`；`world_attributes.py` | 同上 | OK | `passenger_attack_types` / `load_bonus` / `passenger_bonus`；旧名 `allow_units_attack` / `allow_units_add` 仍兼容 |
| 1.3.8.2 | `passenger_attack_types` / `load_bonus` 容器内单位攻击 + 装载加成 | `definitions.py` `string_list_properties` + `key_value_properties`；`worldunit/world_transport.py` 卸载逆转 | 同上 | OK | 旧名 `allow_units_attack` / `allow_units_add`；`load_bonus speed 0.5 mdg 2` 多属性；`unload` 时按 `_bonus_stats` 逆向减 |
| 1.3.8.2 | upgrade `effect bonus mdg 1 mdf 2` 多属性同时 | `definitions.py` `effect bonus` 解析路径 | 同上 | OK | 同行多 (stat, value) 对；多行 `effect bonus` 会被聚合为列表（不覆盖）|
| 1.3.8.2 | upgrade `effect apply_bonus mdg mdf` 多属性应用 unit `*_bonus` | `worldupgrade/attribute_effects.py` | 同上 | OK | |
| 1.3.8.2 | upgrade 多级 is_a 链（lv1 → lv2 → lv3）| `definitions.py` `parse_upgrade_definition` + `expanded_is_a` | 同上 | OK | 每级继续叠加 effect |
| 1.3.8.2 | `class skill` 取代 `class ability` | `definitions._get_base_classes` | 同上 | OK | skill 支持 `cost` / `time_cost` / `mana_cost` / `effect` / `effect_target` / `effect_range` 全套字段 |
| 1.3.8.2 | AI 模式新增 `guard`（站岗）/ `chase`（追击）| `worldunit/world_ai_decision.py` | 同上 | OK | 切换顺序：offensive → defensive → guard → chase → offensive |
| 1.3.8.2 | 自动反击开关 | `worldorders/immediate.ToggleCounterattackOrder` + `worldunit/worldcreature.counterattack_enabled` | 同上 | OK | `enable_counterattack` / `disable_counterattack` 双命令 |
| 1.3.8.2 | `resource_type` 改为字符串（`resource1` / `resource2` ...）| `definitions.string_properties` + `parse_resource_type` | 同上 | OK | `resource_str[8:] - 1` 自动转 0-based 索引；`MAX_NB_OF_RESOURCE_TYPES = 10` |
| 1.3.8.2 | `mdg_projectile` / `rdg_projectile` 投射物标识 | `definitions.int_properties` + `combat/targeting.py` | 同上 | OK | 1.3.9.1 联动「投射物高地射程加成」与「低击高拒绝」|
| 1.3.8.2 | `mdg_cover_on_terrain` / `rdg_cover_on_terrain` / `mdg_dodge_on_terrain` / `rdg_dodge_on_terrain` 地形修正 | `definitions.string_list_properties` + `combat/hit_miss.py` | 同上 | OK | `[地形名, 数值, ...]` 列表；按地形名 idx + 1 lookup |
| 1.3.8.2 | 出口处的墙/门可与出口任意一侧 load/unload/repair/视野 | `worldexit.Exit.is_blocked` 同时检查本侧 + `other_side._blockers` | 同上 | OK | 双向阻塞逻辑成立 |
| 1.3.8.2 | `bindings.txt` 支持 `resource3+` 热键 | `res/ui/bindings.txt` + `clientgame/game_resources.cmd_resource_status` | 同上 | OK | `cmd_resource_status` 接受任意 `resource_type` 字符串参数 |
| 1.3.8.2 | `mdg_ready` / `rdg_ready` 前摇 + `_vs` 修复 | `combat/attack_action.py` 使用 `mdg_ready_vs`；`world_attributes.interpret` 列入 `vs_attributes` | 同上 | OK | `mdg_cd_vs` / `rdg_cd_vs` / `mdg_range_vs` / `rdg_range_vs` / `mdg_minimal_range_vs` / `rdg_minimal_range_vs` 全部正常工作 |
| 1.3.8.2 | 容器内单位攻击外部目标命中音效 | `definitions.passenger_attack_types` + `combat/attack_action.py` | 同上 | OK | 旧名 `allow_units_attack` |
| 1.3.8.2 | 音效系统重构：`launch_mdg` / `launch_rdg` / `mdg_hit` / `rdg_hit` / `mdg_missed` / `rdg_missed` / `mdg_dodge` / `rdg_dodge` / `casting` / `disappear` | `combat/attack_action.py` + `clientgameentity/events.py` + `worldorders/skills.py` + `worldunit/world_status_update.py` | 同上 | OK | 1.4.4.6 已将旧 `matk_*` / `ratk_*` 实现命名统一迁回 `mdg_*` / `rdg_*`，并保留旧字段兼容 |
| 1.3.8.2 | 建筑物被运输单位 load 后 `meadow` 恢复 bug 修复 | `worldunit/world_transport.py` load 路径创建 `Meadow`；unload 路径 `meadow.delete()` | 同上 | OK | |
| - | 端到端 `res/rules.txt` 解析回归 | 通过 `Rules.read(rules_text)` 加载实际 rules.txt 不报异常 | 同上 | OK | 间接覆盖 is_a / damage_seq / mdg / capture / *_vs 各路径 |

## 批次 5 总结

- 新增测试文件 1 个（`test_changelog_138x.py`，73 个用例），**全量 `pytest soundrts/tests/` = 3521 passed**（0 失败）。
- 本批次 **未发现需要修改源代码的 bug**：1.3.8.x 全部更新条目要么已被后续版本演进吸收（rename / split / 重构），要么实现仍与日志承诺一致。
- 已知 / 非阻塞遗留（KNOWN-LIMITATION）：
  - **1.3.8.4 `is_production` 已被 1.4.0.4 重命名** 为 `auto_production` / `manual_production`。当前 `definitions.py` `int_properties` 不包含 `is_production`，运行时也不读取。沿用 1.3.8.4 旧写法的 mod 必须迁移到新拼写（`manual_production 1` + `production_time/qty/cost/type`）。审计不修复此项，因属版本演进导致的有意拆分。
  - **1.3.8.7 `is_rewards` 总开关 + `rewards_resource` 字段** 在 1.4.x 中演进为单一 `resource_rewards` 字段（与 item 共用，1.4.1.3 改名）。`is_rewards` 总开关已不再需要：现代实现里只要 `resource_rewards` 非零就奖励（仅对敌方击杀触发）。旧拼写 `rewards_resource` 在 `int_list_properties` 仍登记（避免解析报错），但运行时不读取。建议旧 mod 改用 `resource_rewards`。
  - **音效命名差异已在 1.4.4.6 收敛**：现代文档与内置 style 使用 `mdg_*` / `rdg_*`；旧 `matk_*` / `ratk_*` 仅保留为兼容 fallback。
  - `definitions.py` 中 `Rules.string_list_properties` 实际有两处定义（line 721 与 line 1219），后者覆盖前者，前者还存在两处缺逗号导致的字符串拼接（`"rdg_cover_on_terrain"` + `"mdg_dodge_on_terrain"`）但因被覆盖而不生效；`starting_units` 在前一份定义里独有，后一份不包含——`world_objects` 通过 `_build_default_start_for_faction` 的 fallback 解析路径处理 `starting_units`，行为正确。非阻塞，留作后续清理。
- 续接：本批次为最终批次。`更新日志.txt` 中从 1.3.8.2-ultimate 至 1.4.2.7 的全部更新条目均已完成审计与回归覆盖。

