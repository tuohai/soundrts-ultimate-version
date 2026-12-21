# D-Phase 2 实施路线图

> 配套文档: `D_PHASE_2_FEASIBILITY.md` (上一轮 session 已写, 含详细 cProfile / MRO / ROI 分析).
> 本文件是基于该可行性结论的**实施侧路线图** — 8 个 mixin 的合并难度评级 +
> 实际可拆 PR 序列 + 每个 PR 的预期收益与风险.
>
> **重要前提**: 用户假设的 "cdef class 单继承 → 2-3x" **不被数据支持**.
> getattr/hasattr 合计 5.2% (25.7 s / 498.6 s), 完全消除也达不到 2-3x.
> 真实可达上限 (D-Phase 2 全套做完) 估算 **5-10%**, 即 498s → 450-475s,
> 累计 1.05-1.13x 进一步加速 (相对 D-Phase 1 后基线).
>
> 路线图按 **保守 ROI** 排列, 每一步独立可验证 + 可回滚. 用户若不接受
> "实际上限 1.1x", 推荐转向 `D_PHASE_2_FEASIBILITY.md §6` 的算法层方向
> (incremental perception / batch known_enemies 等) 或重新审视 AI decide
> 频率约束.

---

## 1. Creature 8 mixin 合并难度评级

> Creature MRO (`worldcreature.py:40`):
> `Creature → CreatureAttributes → CreatureMovement → CreatureAttack → CreatureStatusUpdate → CreatureAIDecision → CreatureOrders → CreatureProductionAndBuilding → CreatureTransport → Entity → object`
>
> 含 `CreatureAttack` 内部的 4 个嵌套 mixin (Targeting/Damage/Splash/HitMiss/AttackAction),
> 真实 MRO 深度 **20**.

| # | Mixin | 文件 | LOC | 难度 | 风险 | 预期净收益 | 备注 |
|---|---|---|---:|---|---|---:|---|
| 1 | `CreatureProductionAndBuilding` | `world_production_and_building.py` | **37** | ⭐ Trivial | 极低 | <1% | 只有 2 方法; `_delta` 是 dead code (被 CreatureAttributes._delta 覆盖); `be_built` 冷路径 |
| 2 | `CreatureOrders` | `world_order.py` | 107 | ⭐⭐ Easy | 低 | <1% | 7 方法; 全冷; 无 property / 无元类 |
| 3 | `CreatureTransport` | `world_transport.py` | 279 | ⭐⭐ Easy | 低 | <1% | 8 方法; transport 相关; 几乎所有方法冷 (`contains_enemy` 例外) |
| 4 | `CreatureStatusUpdate` | `world_status_update.py` | 1172 | ⭐⭐⭐ Medium | 中 | 1-2% | **顶层 dispatch `update` 在此** (1.14 M calls); 含 `heal/harm_nearby_units`; 类级 cache 字段 |
| 5 | `CreatureAIDecision` | `world_ai_decision.py` | 466 | ⭐⭐⭐ Medium | 中 | 1-2% | **hot: `decide`**; D-Phase 1 已 Cython 化 `compute_decide_interval` / BFS; class 体合并不会再加速 Cython 部分 |
| 6 | `CreatureMovement` | `world_movement.py` | 421 | ⭐⭐⭐ Medium | 中 | 1-2% | hot: `_near_enough_to_aim`, `_reach`; `_can_go_cache` 实例 dict (合并不影响) |
| 7 | `CreatureAttributes` | `world_attributes.py` | 494 | ⭐⭐⭐⭐ Hard | 中-高 | 1-2% | **多个 `@property`** (menace/activity/height/is_dead/actual_speed 等); 类级 `interpret` classmethod; 多次重复定义 `actual_speed` 需清理 |
| 8 | `CreatureAttack` | `combat/creature_attack.py` (+5 嵌套) | 13 + 1185+853+423+384+263 ≈ 3100 | ⭐⭐⭐⭐⭐ Hard | 高 | 2-3% | 包含 5 个嵌套 mixin (Targeting/Damage/Splash/HitMiss/AttackAction); **hot: `aim`, `_attack`, `_choose_best_weapon_for_target`, `_get_*_damage_vs`**; 任一改动牵动 combat 全套测试 |

