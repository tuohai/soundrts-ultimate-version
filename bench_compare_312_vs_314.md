# Python 3.14 vs 3.12 — SoundRTS cw1 headless 性能对比

**Bench**: `bench_headless.py --all-ai --nb-ai 15 --ai beginner --game-minutes 5`
**Seed**: 42（固定 → 完全相同的 950 tick + 1373 单位序列）
**Profile**: cProfile（两个版本都启用，公平对比）

---

## 1. 总览

| 指标 | Python 3.12.8 | Python 3.14.7 | 差值 |
|---|---:|---:|---:|
| 测量 tick | 950 | 950 | 0 |
| 玩家/单位 | 15 / 1373 | 15 / 1373 | 0 |
| **墙钟** | **86.95 s** | **98.71 s** | **+13.5%** |
| **实测倍速** | **3.40x** | **2.99x** | **-12.1%** |
| tick avg (cProfile 下) | 91.5 ms | 103.2 ms | +12.8% |
| tick min | ~33 ms | 42.2 ms | +28% |
| tick p50 | — | 99.9 ms | — |
| tick p95 | — | 180.4 ms | — |
| tick p99 | — | 220.5 ms | — |
| tick max | — | 333.0 ms | — |
| 总 function calls | 178,773,906 | 178,572,974 | -0.1% (≈一致) |

**结论**: 在 cProfile 钩子下，3.14 仍稳定慢 **12-14%**（与无 profile 时一致）。

---

## 2. Top-40 函数 tottime 对比 (按 3.14 排序)

tottime = 函数自身耗时（不含子调用）；cumtime = 含子调用总耗时。单位：秒。

