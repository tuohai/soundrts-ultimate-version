# El Cid 第四章（Black Guards）重平衡方案

## 用户报告的两个问题

1. 「有那么多村民，地图上也有资源，但没城镇中心，我不能挖矿。」
2. 「兵力也不够用，尤其是没工程器械，根本打不了尤素福的基地。」

## 根因（逐条已用引擎源码 + probe 脚本核实）

### 根因 A：玩家完全没有城镇中心 → 村民无法采集

probe 实测（`_probe_pop.py`）：

```
=== CHAPTER 4 (saracens) ===
  housing (player.population): 0
  used_population: 23
  available_population: 0
  units: {'npc_cid_mounted': 1, 'conquistador': 4, 'mameluke': 4, 'monk': 2, 'peasant': 4}
  nearest_warehouse(gold): None
  nearest_warehouse(wood): None
  nearest_warehouse(food): None
  nearest_warehouse(stone): None
```

对照第 5、6 章（已修好的同战役写法）：

```
=== CHAPTER 5 (spanish) ===
  housing: 15    nearest_warehouse(gold): town_center()
=== CHAPTER 6 (spanish) ===
  housing: 15    nearest_warehouse(gold): town_center()
```

- `town_center` 是**唯一** `storable_resource_types resource1 resource2 resource3 resource4`
  的建筑（`rules.txt:5256`）。`workshop` / `aoe_castle` / `scouttower` / `shipyard`
  都**不能**存放资源。
- 于是 `nearest_warehouse` 全部返回 `None` → 村民的采集指令 `order_impossible`，
  **一点资源都采不到**。
- 而且 `available_population == 0`：玩家连**一栋房子**都造不出来
  （`house` 的 `requirements town_center`，`rules.txt:5361` 区块）。
- 更糟：`mining_camp` / `lumbermill` / `mill` / `barracks` 全部
  `requirements town_center`（`rules.txt:5444 / 5458 / 5473 / 5577`），
  所以采集点和兵营都建不了。

**注意**：地图上的 `goldmines 300 c3` / `woods 500 c3 c2` / `orchard 200 c3` /
`stone_mines 400 c3` 是**存在的**，资源点不缺 —— 缺的只是存放它们的城镇中心。

### 根因 B：玩家是黑暗时代，且完全没有工程器械

probe 实测：`player.upgrades == ['dark_age']`，`current_phase == 'dark_age'`。

- `player` 行没有列 phase → 引擎自动选「起源时代」`dark_age`
  （`worldplayerbase/base.py:1935-1941`）。
- `workshop` / `battering_ram` / `mameluke` / `mangonel` 全部
  `requirements castle_age` → **玩家连攻城工坊都造不出来**。
- `town_center` 才有 `can_advance feudal_age castle_age imperial_age`
  （`rules.txt:5260`）→ 没有城镇中心 = 永远升不了时代 = 永远没有攻城器械。
  这是「没工程器械」的**根本原因**，不只是「少给了几台攻城车」。

### 根因 C：尤素福的基地无法攻破（DE 原版也是靠攻城器械）

probe 实测 `h7`（= 7,6）：

```
   aoe_castle: hp=4800 mdf=8 rdf=11 rdg=11 range=8
   town_center: hp=2400 mdf=3 rdf=5
   mamelukes: 6  mangonels: 2
```

- `aoe_castle` 4800 HP、护甲 mdf 8 / rdf 11。
- 玩家现有部队的实测 DPS（`_probe_ch4.py`）：
  - `conquistador`：16 - 11 = 5 伤害/次，cd 3s → **1.67 dps**（4800 HP 要 48 分钟）
  - `mameluke`：7 - 8 = 0 → **完全被护甲挡住**，0 dps
- 攻城器械实测（rules 数据）：

| 单位 | 单次伤害 | cd | dps | 拆 4800 HP 城堡 |
|---|---|---|---|---|
| `trebuchet` | (200+250) - 11 = 439 | 9.12s | 38.5（80% 命中） | ~125s |
| `battering_ram` | (2+150) - 8 = 144 | 5s | 28.8 | ~167s |
| `mangonel` | (40+35) - 8 = 67 | 6s | 11.2 | ~430s |