### 阻断因素核查 (好消息)

经全代码库 grep 确认:
- ❌ **没有** `__init_subclass__` / metaclass — 不会阻断 class 合并.
- ❌ **没有** `isinstance(x, CreatureXxx)` (针对任何 mixin) — 合并后类型检查不变.
- ❌ **没有** `__slots__` 已存在 — 不冲突.
- ❌ **没有** `cached_property` 在 Creature 路径 (`Square` 用了但与 Creature 独立).
- ✅ 8 mixin 全部继承自 `Entity` (`CreatureAttack` 路径除外, 内含 4 个裸继承 `object` 的 mixin), 合并不破单继承拓扑.
- ⚠️ `Worker(Unit) / Soldier(Unit) / Effect(Unit) / Building(_Building) / BuildingSite(_Building)` 通过 `super().__init__()` 调用父类初始化, 合并后 MRO 改变会影响 super 链, **但因 mixin 全部用 same-base (`Entity`)**, 实际 super 链不会断.

### 不可合并 / 必须保留 Python class 的项

实际上 **8 个 mixin 全部可以合并** — 没有任何技术阻断. 唯一例外是
`CreatureAttack` 嵌套的 5 个 combat mixin (TargetingMixin/DamageCalculationMixin/...),
他们已被独立的 cython `_cf` 模块 (`combat_fast.pyx`) 使用 — 合并后需重新核对
cython 调用入口. 这是工程量, 不是阻断.

### Cython cdef class 化候选 (≠ 合并)

如果未来真要走 cdef class 路线 (本路线图不推荐):

| 字段 | 类型 | 合并难度 |
|---|---|---|
| `x`, `y`, `o`, `hp`, `hp_max`, `mdg`, `rdg`, `mdf`, `rdf`, `speed` | `int` cdef | 易 |
| `mdg_range`, `rdg_range`, `mdg_minimal_range`, `rdg_minimal_range` | `int` cdef | 易 |
| `ai_mode_id` (现已 int) | `int` cdef | 易 |
| `place`, `player`, `world`, `action` | object (PyObject) | 易 |
| `mdg_vs` / `rdg_vs` / ~40 个 vs dict | dict (PyObject) | 中 |
| `orders`, `inventory`, `_buffs`, `_cooldowns` | list/dict | 中 |
| `expanded_is_a` | set | 中 |
| `_can_go_cache`, `_decision_cache` 等 ~20 个 cache dict | dict | 中-易 (但与子类 monkeypatch 冲突) |
| `__init__` 的 ~80 个 `self.xxx = type(self).xxx` | 需手写 cdef __init__ | 中 |

实际收益评估 (取自 `D_PHASE_2_FEASIBILITY.md §4`): **5-8%**.

---

## 2. Place / Player hot-path 类调研

### Place (`worldroom._Space / Square`)

- `_Space` (`worldroom.py:61`) 22 行, 是 Square / Inside 共同基类.
- `Square(_Space)` (`worldroom.py:81`) 是热点, 含 cached_property `objects` 等.
- **关键: 已用 `@cached_property` (descriptor)** — Cython cdef class 不能直接继承 functools.cached_property 风格的描述符, 需要手写 cython property.
- 内部 A* 已经 cython 化 (`worldroom_fast.pyx`).
- ROI: cdef class 化 Square 需要重写 cached_property → cython property descriptor (中等), 但 Square 是 24×24 网格上 ≤576 个实例, attribute access 没有 Creature 那么 hot. 不推荐.

### Player (`worldplayerbase/`)

