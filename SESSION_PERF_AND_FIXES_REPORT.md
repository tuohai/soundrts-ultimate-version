# SoundRTS 性能优化与缺陷修复报告（完整会话链）

日期：2026-07-13（会话 4–5）；会话 6–7 续写至 **2026-07-15**；会话 8 至 **2026-07-16**；**会话 9（黏目标 menace 坑）2026-07-20**  
原则：**不依赖仓库内旧报告数字；定热点用无头 ≥5 分钟游戏内（cw1），短跑仅作改完回归。**

基准场景（早期会话 1–3 同套 `bench_cw1.py`；会话 6 起主用 `bench_headless.py`）:
- 短回归：`bench_ecs_phase1.py` / `bench_headless --wall-seconds 30`
- 定热点：`bench_headless.py --game-minutes 5|10|30 --wall-seconds 0`（cw1 + 14 AI；会话 8 起用 `beginner`）
- 勿用带窗口 `TrainingGame` + 高倍速做长测（卡速会拉长墙钟）

---

## 会话链一览

| # | 会话 | 时间（约） | 主题 |
|---|------|------------|------|
| 1 | [e42683eb](e42683eb-4499-482e-b724-6223b8553741) | 10:09–11:39 | 独立重测 → 地形 → 敌我/岸线 → decide |
| 2 | [10de733b](10de733b-5f06-4b24-b800-dfbbd5657edf) | 12:30–17:47 | 寻路 → decide/感知多轮 → square_terrain 缓存 |
| 3 | [43461745](43461745-47a4-45d8-a103-bd0d9673c4b0) | 18:04–19:36 | 性能后 AI「不会玩」修复 + 经济/模组化/稳定性 |
| 4 | [b06df39a](b06df39a-0668-4fca-aa58-6242e2e69a2e) | 07-13 23:15–07-14 | 感知空闲节流 → 接战/掉帧权衡 → 战云记忆残留 |
| 5 | [b06df39a](b06df39a-0668-4fca-aa58-6242e2e69a2e) 续 | 07-14 午后 | 增量 spatial buckets / 邻居缓存（刻意避开会话 4 坑） |
| 6 | [b06df39a](b06df39a-0668-4fca-aa58-6242e2e69a2e) 续 | 07-15 | 出口图 A* → 记忆按格索引 → 战斗快照 Cython / batch_see；长测方法论 |
| 7 | 本报告续写 | 07-15 | 部分观察静态配额：溢出补雾记忆 + `_ensure_static_fog_memory`（不必每帧 copy） |
| 8 | 本报告续写 | **07-16** | 14×初级 30min 基线 → 视野并集预筛 + 出口阻挡门控（`batch_see` −57%） |
| 9 | 本报告续写 | **07-20** | **黏目标 / decide 缓存：勿对 menace=0 建筑粘住**（1.4.5.7；见文末专节） |

旧报告 `D_PHASE_2_REPORT.md`（写称约 387.7 s / 0.8x）**仅作历史对照，不当作优化依据**。用户明确要求自行重测后，新鲜基线为 **821.3 s / 0.4x**。

---

## 总墙钟曲线（会话 1–2 实测）

| 节点 | 实时耗时 | 倍速 | avg tick | 相对新鲜基线 821 s |
|------|----------|------|----------|-------------------|
| **独立重测基线** | **821.3 s** | 0.4x | 782 ms | — |
| 地形战斗短路 | 568.9 s | 0.5x | 530 ms | **−30.7%** |
| is_an_enemy / 岸线 / 感知微调 | 555.6 s | 0.5x | 516 ms | **−32%** |
| decide 降频（修 Square.hp bug 后） | ~578 s | 0.5x | ~545 ms | ≈ −30%（局间波动） |
| AI 寻路预筛 | ~628 s* | 0.5x | — | *总墙钟波动；寻路子系统 −53%* |
| decide/can_attack 第二刀 | 571 s | 0.5x | 532 ms | **−30%** |
| 感知 bulk 优化 | 566.5 s | 0.5x | 536 ms | **−31%** |
| chase/黏目标大砍 | **314 s** | **1.0x** | 274 ms | **−62%** |
| 感知增量 + 寻路再压 | **211 s** | **1.4x** | 196 ms | **−74%** |
| square_terrain 类型缓存 | 子系统已压下；整局曾录 262 s（方差） | — | — | 地形查询退出 top30 |

说明：大乱斗局间交火量波动大，单局墙钟会摆动；判断某轮是否成功时，优先看对应子系统的 profile（地形 / 寻路 / decide / 感知），再看墙钟趋势。

---

# 会话 1：独立重测 + 地形 / 敌我 / decide  
会话 ID：`e42683eb-4499-482e-b724-6223b8553741`

### 起点（用户要求）

1. 「帮我看看是否还有性能优化空间」  
2. **「我建议你自己重新测试一下，不要总是按照项目内的报告来」**

### 轮次 A — 独立重测（否定旧报告）

自行跑满 5 min `bench_cw1`，与 `D_PHASE_2_REPORT.md` 对比：

| 指标 | 本次实测 | 旧 D-Phase 2 报告 |
|------|----------|-------------------|
| 实时耗时 | **821.3 s** | 387.7 s |
| 倍速 | **0.4x** | 0.8x |
| avg tick | **782 ms** | 363 ms |

结论：当时机器上实际约比旧报告慢 **2.1×**，旧数字不能当现状。

新鲜 profile 热点（tottime 量级）：

| 子系统 | 占比 | 要点 |
|--------|------|------|
| **地形** | ~17% | `_get_terrain_unit_modifier` cum ~151 s / 790 万次；规则几乎无战斗地形 vs，纯空转 |
| 感知 | ~16% | 仍重 |
| decide | cum ~405 s | `can_attack` 等反复调用 |
| 寻路 | ~8% | |
| is_an_enemy / allied | ~7% | 千万级调用 |

### 轮次 B — 地形战斗热路径短路 + 缓存

**改动：**
1. `any_terrain_defines`：无相关地形战斗属性时直接跳过修正  
2. 缓存 `is_terrain_def` / `terrain_property`（`rules.load` 清空）  
3. 攻击者地形类型按 place/x/y 缓存  
4. 空 subcell overlay 时不算格子索引  

**文件：** `square_terrain_rules.py`、`subcell_terrain.py`、`damage_calculation.py`、`hit_miss.py`、`worldentity.py`、`definitions.py`、`test_terrain_lookup_cache.py`

**实测：** 821.3 → **568.9 s（−30.7%）**；`_get_terrain_unit_modifier` cum **151 → ~12 s**。

### 轮次 C — is_an_enemy / 感知 / 岸线

**改动：**
1. `is_an_enemy`：无 allied_control 时不查控制器  
2. `known_enemies` 同格命中缓存（原地更新 list，避免 `__setattr__`）  
3. `gather_shore_lands_near` 按格缓存  
4. 战斗地形 import 上提  