**结论**：只靠士兵永远拆不掉城堡 —— 这正是用户说的「根本打不了尤素福的基地」。

### 根因 D：DE 原版的关键设计没实现 —— 阿方索的营地本该是玩家的基地

DE 原版（ageofempires.fandom.com/wiki/Black_Guards）：

> "bring him towards the king's base (blue), where **the whole base will switch to the
> player's control**."
> "On Standard difficulty, King Alfonso's base has a Castle, which will be given to
> the player with the rest of his base"

现在的 `4.txt` 里，`a1`（阿方索营地）只有：

```
computer_only 0 0 0 0 neutral faction saracens a1 2 scouttower 4 peasant 2 aoe_knight
```

**没有城镇中心**！而且 `trigger ... (transfer_units computer2 player1)` 虽然在
目标 2 里，但转过来的还是一堆没有仓库的村民 + 塔 —— 玩家拿到了「基地」却
依然不能采矿。

### 根因 E：尤素福没有 AI，也不会进攻

probe 实测所有 `computer_only` slot 的 `AI_type` 都是 `timers`（触发器专用、
什么都不做的 AI）。第 5、6 章都有 `trigger computerN (timer 0) (ai intermediate)`
来让敌人真的进攻；第 4 章**完全没有**。

后果：尤素福的 6 个马穆鲁克 + 2 台中型投石车永远缩在基地里，
玩家不需要防守，也无法通过实战检验自己的部队强度。

## 关键设计决策

### 决策 1：玩家起始时代 = 城堡时代

DE 原版第四章是城堡时代（有攻城器械、投石机）。沿用同战役 3/5/6 章的写法，
在 `player` 行末加 `dark_age feudal_age castle_age`：

- `worldplayerbase/base.py:1920-1938`：起始 upgrades 中的 phase 会被注册进
  `player.upgrades` 并应用 phase bonus，`current_phase = castle_age`
- `Player.has()` 按字面名检查 `player.upgrades` → `requirements castle_age` 直接满足
- 必须**同时**列出 `dark_age feudal_age`：`castle_age` 自身的
  `requirements feudal_age any_buildings 2 feudal_age_buildings`
  是按字面名检查的

### 决策 2：玩家起始就带城镇中心 + 兵营 + 攻城工坊 + 房子

这是解决「不能挖矿」和「没工程器械」两个问题的**唯一**根治办法：

- `town_center`：唯一四系资源存放点 → 村民能采集；也是
  `requirements town_center` 那一串经济建筑的前提；还是唯一能
  `can_advance` 时代的建筑。
- `barracks`：能训练 `militia` / `spearman`（`rules.txt:5578`），
  给玩家一条「自己补兵」的路。
- `stables`：能训练 `scout_cavalry` / `aoe_knight` / `camel_rider`
  （`rules.txt:5620`）。
- `workshop`：能造 `battering_ram` / `mangonel` / `scorpion`
  （`rules.txt:5636`）→ 玩家的**可持续**攻城能力。
- `house` x2：+10 人口上限。

人口核算（`population_provided`）：
- `town_center` +5，`house` +5 ×2 = +10 → 共 **15 人口上限**
- 起始单位消耗：`npc_cid_mounted` 1 + `conquistador` 4×2 + `mameluke` 4×2
  + `monk` 2×1 + `peasant` 4×1 = 1+8+8+2+4 = **23**
- 23 > 15 → **人口超载**，连一个村民都补不了！所以 `house` 给 4 座
  （+20 → 25 上限），并且把起始人口降下来。

### 决策 3：起始资源重新分配

起始资源同时决定「能否建城镇中心」和「能否造攻城器械」：

- `town_center` = 275 木 + 100 石
- `house` = 25 木（×4 = 100 木）
- `barracks` = 175 木，`stables` = 175 木，`workshop` = 200 木
- `battering_ram` = 75 金 + 160 木
- `mangonel` = 135 金 + 160 木

