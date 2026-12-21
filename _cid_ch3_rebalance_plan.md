# El Cid 第三章（The Exile of the Cid）重平衡方案

## 用户报告的两个问题

1. 兵力打不过敌人；摧毁贝伦加尔堡垒（`i2`）和可选目标摧毁阿方索城堡（`f4`）都打不动，
   对方有城堡时玩家连工程器械都没有。
2. 摧毁贝伦加尔工坊（`h4`）后给了 4 个村民，但玩家**没有城镇中心**，村民既不能采集
   （`nearest_warehouse` 返回 None → `order_impossible`），也不能建任何建筑
   （`house`/`mill`/`lumbermill`/`mining_camp`/`barracks` 全部 `requirements town_center`）。

## 根因（逐条已用引擎源码核实）

### 根因 A：盟友资产根本没有交接触发器

| 方格 | 内容 | 现状 |
|---|---|---|
| `c6` | 2 `aoe_knight` + 6 `pikeman`（风车守军，倒戈） | 只有 `alliance 1`，**无 `has_entered` 触发器** → 玩家永远拿不到 |
| `f2` | GATA 营地：4 `peasant` + `workshop` | 只有 `alliance 1`，**无 `has_entered` 触发器** → 玩家永远拿不到工坊和村民 |
| `h6` | Motamid + `aoe_castle`（萨拉戈萨） | 触发器只做 `objective_complete 2`，**没有 `transfer_units computer9 player1`** → 莫塔米德和城堡不归玩家 |

DE 原版中这三处都是**主动来投**，必须交接到玩家名下。

### 根因 B：玩家全程没有城镇中心

- `town_center` 造价 `0 275 0 100`（275 木材 + 100 石头），`rules.txt:5223`
- 玩家起始资源 `player 200 200 200 200` → 只有 200 木材 < 275，**永远建不出城镇中心**
- `town_center` 的 `storable_resource_types resource1 resource2 resource3 resource4`
  （`rules.txt:5256`）——它是四系资源唯一通用的存放点
- `workshop` 与 `aoe_castle` **没有** `storable_resource_types` → 不可存放资源
  → 没有城镇中心 = 村民无法采集任何东西
- `requirements town_center` 的建筑：`house` `mill` `lumbermill` `mining_camp` `barracks`
  → 没有城镇中心 = 采集点和兵营都建不了
- `town_center` 的 `can_advance feudal_age castle_age imperial_age`（`rules.txt:5260`）
  → 没有城镇中心 = 无法升时代；而 `workshop` / `battering_ram` / `mangonel`
  都 `requirements castle_age` → **没有城镇中心 = 永远没有攻城器械**

这三条合起来解释了「连工程器械都没有」。

### 根因 C：初始时代是 Dark Age

`player ... npc_cid` 未列任何 phase。引擎会自动选「起源时代」`dark_age`
（`worldplayerbase/base.py:1940-1977`），玩家必须自己攒 500 食物升封建、
再攒 800 食物 + 200 金升城堡时代。这与 DE 原版（第三章已是城堡时代）不符，
而且在无城镇中心的前提下根本升不上去。

同战役第 5、6 章已经用对了写法（`5.txt:163`、`6.txt:150`）：

```
player 500 400 400 300 b7 town_center 2 house 8 peasant ... dark_age feudal_age castle_age
```

## 关键设计决策

### 决策 1：玩家起始时代 = 城堡时代（Castle Age）

DE 原版第三章 El Cid 是城堡时代（能造攻城器械）。沿用 5/6 章的写法，
在 `player` 行末加 `dark_age feudal_age castle_age`：

- `worldplayerbase/base.py:1920-1938`：起始 upgrades 中的 phase 会被注册进
  `player.upgrades` 并应用 phase bonus，`current_phase = castle_age`
- `Player.has()`（`base.py:656-678`）检查 `type_name in self.upgrades`
  → `requirements castle_age` 直接满足
- 必须**同时**列出 `dark_age feudal_age`：因为 `castle_age` 的
  `requirements feudal_age any_buildings 2 feudal_age_buildings`
  走的是 `parse_requirement_clauses`（`worldrequirements.py:49-76`），
  按字面名检查 `player.upgrades`

注意：`trebuchet` 是 `requirements imperial_age` 且只能由城堡（`aoe_castle`）
生产（`rules.txt:2825-2838`、`6392`），**攻城工坊造不出投石机**。
所以投石机必须作为**现成单位**直接给玩家（DE 原版 GATA 营地正是如此）。

### 决策 2：起始资源重新分配

起始资源同时决定「能否建城镇中心」和「能否造攻城器械」：

- `town_center` = 275 木材 + 100 石头
- `battering_ram` = 75 金 + 160 木材
- `mangonel` = 135 金 + 160 木材
- `house` = 25 木材（+5 人口）

因此起始给 **600 木材 / 500 黄金 / 400 食物 / 400 石头**：
建完城镇中心（275 木 + 100 石）还剩 325 木 + 400 石，足够建 2 座房子、
采矿营、伐木场，并且马上能造攻城器械。

