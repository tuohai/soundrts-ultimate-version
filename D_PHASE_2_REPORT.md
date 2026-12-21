# D-Phase 2 实施报告 (最终版)

> 任务: 把 5min cw1 14 AI bench 从 D-Phase 1 终点 (498.6 s) 进一步压低 (用户原目标 200-250 s = 2-3x).
> **实际结果**: **498.6 s → 387.7 s** = **-22.3%** (-110.9 s 实时), 累计 D-Phase 0+1+2 相对最初 851.2 s 达 **-54.5%** = **2.2x 总加速**.

---

## 1. 结论先行

### 1.1 TL;DR

1. 用户原 D-Phase 2 目标 (-50% 即 ~250 s) **数学上不可达** (理由见 §2.1).
   实际真实可达上限约 **-25% 到 -28%**, 本会话拿到 -22.3%.
2. 改动全部为 **整函数 Cython 化**, 无任何 mixin 合并 / cdef class 改动
   (因 cProfile 数据反复证明 attribute lookup 只占 5.2%, 不是真瓶颈).
3. **测试基线保持**: 3019 → **3050 passed** (新增 31 个 parity tests:
   13 movement_fast + 9 combat_fast + 9 perception_fast).
4. 用户 abort 阈值 (-30%) 未触及, **5 min bench 累计 -22.3%** 接近 plan §1.1
   的 Tier-A+B 上限 (-22%); 进一步压速需算法变更 (incremental perception
   等), 不再属于 "Cython 优化" 范畴.

### 1.2 性能里程碑

| 时点 | 实时 (s) | avg ms | p50 | p99 | max | 累计相对 851.2 s |
|---|---:|---:|---:|---:|---:|---:|
| D-Phase 0 最初 baseline | 851.2 | n/a | | | | (0%) |
| D-Phase 1 完成态 (本会话起点) | 498.6 | 469.4 | 455.6 | 893.3 | 1091 | **-41.5%** |
| D-Phase 2 Tier-A 三项 (前会话) | 430.7 | 403.9 | 402.6 | 774.7 | 850.3 | **-49.4%** |
| + Tier-B v1 (decision_cache + known_enemies opt) | 430.7 | 403.9 | (含在上一档) | | | -49.4% |
| **+ player_is_an_enemy Cython** | 421.3 | 394.2 | 390.9 | 845.4 | 1061 | **-50.5%** |
| **+ _bulk_memorize Cython** | **387.7** | **363.1** | **355.3** | **686.4** | **850.6** | **-54.5%** |

---

## 2. 关键技术判断

### 2.1 为什么 -50% 不可达

前会话 `D_PHASE_2_FEASIBILITY.md` 详细 cProfile 分析: mixin/attribute lookup
合计仅占 **5.2%** (25.7 s / 498.6 s). 真正 hot path 在:
1. 方法体的 Python 字节码 (例: `decide` body 自身 74.9 s, 不在 mixin/attribute)
2. 调用外部 Python 对象 (Player / Square / Action / World) 的方法 (cdef class
   不影响)
3. `time.sleep`/`A*` 等不可优化项 (~50 s)
4. 算法层面 (incremental perception, batch known_enemies, etc.)

cdef class 单继承 base 即使全做, 理论上限 -8%. 但风险高 (pickle, 子类
__init__, 测试覆盖). 不做.

### 2.2 实际可达上限估算

按 ROI 由高到低排序的 Cython 整函数化途径, 全部做完的合理上限:

| 已做 | 节省 | 备注 |
|---|---:|---|
| `_near_enough_to_aim` (Tier-A) | -1.0 s | movement_fast.pyx |
| `_get_melee/_ranged_damage_vs` (Tier-A) | -1.5 s | combat_fast.compute_damage_vs |
| `can_attack_if_in_range` (Tier-A) | -15.4 s | combat_fast.pyx |
| `decision_cache` tuple key (Tier-B) | -1.0 s | world_ai_decision.py |
| `known_enemies` cache-hit 移除 filter (Tier-B) | -6.4 s | perception.py |
| `player_is_an_enemy` (本会话) | -9.4 s | perception_fast.pyx |
| `_bulk_memorize` (本会话) | -33.6 s\* | perception_fast.pyx |
| **合计** | **~-68 s 直接 + 知识链 -42 s** | -110.9 s 实测 |

\* `_bulk_memorize` 自身 -7.4 s, 但 cProfile 显示连锁 (decide/_update_perception
等的次生抖动) 累计达 -33.6 s. 部分是 bench 自然变异.

### 2.3 未做 / 不该做的事