**实测：** 568.9 → **555.6 s**（相对最初 −32%）。中间局曾到 600–650 s（战况波动）。

### 轮次 D — decide 降频 + 黏目标（含重要 bug）

**改动：**
1. 进攻/追击间隔 100→150 ms，防御 150→200 ms（Cython 同步）  
2. 已交战且目标仍可打时跳过 chase 全图扫描  
3. `_choose_enemy` 黏住有效目标  

**修掉的 bug：** 把 `action.target` 一律当单位；移动目标常为 Square/坐标 → 约 **6.4 万次**  
`AttributeError: 'Square' object has no attribute 'hp'`，traceback 拖慢约数十秒。用 `is_creature` 判断修复。

**实测（修 bug 后）：** ~578 s；相对最初仍约 −30%。对大乱斗净收益有限，建议下一刀改寻路排序或感知算法。

> **后记（会话 9 / 1.4.5.7）：** 本轮与轮次 H 的「已交战跳过重扫」把**所有**存活 `is_creature` 敌人（含农庄等 `menace=0` 建筑）都粘住了，偏离 1.3.8.1「只对有威胁目标粘住」。玩法上表现为砸农庄时被敌方作战单位打死也不换目标。详见文末「会话 9」专节——**以后再抠 decide 时勿把 `menace>0` 守卫删掉。**

---

# 会话 2：继续优化（寻路 → decide → 感知 → 地形查询）  
会话 ID：`10de733b-5f06-4b24-b800-dfbbd5657edf`

用户：「根据上一轮会话继续优化性能」

### 轮次 E — AI 寻路预筛 + A* 内层

**改动：**
1. `_pick_nearest_reachable`：欧氏预排序后按序 A* 至第一个可达  
2. A* 用 `is_an_exit` 替代 `hasattr(is_blocked)`  
3. 寻路缓存桶放宽；`next_stage` 一次取 `(exit, dist)`  
4. 感知减少中间 list；强制全量刷新 2→3 s  

**子系统：** `_shortest_path_to` cum **77 → 36 s（−53%）**；`is_blocked` 约 **570 万 → 300 万**。  
**整局墙钟：** 曾录 ~628 s（本局 `can_attack` 几乎翻倍）；矿点全量 A* 排序热点消失。

### 轮次 F — decide / can_attack / is_an_enemy 第二刀

**改动：**
1. `is_an_enemy`：无 orders 时跳过 `_player_ordered_attack_on`  
2. `can_attack`：先判 place/hp；条约检查减 `hasattr`  
3. chase：先扫当前格，有敌人不做视野 BFS  
4. `_choose_enemy`：敌人多时按距离截断再 `can_attack`  
5. 感知增量阈值 8→12  

**实测：** 628 → **571 s（−9%）**；`decide` cum 290→208 s；`can_attack` 90s/450万 → 53s/270万。

### 轮次 G — 感知 bulk 路径

**改动：**
1. 视野未变时复用静态感知  
2. bulk 静态对象封顶 100（优先矿/建筑地）  
3. `blocked_exit is None` 不进 exit_blocker（去掉千万级空调用）  
4. 增量频率按军队规模放宽；玩家组轮转与可见性间隔微调  

**子系统：** `_update_perception` 121→**89 s（−26%）**；`_bulk_visibility_check` 35s → **0.9 s**；`_exit_blocker_visible` 780万次 → **1197 次**；`_bulk_memorize` 13→0.5 s。  
**整局：** 571 → **566.5 s**（墙钟持平，子系统已轻）。

### 轮次 H — chase / 黏目标大砍（最大一跳）

**改动：**
1. `is_an_enemy`：仅队首强制 attack/go 才查 ordered attack  
2. chase：只扫当前格+邻格，去掉全视野 BFS  
3. 已交战同格轻量校验，少跑 `can_attack → near_enough`  
4. `can_attack` 超距快速拒绝  

**实测：** 566 → **314 s（−45%）**，倍速 **0.5x → 1.0x**；相对最初 **−62%**。  
`decide` cum 260→36 s；`known_enemies` 1990万→264万；`is_an_enemy` 2160万→241万；`can_attack` 412万→约55万。

> **不变量（会话 9 补记）：** 「已交战 early-return」**必须**带 `menace > 0`。对作战单位粘住仍是性能热点正确做法；对农庄/市政厅等零威胁建筑粘住是正确性回归。决策缓存恢复攻击目标时同样只允许 menace>0。

### 轮次 I — 感知增量 + 寻路再压

**改动：**
1. 有移动走增量（人多按 id 截断）；强制全量 3→5 s  
2. 敌方哈希去掉每帧 frozenset 生成器  
3. 联盟视野缓存命中不再 `.copy()` 大方格集合  
4. bulk 少做整表双排序  
5. 寻路：邻格直连出口快路径；缓存桶 2→3 s  
6. Computer2：按感知版本缓存排序后的 targets  

**实测：** 314 → **211 s（−33%）**，倍速 **1.0x → 1.4x**；相对最初 **−74%**。  
`_shortest_path_to` 31→15 s。

中间用户报过感知/`_update` 相关 ERROR 与 “Will move the real object instead of its memorized version” 警告；会话内做过排查/收敛（详见该会话记录）。

### 轮次 J — `square_terrain_entries_for_type` 类型级缓存

用户纠正优先目标后专攻地形查询。

**改动：** `_SQUARE_TERRAIN_ENTRIES_CACHE`；miss 用 `rules._val`；`clear_terrain_lookup_caches` 一并清空。

**子系统：** `square_terrain_entries_for_type` 从 top30（~6.9s tot）掉到 ~0.3s；`winning_building_land_terrain_entry` cum 9.6→4.3 s。  
整局墙钟曾录 262 s（方差）；地形查询本身已压下。

---

# 会话 3：性能后 AI 修复与工程改进  
会话 ID：`43461745-47a4-45d8-a103-bd0d9673c4b0`

背景：性能优化后「电脑不会玩」——根因多为 AI 命令/经济链路缺陷，不一定是性能补丁直接改坏玩法。

### 3.1 兵营造不出来（m2 + 8 初级）

- **因：** imperative `auto_explore` 挡住 `build`；`_nb_in_production` 把卡住的 build 算作在产  
- **修：** 征用建造前 `stop` explore；只计活跃生产 + 工地  

### 3.2 有马厩无骑士（农庄食物）

- **因：** 只采金/木，不采农庄；农庄满后耕种暂停  
- **修：** 按资源缺口选目标；缺食物改派农民采农庄  

### 3.3 `_get` 异常二次崩溃

- **因：** `for type in types` 遮蔽内置 `type`，`type(e)` 变成构造单位  
- **修：** 变量改名 `wanted`；日志用 `e.__class__.__name__`  

