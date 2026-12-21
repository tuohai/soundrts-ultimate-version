# SoundRTS 混合 C++ ECS 路线图

> **目的**: 让新会话（或新开发者）无需翻聊天记录即可接手 ECS 性能工作。  
> **用户目标**: cw1 满员 14 电脑 — 开局 **x10–12**，中后期 **x2–3**（相对最初 Python 基线）。  
> **性质**: **不是**用 C++ 重写整个游戏；是 **Python 游戏 + C++ 模拟核心（SoA 批处理）** 的混合升级。

---

## 0. 结论先行（给新会话 30 秒版）

| 项目 | 状态 |
|------|------|
| 整游戏 C++ 重写 | ❌ 不做（年级别、破坏 mod/存档/联机生态） |
| **D-Phase 2**（8 个 `_fast.pyx` Cython 热点） | ✅ **当前主性能线**；见 `D_PHASE_2_REPORT.md` |
| **混合 ECS（本路线）** | ✅ Phase 1–2 已合并；**默认开启**（无扩展或 `SOUNDRTS_ECS=0` 则关） |
| Phase 1（单位坐标 SoA + 空间桶） | ✅ 已合并（增量桶 + 热路径 SoA sync） |
| Phase 2 ECS（批量敌军可见） | ✅ **`batch_see_enemies`**（观察者去重 + observed 缓存；格列表就地压缩） |
| Phase 3（单位 update 标量批处理） | ❌ **已放弃**（Amdahl：理论 ~0.2%，见 §5） |
| Phase 4（AI decide 读原生数组） | ❌ **已放弃**（实验分支已回滚） |

**两条性能线关系**:

- **默认游戏路径**: D-Phase 2 Cython + **ECS Phase 1–2**（扩展可用时默认开）。
- **关闭 ECS**: `set SOUNDRTS_ECS=0`。
- **会话 6（2026-07-15）**: 出口图 A*、战云 `_memory_by_place`、快照 menace Cython —— 见 **`SESSION_PERF_AND_FIXES_REPORT.md` §会话 6**。

**关闭 ECS**:

```cmd
set SOUNDRTS_ECS=0
python soundrts.py
```

**性能怎么量**:
- **定热点（推荐）**: `python bench_headless.py --game-minutes 10 --wall-seconds 0`
- 短回归: `bench_ecs_phase1.py` / `bench_headless --wall-seconds 30`
- 实机手感: 控制台 `s 1111` 看 **x**；窗口局 `bench_cw1.py` 可选
- 详表: `SESSION_PERF_AND_FIXES_REPORT.md`

---

## 1. 背景：为什么需要 ECS

### 1.1 速度上限公式

```
显示速度 x ≈ 300ms（每 tick 游戏时间）÷ 每帧墙钟耗时（ms）
```

cw1 + 14 初级电脑（D-Phase 2 基线，约开局 1 分钟）:

| 指标 | 数值（参考） |
|------|------|
| 5min bench 实时 | ~387 s（D-Phase 2 完成态，见 `D_PHASE_2_REPORT.md`） |
| 实际游戏 x | 峰值 **x3–4**，中后期随单位增加回落 |

用户用 `s 1111` 只是取消客户端等待；**CPU 算不完则 x 上不去**。

### 1.2 为何 Cython 热点不够（仍需 ECS 作为长期路径）

见 `CPP_FEASIBILITY_REPORT.md`：

- 数据仍在 Python 对象里 → 每次读 `unit.x` 过 CPython 边界（~60–180ns）
- 单函数 C++ 包一层 ≈ **2x**，和现有 `combat_fast` 等同档
- **127x** 只出现在 **SoA + 一次批量调用**（数据已在 typed 数组）

D-Phase 2 已榨干「整函数 Cython」路线；进一步整体 **2–4x** 仍需 SoA 批处理（ECS Phase 2+），但 Phase 3/4 实验表明下一热点 `decide()` 耦合过重，**当前决策是停在 Phase 1，不继续 ECS Phase 2–4 开发**。

### 1.3 为何不做「增量感知」替代 ECS

见 `INCREMENTAL_PERCEPTION_REPORT.md`：大乱斗下每帧 51–100 单位移动，增量路径比全量**更慢**（缺 250ms 联盟视野缓存摊销）。默认 `moved_units <= 5` 不变。

---

## 2. 架构总览

```mermaid
flowchart TB
  subgraph python [Python 层 — 保持不动]
    UI[客户端 UI / 语音]
    Orders[订单 / 触发器 / mod]
    Net[联机 lockstep / cloudpickle]
    Units[Unit 对象 — 权威状态]
  end

  subgraph cython [D-Phase 2 — 当前主路径]
    Fast[8x _fast.pyx 整函数加速]
  end

  subgraph ecs [ECS Phase 1 — 可选叠加]
    SoA[UnitStore SoA: x, y]
    Sync[每 tick sync_all]
    Batch[build_buckets]
  end

  Units --> Fast
  Units -->|SOUNDRTS_ECS=1| SoA
  SoA --> Batch
  Batch -->|桶索引| Units
  python --> Units
```