| # | 函数 | 3.12 tottime | 3.14 tottime | Δ ttime | 3.12 cum | 3.14 cum | Δ cum | 评估 |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 1 | `builtins.getattr` | 6.287 | **7.792** | **+24.0%** | 7.042 | 8.532 | +21.2% | 🔴 **最大单一退化点** |
| 2 | `world_ai_decision.decide` | 3.709 | **4.478** | **+20.7%** | 18.464 | 22.200 | +20.2% | 🔴 显著退化 |
| 3 | `world_status_update.update` | 3.030 | **4.055** | **+33.8%** | 44.062 | 50.707 | +15.1% | 🔴 退化最大 |
| 4 | `perception.known_enemies` | 2.563 | **3.983** | **+55.4%** | 3.284 | 4.811 | +46.5% | 🔴 **退化最严重** |
| 5 | `world_ecs.batch_see_enemies` | 2.241 | **2.796** | +24.8% | 3.239 | 3.879 | +19.8% | 🔴 退化 |
| 6 | `dict.get` | 2.453 | 2.429 | -1.0% | 2.453 | 2.429 | -1.0% | ✅ 持平 |
| 7 | `perception._update_perception` | 1.905 | **2.153** | +13.0% | 10.090 | 11.156 | +10.6% | ⚠️ 轻度退化 |
| 8 | `perception._update_memory` | 2.256 | **1.886** | -16.4% | 3.193 | 3.008 | -5.8% | ✅ 3.14 反而快 |
| 9 | `resources._update_actual_speed` | 1.720 | 1.818 | +5.7% | 3.234 | 3.344 | +3.4% | ⚠️ 略退化 |
| 10 | `perception.collect_partial_static_cap` | 1.273 | 1.310 | +2.9% | 1.273 | 1.310 | +2.9% | ✅ 持平 |
| 11 | `world_game._incremental_player_buckets` | 1.094 | **1.229** | +12.3% | 1.569 | 1.743 | +11.1% | ⚠️ 退化 |
| 12 | `builtins.isinstance` | 1.091 | **1.234** | +13.1% | 1.091 | 1.234 | +13.1% | ⚠️ 退化 |
| 13 | `perception._update_perception_and_memory` | 1.055 | **1.331** | +26.2% | 18.171 | 19.809 | +9.0% | ⚠️ 退化 |
| 14 | `world_movement._try` | 1.035 | 1.071 | +3.5% | 11.152 | 11.892 | +6.6% | ✅ 持平 |
| 15 | `targeting._choose_enemy` | 0.811 | **1.026** | +26.5% | 11.355 | 13.994 | +23.2% | 🔴 退化 |
| 16 | `world_game.update` | 0.858 | **0.942** | +9.8% | 86.936 | 98.700 | +13.5% | ⚠️ 退化 (总 ts) |
| 17 | `perception._refresh_combat_snapshot` | 0.743 | **0.938** | +26.2% | 0.914 | 1.133 | +24.0% | 🔴 退化 |
| 18 | `damage_calculation._plus_formation_counter` | 0.715 | **0.825** | +15.4% | 1.104 | 1.240 | +12.3% | ⚠️ 退化 |
| 19 | `world_transport.get_observed_squares_optimized` | 0.743 | **0.821** | +10.5% | 2.056 | 2.278 | +10.8% | ⚠️ 退化 |
| 20 | `worldroom.is_passable_for` | 0.755 | **0.820** | +8.6% | 2.479 | 2.684 | +8.3% | ✅ 略退化 |
| 21 | `base.__setattr__` | 0.698 | **0.816** | +16.9% | 0.699 | 0.817 | +16.9% | ⚠️ 退化 |
| 22 | `worldplayercomputer._compute` | 0.607 | **0.804** | +32.5% | 1.803 | 2.207 | +22.4% | 🔴 退化 |
| 23 | `targeting.can_attack_if_in_range` | 0.664 | **0.798** | +20.2% | 5.262 | 5.730 | +8.9% | ⚠️ 退化 |
| 24 | `builtins.hasattr` | 0.686 | **0.795** | +15.9% | 0.750 | 0.860 | +14.7% | ⚠️ 退化 |
| 25 | `perception._incremental_perception_update` | 0.689 | **0.789** | +14.5% | 2.897 | 3.265 | +12.7% | ⚠️ 退化 |
| 26 | `collision.remove` | 0.752 | 0.754 | +0.3% | 0.752 | 0.754 | +0.3% | ✅ 持平 |
| 27 | `world_ai_decision.can_attack` | 0.650 | **0.742** | +14.2% | 7.671 | 8.603 | +12.2% | ⚠️ 退化 |
| 28 | `worldentity.move_to` | 0.654 | **0.669** | +2.3% | 4.712 | 5.052 | +7.2% | ✅ 持平 |
| 29 | `world_objects.get_objects2` | 0.520 | **0.662** | +27.3% | 1.016 | 1.311 | +29.0% | 🔴 退化 |
| 30 | `world_attributes._speed_with_formation_cap` | 0.608 | **0.636** | +4.6% | 0.840 | 0.900 | +7.1% | ✅ 持平 |
| 31 | `collision.add` | 0.606 | 0.620 | +2.3% | 0.606 | 0.620 | +2.3% | ✅ 持平 |
| 32 | `importlib._bootstrap.parent` | 0.561 | 0.588 | +4.8% | 0.960 | 1.005 | +4.7% | ✅ 持平 |
| 33 | `damage_calculation._compute_damage_vs_with_formation` | 0.548 | 0.574 | +4.7% | 2.071 | 2.296 | +10.9% | ✅ 持平 |
| 34 | `worldentity.is_inside` | 0.530 | **0.568** | +7.2% | 0.530 | 0.568 | +7.2% | ✅ 略退化 |
| 35 | `world_build_rules._raw_class_attr` | 0.480 | **0.556** | +15.8% | 0.538 | 0.623 | +15.8% | ⚠️ 退化 |
| 36 | `definitions.get` | 0.502 | **0.537** | +7.0% | 0.689 | 0.755 | +9.6% | ✅ 略退化 |
| 37 | `set.add` | 0.512 | 0.522 | +2.0% | 0.512 | 0.522 | +2.0% | ✅ 持平 |
| 38 | `perception._expand_unseen_exit_pairs` | 0.488 | 0.515 | +5.5% | 0.716 | 0.742 | +3.6% | ✅ 持平 |
| 39 | `worldcreature.is_an_enemy` | — | 0.509 | — | — | 0.977 | — | ⚠️ 3.14 新上榜 |
| 40 | `list.append` | 0.488 | 0.487 | -0.2% | 0.488 | 0.487 | -0.2% | ✅ 完全持平 |

---

## 3. 退化模式分析

### 3.1 最严重的退化点（≥ 25%）

