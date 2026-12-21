# D-Phase 2 可行性评估报告

**结论先行 (TL;DR)**: 用户提出的核心假设 ("Creature 8-mixin → cdef class
单继承可拿到 2-3x") **与 cProfile 数据不符**。getattr/hasattr 总耗时
~25.7s (498s 中的 **5.2%**), 即使全部消除也远达不到 2-3x. 真实的热点是
**算法/逻辑本身**, 不是 mixin lookup. 本报告建议**不实施 Phase 2.1**
(任何形式的 mixin 重构), 因为 ROI 远低于 20% 阈值. 详见 §4.

> Phase 2.0 评估输出. 由当前任务并行评估写成. 数据来源:
> `bench_cw1_report.txt` (498.6 s 实时 / 469 ms avg tick, 5min cw1 + 14 AI).
> 测试基线 3019 passed (`pytest soundrts/tests` 2.4 s).
> 60s smoke (`_bench60.py`): 27.98 s 实时, 116.4 ms avg, 0 silent exc.

---

## 1. 8 个 Mixin 文件依赖图

### 1.1 Creature MRO

```
Creature                       worldcreature.py:40
├── CreatureAttributes         worldunit/world_attributes.py:16     (Entity)
├── CreatureMovement           worldunit/world_movement.py:27       (Entity)
├── CreatureAttack             combat/creature_attack.py:8          (Entity, 4 mixins)
│   ├── TargetingMixin         combat/targeting.py:48
│   ├── DamageMixin            combat/damage_effects.py:941
│   │   └── DamageEffectsMixin combat/damage_effects.py:5
│   │       └── DamageCalculationMixin combat/damage_calculation.py:37
│   ├── SplashMixin            combat/splash.py:15
│   ├── HitMissMixin           combat/hit_miss.py:3
│   └── AttackActionMixin      combat/attack_action.py:5
├── CreatureStatusUpdate       worldunit/world_status_update.py:26  (Entity)
├── CreatureAIDecision         worldunit/world_ai_decision.py:40    (Entity)
├── CreatureOrders             worldunit/world_order.py:17          (Entity)
├── CreatureProductionAndBuilding  worldunit/world_production_and_building.py:15  (Entity)
└── CreatureTransport          worldunit/world_transport.py:11      (Entity)
```

真实总 mixin 数 (含 combat 嵌套): **12**, 不是 8. 全部经 `Entity` 共同
祖先, 但 combat mixins 不继承 Entity (DamageCalculationMixin / TargetingMixin /
SplashMixin / HitMissMixin / AttackActionMixin 都裸继承 object).

子类:
- `_Building(Creature)` → `BuildingSite(_Building)`, `Building(_Building)`
- `Unit(Creature)` → `Worker(Unit)`, `Soldier(Unit)`, `Effect(Unit)`

### 1.2 每 mixin public method 计数 (粗略, 含 property/classmethod)

| Mixin | 文件 | method 数 | 标记 |
|---|---|---|---|
| CreatureAttributes | world_attributes.py | 26 | 含 property `height`/`menace`/`activity` 等 |
| CreatureMovement | world_movement.py | 24 | hot: `_near_enough_to_aim` |
| TargetingMixin | combat/targeting.py | 11 | hot: `_choose_enemy`, `can_attack_if_in_range`, `get_effective_*_range`, `in_melee/ranged_range` |
| DamageCalculationMixin | damage_calculation.py | 10 | hot: `_get_melee/ranged_damage_vs` |
| DamageEffectsMixin | damage_effects.py | 5 | `receive_hit` 主入口 (700+ 行) |
| SplashMixin | splash.py | 2 | `splash_aim` 250 行 |
| HitMissMixin | hit_miss.py | 7 | `_hit_or_miss`, `chance_to_hit`, dodge/cover vs |
| AttackActionMixin | attack_action.py | 25 | hot: `aim` (200+ 行), `_attack`, `can_attack`, `_choose_best_weapon_for_target` |
| CreatureStatusUpdate | world_status_update.py | 28 | **顶层 dispatch: `update`** (290 s cumtime) |
| CreatureAIDecision | world_ai_decision.py | 7 | **hot: `decide`** (192 s cumtime) |
| CreatureOrders | world_order.py | 7 | cold: take_order, pickup, drop |
| CreatureProductionAndBuilding | world_production_and_building.py | 2 | cold: be_built |
| CreatureTransport | world_transport.py | 8 | cold (除 `contains_enemy`) |

外部 `isinstance(x, Creature)` 探测点 (grep): `worldcreature.is_an_enemy:395`,
另外 `_Building`/`Building`/`Worker`/`Soldier`/`BuildingSite` 也会被
`isinstance` 检测. 改成 `cdef class CythonCreature` 后 isinstance 还能用,
但 `Worker(Creature)` 这类子类**必须**也是 cdef class 才能保留 isinstance
语义 — 因为 Python class 继承 cdef class 是允许的, 但 cdef class 子类继承
Python class **不允许**.

### 1.3 Mixin 之间的调用图 (only hot)

```
world_ai_decision.decide
  ├──> targeting._choose_enemy          (558 k calls, cumtime 28.4 s)
  │      ├──> perception.known_enemies  (17.8 M, 1 μs each)
  │      └──> world_ai_decision.can_attack (3.07 M)
  │             └──> targeting.can_attack_if_in_range (4.26 M, 5 μs each)
  │                    ├──> damage_calculation._get_melee_damage_vs
  │                    └──> damage_calculation._get_ranged_damage_vs
  ├──> world_ai_decision._get_squares_in_sight  (31 k, _fast Cython)
  ├──> combat.balance                    (334 k, on Player)
  ├──> worldentity.is_inside             (19 M reads via property)
  └──> world_ai_decision._attack         (-> attack_action.aim 内部链)

world_status_update.update (1.14 M calls = 顶层 dispatch)
  └──> decide  (38 % of total)
  └──> action.update / _execute_orders / 各 buff/inventory 排序

world_movement._near_enough_to_aim  (2.99 M calls, 22 s cumtime)
  ├──> damage_calculation._get_melee_damage_vs  (2.99 M)
  └──> damage_calculation._get_ranged_damage_vs (2.99 M)
```

---

## 2. Top-10 hot method (cProfile, 5min cw1 baseline 498.6 s 实时)

按 **tottime** 排序 (Python 自身内部时间, 不含 callee):

| 排名 | Function | tottime | cumtime | ncalls | tt% of 498s | callee 主体 |
|---|---|---:|---:|---:|---:|---|
| 1 | `world_ai_decision.decide` | 72.1 | 192.1 | 1,081,490 | **14.5%** | 一大堆 Python 分支 + 调用 perception/targeting |
| 2 | `perception._bulk_visibility_check` | 42.5 | 48.7 | 14,215 | 8.5% | 已有 perception_fast 提供 helper, 主体仍 Python (250+ 行) |
| 3 | `worldroom._shortest_path_to` | 29.8 | 56.1 | 25,240 | 6.0% | **A* 寻路, 用户禁止动** |
| 4 | `time.sleep` | 28.1 | 28.1 | 13,312 | 5.6% | speed=100 限速, 不可优化 |
| 5 | `perception.known_enemies` | 23.5 | 28.8 | 20,255,045 | 4.7% | 已 Cython 化内层 (`filter_visible_vulnerable_enemies`); 主要剩 Python frame overhead |
| 6 | `targeting.can_attack_if_in_range` | 21.8 | 37.3 | 4,255,544 | 4.4% | 200 ms cache + 长 hasattr/getattr 链 |
| 7 | `builtins.getattr` | 19.1 | 21.0 | 122,450,279 | 3.8% | 散布在所有 mixin |
| 8 | `perception._bulk_memorize` | 15.8 | 18.0 | 22,391 | 3.2% | 大记忆同步; 一帧 ~3 ms |
| 9 | `perception._update_perception` | 15.2 | 111.9 | 14,215 | 3.0% | 顶层 perception 入口 |
| 10 | `world_movement._near_enough_to_aim` | 10.8 | 22.4 | 2,996,383 | 2.2% | 干净算术 + dict vs lookup |

附 (hot 但 ranking 11+):

| Function | tottime | ncalls |
|---|---:|---:|
| `world_status_update.update` | 8.4 (290 cumtime) | 1,143,623 |
| `worldexit.is_blocked` | 7.8 | 4,185,917 |
| `world_ai_decision._get_squares_in_sight` | 7.5 (已 Cython 化 BFS) | 30,996 |
| `combat.player_is_an_enemy` | 6.3 | 18,427,382 |
| `damage_calculation._get_melee_damage_vs` | 5.2 | 6,441,062 |
| `world_ai_decision.can_attack` | 4.8 (44.5 cumtime) | 3,066,192 |
| `damage_calculation._get_ranged_damage_vs` | 4.2 | 6,367,824 |
| `builtins.hasattr` | 6.6 | 58,084,332 |

### 关键观察: getattr/hasattr 合计耗时

```
getattr  19.1 s + hasattr   6.6 s = 25.7 s = 5.2% of 498.6 s
```

**这是 mixin 多继承 attribute lookup 的真实成本上限.** 即使把所有
`self.xxx` / `getattr(self, ...)` 都换成 cdef struct 字段访问, **理论最大
节省也只有 5.2%**. 离 "2-3x" 差一个数量级.

---

## 3. Top-10 hot method 迁移难度评级

| 方法 | tottime | 迁移到 Cython 难度 | 预期节省 (实测口径) | 备注 |
|---|---:|---|---:|---|
| `decide` | 72.1 s | **High** (调 5+ 外部 Python 对象的方法; 30+ 条件分支; 局部状态多) | 5-15 s ≈ 1-3% | cdef class 单继承也只省 `self.xxx` 的部分, callee 仍 Python |
| `_bulk_visibility_check` | 42.5 s | High (250+ 行, 6 层 cache, 闭包 lambda) | 8-12 s ≈ 1.6-2.4% | 可拆出内层热循环 (类似 `filter_visible_vulnerable_enemies` 的做法), 但已经做过一轮 |
| `_shortest_path_to` | 29.8 s | **禁止动** | 0 | A*, 已 Cython 化 |
| `time.sleep` | 28.1 s | 不可优化 | 0 | speed=100 sim throttle |
| `known_enemies` | 23.5 s | Low (已部分 Cython 化), 剩下是顶层 Python | 1-2 s ≈ 0.3% | 内层 `filter_visible_vulnerable_enemies` 已 cpdef |
| `can_attack_if_in_range` | 21.8 s | Med (5+ getattr 防御, 但纯逻辑) | 3-5 s ≈ 0.6-1% | 可把 cache 路径 + 早 return 写成 cpdef 包裹 |
| `getattr` 调用 | 19.1 s | 替换为 class-level default + 直接访问 | 5-10 s ≈ 1-2% | Round 4 已做一波, 剩下都是真正动态的 |
| `_bulk_memorize` | 15.8 s | Med | 2-3 s ≈ 0.4-0.6% | 内层 set/dict 操作 |
| `_update_perception` | 15.2 s | High (顶层 dispatch) | 1-3 s | 同 `_bulk_visibility_check` 思路 |
| `_near_enough_to_aim` | 10.8 s | **Med-Low** (干净算术 + dict lookup) | 3-5 s ≈ 0.6-1% | 已是 `_fast.resolve_vs_lookup` callee; 可包整体函数 |

**全部加总最乐观估计**: 30-50 s 节省 = **6-10% 速度提升**.
保守估计: 15-25 s = **3-5%**.

---

## 4. 关键技术判断: 为什么 cdef class 单继承不能拿到 2-3x

### 4.1 假设审视

用户假设: "MRO lookup 慢 → cdef class 单继承 → 2-3x".

**问题 1**: cProfile 数据 122 M 次 getattr + 58 M 次 hasattr 合计仅 25.7 s
(498.6 s 的 5.2%). MRO lookup 在 CPython 3.11 有 inline cache, 实测每次
~150-300 ns, 不是主要成本. 大头是**方法体本身**的 Python 字节码 dispatch.

**问题 2**: 即使 `Creature` 变成 `cdef class`, **所有外部对象** (Player,
Square, BuildingSite, Action, Order, World) **仍是 Python 类**. 热路径里
绝大多数 attribute 访问是 `self.player.xxx`, `self.place.xxx`,
`self.world.xxx`, `target.expanded_is_a` — 这些访问 Python 对象的成本不变.

**问题 3**: Cython cdef class 只对 **typed self attributes** 加速. 用 `cdef`
声明的字段读取 ~10 ns, 比 Python 属性 ~200 ns 快 20x. 但 hot path 上
typed-self 访问只占少数 (相比外部对象方法调用).

举例: `decide()` 里典型一行 — `self.player.balance(self.place, ...)`:
- `self.player` (typed cdef): 10 ns
- `.balance` (Python method on Player): 200 ns
- `self.place` (typed cdef): 10 ns
- `.balance(...)` 方法调用 + body 执行: 数百 ns - 数 μs

cdef class 节省的: 200 ns × 2 / call = 400 ns / call.
`decide` 1.08 M 次 × ~10 个 self.xxx 平均 / call → 节省 ~5 s = **1%**.

### 4.2 现有 Cython 子集已经完成的事

| Cython 模块 | 已优化的范围 | 节省量级 (推断) |
|---|---|---|
| `combat_fast.pyx` | `resolve_vs_lookup`, `range_check`, `calc_actual_damage`, `calc_hit_chance`, `calc_splash_factor`, `dot_product_2d`, `square_of_distance` | 累计 5-10% |
| `perception_fast.pyx` | `filter_in_radius`, `filter_in_radius_with_cb`, `filter_visible_vulnerable_enemies`, `merge_buckets_3x3` | ~5% |
| `worldroom_fast.pyx` | A* 内层 | 显著 (already done) |
| `world_buckets_fast.pyx` | 空间索引 | 中等 |
| `world_ai_decision_fast.pyx` | `compute_decide_interval`, `bfs_squares_in_sight` | ~2-3% |
| `movement_fast.pyx` | (内层运动算术) | 小 |
| `world_ai_decision_fast.pyx` | (decide 内层 BFS) | 小 |
| `collision_fast.pyx` / `nofloat_fast.pyx` | 通用数学/碰撞 | 中 |

**结论**: 现有 _fast 模块已经把"易剥离的算术内层"做完了. 剩下的难度
在于**算法层面**, 不是 mixin 层面.

### 4.3 三个方向真实可行性

#### A. cdef class 单继承 base

- **可行性**: 技术上可以. 把 `CreatureAttributes` + `CreatureMovement` +
  `CreatureAIDecision` 部分字段 (x/y/o/hp/mdg/rdg/mdf/rdf/speed/ai_mode_id
  /place/player/world/_last_decide_time) 合并到 `cdef class CythonCreature`.
- **实际节省**: 估计 **5-8%** (typed self.xxx 在 hot path 的占比).
- **风险**:
  1. `Creature.__init__` 有 250+ 行复杂初始化, 大量 `getattr(type(self), 'xxx', default)` 风格. cdef class 不能动态 set 任意属性; 需要把所有 vs dict 也声明成 cdef 字段或 dict 类型.
  2. `Worker(Unit)` / `Soldier(Unit)` / `Building(_Building)` 都 override `__init__` 并写 `self.xxx = type(self).xxx`. 必须保持子类是 Python class 继承 cdef base, 才能允许动态属性 — 这意味着 hot path 上的 self.xxx 又退回 Python attribute lookup (PyObject_GenericGetAttr), **就丢了主要的速度收益**.
  3. cloudpickle 兼容性. SoundRTS 网络对局用 pickle 序列化 World. cdef class 必须显式声明 `__reduce__`. 否则同步崩溃.
  4. 测试覆盖: 3019 个 pytest. 改 base class 必然破坏一批 mock/spec 测试.
- **结论**: ROI **极低 + 风险极高**. **不推荐.**

#### B. hot method 平铺 (把 mixin 方法 copy 到 Creature 类体)

- **可行性**: 技术上简单. 但 CPython 3.11 已经对单继承 + 类内方法有
  bytecode inline cache, MRO lookup 实际成本不到 100 ns. 看 (Python 3.11
  PEP 659 "Specializing Adaptive Interpreter").
- **实际节省**: 估计 **<2%**. 几乎不可测.
- **风险**: 代码膨胀, 维护困难.
- **结论**: **不推荐**.

#### C. C struct sidecar (`self._fast`)

- **可行性**: 给 `Creature` 加 `_fast` 字段, cdef class `CreatureFastState`
  缓存 hp/x/y/mdg/rdg/place_id 等. hot path 内层走 `self._fast.x`.
- **实际节省**: 取决于 hot path 改写多少. 如果改 `_near_enough_to_aim`
  和 `can_attack_if_in_range`, 估计 **3-5%**.
- **风险**: 同步开销. 每次 `self.x = ...` 都要 `self._fast.x = self.x`,
  或者用 descriptor (拖慢). 容易出 stale data bug (RTS desync).
- **结论**: **不推荐**. 收益与改写量不成比例.

### 4.4 真正有数据支撑的优化方向 (out of D-Phase 2 mixin 重构范围)

按 ROI 从高到低:

1. **`_bulk_visibility_check` 内层 place 循环 Cython 化** (-1.5 to -3%, 中风险): 250 行函数有 6 层 cache + 一个 `for place in objects_by_place` 大循环. 把循环体 + 缓存查找路径剥离到 cpdef 函数.
2. **去掉 `decide` 里 30+ 个 `hasattr/getattr` 默认值** (-1 to -2%, 低风险): 当前一些缓存字段 (`_can_attack_cache`, `_can_attack_cache_bucket`) 仍走 getattr 默认值. Round 4 已做一波, 剩下都需要全局影响评估.
3. **`_near_enough_to_aim` + `can_attack` 整体 cpdef 包装** (-1 to -2%, 中风险): 两个函数都是干净算术, 接收 self/target 作 PyObject. 整体迁移可省 Python frame overhead.
4. **`update` 顶层 inventory/buff 排序去掉每帧 hash(tuple(...))** (-0.5 to -1%, 低风险): 1.14 M 次每帧排序, 大多数 buff/inventory 不变. 可以用 dirty flag.

**这些都不是 D-Phase 2 "mixin → cdef class" 范畴, 而是延续 D-Phase 1
的"剥内层算术到 Cython"思路**. 累计上限约 -5 到 -8%.

---

## 5. 推荐的实施路径

### Option 1: 不做 Phase 2.1 (推荐)

理由:
- Phase 2.0 数据明确显示 mixin 重构的 **理论上限** 是 -5% 左右, 远低于
  用户设定的 -20% 阈值.
- 风险/收益比极差: 改 cdef class base → 高概率破 pytest, 破 pickle 兼容,
  改子类 __init__, 仍只省 5%.
- D-Phase 1 已经把"易摘的果实" (compute_decide_interval, vs_lookup,
  range_check, filter_in_radius, 等) 摘完, 累计 -41.5%.
- 剩余空间在**算法/数据结构**层, 不在 mixin 结构层. 例如:
  - perception 改 incremental update (现在大多 full rebuild)
  - decide 进一步降频 (但用户明确禁止)
  - 减少 `known_enemies` 17.8 M 次调用 (例如批量过滤)
  - 路径缓存 (但 A* 已做)

### Option 2 (若真要做): 小步骤 incremental cdef 实验

不重构 mixin, 仅把 `_near_enough_to_aim` 和 `can_attack_if_in_range`
**整体函数** 迁到 `world_ai_decision_fast.pyx` 作 `cpdef bool can_attack_internal(self, target)`. self/target 作 PyObject 传入.

预期: -2 to -4%. 测试影响: 低 (因为函数级替换, 不动 class).
工作量: 2-4 小时.

但因 ROI 仍 <20%, 仍不建议.

### Option 3 (用户应该考虑, 但 spec 明确禁止): AI 决策降频

- decide 在 chase/offensive 模式现在 100 ms 间隔, 1.08 M 次/5min.
- 改成 150 ms → ncalls 减 33%, decide cumtime 192 → 128 s, **节省 ~12%**.
- 唯一确定能拿到 >10% 的优化.
- 用户在 "你必须避免的事" 中列为禁止. 跳过.

---

## 6. 给用户的最终建议

> 本任务我已完成 Phase 2.0 评估. **建议不进入 Phase 2.1.**

诚实陈述:

1. **cProfile 数据不支持 "mixin 重构 → 2-3x" 的假设.** mixin attribute
   lookup 仅占总时间 5.2%. 真实 hot path 是方法体 Python 字节码 + 调用
   外部 Python 对象的方法.

2. **D-Phase 1 已逼近 Python 层 Cython 优化的天花板**. 累计 -41.5% 是
   合理范围 (851 → 498 s). 进一步压到 ~250 s 需要**算法变更**, 不是
   Cython 优化.

3. **推荐下一步方向**:
   - (a) 重新审视用户禁止的 "AI 决策频率" 约束. 这是数据上唯一确定 >10%
     的途径. 如果 chase/offensive 从 100 ms → 150 ms 不影响游戏体验,
     可拿到 ~12%.
   - (b) 算法层优化: incremental perception, batch known_enemies
     pre-filter, place-level visibility memoization. 工作量大但有 -10
     to -20% 空间.
   - (c) 接受当前性能, 把工程重心转向**功能/平衡**而不是性能.

4. **本次不修改任何代码** (因为 Phase 2.1 的最高 ROI 估算 <20%, 按 spec
   规定不实施). pytest 3019 passed, 60s smoke 27.98 s real / 116 ms avg /
   0 silent exc. 当前代码状态健康.