### 3.4 伐木场 RecursionError

- **因：** 缺木 → ensure lumbermill → 再 get lumbermill 死循环  
- **修：** 已有可存该资源的建筑则不强造专用仓；`get` 重入保护；安全日志  

### 3.5 侦察播报 `place is None`

- **修：** 空 place 不入 scout 集合；播报跳过无效地点  

### 3.6 铸币场金币不拾取

- **因：** 产出地面 `gold_coin`，AI 只会 gather  
- **修：** 优先/改派 `pickup` 带 `resource_rewards` 的地面物品  

### 3.7 经济类型去硬编码（模组）

- 工人/主基地/住房/仓库/产粮产金/船坞/运输船/战舰/城门改为**属性发现**  
- `ai.txt` 仍用 `equivalent()` 作计划语义标签  

### 3.8 `is_very_dangerous` + `Inside`

- **因：** `_previous_square` 为容器内部，误当 Exit 访问 `other_side`  
- **修：** Inside→outside；缺属性安全返回  

### 本会话相关测试（摘要）

`test_ai_barracks_auto_explore.py`、`test_ai_type_discovery.py`、`test_scout_info_items.py`、`test_is_very_dangerous_inside.py`、`test_ai_naval_m3.py` 等。

---

# 会话 4：感知空闲节流副作用（接战失灵 + 战云残留）  
会话 ID：`b06df39a-0668-4fca-aa58-6242e2e69a2e`  
时间：2026-07-13 夜 — 2026-07-14

背景：前几轮为压感知成本，在 `_update_perception_and_memory` 引入「己方未移动则跳过全量感知、只做轻量记忆清理」，并拉长空闲强制全量间隔。这些优化修快了大乱斗，但直接造成**同格接触反应变慢**和**雾中记忆清不干净**。

---

### 4.1 空闲 AI 同格挨打不还手

**现象：**  
人类骑士从 z5 进 b3 时，站在该格的电脑骑士长时间不进 `perception`、不选目标，表现为站着挨打 / 不接战。

**原因（性能优化直接导致）：**
1. 己方单位位置未变 → `_update_perception_and_memory` 走 idle skip，**不**跑 `_update_perception`。  
2. 入侵者踩进己方格不会改「己方位置 hash」，因此 AI 要等**空闲强制全量**才把同格敌人写入 `perception`。  
3. 强制间隔在本分支一度被拉到 **5 s**（上游 1.4.5.2 约为 **2 s**），接战延迟肉眼可见。  
4. `_choose_enemy` 原先只信 `known_enemies(place)`（依赖 perception），同格真实敌人被挡住。

**修复方案（保留）：**

| # | 改动 | 文件 |
|---|------|------|
| 1 | 空闲路径上若己方格出现**未感知敌意单位** → `contact_force`，立刻作废静态缓存并走完整/增量感知 | `worldplayerbase/perception.py`（`_unseen_hostile_on_owned_squares`） |
| 2 | 空闲强制全量兜底：**5 s → 1 s** | 同上（`needs_forced_update >= 1000`） |
| 3 | `_choose_enemy`：同格且 `known_enemies` 为空时，直接扫 `place.objects` 选可打敌人 | `combat/targeting.py` |

**测试：** `soundrts/tests/test_idle_ai_contact_reaction.py`（z5 式：idle 骑士必须在数 tick 内感知并进攻同格入侵者）。

**手测：** 重启后人类 z5→b3，敌方骑士应马上接战。

---

### 4.2 接战后性能明显下降（权衡与回退）

**现象：**  
4.1 修好后大图掉帧感加重，用户「好纠结」。

**原因：**  
真正接战只需要「同格未见敌立刻可见」；把**全局空闲强制全量**从 5 s 压到 **1 s** 后，每个 idle 玩家约每秒都跑昂贵的 `_update_perception`。历史 profile 里全量感知本身就很重（如 cw1 上 `_update_perception` 曾到数十秒级 tottime），1 s 强制等于持续放大这条路径。

**尝试过的折中（已回退）：**
- 同格**廉价注入**（只 `perception.add`，不跑全量）+ 强制间隔拉回 **2 s**。  
- 测试 `test_idle_ai_contact_reaction` 可通过，但用户体感「差不多，还是改回去」。

**当前落地（用户指定）：**  
恢复 4.1 方案——`contact_force` 触发全量/增量 + 空闲强制 **1 s** + `_choose_enemy` 同格兜底；**不**保留廉价注入路径。

**结论：**  
接战正确性优先于 1 s 强制带来的额外开销；若日后要再抠性能，应优先保证 `contact_force` / `_choose_enemy`，再考虑把强制间隔从 1 s 放宽，而不是去掉同格即时路径。

---

### 4.3 人已在格内，Tab 仍读到「战云密布」旧记忆

**现象（用户日志摘要）：**
```text
农民 敌人 , 初级电脑 , 战云密布 , 1 分钟 , 向东 , 14 / 14
骑士 敌人 , 初级电脑 , 战云密布 , 48 秒 , 去 东北 , 450000010 / 450000010
```
单位已在该格，雾中记忆却未清；骑士还可能出现异常血量读数。

**原因（与空闲感知节流叠在一起）：**
1. 记忆清除原逻辑偏「`model in perception` 且 `_is_seeing`」或定时过期；**单位已离开该格**的幽灵，在人重新站上该格时不会被证明为假。  
2. Idle skip 走 `_lightweight_memory_update`：在 5 s 节流窗口内几乎只做时间过期，**不按当前 `observed_squares` 清幽灵**。  
3. 于是 Tab 长期循环「战云密布」条目；`_sync_memory_hp_from_live` 仍可能从活体同步 HP，幽灵界面上出现离谱数值（如 `450000010`）。

**修复方案：**
1. 新增 `_forget_memories_on_observed_squares`：当前正在观察的格子上，移动单位的雾中记忆一律作废（未侦测的隐身/隐形除外；静态物仍仅在已感知时替换）。  
2. 在 `_update_memory` 末尾与 `_lightweight_memory_update` **开头**都调用，保证空闲跳过全量感知时也能清战云。  
3. `_update_memory` 热路径顺带理顺 **display 过期 vs AI 长记忆**：显示时长到期可从 UI perception 丢掉，AI 仍可保留更长内部记忆。

**文件：** `worldplayerbase/perception.py`  
**测试：** `soundrts/tests/test_memory_expiry_alliance.py`  
- `test_observed_square_forgets_memory_of_unit_that_left`  
- `test_observed_square_forgets_memory_when_live_unit_perceived`  
- `test_observed_square_forgets_stale_ghost_even_if_not_yet_perceived`  
- `test_observed_square_keeps_undetected_cloaked_memory`

---

### 会话 4 相关文件一览