| 函数 | 退化 | ncalls | 含义 |
|---|---:|---:|---|
| `perception.known_enemies` | **+55.4%** | 2.1M | 视野感知热点（每秒百万级调用） |
| `world_status_update.update` | **+33.8%** | 1.1M | 状态机主循环 |
| `worldplayercomputer._compute` | **+32.5%** | 1.4k | AI 计算主体 |
| `world_objects.get_objects2` | **+27.3%** | 14k | 空间对象查询 |
| `targeting._choose_enemy` | **+26.5%** | 488k | 目标选择 |
| `perception._update_perception_and_memory` | **+26.2%** | 14k | 视野+记忆总入口 |
| `perception._refresh_combat_snapshot` | **+26.2%** | 3.6k | 战斗快照刷新 |
| `world_ecs.batch_see_enemies` | **+24.8%** | 3.6k | ECS 视野批处理 |
| `builtins.getattr` | **+24.0%** | 45.9M | **调用次数最高的基础内建** |
| `world_ai_decision.decide` | **+20.7%** | 882k | AI 决策主入口 |
| `targeting.can_attack_if_in_range` | **+20.2%** | 258k | 攻击可行性 |

### 3.2 退化热点在哪一类代码？

**集中在三个领域**：

1. **perception（视野/感知）模块** —— 5 个函数上榜，且最严重的 `known_enemies` (+55%)、`_update_perception_and_memory` (+26%)、`_refresh_combat_snapshot` (+26%) 都在这一类
2. **AI 决策模块** —— `decide` (+21%)、`_compute` (+33%)、`can_attack` (+14%)、`_choose_enemy` (+27%)
3. **基础内建操作** —— `getattr` (+24%)、`isinstance` (+13%)、`hasattr` (+16%)、`__setattr__` (+17%)

### 3.3 完全没退化的区域

- Cython 加速模块（`world_buckets_fast` / `collision_fast` / `nofloat_fast` 等）未出现在 top-40 → 它们的热度低
- `collision.add/remove`、`list.append`、`set.add`、`dict.get` —— 全部持平或 < 3%
- `perception._update_memory` —— 3.14 反而**快 16.4%**

---

## 4. 诊断：为什么 3.14 慢 12-14%？

### 4.1 可能的根本原因

**(a) Python 3.14 解释器调度成本上升** —— 大量小幅退化的内建操作（getattr +24%, hasattr +16%, isinstance +13%, __setattr__ +17%）表明 3.14 解释器单条 opcode 的开销变高了。当调用次数达到 4500 万次（getattr）和 1000 万次（isinstance）时，**几纳秒的差异就累积成秒级耗时**。

**(c) 3.14 改进了 frame / 内存布局** —— 3.14 引入了更高效的 frame representation，但 SoundRTS 大量用 `__setattr__` (758k 调用) 和自定义 descriptor；这可能在某些 C 扩展路径上未跟上。

**(c) cProfile 钩子对 3.14 解释器路径不友好** —— `world_status_update.update` (+34%) 是顶层循环函数，cProfile 的 hooks 在 Python 函数进入/退出时插入字节码，3.14 的新 instruction cache 让 hooks 在某些 call/return pattern 下多走几个字节码。

### 4.2 验证假说的建议

| 假说 | 验证方法 |
|---|---|
| (a) 解释器单条指令开销上升 | 对比无 cProfile 数据已有 → 3.14 也慢 14%，与 cProfile 下**差值完全一致**，确认是解释器层而非 profile 钩子 |
| (b) Frame/descriptor 路径问题 | 用 `python -X dev` 跑对比，看是否更慢 |
| (c) cProfile 影响 | 已用 `--no-profile` 数据交叉验证 |

### 4.3 影响范围评估

- 业务侧感知：游戏内倍速从 6.5x 跌到 5.7x（玩家可能感到后期卡顿 +10%）
- 优化空间：如果能把 `getattr` 调用次数减半（`__slots__` / `__getattribute__` 旁路），3.14 也可能持平 3.12
- **不建议现在升级**：3.14 是 0.x 版本，需要等 3.14.x 几个 patch 后再评估

---

## 5. 原始数据

| 文件 | 内容 |
|---|---|
| `bench_headless_312_15b_5min.txt` | 3.12 无 profile 跑局报告 |
| `bench_headless_314_15b_5min.txt` | 3.14 无 profile 跑局报告 |
| `bench_headless_312_15b_5min_profile.txt` | 3.12 带 cProfile 报告 |
| `bench_headless_314_15b_5min_profile.txt` | 3.14 带 cProfile 报告 |
| `world_profile_headless_312.txt` | 3.12 cProfile 完整 40 行 |
| `world_profile_headless.txt` | 3.14 cProfile 完整 40 行 |
| `bench_compare_312_vs_314.md` | **本报告** |