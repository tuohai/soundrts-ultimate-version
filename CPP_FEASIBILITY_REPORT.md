# 用 C++ 提升 SoundRTS 性能 - 可行性评估报告

> 任务: 评估 "用 C++ 进一步提升性能" 是否可行、能拿多少。
> 方法: 三层实测 (Layer 0/1) + 量化论证 (Layer 2), 用数据说话, 不盲目重写。
> 基线: 5min cw1 + 14 AI bench = 387.7 s (相对最初 851.2 s 已 2.2x);
> pytest 3545 collected, 全绿。
> 机器: win32 10.0.26200, Python 3.11.8, MSVC 14.44 (/O2 /GL /openmp)。

---

## 0. 结论先行 (TL;DR)

1. **代码库早就在用 C 了**: 8 个 `_fast.pyx` 经 Cython 编成 C 再编成 `.pyd`,
   热点已跑原生码。把 `.pyx` 切到 **C++ 语言模式几乎零收益** (实测 +2.1%,
   在噪声内; 同一份 C 代码两次跑相差 24.7%)。
2. **单函数级 "改成原生 C++" 拿不到数量级加速**: 只要数据还在 Python 对象里,
   每次访问 `obj.x` / `unit.sight_range` 都要穿越 Python 边界。实测把热点内层
   循环用 C++ 包起来 (对象仍是 Python) 只有 **~2x** — 和现有 Cython cpdef wrap
   同档; 而 "原生数组但逐对象调用" 反而 **0.46x (更慢)**。
3. **唯一的数量级路径是把模拟状态搬进原生层 (ECS)**: 同一内层循环, 数据全在
   typed 数组 + 一次批量调用, 实测 **127x**。但这要求重写 Creature/Player 的
   状态模型, 冲击确定性 / cloudpickle 网络同步 / 3545 测试, 是 **数周-数月级
   高风险工程**, 且受 Amdahl 限制整体真实收益远小于 127x。
4. **建议**: **不值得为 C++ 做单函数级改写** (与现有 Cython 同档, 边际收益
   < 3%)。若要冲 2-3x, ECS 重写是唯一 C++ 路径但风险极高; **性价比更高的是
   算法层 incremental perception (-5%~-10%, 中风险)**, 与语言无关。

---

## 1. Layer 0 — C++ 语言模式空跑实验

### 1.1 做法

给已有热点模块 `combat/combat_fast.pyx` 顶部加 `# distutils: language = c++`,
`--force` 重编 (MSVC 用 `/Tp ... .cpp /EHsc` 走 C++ 编译器, 已确认), 对 10 个
纯算术 / dict-lookup cpdef 热点做紧循环微基准 (脚本 `_cpp_microbench.py`)。

> 为何用微基准而非 `bench_cw1.py`: 5min bench 的自然变异 (数 %) 远大于语言模式
> 差异, 无法分辨 "C++ 收益 0%" 与 "2%"。ns/call 微基准精度足够暴露真实 codegen 差异。

### 1.2 数据 (ns/call, 越低越好)

| 函数 | C-baseline | C++ (distutils) | C-confirm (同 C 码) |
|---|---:|---:|---:|
| range_check | 81.87 | 86.56 | 74.36 |
| calc_actual_damage | 75.61 | 87.55 | 73.34 |
| calc_hit_chance | 87.03 | 94.25 | 81.44 |
| square_of_distance | 85.64 | 86.05 | 78.87 |
| dot_product_2d | 75.49 | 76.13 | 84.16 |
| apply_piercing | 71.49 | 68.75 | 75.69 |
| clamp_0_100 | 59.30 | 57.12 | 67.30 |
| calc_splash_factor | 74.73 | 70.91 | 129.15 |
| resolve_vs_lookup | 81.78 | 82.62 | 152.57 |
| compute_damage_vs | 108.72 | 108.84 | 183.10 |
| **SUM** | **801.66** | **818.79** | **999.97** |

### 1.3 结论

- C++ vs C baseline 差 **+2.1%** (噪声内, 个别函数双向波动)。
- **C-confirm 用与 baseline 完全相同的 C 代码却慢 24.7%** (801→999), 纯系统抖动。
  => 运行间噪声 (24.7%) >> C-vs-C++ 差 (2.1%), **语言模式无可测收益**。
- `clamp_0_100` (单次比较) 也要 ~60 ns/call: 证明 60-180 ns 全是 CPython cpdef
  **调用边界开销**, 算术本身 <5 ns。C++ 改不了调用边界。
- 回归: combat_fast 重编后 53 个 parity test 全绿; 已还原为 C 模式。

---

## 2. Layer 1 — 单热点原生 C++ POC

### 2.1 做法

目标: `perception._bulk_visibility_check` (cProfile 42.5 s tottime, 剩余最大的
非算法热点)。把其内层 "观察者距离/可见性循环" (perception.py:1067-1102) 复刻成
三个逐值等价的实现 (POC 模块 `soundrts/worldplayerbase/perception_poc_fast.pyx`,
`distutils: language = c++`, 不接入生产):