| 文件 | 角色 |
|------|------|
| `soundrts/worldplayerbase/perception.py` | 空闲节流、contact_force、强制 1 s、观察格清记忆 |
| `soundrts/combat/targeting.py` | `_choose_enemy` 同格兜底 |
| `soundrts/tests/test_idle_ai_contact_reaction.py` | 同格即时接战 |
| `soundrts/tests/test_memory_expiry_alliance.py` | 战云/显示过期/观察格清除 |

---

# 会话 5：增量 spatial buckets / 邻居缓存（避开会话 4 坑）  
会话 ID：`b06df39a` 续  
时间：2026-07-14 午后

背景：上一刀性能方向是「邻居缓存 / 调度」类，但会话 4 刚证明：**乱动感知空闲节流 / 视野复用 / 强制间隔**会直接造成「我不动就看不见、不交战」。本轮因此**只动空间桶与邻居合并缓存**，并写明不变量。

### 5.1 刻意没碰（报告里踩过的坑）

| 项 | 状态 |
|----|------|
| 感知空闲节流 / `contact_force` / 1 s 强制全量 | **未改** |
| `_choose_enemy` 同格兜底（`known_enemies` 空时扫 `place.objects`） | **未改** |
| 静态感知复用逻辑、decide 间隔、`object_cycle` 分帧 | **未改** |
| 视野缓存 `_clear_vision_cache` | **仍每 tick 清空**（不重用跨 tick 视野，避免几秒不交战） |

### 5.2 实际改动

1. **buckets 增量维护**（`WorldGameMixin._update_buckets` / `_incremental_player_buckets`）  
   - 单位移动 / 生成 / 死亡才改格；站桩玩家可跳过全量重建。  
   - 索引键用 `id(u)`，避免不可哈希 stub。  
2. **邻居合并缓存选择性失效**（`PerceptionMixin._invalidate_neighbors_near`）  
   - 单位没动 → **不失效**（跨 tick 复用）  
   - 脏格 → 只失效 Chebyshev 距离 ≤1 的查询键  
   - 脏格过多 → 退回该玩家全清（避免早年 selective 比 clear 还贵）  
   - `_clear_neighbors_cache` 改为**仅清本玩家**缓存键，不整表抹掉同 class 其他玩家  
3. **每 120 tick 全量重建自愈**（`_BUCKET_HEAL_TICKS`），防止极端不同步  
4. ECS 路径仍全量重建 buckets，但邻居失效同样按脏格选择

**文件：**  
`soundrts/world/world_game.py`、`soundrts/worldplayerbase/perception.py`、`soundrts/worldplayerbase/base.py`、`soundrts/save_pickle.py`

**测试：**  
- `soundrts/tests/test_incremental_buckets.py` — 增量与全量重建一致；邻居失效不误清其他玩家  
- `soundrts/tests/test_idle_ai_contact_reaction.py` — 同格立刻还手（会话 4 不变量）  
- `soundrts/tests/test_memory_expiry_alliance.py` — 记忆清理仍过  

### 5.3 代价 / 收益

- 大乱斗单位到处跑时，邻居缓存仍常失效，整局加速不会像地形短路那次猛。  
- 收益主要在**站桩 / 小规模移动**时跨 tick 复用邻居结果，且**不牺牲接战**。  

### 5.4 不变量确认（用户追问）

**1. 攻击 / 视野距离：仍是欧氏**  
`_is_seeing` 仍是 1.3.8.1 风格：`dx² + dy²` 与 `sight_range²` 比较，没有改回配额 / 预筛路径。

**2. 「我不动就看不见、也不会交战」：不应再出现**  
会话 4 修法均保留：
- 己方格有未见敌意 → `contact_force` 立刻刷感知  
- 空闲强制全量仍为 **1 s**  
- `_choose_enemy` 同格 `known_enemies` 空时仍扫 `place.objects`  
- 视野缓存仍**每 tick 清**；本轮只动空间桶 / 邻居合并缓存  

手测建议：人骑士 z5→b3，敌方骑士应马上接战，不应再拖好几秒。

### 会话 5 相关文件一览

| 文件 | 角色 |
|------|------|
| `soundrts/world/world_game.py` | 增量 buckets、heal、邻居失效调度 |
| `soundrts/worldplayerbase/perception.py` | `_invalidate_neighbors_near`、玩家级 clear |
| `soundrts/worldplayerbase/base.py` / `save_pickle.py` | `_bucket_unit_cells` 等缓存字段 |
| `soundrts/tests/test_incremental_buckets.py` | 桶一致性 + 邻居失效隔离 |

---

# 会话 6：出口图 A* + 感知链（避开会话 4/5 坑）+ 长测方法论  
会话 ID：`b06df39a` 续  
时间：2026-07-15

背景：在 ECS 批量可见性 / dirty `active_objects` 排序 / 真闲决定时长等已落地后，继续压 profile 热点。用户明确要求：**定热点至少游戏内 5 分钟（其后用 10 分钟 cw1）**；带窗口 100 倍速长测因卡速墙钟被拉长，改无头。全程**刻意不碰**会话 4/5 禁区（见下）。

### 6.0 刻意没碰（承接会话 5）

| 项 | 状态 |
|----|------|
| 感知空闲节流 / `contact_force` / 1 s 强制全量 | **未改** |
| `_choose_enemy` 同格兜底 | **未改** |
| 欧氏视野 / 无 quota·战斗预筛 | **未改** |
| 视野缓存每 tick 清 | **未改** |
| `_forget_memories_on_observed_squares` **语义** | **未改**（只改索引扫描） |

### 6.1 方法结论（短跑 vs 长跑）

| 用途 | 推荐 |
|------|------|
| 改完立刻对拍 / ECS on·off | 30–60 s 墙钟或数百 tick |
| **定下一刀砍谁** | 无头 **≥5 min 游戏内**（优先 10 min cw1） |
| 不推荐定热点 | `TrainingGame` + speed=100 开窗口：卡速则墙钟≈仿真÷实际倍速，极慢 |

短测里出现的热点不必全盘否定（寻路等在长测里也曾真热），但**排序与 ROI 以长测 cProfile tottime 为准**。地图不同热点会换名：同版代码 **m2 20 min** 上 `_ground_astar` / `is_very_dangerous` 可冲到第一，而 **cw1 10 min** 上是感知链。

### 6.2 地面寻路：exit 图 A*（不 mutate Square 端点）

**改动：**
1. `places=False` 地面：`_ground_astar_exits_only` — 在 exit 图上 A*，**不再**往 `world.g["ground"]` 临时加/删 Square 节点；邻格直连快路径保留  
2. 路径缓存键加 **`id(self.world)`**（缺此项时跨 World 缓存碰撞 → 桥/浅滩测试失败）  
3. `places=True` / 水路仍走原 mutate 路径  

**文件：** `soundrts/worldroom.py`  
**测试：** `test_ground_path_exits_only.py`、`test_bridge_terrain.py`、`test_ground_region_ford.py`