- `Player(BasePlayer, PerceptionMixin, ResourcesMixin, TriggersMixin, CombatMixin, CommandsMixin)`.
- `base.py` 1293 行 + perception 1585 行 + triggers 1292 行 = 极大.
- **关键阻断: `Player.__setattr__` (`base.py:255`) 做了 negative-clamping for `population`/`used_population`**. cdef class 化需要保留这个语义 — cdef class 允许定义 `__setattr__` 但会失去 C 级字段加速 (变成 Python 属性 dispatch).
- `_buckets` (空间索引), `_known_enemies`, `_global_vision_cache` (类级) 等都是 dict, cdef 化不会加速 dict 操作本身.
- ROI: 极低. Player 的 hot 是 `_bulk_visibility_check` (250 行 Python 大循环, 已经做过缓存优化), 改 cdef class 帮不上.

### 结论 (Place/Player 段)

两个类都不推荐 cdef class 化. Place 的 cached_property + Player 的 __setattr__
让收益严重缩水. 真要优化, **方向应该是把 `_bulk_visibility_check` 内层循环
剥离到 cpdef 函数** (类似 D-Phase 1 对 `bfs_squares_in_sight` 的做法).

---

## 3. PR 序列设计

每个 PR 独立可验证 (compile + pytest 3019 + bench), 可单独回滚.
按 **风险升序** 排列:

### PR1 (本次 session): 合并 `CreatureProductionAndBuilding` → `Creature` ⭐ Trivial

**目的**: 验证 mixin 合并工具链 (改 import / 改 bases / 删 dead code / 跑测试).
**改动**:
1. 把 `CreatureProductionAndBuilding.be_built` 复制到 `Creature` 类体 (worldcreature.py:1280 之前合适位置).
2. 删除 `CreatureProductionAndBuilding._delta` (dead code; `CreatureAttributes._delta` MRO 在前覆盖).
3. 从 `Creature.__bases__` 移除 `CreatureProductionAndBuilding`.
4. 删除 `from .world_production_and_building import CreatureProductionAndBuilding`.
5. 保留 `soundrts/worldunit/world_production_and_building.py` 文件 (作为空 stub) 或删除.

**预期**: bench real time ±1% (无显著变化), MRO 深度 -1, 验证流程顺畅.
**风险**: 低. 没有外部 isinstance 检查; `be_built` 调用方 (`worldorders/movement.py:236 self.target.be_built(...)`) 不变.

### PR2: 合并 `CreatureOrders` (107 LOC) ⭐⭐ Easy

**改动**: 把 7 个方法 (`take_order`, `take_default_order`, `check_if_enough_resources`,
`cancel_all_orders`, `must_build`, `pickup`, `drop`) 复制到 `Creature` 类体.
**预期**: <1%. **风险**: 低.

### PR3: 合并 `CreatureTransport` (279 LOC) ⭐⭐ Easy

**改动**: 8 个方法 (`have_enough_space`, `load`, `load_all`, `_can_load_from_terrain`,
`unload_all`, `contains_enemy`, `nearest_water`, `get_observed_squares`,
`get_observed_squares_optimized`). 含 `print` 调试输出 (不动).
**预期**: <1%. **风险**: 低-中 (load/unload 有副作用, 跑 pytest 验证).

### PR4: 合并 `CreatureStatusUpdate` (1172 LOC) ⭐⭐⭐ Medium

**改动**: 28 方法 + 类级 cache 字段 (`_cached_inventory_hash`, `_cached_buffs_hash` 等)
合并到 `Creature` 类体. **顶层 `update` dispatch 在此**.
**预期**: 1-2%. **风险**: 中. 改动后 `update` 路径所有测试都需重跑.

### PR5: 合并 `CreatureMovement` (421 LOC) ⭐⭐⭐ Medium

**改动**: 24 方法包括 hot `_near_enough_to_aim`, `_reach`, `_can_go`.
保留 `_can_go_cache` 实例字段.
**预期**: 1-2%. **风险**: 中.

### PR6: 合并 `CreatureAIDecision` (466 LOC) ⭐⭐⭐ Medium