1. `py_ref` — 纯 Python (参考)
2. `visible_pyobj` — C++ 循环, 但每迭代仍走 Python 属性访问 (保留对象模型)
3. `visible_native` / `visible_native_batch` — C++ 循环 + 全 typed 数组 (ECS 场景)

parity: `soundrts/tests/test_perception_poc_parity.py` (4 tests, 全 random,
含空输入边界), 全绿; 全量 pytest **3545 collected, RC=0, 无回归**。

### 2.2 数据

**A. 单对象调用 (保留 Python 对象模型)**

| 实现 | near-hit (units=6) | mid-range (units=4) |
|---|---:|---:|
| py_ref (Python) | 254.87 ns | 276.78 ns |
| visible_pyobj (C++ + PyObj) | 122.52 ns (**2.08x**) | 137.09 ns (**2.02x**) |
| visible_native (C++ 数组, 逐对象) | 560.02 ns (**0.46x**) | 561.40 ns (**0.49x**) |

**B. 批处理 (ECS: 一次 native 调用处理全部 M=2000 对象)**

| 实现 | ns/obj | vs Python |
|---|---:|---:|
| py per-obj loop | 648.31 | 1.00x |
| C++/PyObj per-obj loop | 214.55 | **3.02x** |
| C++/native ONE batch call | 5.08 | **127.49x** |

### 2.3 结论

1. **C++ 循环 + Python 属性访问 ≈ 2-3x** — 正是现有 `combat_fast.can_attack_if_in_range`
   等 cpdef wrap 的量级。在 "对象仍是 Python" 前提下, C++ 与现有 Cython 路线
   **同档, 无额外收益**。
2. **C++ + 原生数组但逐对象调用 = 0.46x (更慢!)**: memoryview buffer 获取开销
   超过内层循环本身。**"把单个热点函数改原生 C++ 但数据还在 Python 对象里" 是
   负优化**。
3. **C++ + 原生数组 + 一次批量调用 = 127x** — 但前提是 `unit.x/y/sight_range` +
   `place` 成员关系全部已在 typed 数组里。这只有把模拟状态搬进原生层 (ECS)
   才成立。
4. **Amdahl 上限**: `_bulk_visibility_check` 占 5min bench 约 42.5/387 ≈ 11%。
   即使内层循环无限快, 该函数还有 set/dict 缓存管理 + 每帧数据抽取/回写, 单函数
   整体上限约 **-1.5% ~ -3%** (与 D_PHASE_2 既有估计一致)。

---

## 3. Layer 2 — 原生 C++ ECS 核心可行性论证 (仅论证, 不实施)

Layer 1 已证明: 数量级加速的**唯一 C++ 路径**是把热点模拟状态搬进连续原生数组
(Entity-Component-System), 让 decide / perception / combat 主循环在 C++ 里跑完
整帧, 只在边界同步。本节量化它的工作量与风险。

### 3.1 要搬进 C++ 的状态 (摘自 D_PHASE_2_ROADMAP §1.3 + 本次核查)

| 组件 | 字段 | 量级 | 难度 |
|---|---|---|---|
| 位置/战斗标量 | `x,y,o,hp,hp_max,mdg,rdg,mdf,rdf,speed,*_range,ai_mode_id` | ~20 int / 单位 | 易 (typed 数组) |
| vs 字典 | `mdg_vs / rdg_vs` + ~40 个 vs dict | 稀疏 map | 中 (需原生 hash 或预编译查找表) |
| 关系/引用 | `place, player, world, action, last_attacker, orders, inventory` | PyObject 引用 | **难** (跨实体引用, 不能简单数组化) |
| 集合 | `expanded_is_a(set), observed_squares(set), _memory_index(dict)` | 变长集合 | **难** (要原生 set + 与 Python 视图同步) |
| ~20 个 cache dict | `_can_go_cache, _decision_cache, _global_vision_cache ...` | 时间桶缓存 | 中 (可留 Python 或重建为原生) |

cw1 + 14 AI 实测峰值 ~1100 单位。ECS 要把这 1100 个对象的上述状态铺成
SoA (struct-of-arrays), 并维护 "Python 对象 <-> 原生 index" 双向映射。

### 3.2 四个硬约束

1. **确定性 (RTS desync 容忍度 = 0)**: 全游戏用整数数学 (`nofloat_fast`,
   `square_of_distance` 整数), 网络对局靠逐帧 lockstep。C++ 侧任何浮点引入 /
   求值顺序变化 / 容器遍历顺序差异都会 desync。原生 set/unordered_map 的
   **遍历顺序不确定**, 必须改用有序结构 (代价) 或显式排序。
2. **cloudpickle 网络同步 + 存档**: World 对象图整体 pickle (见 game.py /
   clientmain.py, 还为深度加了 `setrecursionlimit(20000)`)。cdef class / 原生
   buffer **必须手写 `__reduce__`**, 且要保证反序列化后原生 index 映射重建一致,
   否则 join/load 即 desync。