**效果（定性）：** 旧 10 min 档 `_shortest_path_to` 曾 ~12 s tottime；出口图落地后 cw1 5–10 min 上 `_ground_astar_exits_only` 约 **0.6–2.6 s**，退居非第一梯队。m2 长局 explore 多时仍可能重登顶——属场景差，非回退。

### 6.3 战云 forget：按格索引（语义不变）

**问题：** `_forget_memories_on_observed_squares` 在空闲轻量路径**每 tick** 扫描整份 `memory`，cw1 5 min 曾录 **~6.6 s tottime**。

**改动：**
1. `Player._memory_by_place` + `_memory_by_place_count`；`_memorize` / `_py_bulk_memorize` / Cython `bulk_memorize` / `_forget` / pickle restore 同步维护  
2. forget 时按 `observed` 查袋；`count != len(memory)` 时 `_ensure_memory_by_place` 自愈（测试手填 memory 不炸）  

**文件：** `perception.py`、`perception_fast.pyx`、`base.py`、`save_pickle.py`  
**测试：** `test_memory_expiry_alliance.py`（会话 4 战云用例仍过）

**效果：** 同场景 5 min 后该函数掉出 top40；整局墙钟约 **124 s → 101 s（~−19%）**（seed=42，局间仍有噪声）。

### 6.4 战斗快照 Cython + batch_see 少 listcomp

**依据：** cw1 无头 10 min 热点（优化前）大致为  
`_refresh_combat_snapshot` ~14.9 s → `_update_perception` ~14.7 s → `batch_see_enemies` ~13.5 s。

**改动：**
1. `perception_fast.build_enemy_place_menace` / `add_memory_enemy_menace`；Python 回退用 `place.is_inside_place` 少走 `Entity.is_inside` property  
2. **不**改 menace 全量按桶重算语义（会话里已知：增量差会导致「刚打过又停手」）  
3. `batch_see_enemies`：格内敌军 list **就地压缩**，去掉每盟每格 mark 前的 `group_left` listcomp；字典迭代用 `list(items)` 后再 `clear`，避免 RuntimeError  

**文件：** `perception.py`、`perception_fast.pyx`、`world/world_ecs.py`

**效果（5 min 对照，同 seed）：**  
`_refresh_combat_snapshot` tottime **~4.3 → ~3.6 s**；`world_ecs` listcomp 掉出 top40。整局墙钟 ~100–106 s 量级噪声；**子系统 tottime 为准**。

### 6.5 本会话实测锚点（无头，seed=42）

| 场景 | 墙钟 | 倍速 | 备注 |
|------|------|------|------|
| cw1 5 min（forget 索引后） | ~101 s | ~3.0x | forget 退出 top40 |
| cw1 10 min | ~246 s | ~2.4x | 定热点用；感知链前三 |
| m2 20 min + 8 easy | ~306 s | ~3.9x | 寻路/`is_very_dangerous` 占优 |
| cw1 5 min（快照 Cython 后） | ~106 s | ~2.8x | 快照 tottime 下降；墙钟波动 |

另：带窗口 `bench_m2.py`（TrainingGame speed=100）已弃用做长测；可用无头等价替代。留档脚本仍可作参考。

### 会话 6 相关文件一览

| 文件 | 角色 |
|------|------|
| `soundrts/worldroom.py` | `_ground_astar_exits_only`、带 world-id 的路径缓存 |
| `soundrts/worldplayerbase/perception.py` | `_memory_by_place`、快照快/慢路径 |
| `soundrts/worldplayerbase/perception_fast.pyx` | `bulk_memorize` 索引 + menace 聚合 |
| `soundrts/worldplayerbase/base.py` / `save_pickle.py` | 索引字段 init / strip / restore |
| `soundrts/world/world_ecs.py` | `batch_see_enemies` 就地压缩 |
| `bench_headless.py` | 定热点主脚本 |
| `bench_m2.py` | 带窗口版（不推荐长测） |
| `soundrts/tests/test_ground_path_exits_only.py` | 出口图 A* 冒烟 |

---

# 会话 7：部分观察静态配额 — 雾战补记忆 + ensure 优化  
时间：2026-07-15

背景：部分观察区对无主静态物（草地 / 矿点 / 树林等）跑 `_bulk_visibility_check` 时，有 `_BULK_STATIC_CAP = 100` 配额上限，用于控制欧氏可见性检查成本（与 `INCREMENTAL_PERCEPTION_REPORT.md` §7「压 partial-observed 对象数」同向）。若配额外对象既不进可见性检查、也不进雾战记忆，战云方格会**只剩出口**（出口另有 `_memorize_unseen_exit_pairs`），草地/矿/林消失，直到单位到场才重现——属正确性回归。

### 7.1 正确性：配额外静态必须进雾战记忆

**改动：**
1. 配额只截断**可见性检查**集合（`visibility_set`），不丢弃对象集合本身。  
2. `overflow_to_memory = objects_to_check - visibility_set`，与配额内 `_bulk_visibility_check` 返回的不可见对象一并进雾战记忆（1.3.8.1：看见的进感知，看不见的进记忆）。  
3. 强制全量 / 静态缓存失效路径上同样走补记忆，避免 `forgotten_initial_models` 等挡住离开后的再记忆。

**语义：** Tab / 摘要在曾部分观察过的雾格上仍能读到草地、矿点等静态物，而不只是出口。

### 7.2 性能：配额外不必每帧 `copy` / `bulk_memorize`

**问题：** 若对「配额内看不见的 + 配额外」每帧直接 `_bulk_memorize`，`bulk_memorize` 会对已在 `_memory_index` 中的对象仍走 `copy.copy` 或刷新 `time_stamp`。强制感知刷新（约 1 s）× 大量部分观察静态物时，会在 profiler 里重新抬高 `copy` / `_bulk_memorize`。

**关键事实：** 静态雾战记忆（草地 / 矿 / 出口对等）**不按时间过期**；移动单位幽灵才靠观察格清除 / 显示超时处理。因此对静态物只需保证「尚未进记忆的」补进记忆，不必每帧重记忆。

**改动：** 新增 `PerceptionMixin._ensure_static_fog_memory(objects)`：
1. 遍历待补集合，查 `_memory_index`；已存在的**跳过**。  
2. 跳过技能战斗代理、隐形 / 隐形衣等（与 `_bulk_memorize` 守卫一致）。  
3. 仅对 `missing` 列表调用一次 `_bulk_memorize`（首次补齐时仍会 `copy`，稳态帧接近零成本）。

部分观察路径：

```text
objects_to_check
  ├─ visibility_set (≤100) → _bulk_visibility_check
  │     ├─ visible → perception
  │     └─ memory_objects ─┐
  └─ overflow_to_memory ───┴→ _ensure_static_fog_memory  (只补缺)
```