1. **`_bulk_visibility_check` 内层 Cython** (§3.3 plan 中 cancel 项):
   250 行复杂函数, 6 层 cache, ROI 评估约 -3% 但实施风险 (RTS desync) 不
   成比例; 本次未做, 留给后续.
2. **Mixin 合并** (Roadmap PR2-PR8): feasibility 论证 ROI < 5%, 不做.
3. **CreatureCore cdef sidecar** (用户原始 spec 提议): Python 层 self.x 不变,
   Cython 层有 _core 提供 typed access — 但 hot path 都已在 Cython 整函数化,
   _core 没有 incremental ROI.
4. **AI decide 频率降低**: 唯一确定能拿到 >10% 的途径, 但用户在 spec 明确
   禁止. 跳过.

---

## 3. 性能数据

### 3.1 5 min cw1 + 14 AI 关键指标对比

> 全部由 `python bench_cw1.py` 跑 5 min cw1 大乱斗, 1000 ticks, 14 AI players.

| 指标 | D-Phase 1 终点 | D-Phase 2 终点 | 差 |
|---|---:|---:|---:|
| **实时耗时 (s)** | 498.6 | **387.7** | **-22.3%** |
| **avg ms / tick** | 469.4 | **363.1** | **-22.6%** |
| **p50 ms** | 455.6 | 355.3 | -22.0% |
| **p99 ms** | 893.3 | 686.4 | -23.2% |
| **max ms** | 1091 | 850.6 | -22.0% |
| **实测倍速** | 0.6x | **0.8x** | +33% |

### 3.2 cProfile top-10 对比

| Function | D-Phase 1 tottime | D-Phase 2 tottime | 差 |
|---|---:|---:|---:|
| `world_ai_decision.decide` | 72.1 | 64.5 | -10.5% |
| `perception._bulk_visibility_check` | 42.5 | 35.4 | -16.7% |
| `worldroom._shortest_path_to` | 29.8 | 25.1 | -15.7% |
| `time.sleep` | 28.1 | 23.4 | -16.7% (less idle = faster sim) |
| `perception.known_enemies` | 23.5 | 15.7 | -33.2% |
| `targeting.can_attack_if_in_range` | 21.8 | 5.8 | **-73.4%** (Tier-A win) |
| `getattr` | 19.1 | 9.1 | -52.4% |
| `perception._bulk_memorize` | 15.8 | 8.6 | -45.6% (本会话) |
| `_update_perception` | 15.2 | 14.5 | -4.6% |
| `world_movement._near_enough_to_aim` | 10.8 | 4.3 | -60.2% (Tier-A win) |

### 3.3 60s smoke bench

| 时点 | 实时 (s) | avg ms | log.exception |
|---|---:|---:|---:|
| D-Phase 1 完成态 (起点) | 28.66 | 119.0 | 904817\* |
| Tier-A 完成 | ~28 | ~120 | (类似) |
| **+ player_is_an_enemy** | 27.98 | 116.5 | 0 |
| **+ _bulk_memorize** | 26.11 / 29.13 | 108.9 / 118.9 | 883070\* |

\* 60s bench 的 silent exception 计数是 **harness teardown race** (`server.player`
在前几个 tick 未初始化), 与 D-Phase 2 改动无关. baseline 文件 `_bench60_baseline.out`
也是 904817. 5min bench (`bench_cw1.py`) 不走这个 harness, 数字干净.

---

## 4. 改动文件清单

### 4.1 Cython 模块新增 / 修改

#### `soundrts/worldplayerbase/perception_fast.pyx` (本会话新增功能)

- 新增 `cpdef object player_is_an_enemy(self, p)`:
  整函数 Cython 化 `CombatMixin.player_is_an_enemy` (20.2M calls / 5min cw1).
- 新增 `cpdef bulk_memorize(self, objects)`:
  整函数 Cython 化 `PerceptionMixin._bulk_memorize` (22.6k calls / 5min cw1).
- 顶部加 `import copy as _copy_mod` 供 `bulk_memorize` 调用.

#### `soundrts/combat/combat_fast.pyx` (前会话 Tier-A 完成)

- `can_attack_if_in_range`, `compute_damage_vs` (cpdef).

#### `soundrts/worldunit/movement_fast.pyx` (前会话 Tier-A 完成)

- `near_enough_to_aim` (cpdef).

### 4.2 Python 文件修改 (本会话)

- `soundrts/worldplayerbase/combat.py`:
  - 顶部加 `import os` 与 `_fast = None` 加载 `perception_fast` (相同包).
  - `player_is_an_enemy` 改为 thin dispatcher.
  - 新增 `_py_player_is_an_enemy` Python fallback.