### 决策 3：`f2` GATA 营地——工坊 + 村民 + 现成攻城器械

DE 原版 GATA 营地提供：攻城工坊 + 村民 + 金/粮/木资源，**标准难度下还有一架投石机**。

改成：
```
computer_only 0 0 0 0 neutral faction saracens f2 town_center 4 peasant workshop 1 trebuchet 2 mangonel 1 battering_ram
```

**为什么必须给 `town_center`**：`workshop` 不能存放资源，而玩家在 `f2`
时还没有自己的城镇中心。DE 原版 GATA 营地本身就是一个完整基地。
给了城镇中心后，玩家在 `f2` 就有了：资源存放点（可采集）、造房子的依据、
升时代的依据、训练村民的依据。

**为什么给投石机**：`trebuchet` 只能由城堡生产，攻城工坊造不出来。
投石机是唯一能高效拆城堡的攻城单位：
`(200 + 250) - 11 = 439` 伤害/次，cd 9.12s → 约 48 dps，
4800 HP 的城堡约需 11 次（~100 秒）。
对比攻城锤 `(2 + 150) - 8 = 144`/次 cd 5s → 28.8 dps（约 34 次 / 2.8 分钟），
中型投石车 `(40 + 35) - 8 = 67`/次 cd 6s → 11.2 dps（约 71 次 / 7 分钟）。

### 决策 4：`c6` 风车守军——2 骑士 + 6 长矛兵

DE 原版风车守军倒戈加入 El Cid。加触发器即可。

### 决策 5：`h6` 萨拉戈萨——莫塔米德 + 城堡交接

`(transfer_units computer9 player1)` 让莫塔米德和萨拉戈萨城堡归玩家。
交接后玩家有第二座城堡 → 可以生产投石机。

**注意**：`transfer_units` 不带选择器时转移该玩家**全部存活单位**
（`triggers.py:902-908`），所以 `computer9` 的城堡和两个 `npc_motamid` 都会过来。
这与 `key_unit_killed npc_motamid` 失败条件不冲突（单位只是换主人）。

### 决策 6：`h4` 工坊奖励——真正的基地 + 足够的兵

原奖励：`add_units h5 4 peasant 2 aoe_knight 2 camel_rider`（无城镇中心 → 村民无用）

改成给一整套能运转的前进基地：
```
add_units h5 town_center 6 peasant 4 aoe_knight 4 camel_rider 2 mangonel 1 battering_ram
```

- `town_center` → 村民能采集、能建采集点、能造房子
- 6 村民 + 4 骑士 + 2 骆驼骑兵 → 足以守家
- 1 中型投石车 + 1 攻城锤 → 对付 `i2` 的城堡

同时用 `(grant_resources ...)` 补足资源，让玩家能立刻继续建采集点。

### 决策 7：资源点位置

目前所有资源都在 `a1`（起点西端），而战斗全部发生在东侧（`f2`/`h6`/`h4`/`i2`）。
村民要从 `h5` 走 7 格回 `a1` 采集再走 7 格回来，太远。

DE 原版里金矿在萨拉戈萨城外东南，采石场在阿方索城堡和萨拉戈萨之间。

在东侧补资源点：
- `goldmines 400 g5 h5`（萨拉戈萨外，靠近 `h5`/`h6`）
- `stone_mines 300 g4`（阿方索城堡与萨拉戈萨之间，靠近 `f4`/`h4`）
- `woods 300 g6`（靠近 `h6` 萨拉戈萨）
- `orchard 200 g5`

（`goldmines`/`woods`/`stone_mines`/`orchard` 是复数形式，
`soundrts/lib/map_tokens.py:44-49` 的 `expand_deposit_plurals` 会转成单数，
多个坐标写在同一行是支持的——`world_map.py:1139-1145`。）

### 决策 8：`nb_meadows_by_square 2`

每个方格 2 个 meadow。城镇中心、工坊、房子都需要占一个 meadow
（`find_and_remove_meadow`，`worldroom.py:819-827`）。
`f2` 原本要放 `town_center` + `workshop` + 4 村民 + 3 攻城器械 = 2 个建筑
+ 7 个单位，可能挤。需要确认 `f2` 的 meadow 够用。

## 待验证的引擎细节

1. `f2` 的 meadow 数量是否够（2 个建筑 + 7 个单位）
2. `add_units` 落地格 `h5` 是否有足够空间和 meadow
3. `transfer_units computer8 player1` 之后，GATA 营地的 `town_center` 是否
   正确换主（`set_player` → `player.add`，`world_attributes.py:708-721`）
4. `player.upgrades` 中的 `castle_age` 是否让 `workshop` 的
   `requirements castle_age` 通过（`Player.has` 检查 `upgrades`）
5. `add_units` 里的 `town_center` 会不会因为 `requirements` 缺失而建不出来
   （`add_unit` 直接实例化，不检查 requirements——`base.py:1372-1398`）