**硬约束**（任一 Phase 都必须满足）:

1. **确定性 = 0 desync**：整数坐标（`nofloat`），稳定遍历顺序
2. **默认关闭**：未设 `SOUNDRTS_ECS=1` 时与改前行为一致
3. **parity 测试**：每个批量函数必须有 Python 参考实现对比
4. **存档/联机**：Python 对象仍是权威；ECS 是每 tick 快照；读档后 `rebuild_all_players`（见 `save_pickle.py`）
5. **可回滚**：env 门控，失败可立刻关掉

---

## 3. Phase 1 — 已完成 ✅（当前 ECS 全部实现）

### 3.1 交付物

| 文件 | 说明 |
|------|------|
| `soundrts/world/world_ecs_fast.pyx` | C++ `UnitStore`：`_x[]`, `_y[]`，`build_buckets()` |
| `soundrts/world/world_ecs.py` | `WorldEcs`：按玩家 slice，register/sync/rebuild |
| `soundrts/world/world_core.py` | `register_entity` / `unregister_entity` 挂钩 |
| `soundrts/world/world_game.py` | `_update_buckets()` ECS 分支 |
| `soundrts/save_pickle.py` | 读档后 `WorldEcs.rebuild_all_players` |
| `soundrts/tests/test_world_ecs_parity.py` | 与 `world_buckets_fast` 结果一致 |

### 3.2 设计要点

- **每玩家一个 slice**：`units[]` 与 `UnitStore` 槽位平行；swap-remove 保持稠密
- **sync_all(players)**：若 `len(slice.units) != len(player.units)` 则 `rebuild_player_from_units`
- **性能预期**：Phase 1 单独几乎无感（桶构建已有 `world_buckets_fast`）；价值是 **SoA 基建**

### 3.3 验证

```cmd
python -m pytest soundrts/tests/test_world_ecs_parity.py -q
python bench_ecs_phase1.py
```

`bench_ecs_phase1.py` 对比 `SOUNDRTS_ECS=0/1`（Phase 1 开/关）；报告见 `bench_ecs_phase1_report.txt`。

---

## 4. Phase 2 ECS — 未合并 📋（设计参考，非当前代码）

> **说明**: 下列为曾规划的 ECS 感知批量化方案。**当前仓库未实现** `sight_range` SoA、
> `_ecs_visibility_observer_check` 等接入点；感知热点由 **D-Phase 2** 的
> `perception_fast.pyx` 覆盖。若将来重启 ECS 工作，可从本节设计继续。

### 4.1 目标热点

`perception.py` → `PerceptionMixin._bulk_visibility_check`（profile **~42s tottime / ~11%**）

内层最可批量化的一段：对每个 `(tx,ty)` 与每个观察者 `(ox,oy,sight_range)` 做 dist2 比较；
`place in observed_squares` 需 place 整数索引或仍走 Python 缓存。

### 4.2 建议实施顺序（未做）

| 步骤 | 内容 | 风险 |
|------|------|------|
| **2a** | 扩展 `UnitStore`：`sight_range[]`；`WorldEcs.sync` 同步 | 低 |
| **2b** | `visibility_distance_class` — 纯 dist2 批量判定 | 低 |
| **2c** | `perception.py`：ECS 路径仅替换 dist2 内层 | 中 |
| **2d** | Place → `int place_id`；`observed_squares` 批量化 | 高 |
| **2e** | shadow parity + bench 性能验收 | — |

**不要做的事**（已验证负面）:

- ❌ 扩大 incremental perception 触发上限
- ❌ Layer 1 POC：整段搬进 C++ 却保留每对象 Python 属性读（**0.46x 更慢**）

### 4.3 相关只读参考

- `CPP_FEASIBILITY_REPORT.md` §2 — `_bulk_visibility_check` POC
- `INCREMENTAL_PERCEPTION_REPORT.md`
- `bench_cw1_report.txt` — profile 行号

---

## 5. Phase 3 — 已放弃 ❌

### 5.1 原计划

批处理 `regenerate`、`_update_cooldowns` 等标量 update（不含 `decide()`）。

### 5.2 放弃原因（Amdahl）

| 热点 | 5min cumtime | Phase 3 能否批处理 |
|------|-------------|-------------------|
| `decide()` | ~234s | ❌ 需 Phase 4 |
| `_execute_orders()` | ~52s | ❌ 逻辑耦合 |
| `_update_cooldowns` | **~1.1s** | ✅ 可批，但太小 |
| `regenerate` | **~0.002s** | ✅ 可批，但可忽略 |