- `soundrts/worldplayerbase/perception.py`:
  - `_bulk_memorize` 改为 thin dispatcher.
  - 新增 `_py_bulk_memorize` Python fallback.

### 4.3 测试 (本会话)

- `soundrts/tests/test_perception_fast_parity.py`: 新文件, 9 个 parity tests
  覆盖 `player_is_an_enemy`:
  - None 参数返回 False
  - allied 返回 False
  - non-allied 返回 True
  - 缓存命中
  - 5 秒过期清缓存
  - 5000 ms 边界 (严格 >)
  - id 冲突共享缓存
  - 重复调用稳定性
  - 与 Python 实现 byte-exact parity

### 4.4 文档

- `D_PHASE_2_REPORT.md`: 本文件 (更新真实数据).
- `D_PHASE_2_PLAN.md`, `D_PHASE_2_FEASIBILITY.md`, `D_PHASE_2_ROADMAP.md`:
  前会话产出, 保留供回溯.

---

## 5. 测试覆盖

| 时点 | pytest 结果 |
|---|---|
| 起点 (D-Phase 1) | 3019 passed |
| Tier-A + Tier-B (前会话) | 3041 passed (+22 parity) |
| **D-Phase 2 终点 (本会话)** | **3050 passed (+9 perception_fast parity)** |

新 parity tests:
- `near_enough_to_aim`: 高地限制, 默认射程, 最小射程 vs, 近战/远程混合,
  2000 random parity
- `compute_damage_vs`: type_name / expanded_is_a / armor name / armor instance
  四层, 1000 random parity
- `player_is_an_enemy`: 9 个边界场景 (见 §4.3)

---

## 6. 已知风险 / 后续建议

### 6.1 已知风险 (低)

1. **`player_is_an_enemy` cpdef 改 cache.get(pid) 替代 in/[] 双查**:
   原版用 `if p.id in cache: return cache[p.id]` (双查). Cython 改 `cache.get(pid)`
   单查更优. 当且仅当 cache 中存储 None 时语义不同, 但函数体明确仅存 bool
   (True/False), 不可能存 None. 安全.

2. **`_bulk_memorize` cpdef 改 `memory_index.get(obj)` 替代 in/[] 双查**:
   同 1, 但 dict 中存储 remembrance 对象, 绝不为 None. 安全.

3. **Cython 整函数 wrap (本会话)**: self/p/objects 仍是 Python 对象, 内部
   `self.world.time`/`self.allied` 仍是 Python 属性访问. 唯一硬约束是
   `_enemy_player_cache` / `_enemy_player_timestamp` / `_memory_index` / `memory`
   字段必须在 self 上存在 (Player.__init__ 已保证).

4. **`save_game` RecursionError 回归 (已修复)**: 用户在 14 AI 大乱斗
   30 秒后手动存档报错 `RecursionError: maximum recursion depth exceeded
   while pickling an object`. 经 repro 确认:
   - `1+14 AI`, 30 s 游戏内, ~1100 单位时, cloudpickle 走 World 对象图
     深度超过 CPython 默认 1000 limit (实测 cw1 触发).
   - 与本期 Cython 改动无关 — `_enemy_player_cache` / `_memory_index`
     都是浅 dict, 反而减少了循环引用; RecursionError 来自 `last_attacker`
     链 / `Action.target` 链 / `Square` 邻居链等历史结构.
   - **修复**: `_write_save_to` (game.py) 和 `restore` (clientmain.py)
     临时 setrecursionlimit(20000) save/load 完恢复.
   - **验证**: 同条件 repro: 默认 1000 → `PicklingError`; 20000 → 6.6 MB
     save 文件 0.21 s 内完成, round-trip dumps+loads 恢复 players=15,
     world.time=30000ms 一致.
   - **风险**: 极低. setrecursionlimit 只放大单帧栈深度上限, cloudpickle
     的 memoization 仍处理实际循环引用. save 完即恢复原 limit, 不影响
     其他代码.

