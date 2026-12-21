# 单位治疗与伤害（heal_* / harm_*）

面向 **模组作者**：在 `rules.txt` 中为单位配置自带治疗光环、伤害光环、生命/法力回复节奏，无需 Python 源码。与主动技能（`class skill`）和战场区域（`class effect`）配合使用。

## 概述

自 1.4.1.7 起，单位的伤害与治疗拆分为细粒度参数，可写在 **单位 def** 或 **`class effect`** 上。单位上的参数表示该单位持续或周期性地对周围（或自身）产生治疗/伤害效果。

## 伤害参数（harm_*）

| 属性 | 说明 |
|------|------|
| `harm_level` | 每次伤害量（直观数值，1 = 1 点） |
| `harm_cd` | 伤害间隔（秒）；内部以毫秒存储，如 7.5 秒写 `7.5` |
| `harm_ready` | 首次伤害前延迟（秒） |
| `harm_range` | 作用距离（从单位到目标） |
| `harm_radius` | 以目标为中心的作用半径 |
| `harm_target_type` | 目标筛选标签 |

示例（单位自带毒云）：

```
def poison_aura_unit
class soldier
harm_level 2
harm_cd 3
harm_radius 4
harm_target_type enemy unit -building
```

### harm_target_type 行为说明

- **1.4.4.6 起**：技能上的 `harm_target_type` 未配置时默认 **仅对敌人** 生效。
- 可写 `enemy`、`allied`、`ground`、`air`、`unit`、`building` 等；前缀 `-` 排除，如 `-building`、`-undead`。
- 正向标签为 **AND**（须全部满足）。
- 若未写 `enemy` / `allied` 等外交标签，旧版单位 harm 光环可能不分敌友；新 mod 建议显式写 `harm_target_type enemy …`。

## 治疗参数（heal_*）

| 属性 | 说明 |
|------|------|
| `heal_level` | 每次治疗量 |
| `heal_cd` | 治疗间隔（秒） |
| `heal_ready` | 首次治疗前延迟 |
| `heal_range` | 作用距离 |
| `heal_radius` | 作用半径 |
| `heal_target_type` | 目标筛选；正向标签为 **OR** |

示例（牧师式治疗光环）：

```
def priest
class soldier
heal_level 3
heal_cd 2
heal_radius 5
heal_target_type allied unit -undead
```

## 生命与法力回复（regen）

| 属性 | 说明 |
|------|------|
| `hp_regen` | 每秒生命回复 |
| `hp_regen_cd` | 回复 tick 间隔 |
| `hp_regen_ready` | 首次回复延迟 |
| `mana_regen` | 每秒法力回复 |
| `mana_regen_cd` | 法力回复间隔 |
| `mana_regen_ready` | 首次法力回复延迟 |

## 通过 buff 增强治疗/伤害

可在 buff 中修改 `heal_level`、`heal_cd`、`heal_radius` 或 `harm_level` 等（多属性 buff）。示例：

```
def HealEnhancementBuff
class buff
stat heal_level heal_cd heal_radius
v 1 1500 6
duration 300
temporary 1
```

- `heal_level` 的 `v 1` = 真正 +1 点治疗
- `heal_cd` 的 `v 1500` = 1.5 秒冷却（毫秒）
- `heal_radius` 的 `v 6` = +6 范围

技能施加：`effect buffs HealEnhancementBuff`。

## 与 class effect 的关系

`class effect` 实体使用相同的 `harm_*` / `heal_*` 参数，由技能 `effect deploy` 放置到战场。详见 `EFFECT_BUFF_SYSTEM_说明.md`。

## 与技能 effect 的区别

| 方式 | 用途 |
|------|------|
| 单位 `harm_*` / `heal_*` | 单位常驻或周期光环 |
| `class effect` + `deploy` | 临时战场区域（火墙、圣光等） |
| `effect harm_target` / `harm_area` | 主动技能一次性/连击伤害 |
| `effect buffs` | 通过 buff 间接改 heal/harm 属性 |

**不存在** `effect heal` 的可执行技能效果；治疗请用上述三种方式之一。

## 升级成长

单位可配置 `heal_cd_per_level`、`harm_radius_per_level` 等 `*_per_level` 属性，升级时累加。详见 `relnotes.htm` §1.4.4.6。

## 参数对照速查

| 伤害 | 治疗 | 含义 |
|------|------|------|
| `harm_level` | `heal_level` | 每次数值 |
| `harm_cd` | `heal_cd` | 间隔 |
| `harm_ready` | `heal_ready` | 首次延迟 |
| `harm_range` | `heal_range` | 距离 |
| `harm_radius` | `heal_radius` | 半径 |
| `harm_target_type` | `heal_target_type` | 目标过滤 |