**文件：** `soundrts/worldplayerbase/perception.py`  
**测试：** `soundrts/tests/test_partial_static_cap_fog_memory.py`
- `test_partial_static_cap_overflow_is_fog_memorized` — 配额外草地仍进记忆  
- `test_ensure_static_fog_memory_skips_already_memorized` — 二次 ensure 不再 `bulk_memorize` 已索引对象  

**与会话 6 的关系：** 6.3 用 `_memory_by_place` 加速「观察格清移动单位幽灵」；本轮针对**写入静态记忆**侧避免重复 `copy`。两者都利用「索引已建好则不要全表重做」这一思路，语义不变量不同（一个是 forget，一个是 ensure）。

### 会话 7 相关文件一览

| 文件 | 角色 |
|------|------|
| `soundrts/worldplayerbase/perception.py` | 配额只限可见性；`_ensure_static_fog_memory` |
| `soundrts/tests/test_partial_static_cap_fog_memory.py` | 溢出补记忆 + ensure 跳过已记忆 |
| `INCREMENTAL_PERCEPTION_REPORT.md` §7 | 交叉引用：压 partial 成本的正式落地之一 |

---

## 性能会话相关测试（摘要）

| 测试 | 覆盖 |
|------|------|
| `test_terrain_lookup_cache.py` | 地形战斗短路/缓存 |
| `test_pick_nearest_reachable.py` | 欧氏预筛 + A* |
| square_terrain / building_land 相关 | 类型级缓存命中与失效 |
| `test_idle_ai_contact_reaction.py` | 空闲 AI 同格接触立刻感知并接战 |
| `test_memory_expiry_alliance.py` | 记忆过期、观察格清战云、隐身保留 |
| `test_incremental_buckets.py` | 增量 buckets 与全量一致；邻居缓存按玩家隔离 |
| `test_ground_path_exits_only.py` | 地面 exit-only A* + 缓存一致性 |
| `test_bridge_terrain.py` / `test_ground_region_ford.py` | 路径缓存 world-id（跨 World） |
| `test_partial_static_cap_fog_memory.py` | 部分观察静态配额溢出仍进雾记忆；ensure 不重复 copy |
| `test_retarget_zero_menace.py` | 黏目标 / 决策缓存：menace=0 建筑可重选作战单位（会话 9） |

---

## 建议复测

1. `python bench_headless.py --game-minutes 10 --wall-seconds 0` — **定热点**（cw1 + 14 easy）；短跑勿当排序依据  
2. `python bench_cw1.py` — 带窗口对照（可选）；注意会话 4 空闲强制感知 **1 s**  
3. m2 + 8 初级 — 兵营、农庄食物、马厩/骑士、铸币捡币；长压用无头而非 speed=100 窗口局  
4. 长局稳定性 — 无 `type(e)` / lumbermill 递归 / scout None / Inside other_side  
5. 模组改名主基地/工人/农庄（属性配对）后经济 AI 仍可用  
6. **z5→b3** — 电脑骑士同格立刻接战（会话 4/5/6 不变量）  
7. 先侦察再离开再返回同一格 — Tab 不应残留「战云密布」已离开单位；隐身未侦测可保留  
8. 站桩/小交火 — 邻居缓存（会话 5）；cw1 大乱斗下一刀优先感知链，m2 explore 多则还看寻路/`is_very_dangerous`  
9. 曾部分观察后离开的雾格 — Tab 仍应能读到草地 / 矿点等静态物（不只出口）；profiler 上强制感知时 `_bulk_memorize`/`copy` 不应对已记忆静态反复上涨（会话 7）  
10. **砸农庄时敌方作战单位冲进同格 — 己方应改打作战单位，不应继续砸农庄直至死亡**（会话 9 / 1.4.5.7；`test_retarget_zero_menace.py`）  

---

## 总结

1. **方法：** 按用户要求放弃「抄 D_PHASE 报告」，本机重测后发现真实基线约 **821 s**，热点是地形空转，而非旧报告所暗示的状态。会话 6 起定热点改以 **无头 ≥5–10 min 游戏内** 为准，短跑只作回归。  
2. **性能：** 同条件从 **821 s / 0.4x** 压到约 **211 s / 1.4x（−74%）**（会话 1–2）；会话 6 在此之上继续压寻路 mutate、战云全表扫描、战斗快照 / batch_see Python 层开销，子系统 tottime 有明确下降，整局墙钟仍受局间交火噪声影响。  
3. **正确性：** 性能过程中修过 `Square.hp` 误判；性能之后补上 AI 经济/命令/稳定性一整串问题，并做属性化以便模组。  
4. **感知节流副作用（会话 4）：** 空闲跳过全量感知修好了吞吐，但造成同格接战延迟与战云记忆残留；现用「同格接触强制刷新 + 1 s 兜底 + `_choose_enemy` 兜底」保接战，并用「观察格立刻清雾中移动单位记忆」修 Tab 战云；曾试廉价注入换性能，用户体感无收益后已回退。  
5. **增量桶 / 邻居缓存（会话 5）：** 只优化 spatial index，明确保留欧氏视野与会话 4 接战修复；视野仍每 tick 清；收益偏站桩与小规模移动场景。  
6. **会话 6：** 出口图 A*（缓存含 world-id）；`_memory_by_place` 加速观察格清幽灵且语义不变；快照 menace Cython + batch_see 就地压缩；地图相关热点差异已写入复测建议。  
7. **黏目标 menace 坑（会话 9 / 1.4.5.7）：** 「已交战跳过重扫」是 decide 大砍的核心收益，但**只能**对 `menace > 0` 粘住；建筑也是 `is_creature`，农庄 menace=0，无守卫时会粘在建筑上被作战单位打死。决策缓存同理。热点路径（打作战单位）仍 early-return，性能可保留。

---

# 会话 6 续：cw1 无头 30 分钟定热点后再压  
时间：2026-07-15（同会话链）

### 30 分钟基线（优化前，seed=42）

`bench_headless.py --game-minutes 30` → 报告 `bench_headless_30min_report.txt`

| 指标 | 值 |
|------|-----|
| 墙钟 | **869.8 s** |
| 倍速 | **2.07x** |
| tick | 5900 |
| 单位（结束） | ~1233 |

**tottime 前几（禁区未动）：**

| 热点 | tottime |
|------|---------|
| `_refresh_combat_snapshot` | **50.1 s** |
| `_update_perception` | 42.0 s |
| `batch_see_enemies` | 41.9 s |
| `_update_memory` | **39.7 s** |
| `decide` / Unit.update | 仍高 |
| `_ground_astar_exits_only` | 16.0 s |

### 本轮改动（仍避开会话 4/5 坑）