3. **Python `__setattr__` 语义**: `Player.__setattr__` (base.py) 对
   `population/used_population` 做负值 clamp; `Square` 用 `functools.cached_property`
   (worldroom.py:146)。ECS 化要么保留这些 Python 语义 (丢失原生加速), 要么逐个
   重写为原生等价 (高风险)。
4. **每帧同步成本 (Amdahl)**: 即便核心循环 127x, 每帧仍要把 1100 单位的状态
   从 Python 抽到原生数组、算完再写回 (供 AI/触发器/UI/存档读取)。这层
   marshaling 是新增的固定成本; 若不彻底消灭 Python 对象 (动子类 / 触发器 /
   订单系统 / mod 脚本全部重写), 收益会被同步开销大幅吃掉。

### 3.3 工作量 / 风险矩阵

| 维度 | 评估 |
|---|---|
| 工作量 | **数周-数月** (状态迁移 + 双向映射 + `__reduce__` + 确定性审计 + 重跑/修 3545 测试) |
| desync 风险 | **极高** (容器顺序 / 浮点 / pickle 重建任一处错即网络对局崩) |
| 可维护性 | **降低** (mod/脚本作者面对的 Python API 要么改, 要么加翻译层) |
| 真实收益 | 乐观 **1.5-3x**, 但强依赖 "能否消灭每帧 Python<->native 同步"; 若不能, 可能仅 -10%~-20% |
| 可回滚性 | 差 (动核心数据模型, 不像现有 `_fast` 那样可单模块 fallback) |

### 3.4 结论

ECS 是 C++ 唯一能拿数量级的路径, 但它**不是 "用 C++ 提升性能", 而是 "重写
游戏核心"**。在 desync 容忍度 = 0 + cloudpickle lockstep + 3545 测试的约束下,
风险/收益比对一个已经 2.2x 的成熟代码库不划算。

---

## 4. 与非 C++ 方向的对比

| 方向 | 预期收益 | 风险 | 工作量 | 是否 C++ |
|---|---:|---|---|---|
| `.pyx` 切 C++ 语言模式 | ~0% | 低 | 1h | 是 |
| 单热点函数原生 C++ wrap | -1.5%~-3% | 中 | 1-2 天/个 | 是 |
| **原生 ECS 核心** | 1.5-3x (乐观) | **极高** | 数周-数月 | 是 |
| **算法: incremental perception** | **-5%~-10%** | 中 | 数天-1 周 | **否** |
| 算法: known_enemies frame cache | -2%~-4% | 中 | 数天 | 否 |
| (用户禁止) AI decide 降频 100->150ms | ~-12% | 低 | 1 天 | 否 |

> incremental perception (D_PHASE_2_REPORT §6.2): 把 `_update_perception` 改为
> dirty-bit 驱动, 每帧只重算移动/出生/死亡单位的可见性, 而非全量 rebuild。
> 与语言无关, 性价比高于任何单函数级 C++ 化。

---

## 5. 最终建议

1. **不建议为性能把 `.pyx` 切到 C++** — 实测 0 收益 (Layer 0)。
2. **不建议做单函数级原生 C++ 改写** — 只要数据还在 Python 对象, 收益与现有
   Cython cpdef 同档 (~2x), 边际整体收益 < 3%, 还可能负优化 (Layer 1)。
3. **C++ ECS 重写是唯一数量级路径, 但风险极高**, 对已 2.2x 的代码库不划算
   (Layer 2)。仅当愿意接受数周-数月 + desync 风险 + 核心数据模型重写时才考虑。
4. **若要继续压速, 优先算法层 incremental perception (-5%~-10%, 与语言无关)**,
   其次重新评估被禁止的 AI decide 降频 (-12%, 数据上唯一确定 >10% 的途径)。

---

## 6. 交付物 / 复现

本报告的全部实测数据已固化在 §1 (Layer 0 表) 与 §2 (Layer 1 表) 中。

评估用的临时脚手架 (微基准脚本 `_cpp_microbench.py` / `_cpp_layer1_bench.py`、
POC 模块 `perception_poc_fast.pyx`、parity 测试 `test_perception_poc_parity.py`、
结果 txt、以及 C++ 模式生成的 `combat_fast.cpp` / POC 的 `.cpp`/`.pyd`/build 产物)
**已在评估结束后清理删除**, 不残留于生产代码。`combat_fast.pyx` 已还原为 C 模式。

若需复现, 按 §1/§2 描述重建即可:
- Layer 0: 给 `combat_fast.pyx` 顶部加 `# distutils: language = c++`, `--force`
  重编, 对纯算术 cpdef 做 ns/call 紧循环微基准, 与 C 模式对比 (差异在噪声内)。
- Layer 1: 把 `_bulk_visibility_check` 内层循环 (perception.py:1067-1102) 复刻成
  Python / C++(PyObj) / C++(native batch) 三个等价实现, 对比 ns/call。

> 当前仓库状态: `combat_fast.pyx` = C 模式; 无 POC 残留; 生产 8 个 `_fast` 模块
> 不受影响 (全量 pytest 全绿)。