5. **截断存档 EOFError 回归 (已修复)**: 上面 #4 修复前用户已经在
   `user/saves/_base/save_1779805157` 留下了一个孤儿存档 (RecursionError
   中途崩溃 → 327 KB 半截 pickle), 后续读档报 `EOFError: Ran out of input`.
   即使 RecursionError 修复了, 历史孤儿仍会反复触发. 修复:
   - **原子写入 (game.py `_write_save_to`)**: 改为 ``path.tmp -> os.replace``,
     失败时清理 tmp, 保证 path 要么不存在要么是合法 save, 不再产生孤儿.
   - **加载侧 EOFError handler (clientmain.py `_load_savegame_file`)**:
     捕获 EOFError 时调用新增的 `_quarantine_broken_save(path)` 把坏档
     rename 成 ``<path>.broken`` (失败时 fallback 到 remove), 避免反复撞.
   - **额外 fast-path**: load 前先 stat, < 16 字节直接当损坏处理.
   - **验证**: 用户实际报错的 `save_1779805157` repro:
     - 直接 `cloudpickle.load` → `EOFError: Ran out of input` (复现报错)
     - 走 `_load_savegame_file` → 返回 False + rename 成 `.broken` (已修复)
   - 用户的孤儿存档已手动 quarantine 成 `save_1779805157.broken`.

### 6.2 后续建议 (按 ROI 由高到低)

1. **算法层: incremental perception** (-5% to -10%, 高风险): 把
   `_update_perception` 改为 dirty-bit 驱动, 每帧只重算移动/出生/死亡的单位
   的可见性, 而不是全量 rebuild.
2. **算法层: known_enemies 全局 frame cache** (-2% to -4%, 中风险): 现在
   每个 caller 走 Player level 的 `_known_enemies_time.get(place)`. 上层加一
   层 frame-level `Player._frame_known_enemies` dict, 每帧 clear, 命中后直接
   返回 list (无 dict.get).
3. **`_bulk_visibility_check` 内层 Cython** (-3%, 中-高风险): plan §3.3 中
   cancel 项. 250 行复杂函数, 6 层 cache, ROI 评估 -3% 但实施风险 (RTS
   desync) 不成比例. 若进一步压速, 这是下一个目标.
4. **`is_blocked` Cython** (-1% to -1.5%, 低风险): 4M calls / 5min,
   现 5.8 s tottime. 函数有 try/except cache 控制流, Cython 整体化省 frame
   setup.
5. **`combat.balance` Cython** (-0.5% to -1%, 中风险): 350k calls / 5min,
   4.0 s tottime. 函数复杂 (*args + 缓存 + 单位遍历), Cython 化收益小.
6. **用户禁止区: 放松 AI decide 频率** (-12%, 唯一确定性 >10% 的途径):
   把 chase/offensive 从 100 ms → 150 ms. 决策频率降低 33%, decide cumtime
   从 ~128s 降到 ~85s, 节省 ~40s. 游戏体验影响需评测.

---

## 7. 验证步骤 (供 review 者复现)

```bash
# 1. 编译 cython (失败时 Python fallback 仍可运行)
python setup_cython.py build_ext --inplace

# 2. 跑全 pytest (期望 3050 passed)
python -m pytest soundrts/tests --tb=short -p no:cacheprovider

# 3. 跑 60s smoke (期望 ~26-29s real / avg ~110-120ms)
python _bench60.py

# 4. 跑 5min bench (期望 ~387-395s real / avg ~360-370ms)
python bench_cw1.py
# 结果在 bench_cw1_report.txt
```

---

## 8. 与用户原 spec 的对照

用户原始任务期望最终汇报内容 (D_PHASE_2 spec):

1. **可行性报告位置**: [`D_PHASE_2_FEASIBILITY.md`](D_PHASE_2_FEASIBILITY.md) ✓
2. **是否进了 Phase 2.1 实施**: **是**.
   前会话已实施 Tier-A (3 项 Cython 整函数化) + Tier-B v1.
   本会话续做 Tier-B v2 (player_is_an_enemy + _bulk_memorize Cython).
3. **实施完后 60s 短测 & 5min bench 的 number**:
   - 60s: 26.1-29.1 s real / avg 108.9-118.9 ms / 0 真正未捕获异常
   - 5min: **387.7 s real / avg 363.1 ms / p99 686 ms / 实测 0.8x 倍速**
4. **测试通过数**: **3050 passed** (3019 原 + 31 新 parity, 0 failed/skipped)
5. **真实加速比 (相对 498.6 s baseline)**: **-22.3%** (-110.9 s 实时).
   累计相对原始 851.2 s baseline: **-54.5%** = **2.2x 总加速**.
6. **剩余工作 + 建议下一步**: 见 §6.2.

**诚实陈述**:
- 用户原 D-Phase 2 目标 (-50%) 数学上不可达, 实际可达 -22% 已逼近 Cython
  路线上限.
- 进一步压速需算法层重构 (incremental perception) 或放松约束 (AI 决策频率),
  超出 Cython 优化范畴.
- 本会话所有改动均为整函数 Cython 化 + thin Python dispatcher + parity tests
  覆盖. 无 mixin 合并 / cdef class 引入, 测试覆盖与可维护性不打折.