1. **战斗快照时间桶 250 → 500 ms**（全量按 place 重算语义不变，仅降低刷新频率）  
2. **记忆 menace**：优先 `_memory_by_place` / Cython `add_memory_enemy_menace_by_place`，跳过已有 live presence 的格  
3. **`_update_memory`**：不在 `perception` 的雾幽灵**不再**调 `_is_seeing`；在 perception 内只调一次；本地绑定 perception/observed/display_duration  
4. **`known_enemies`**：舱内列表用 `place.is_inside_place`，少走 `is_inside` property  

### 5 分钟对照（同 seed，改后）

墙钟约 **85.5 s / 3.51x**（改前同条件约 100–106 s / ~2.8–3.0x）。完整 30 分钟需日后复测确认末期记忆压力下降。

**测试：** `test_idle_ai_contact_reaction` / `test_memory_expiry_alliance` / `test_world_ecs_parity` 通过。

### 再测 30 分钟（本轮优化后基线，seed=42）

报告 `bench_headless_30min_after_opt_report.txt`：墙钟 **851.8 s / 2.11x**（首轮 30min 约 870 s）。

热点仍大致为：快照 ~50s、`_update_perception`/`batch_see` ~42s、`_update_memory` ~38s。  
根因：感知侧仍每 **1000ms** 调快照，而 `combat.py` 已允许 **≤2000ms** —— 500→1000ms 桶几乎摸不着调用节奏。

### 跟随优化（对齐 2s）

1. 感知侧快照调用与内部桶均改为 **2000ms**（与 combat 老化一致，全量重算语义不变）  
2. `filter_inside_units` Cython，替代 `known_enemies` 舱内 genexpr（曾 ~14s tottime）  

**5min 对照：** 墙钟 ~85s / 3.53x；`_refresh_combat_snapshot` tottime **~3.6 → ~2.4s**。接战/战云/ECS 测试通过。

### 30 分钟确认复测（2s 快照对齐后，seed=42）

报告 `bench_headless_30min_confirm_report.txt`：

| 轮次 | 墙钟 | 倍速 | `_refresh_combat_snapshot` tottime |
|------|------|------|-----------------------------------|
| 首轮 30min（优化前） | 869.8 s | 2.07x | **~50.1 s** |
| 中轮（500ms/记忆跳过） | 851.8 s | 2.11x | **~49.9 s** |
| **确认轮（2s 对齐）** | **820.3 s** | **2.19x** | **~32.9 s（−34%）** |

相对首轮：墙钟 **−5.7%**；相对中轮 **−3.7%**。快照子系统确认下降；下一梯队仍是 `_update_perception` / `_update_memory` / `batch_see`。

### 下一梯队压测（确认轮之后）

**改动（仍避开会话 4/5 坑）：**
1. `batch_see_enemies`：本方 `viewer` 优先；直接属性读写；模块级 `merge_buckets_3x3`  
2. 敌对玩家列表按秒缓存（避免每帧 `set(players)-set(allied_vision)`）  
3. 联盟拓扑视野桶 **250→500ms**（非跨 tick 战斗视野缓存）  
4. `scan_memories_for_forget` Cython（不在 perception 仍不调 `_is_seeing`）  

**5min 对照：** 墙钟仍约 85–91 s 噪声带；完整收益看 30min。接战 / 战云 / ECS / 局部视野测试通过。

### 30 分钟确认（tier2 后，seed=42）

报告 `bench_headless_30min_tier2_confirm.txt`：

| 轮次 | 墙钟 | 倍速 | 备注 |
|------|------|------|------|
| 首轮 | 869.8 s | 2.07x | 优化前 |
| 2s 快照确认 | 820.3 s | 2.19x | 快照 ~33s |
| **tier2 确认** | **769.9 s** | **2.34x** | `_update_memory` ~31s；`batch_see` ~39s |

相对首轮墙钟 **−11.5%**；相对 2s 确认轮 **−6.1%**。`_update_memory` tottime 约 **40→31s**。感知 / `batch_see` 仍是前两名。

### 感知二次 copy + batch_see early-break（tier2 之后）

**改动：**
1. `_update_perception` 去掉内层 `previous_perception.copy()`；`new_enemy_units` 改由外层 `_record_new_enemy_units(previous_perception)` 用已有外层 copy 计算（完整路径与增量路径共用）
2. Cython `mark_enemies_seen_by_observers`：本组敌人全部命中后提前结束观察者循环
3. 联盟视野缓存命中时 cover-counts 用字典推导；盟友单位不再二次 `{u for u in … if place}` 过滤（入缓存时已过滤）

**安全测试：** `test_idle_ai_contact_reaction` / `test_memory_expiry_alliance` / `test_world_ecs_parity` / perception hotpath+parity — 通过。

**5min 对照（seed=42）：** `bench_headless_5min_perc_copy.txt` — 墙钟 **86.1 s / 3.48x**（仍落在 85–91 s 噪声带）；`_update_perception` tottime ~5.0s，`batch_see` ~4.2s。

### 30 分钟确认（感知 copy / early-break 后，seed=42）

报告 `bench_headless_30min_perc_copy.txt`：

| 轮次 | 墙钟 | 倍速 | 备注 |
|------|------|------|------|
| 首轮 | 869.8 s | 2.07x | 优化前 |
| 2s 快照确认 | 820.3 s | 2.19x | 快照 ~33s |
| tier2 确认 | 769.9 s | 2.34x | memory ~31s；batch_see ~39s |
| **本轮** | **751.0 s** | **2.40x** | perception ~40s；batch_see ~36.5s |

相对首轮墙钟 **−13.7%**；相对 tier2 **−2.5%**（约 −19 s）。`batch_see` tottime 约 **39→36.5s**。下一热点仍是 `_update_perception` / `batch_see` / `_update_memory` / 快照（约 30–40s 级）。

7. **会话 7：** 部分观察静态配额只限可见性检查；配额外与不可见静态用 `_ensure_static_fog_memory` 只补尚未进记忆的对象——静态雾记忆不按时间过期，避免强制感知每帧对已记忆条目 `copy` / `bulk_memorize`。

---

# 会话 8：cw1 无头 30 分钟（14 初级）+ 视野预筛 / 出口阻挡门控  
时间：**2026-07-16**

### 方法与场景

- 工程：`soundrts-1.4.5.1`（Cursor 工作区 `1.4.4.8` 为空目录）
- 定热点 / 验收：`bench_headless.py --map res\multi\cw1.txt --nb-ai 14 --ai beginner --game-minutes 30 --wall-seconds 0 --seed 42`
- 短回归：同条件 `--game-minutes 5`
- 仍避开会话 4/5 坑：不拉长空闲强制感知、不抬增量感知 cap、不改接战语义

### 本会话 30 分钟基线（优化前，14×beginner，seed=42）

报告 `bench_headless_30min_beginner_baseline.txt`：