起始给 **800 木 / 600 金 / 500 食物 / 400 石**：
建完 TC + 4 房子 + 兵营 + 马厩 + 工坊（275+100+175+175+200 = 925 木）后
仍有余量，马上能造攻城车。

### 决策 4：起始兵力按 DE 原版 + 攻城纵队

DE 原版第四章起始部队（fandom wiki "Starting units"）：

> 2 Scorpions / 2 Monks / 4 Long Swordsmen / 4 Conquistadors /
> 6 Pikemen / 6 Knights / El Cid Campeador

我们照这个思路给，加上攻城器械和能用的经济：

- `npc_cid_mounted` 1（英雄，`key_unit_killed` 失败条件）
- `conquistador` 4（DE 原版有 4 个；Saracen 专属，不可替换）
- `mameluke` 4（DE 原版的「骆驼弓骑兵」= mameluke）
- `pikeman` 6（DE 原版 6 个长矛兵）
- `aoe_knight` 6（DE 原版 6 个骑士）
- `monk` 2（DE 原版 2 个僧侣；也是清掉「黑卫队清真寺」可选目标所需）
- `peasant` 4（经济）
- `battering_ram` 2、`mangonel` 2、`trebuchet` 1（攻城纵队）

**为什么给投石机**：DE 原版推荐用 Trebuchet 打带塔的城墙
（"All three of your enemies have walled cities with many towers, so try using
Trebuchets and garrisoned Battering Rams against them"）。
投石机射程 16 > 城堡箭塔射程 8，可以从射程外安全输出。
`trebuchet` 是 `requirements imperial_age` 且只能由 `aoe_castle` 生产，
但**起始单位表不受 requirements 限制**（`add_unit` 直接实例化，
`base.py:1372-1398`），所以可以直接给。

**攻城 DPS 核算**：投石机 38.5 + 攻城锤 2×28.8 + 中型投石车 2×11.2 = **118.5 dps**
→ 拆 4800 HP 城堡约 40 秒。再加 4 台 `mangonel` 拆尤素福的塔
（scouttower 850 HP / rdf 7 → (40+35)-7 = 68/次 → 11.3 dps）。

### 决策 5：阿方索的营地（a1）必须有城镇中心

DE 原版明确说「基地整个转交给玩家」，而且标准难度下**含城堡**。
现在 `a1` 只有 2 座塔 + 4 村民 + 2 骑士 —— 玩家拿到手也没有仓库。

改成：

```
computer_only 0 0 0 0 neutral faction saracens a1 town_center 2 house 4 peasant 2 aoe_knight 2 scouttower aoe_castle
```

这样目标 2 的 `transfer_units computer2 player1` 之后，玩家在西部
（`a1`）拿到的是**第二个城镇中心**（资源存放点）+ 一座**城堡**
（可生产投石机，DE 原版正是让玩家在阿方索营地里建城堡）。

### 决策 6：`a1` 的 meadow 要够

`nb_meadows_by_square 2` 给每格 2 个 meadow。`a1` 现在要放：
`town_center` + 2 `house` + `aoe_castle` + 2 `scouttower` = **6 座建筑**。
`a1` 现在只有 2 个 meadow（probe 实测 row 0 全是 2）→ 不够。

用 `additional_meadows a1 a1 a1 a1` 补 4 个 → 6 个。

同样，`c3`（玩家出生点）要放：`town_center` + `barracks` + `stables` +
`workshop` + 4 `house` = **8 座建筑**，而 c3 只有 2 个 meadow。
用 `additional_meadows c3 c3 c3 c3 c3 c3` 补 6 个 → 8 个。

（`space` 属性所有单位都是 0，所以**单位数量不受格子上限限制**，
只有建筑占 meadow —— 与第三章的结论一致。）

### 决策 7：尤素福和其他敌人要有真 AI

照第 5、6 章的做法：