即使 cooldown 省满 1.1s，整局 ~617s 墙钟也只约 **-0.18%**。`s 1111` 体感几乎不变。

**结论**: 架构上可行，**性价比不足**，实验分支已回滚；验收脚本 `bench_ecs_phase3.py` 已删除。

---

## 6. Phase 4 — 已放弃 ❌

### 6.1 原计划

`world_ai_decision.py:decide` 读 ECS 邻居/距离/combat SoA（profile **#1 cumtime**）。

### 6.2 放弃原因

- `decide()` / `can_attack` / 订单队列强耦合 Python 对象与 `world.random`
- 4a–4c 实验未完成正式 shadow parity 签收
- 下一杠杆收益不确定，维护成本高

验收脚本 `bench_ecs_phase4.py` 已删除。

---

## 7. 里程碑与验收标准

| 里程碑 | 场景 | 状态 |
|--------|------|------|
| D-Phase 2 Cython | cw1+14AI 5min bench | ✅ ~387 s（-54% vs 最初 851 s） |
| ECS Phase 1 | 桶 parity + 读档 rebuild | ✅ 默认关 |
| ECS Phase 2–4 | 感知 / update / decide SoA | ❌ 不继续 |

长期 **x10–12 / x2–3** 目标需算法级变更或重启 ECS Phase 2 设计，**不在当前维护范围**。

---

## 8. 客户端优化（已完成，与 ECS 正交）

| 问题 | 文件 | 说明 |
|------|------|------|
| Ctrl+D 卡顿 | `game_unit_control.py` | 全图选农民快路径 |
| 播报回归 | `game_unit_control.py` | `_remove_duplicates(orders)` |
| 语音缓存 | `lib/message.py` | `_COLLAPSE_CACHE` |
| 存档读档 | `save_pickle.py` | 延迟恢复 target；`rebuild_world_after_load` |

测试: `soundrts/tests/test_save_resume_pickle.py`、`test_select_units_performance.py`

---

## 9. 常用命令

```cmd
:: 编译全部 .pyx（含 world_ecs_fast）
python setup_cython.py build_ext --inplace

:: ECS Phase 1 parity
python -m pytest soundrts/tests/test_world_ecs_parity.py -q

:: Cython 热点 parity（D-Phase 2）
python -m pytest soundrts/tests/test_perception_fast_parity.py -q

:: 全量测试
python -m pytest soundrts/tests -q

:: 速度上限 / 5min profile
python bench_speed_cap_cw1.py
python bench_cw1.py

:: ECS 开/关对比（Phase 1 only）
python bench_ecs_phase1.py
```

环境变量:

| 变量 | 含义 |
|------|------|
| `SOUNDRTS_ECS=1` | 启用 ECS Phase 1（坐标 SoA + 桶） |
| `SOUNDRTS_NO_CYTHON=1` | 禁用所有 Cython/ECS 扩展 |
| `SOUNDRTS_SKIP_CYTHON=1` | 打包时跳过编译 |

~~`SOUNDRTS_ECS_NO_PHASE3` / `SOUNDRTS_ECS_NO_PHASE4`~~ — 已移除，无对应代码。

---

## 10. 新会话接手清单

1. 读本文 **§0**
2. 性能现状看 **`D_PHASE_2_REPORT.md`**（主路径）
3. ECS 仅 Phase 1：确认 `world_ecs_fast.pyd` 已编译
4. 跑 `pytest soundrts/tests/test_world_ecs_parity.py -q`
5. **不要**继续 Phase 3/4；若重启 ECS，先评估 §4 Phase 2 设计是否仍值得做
6. 勿改：incremental perception 默认 cap、联机确定性语义

---

## 11. 变更日志

| 日期 | 内容 |
|------|------|
| 2026-06-14 | 创建本文；Phase 1 合并 |
| 2026-06-14 | Phase 3/4 实验（后回滚） |
| 2026-06-14 | **定稿**: 放弃 ECS Phase 3/4；删除 phase3/4 bench；`bench_ecs_phase2e.py` 重命名为 `bench_ecs_phase1.py` |

---

## 12. 文件索引

```
soundrts/world/world_ecs_fast.pyx       # ECS Phase 1 SoA
soundrts/world/world_ecs.py             # WorldEcs 协调器
soundrts/world/world_game.py            # _update_buckets ECS 分支
soundrts/save_pickle.py                 # 读档 rebuild ECS
soundrts/tests/test_world_ecs_parity.py
soundrts/worldplayerbase/perception_fast.pyx  # D-Phase 2 感知（非 ECS）
bench_ecs_phase1.py                     # ECS 开/关 bench（Phase 1）
bench_speed_cap_cw1.py
bench_cw1.py
D_PHASE_2_REPORT.md                     # 当前主性能里程碑
CPP_FEASIBILITY_REPORT.md
INCREMENTAL_PERCEPTION_REPORT.md
```