6. `grant_resources` 的参数顺序（`triggers.py:1392-1422`）
7. 人口上限：城镇中心 +5，房子 +5；`world.population_limit = 80`

## 实测确认的引擎事实（probe 脚本验证）

| 事实 | 实测值 |
|---|---|
| `player` 行未列 phase 时 | `player.upgrades == ['dark_age']`，`current_phase == 'dark_age'` |
| 玩家起始资源（当前 200/200/200/200） | `[200000, 200000, 200000, 200000]`（内部 ×1000） |
| `castle_age_buildings` 分组 | `aoe_castle, fortified_gate, fortified_wall, guardtower, krepost, monastery, university, workshop` |
| `feudal_age_buildings` 分组 | `archery_range, blacksmith, gate, market, scouttower, stables, wall` |
| 村民可建造清单 | 含 `town_center`、`workshop`、`mining_camp`、`lumbermill`、`mill`、`house`、`barracks`、`aoe_castle` |
| `town_center` 可存放资源 | `resource1 resource2 resource3 resource4`（四系全可） |
| `workshop` / `aoe_castle` 可存放资源 | **空**（不能当资源存放点） |
| `mining_camp`/`lumbermill`/`mill`/`house`/`barracks` | 全部 `requirements ['town_center']` |
| `town_center` | `requirements ()`（无前置建筑），造价 275 木 + 100 石 |
| `space` 抽象占位 | 所有单位 `space=0` → **不限格**，不会因单位多而放不下 |
| `is_buildable_anywhere` | 士兵类默认 `True`；建筑类未定义（即 `False`） |
| `f2` 当前 meadow 数 | 1（`workshop` 已占掉）→ 再放 `town_center` 会**没有 meadow** |
| `h5` 当前 meadow 数 | 2 → 可放 2 座建筑 |

**关键修正（决策 8）**：`f2` 只有 1 个 meadow，放不下 `town_center` + `workshop`。
但 `space` 全为 0，所以**非建筑单位数量不是问题**，只有建筑占 meadow。
解决：给 `f2` 加 `additional_meadows f2`（多一个 meadow）。
`additional_meadows` 在 `world_map.py:809-814` 是官方支持的地图指令。

## 实施结果（已完成）

- [x] `player` 行：加 `dark_age feudal_age castle_age`，资源改为
      `600 500 400 400`
- [x] `f2` 营地：`town_center 4 peasant workshop 1 trebuchet 2 mangonel 1 battering_ram 3 house`
- [x] `c6` 触发器：`transfer_units computer2 player1`
- [x] `f2` 触发器：`transfer_units computer8 player1` + `grant_resources`
- [x] `h6` 触发器：加 `transfer_units computer9 player1`
- [x] `h4` 奖励：`add_units h5 1 town_center 6 peasant 4 aoe_knight 2 camel_rider
      1 mangonel 1 battering_ram` + `grant_resources`
- [x] 东侧资源点：`goldmines 400 g5 h5` / `stone_mines 300 g4` /
      `woods 300 g6` / `orchard 200 g5`
- [x] `additional_meadows f2 f2 f2 h5 h5`（GATA 营地要放 5 座建筑）
- [x] 补测试到 `soundrts/tests/test_el_cid_campaign.py`（7 个新测试）
- [x] 跑 `pytest soundrts/tests/test_el_cid_campaign.py` → 134 passed

### 实测的攻城伤害（对 `aoe_castle` 4800 HP / mdf 8 / rdf 11）

| 单位 | 单次伤害 | cd | 命中率 | dps | 拆城耗时 |
|---|---|---|---|---|---|
| `trebuchet` | 439 | 9.12s | 80%（15 + 65 vs building） | 38.5 | ~125s |
| `battering_ram` | 144 | 5s | 100% | 28.8 | ~167s |
| `mangonel` | 67 | 6s | 100% | 11.2 | ~430s |
| `aoe_knight` | 2 | 2s | — | 1.1 | ~72 分钟 |
| `pikeman` / `camel_rider` | 0（被护甲完全挡住） | — | — | 0 | 永远打不动 |

**结论**：只靠士兵永远拆不掉城堡——这正是用户报告的「兵力根本打不过敌人」。
GATA 营地的攻城纵队合计 89.6 dps（~54 秒），加上 `h4` 奖励后 129.6 dps（~37 秒）。
投石机射程 16 > 城堡箭塔射程 8，可以从射程外安全输出；
攻城锤 `rdf 180` 免疫城堡箭矢。

### 补充发现

- 起始人口上限是 **0**（玩家没有任何提供人口的建筑）。拿到 GATA 营地的
  城镇中心（+5）和 3 座房子（+15）后才有 20 人口。
- `h4` 奖励落地格 `h5` 原本只有 2 个 meadow，放不下城镇中心 → 已用
  `additional_meadows h5 h5` 补到 3 个。
- `space` 全为 0（所有单位），所以单位数量不受格子上限限制，只有建筑占 meadow。