```
trigger computer10 (timer 0) (ai intermediate)
```

`berbers_intermediate`（`mods/aoe2/ai.txt`）有真正的 `attack` 线和
`attack_ratio`。这样尤素福会带 6 马穆鲁克 + 2 中型投石车来打玩家，
玩家必须用城堡/攻城器械防守 —— 也让「兵力够不够」变成可验证的事实。

黑卫队海军（computer4..9）也换成 `berbers_intermediate`，让他们
用战舰和塔来守 docks。

### 决策 8：尤素福的基地要有经济，否则他的 AI 永远造不出兵

尤素福现在是 `computer_only 0 0 0 0 non_neutral faction berbers h7 ...`，
**资源全是 0**，只有 4 个村民 —— 他的 AI 连房子都造不出来（没有仓库，
没有资源），永远只有那 6 个马穆鲁克和 2 台投石车。

DE 原版说「摧毁尤素福的城镇中心和城堡才能让他投降」。给他一套完整基地：

```
computer_only 500 500 600 400 non_neutral faction berbers h7 town_center 2 house 2 barracks stables workshop aoe_castle 2 scouttower 8 mameluke 4 camel_rider 2 archer 2 mangonel 10 peasant dark_age feudal_age castle_age
```

- `aoe_castle` + `town_center` → 满足「摧毁 TC 和城堡」的 DE 条件
- `workshop` + `mangonel` → 他能持续造攻城器械
- `barracks` / `stables` → 他能持续造兵
- 资源 + 10 村民 → 他的 AI 能真正运转
- `dark_age feudal_age castle_age` → 他能造城堡时代的东西

同时 `h7` 需要更多 meadow：现在要放 `town_center` + 2 `house` + `barracks`
+ `stables` + `workshop` + `aoe_castle` + 2 `scouttower` = **9 座建筑**，
h7 只有 2 个 → `additional_meadows h7 h7 h7 h7 h7 h7 h7`（补 7 → 9 个）。

### 决策 9：黑卫队海军的经济与防守

六个 dock 各带 2 座 `scouttower`（850 HP / rdf 7）和 2 艘 `war_galley`。
- `war_galley` 是 `airground_type water`，但地图**没有水格**
  （probe 实测 `world.water_squares == []`，全部 80 格都是陆地），
  所以战舰停在陆地上 —— 这跟地图「东海岸」的设计意图不符，但**不影响
  目标 3**（目标判定是 `enemy_building_destroyed <sq> shipyard`）。
- 玩家的陆军能直接打这些陆地上的 dock 和塔（实测 dock 方格可达：
  `7,1 8,1 8,3 8,5 9,2 9,5` 全部 `reachable=True`）。
- 但塔的 `rdg 5 / rdg_range 8` 会射玩家，所以玩家需要攻城器械先清塔。

给黑卫队海军补经济，让他们能持续出兵骚扰：

```
computer_only 400 400 600 200 non_neutral faction berbers <sq> shipyard 2 house 2 peasant 4 war_galley 2 scouttower
```

### 决策 10：目标 4 的判定要同时覆盖城镇中心

DE 原版：「forcing Yusuf to resign requires **destroying his Town Center and his
Castle**」。现在只有 `enemy_building_destroyed h7 aoe_castle`。
改成两个触发器（和第三章「两个目标点用计数器」同样的写法）：

```
trigger player1 (enemy_building_destroyed h7 aoe_castle) (add_var yusuf 1)
trigger player1 (enemy_building_destroyed h7 town_center) (add_var yusuf 1)
trigger player1 repeat (var yusuf >= 2) (do (objective_complete 4) (victory))
```

### 决策 11：资源点分布

战斗全部发生在东部（`h7` 尤素福）和东部海岸（`h2`~`j6` 六个 dock），
而 `c3` 的资源点离战场 4~6 格。加上阿方索营地（`a1`）成为玩家第二个
基地后，西部也有资源。

在东边补资源点，让玩家在推进时有就近的采集点：