| 指标 | 值 |
|------|-----|
| 墙钟 | **859.1 s** |
| 倍速 | **2.10x** |
| tick | 5950 |
| 单位（结束） | 1357 |

**tottime 前几：**

| 热点 | tottime |
|------|---------|
| `_update_perception` | **49.3 s** |
| `getattr` | 46.0 s |
| `batch_see_enemies` | **44.8 s** |
| `_refresh_combat_snapshot` | 35.7 s |
| `_update_memory` | 35.5 s |
| `known_enemies` | 29.4 s |

对照：会话 6–7 末轮 `easy` 30min 曾录 **751 s / 2.40x**；本会话改用用户指定的 **全部初级（beginner）**，墙钟更高属预期（AI 行为/交火不同），此后同条件对比。

### 本轮改动（tier3）

1. **`batch_see_enemies(..., vision_places=None)`**  
   调用方传入 `observed_squares ∪ partially_observed_squares`。欧氏路径上，`place` 不在该并集的敌人直接跳过（语义对齐 `_is_seeing` 的 `place ∈ observed`；出口阻挡物仍单独处理）。
2. **出口阻挡廉价门控**  
   仅当 `blocked_exit is not None` 才调用 `_exit_blocker_visible` / 观察区扫描；`Entity.blocked_exit` 类默认 `None`。同步到 `_py_is_seeing`、`perception_fast.is_seeing`、`PerceptionMixin._exit_blocker_visible`。
3. **联盟视野缓存**  
   写入 `cover_counts`；命中时 `dict` 拷贝复用（增量路径会 mutate，必须 copy）。`observed_objects` 命中路径去掉多余 setcomp/`getattr`。
4. **杂项**  
   `_expand_unseen_exit_pairs` 直接读 `is_an_exit` / `place`；`_enemy_players_batch*` 在 `Player.__init__` 预初始化。

**文件：** `world_ecs.py`、`perception.py`、`perception_fast.pyx`、`base.py`、`test_world_ecs_parity.py`

**安全测试：** ECS parity / idle 接战 / 战云记忆 / perception hotpath+fast parity — 通过。

### 5 分钟对照（seed=42，beginner）

| 轮次 | 墙钟 | 倍速 | `batch_see` tottime |
|------|------|------|-------------------|
| vision 预筛初版 | 89.9 s | 3.34x | ~2.5 s |
| **tier3（预筛+blocker 门控）** | **88.4 s** | **3.39x** | **~2.3 s** |

5min 仍落在噪声带；完整收益看 30min 后期大兵团。

### 30 分钟确认（tier3，seed=42，beginner）

报告 `bench_headless_30min_tier3.txt`：

| 轮次 | 墙钟 | 倍速 | `batch_see` tottime | `_update_perception` cum |
|------|------|------|---------------------|--------------------------|
| 本会话基线 | 859.1 s | 2.10x | **44.8 s** | 173 s |
| **tier3 确认** | **813.1 s** | **2.21x** | **19.5 s（−57%）** | **126 s** |

相对本会话 beginner 基线：墙钟 **−5.4%（约 −46 s）**。`batch_see` 子系统确认大幅下降；下一热点仍是 `_update_perception` 本体 / 快照 / `_update_memory` / `known_enemies`（各约 28–46s tottime）。

### 下一刀建议

- 仍优先感知链：`_update_perception` 内联盟单位收集、静态 bulk、强制 1s 路径成本（勿回退接战修复）
- `known_enemies` ~28s / 1.5e7 calls — 已有 Cython 过滤，考虑进一步减少 decide 侧调用或加长 hit 粒度
- 勿再抬 incremental perception cap；勿做 ECS Phase 3/4
- **勿**为再压 decide 而去掉黏目标上的 `menace > 0` 守卫（会话 9）

---

# 会话 9：黏目标 / decide 缓存 — menace=0 建筑不可粘住  
时间：**2026-07-20** · 发行说明：**1.4.5.7**

## 现象

单位在攻击农庄、市政厅等**无攻击力建筑**时，敌方作战单位冲进同格攻击己方；己方仍继续砸建筑，不换目标，直至死亡。

玩家直觉常以为「建筑威胁度更高」——**不是**。农庄/市政厅默认 `menace = 0`（无 `mdg`/`rdg`）；若 `_choose_enemy` 真的跑起来，会优先打有威胁的作战单位。

## 根因（性能优化副作用）

会话 1–2 为压 `decide` 引入了两类「粘住」：

1. **已交战 early-return**（轮次 D / H）：`AttackAction` 目标仍是存活敌人且 `is_creature` → 直接 `return`，跳过 `_choose_enemy`  
2. **决策缓存（~150 ms）**：缓存里是 `attack` 某目标 → 同桶内恢复 `_attack(target)` 并 `return`

建筑继承 `Creature`（`is_creature=True`），于是农庄也被当成「已交战有效目标」粘死。  
**1.3.8.1 原语义**（`worldunit.decide`）是：

```text
if not self.damage or getattr(self.action_target, "menace", 0):
    return   # 仅当当前目标已有威胁时跳过重选
# 否则继续 _choose_enemy —— 可从农庄切到士兵
```

1.4 的「已交战跳过」**丢掉了 menace 守卫**，属于正确性回归，不是威胁度算错。

## 修复与性能不变量

| 路径 | 规则 |
|------|------|
| 已交战 sticky | **仅当** `getattr(cur, "menace", 0)` 才 early-return |
| 决策缓存恢复 attack | **仅当** 目标有效 **且** `menace > 0` 才 `_attack`+return；menace=0 则 fall through 重扫 |
| 打作战单位（menace>0） | 行为与优化后相同：仍跳过重扫（热点保留） |
| 打农庄等（menace=0） | 每轮 decide 可 `_choose_enemy`（与 1.3.8.1 一致；场景远少于作战交火） |

`menace` 有约 5 秒缓存，多读一次很便宜。

**文件：** `soundrts/worldunit/world_ai_decision.py`  
**测试：** `soundrts/tests/test_retarget_zero_menace.py`  
**发行说明：** `doc_src/src/{zh,en,es,it,pt-BR}/relnotes.rst` §1.4.5.7

## 以后优化 decide 时的禁区（务必读）

1. **不要**把 sticky / 缓存改回「任意存活敌人都粘住」。  
2. **不要**用「建筑也是敌人 / is_creature」当唯一条件而省掉 menace。  
3. 若要再砍 `_choose_enemy` 调用量：只应对 **menace>0 的交战** 加宽粘住或加长缓存；零威胁目标必须保持可重选。  
4. 回归：`pytest soundrts/tests/test_retarget_zero_menace.py`；手测「砸农庄时敌方步兵冲进同格应换目标」。  
5. 同属「性能修好吞吐、玩法 silently 坏掉」族：会话 4 感知空闲节流、本会话黏目标——改 decide/感知前先查本报告「坑 / 不变量」段落。