**改动**: 7 方法 (`decide`, `_get_squares_in_sight`, `_py_bfs_squares_in_sight`,
`in_attack_range`, `can_attack`, `immediate_order_toggle_ai_mode`,
`immediate_order_toggle_counterattack`).
**警告**: 不能改 D-Phase 1 新增的 cython 调用 (`_fast.compute_decide_interval`,
`_fast.bfs_squares_in_sight`).
**预期**: 1-2%. **风险**: 中.

### PR7: 合并 `CreatureAttributes` (494 LOC) ⭐⭐⭐⭐ Hard

**改动**: 26 方法 + 多个 @property + classmethod `interpret`.
特殊清理: `actual_speed` 在源文件中重复定义 3 次, 合并时只保留一次.
**预期**: 1-2%. **风险**: 中-高 (property 行为微妙).

### PR8: 合并 `CreatureAttack` + 5 嵌套 combat mixin (3100 LOC) ⭐⭐⭐⭐⭐ Hard

**改动**: 最大. 涉及 `combat_fast.pyx` 入口核对.
建议**分子 PR**: 8a (TargetingMixin), 8b (HitMissMixin), 8c (SplashMixin),
8d (DamageMixin 链), 8e (AttackActionMixin).
**预期**: 2-3% (累计). **风险**: 高 (combat 全套测试覆盖).

### 累计目标 (PR1-PR8 全做完)

- **乐观**: 498.6s → ~460s (-7.8%) = 1.08x 进一步加速.
- **悲观**: 498.6s → ~490s (-1.7%) = 1.02x.
- **达不到** 用户提出的 2-3x real-time 目标 (即 100-167s real).

---

## 4. 真正能拿到 >10% 的方向 (out of scope, 推荐主 agent 评估)

按 ROI 从高到低 (摘自 `D_PHASE_2_FEASIBILITY.md §4.4`):

1. **`_bulk_visibility_check` 内层 place 循环 Cython 化** (-1.5 to -3%, 中风险):
   250 行函数有 6 层 cache + 一个大循环, 类似 D-Phase 1 拆 `bfs_squares_in_sight`
   的做法.
2. **`_near_enough_to_aim` + `can_attack` 整体 cpdef 包装** (-1 to -2%, 中风险):
   两个干净算术函数 (2.99 M / 3.07 M 次调用), self/target 作 PyObject 传入.
3. **`update` 顶层 inventory/buff 排序加 dirty flag** (-0.5 to -1%, 低风险):
   1.14 M 次每帧 hash(tuple(...)).
4. **(用户明确禁止)** AI decide 频率从 100 ms → 150 ms in chase/offensive (-12%):
   唯一确定 >10% 的途径.
5. **算法层**: incremental perception (现在大多 full rebuild), batch
   known_enemies pre-filter (17.8M calls/5min).

把上述 1+2+3 一起做, 估计 -3 to -6%, 累计 D-Phase 2 全套 (mixin 合并 + 内层 Cython)
**乐观上限 -10 to -15%**, 即 498.6s → 425-450s = 1.10-1.17x 进一步加速.

仍**远达不到** 2-3x real-time 目标. 真要 2-3x 必须改算法或放松约束 (decide 频率).

---

## 5. 推荐路径

| 目标 | 推荐路径 | 工作量 | 实际可达 |
|---|---|---|---|
| 想验证 mixin 合并是否有效 | PR1 (本次 session 实施) | 0.5-1h | 验证 OK |
| 想拿 D-Phase 2 全部理论收益 | PR1-PR8 全做 + 内层 Cython | 1-2 周 | 1.10-1.17x |
| 真要 2-3x real-time | 算法层重构 / 放松 decide 频率 | 数周-数月 | 1.5-3x (取决于约束) |
| 当前已够好, 转方向 | 接受现状, 工程重心转功能 | 0 | — |

**本次 session 实施**: PR1, 验证基础设施.
**后续 session 选项**: 用户决定继续 PR2-PR8, 还是转向算法层 / 内层 Cython.