- `goldmines 400 h6`（尤素福基地旁 —— 危险但 DE 原版也有类似布局）
- `stone_mines 300 g6`（中东部）
- `woods 400 g5 g6`
- `orchard 200 g6`

`goldmines`/`woods`/`stone_mines`/`orchard` 是复数形式，
`soundrts/lib/map_tokens.py` 的 `expand_deposit_plurals` 会转成单数，
多个坐标写在同一行是支持的。

### 决策 12：起始人口上限

`world.population_limit` 默认 80（`world_objects.py:221`），够用。

但起始部队消耗 23 人口，而起始住房 = TC(5) + 4×house(20) = 25。
25 - 23 = **只剩 2 个空位** —— 玩家必须马上补房子才能继续出兵。

再给 2 座房子 → 6 座 house = 30 住房，23 已用 → 7 空位。
同时起始资源足够建这 6 座房子（6×25 = 150 木）。

最终 `c3` 的建筑数：`town_center` + `barracks` + `stables` + `workshop`
+ 6 `house` = **10 座** → meadow 需要 10 个（`additional_meadows c3` × 8，
加上基础 2 个 = 10）。

## 待验证的引擎细节（probe 已确认）

| 事实 | 实测值 |
|---|---|
| `player` 行未列 phase 时 | `player.upgrades == ['dark_age']` |
| 第 4 章玩家起始住房 | **0** → `available_population == 0` |
| 第 4 章 `nearest_warehouse` | 四系全 `None` |
| 第 5/6 章 `nearest_warehouse` | 四系全 `town_center()` |
| `town_center` 可存放资源 | `resource1 resource2 resource3 resource4` |
| `workshop`/`aoe_castle`/`scouttower`/`shipyard` 可存放资源 | **空** |
| `house`/`mill`/`lumbermill`/`mining_camp`/`barracks` | 全部 `requirements ['town_center']` |
| `town_center` | `requirements ()`，造价 275 木 + 100 石，`population_provided 5` |
| `house` | `population_provided 5`，造价 25 木 |
| `workshop` | `requirements ['castle_age']`，`can_train battering_ram mangonel scorpion siege_tower` |
| `aoe_castle` | 4800 HP / mdf 8 / rdf 11 / rdg 11 / range 8，`can_train trebuchet` |
| `trebuchet` | `requirements ['imperial_age']`，rdg 200，rdg_vs building 250，range 16 |
| `battering_ram` | mdg_vs building 150，rdf 180（免疫箭矢） |
| `mangonel` | mdg 40，mdg_vs building 35，cd 6s，range 7 |
| `conquistador` vs 城堡 | 16 - 11 = 5/次，cd 3s → 1.67 dps |
| `mameluke` vs 城堡 | 7 - 8 = 0 → 完全被挡住 |
| 第 4 章所有 `computer_only` 的 `AI_type` | 全部 `timers`（不会进攻） |
| 第 4 章 `water_squares` | **空**（无水格） |
| `space` | 所有单位 0 → 单位数量不限，只有建筑占 meadow |
| dock 方格可达性 | `7,1 8,1 8,3 8,5 9,2 9,5` 全部可达 |

## 实施清单

- [x] `player` 行：加 `dark_age feudal_age castle_age`，加城镇中心/兵营/马厩/
      工坊/房子/攻城纵队，重分配起始资源
- [x] `a1` 阿方福索营地：加 `town_center` + `aoe_castle` + 房子 + 资源
- [x] `h7` 尤素福：加完整基地（TC/城堡/兵营/马厩/工坊/房子/资源）
- [x] 六个 dock：加经济（房子 + 村民 + 资源）
- [x] 敌人 AI：`(ai intermediate)`
- [x] 目标 4：改成「城堡 + 城镇中心」双判定
- [x] meadow：`additional_meadows c3 ... a1 ... h7 ...`
- [x] 东侧资源点
- [x] 补测试到 `soundrts/tests/test_el_cid_campaign.py`
- [x] 跑 pytest 确认无回归
