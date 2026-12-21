# 战场效果（class effect）与 Buff 系统

面向 **模组作者**：在 `rules.txt` 中用 `class effect` 配置战场区域效果，用 `class buff` / `class debuff` 配置增益减益；通过技能 `effect deploy` 或 `effect buffs` / `debuffs` 施加。无需 Python 源码。

## 战场效果（class effect）

自 1.4.1.7 起，`class effect` 实体可在地图上持续造成范围伤害、治疗或携带 debuff。

### 伤害区域示例

```
def exorcism
class effect
harm_level 2
harm_cd 7.5
harm_radius 6
harm_target_type undead
debuffs b_slow
```

### 治疗区域示例

```
def holy_ground
class effect
heal_level 5
heal_cd 3
heal_radius 4
heal_target_type allied unit
```

### 参数说明

伤害与治疗参数与单位上的 `harm_*` / `heal_*` 相同（见第二节「单位治疗/伤害」）。`class effect` 还可写 `decay`（存活秒数，deploy 时也可由技能指定）。

### 通过技能部署

```
def skill_blizzard
class skill
effect deploy 8 blizzard_fx
effect_target ask
effect_range 10
```

语法：`effect deploy <秒> [<数量>] <effect类型名>`

与 `effect summon` 不同：deploy 只生成 `class effect`，不生成单位。可选 `summon_requires_build_field` / `summon_requires_marked_field`（如菌毯肿瘤）。

内置示例见 `res/rules.txt`（牧师 `effect deploy` + 驱魔 `class effect`）。

## Buff 与 Debuff（class buff / class debuff）

### 基本语法

```
def b_slow
class debuff
stat speed
v -2
duration 10
temporary 1
stack 1
```

| 属性 | 说明 |
|------|------|
| `stat` | 影响的属性（可多个） |
| `v` | 固定加值 |
| `dv` | 每秒变化量（配合 `dt`） |
| `percentage` | 百分比加成 |
| `duration` | 持续时间（秒） |
| `temporary` | `1` = 死亡时移除 |
| `stack` | 叠加层数 |
| `target_type` | 可作为 buff 目标的条件（AND 逻辑） |
| `buff_radius` | 光环半径（光环型 buff） |

### 技能施加 buff

```
def skill_douzhuan
class skill
effect buffs b_douzhuan
effect_target self
```

```
def skill_curse
class skill
effect debuffs b_slow
effect_target ask
effect_range 8
```

攻击也可附带：`buffs` / `debuffs` 写在单位 def 上，或通过 `attack_trigger_buffs` 等触发。

### 伤害反弹（reflect_percent）

**没有** `effect reflect` 关键字。反弹须在 buff 上配置：

```
def b_douzhuan
class buff
duration 8
temporary 1
reflect_percent 100
```

再由技能 `effect buffs b_douzhuan` 施加。wuxia mod 的「斗转星移」即此模式。

`reflect_percent` 为整数百分比（100 = 全额反弹）。

### 多属性 buff

一个 buff 可同时影响多个属性：

```
def HealEnhancementBuff
class buff
stat heal_level heal_cd heal_radius
v 1 1500 6
duration 300
temporary 1
```

值匹配规则：

- 属性数 = 值数：一一对应
- 值不足：用最后一个值填充
- 单个值：应用到所有属性

直观数值属性（`v 1` = 1 点）：`hp`、`mdg`、`rdg`、`heal_level`、`harm_level`、`heal_radius`、`harm_radius`、`speed` 等 20+ 项。

时间类（毫秒）：`heal_cd`、`harm_cd`、`mdg_cd`、`rdg_cd` 等。

### 触发式 buff

```
def CombatStanceBuff
class buff
stat mdg rdg
v 30 25
duration 100
temporary 1
is_active 1
mdg_trigger_rate 80
```

| 模式 | 属性 |
|------|------|
| 攻击命中后 | 默认 |
| 发起攻击时 | `is_active 1` |
| 遭受攻击时 | `is_passive 1` + `trigger_condition` + `passive_trigger_rate` |

### Buff 音效（style.txt）

```
def b_douzhuan
triggered douzhuan_proc
noise loop douzhuan_hum
```

- `triggered`：施加瞬间播放
- `noise loop`：持续期间循环
- `noise repeat <间隔> <音效…>`：按间隔重复

## 目标类型过滤（target_type）

buff / debuff 的 `target_type` 语法与 `harm_target_type` 一致，多条件 **AND**。支持 `-tag` 排除：

```
target_type unit -undead -building
```

## 与技能系统的关系

| 技能 effect | 作用 |
|-------------|------|
| `effect deploy` | 放置 `class effect` |
| `effect buffs` / `debuffs` | 对目标施加 buff |
| `effect harm_target` / `harm_area` | 直接伤害（不经过 effect 实体） |

完整技能关键字见 `GENERIC_SKILL_SYSTEM.md`（第一节）。

## 快速参考

### 治疗增强 buff

```
def heal_aura_buff
class buff
stack 1
stat heal_level heal_cd heal_radius
v 1 1500 6
temporary 1
duration 10
target_type self
```

### 伤害增强 buff

```
def harm_aura_buff
class buff
stack 1
stat harm_level harm_cd harm_radius
v 2 -1000 4
temporary 1
duration 15
target_type self
```

在 [MULTI_ATTRIBUTE_BUFF_说明.md](MULTI_ATTRIBUTE_BUFF_说明.md) 中有更完整的多属性 buff 示例。伤害反弹使用 buff 属性 `reflect_percent`（整数百分比，100 = 全额反弹），由技能 `effect buffs` 施加；无独立 `effect reflect`。wuxia 示例见 `b_douzhuan`。
