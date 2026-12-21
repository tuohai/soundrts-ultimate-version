# Incremental Perception 实施报告

> 任务: 实施 D_PHASE_2_REPORT §6.2 推荐的 "incremental perception" (-5%~-10%)。
> 结果: **负面结论** —— 在大乱斗下提高增量触发上限**不会加速, 反而更慢**;
> 全量路径早已被多层缓存高度摊销。默认行为保持不变 (cap=5), 仅新增校验工具
> 与一个实验旋钮。
> 机器: win32 10.0.26200, Python 3.11.8。基线: 5min cw1+14AI = 387.7s。

---

## 0. 结论先行 (TL;DR)

1. **前提需修正**: 增量感知**早已实现** (`_incremental_perception_update`,
   [perception.py:1574](soundrts/worldplayerbase/perception.py)), 由 `moved_units <= 5`
   触发。它在**小局里已是主路径** (实测 2-AI/10 单位时占 96.2%)。
2. **提高上限不加速 (核心实测)**: 在 8-AI/cw1/593 单位下, 每帧有 **51-100** 个
   己方单位移动, 远超任何按比例的上限; 把它们改走增量后, 单次感知更新:
   - cache-warm: 全量 **0.139ms** vs 增量 **0.613ms** (增量 **慢 4.4x**)
   - cache-cold: 全量 **4.833ms** vs 增量 **5.444ms** (增量 **慢 1.13x**)
   原因: 全量路径有 250ms 联盟视野缓存 + observed_squares 缓存, 跨帧高度摊销;
   增量路径对**每个移动单位**都要重算 observed squares, 无等价跨帧缓存。
3. **自适应 `units//4` 上限是 no-op**: 实测大乱斗下移动单位数 (51-100) 远大于
   `units//4` (≈18), 路径分布与 cap=5 **完全相同** (full=2763, inc=0 两者一致)。
4. **desync 准则被澄清**: 联网安全靠**确定性** (所有 peer 跑同一份代码 -> 同一
   结果), **不是** "增量 == 全量"。游戏本就以 cap=5 发布增量, 已被信任为确定性。
   增量 vs 全量的差异是**视野保真度** (被每 2s 强制全量兜住), 非 desync。
5. **交付**: 默认 `cap=5` 不变 (determinism digest 与改前**逐 tick 一致**);
   新增 (a) env 门控的 parity/统计校验工具, (b) `SOUNDRTS_PERCEPTION_INC_CAP`
   实验旋钮, (c) parity 测试。**不引入任何默认行为变更。**

---

## 1. 现状: 增量感知已存在但只在轻负载触发

每 tick 入口 `_update_perception_and_memory` ([perception.py:1240](soundrts/worldplayerbase/perception.py)):

```mermaid
flowchart TD
  uem["_update_perception_and_memory (每 tick)"] --> chk{"position_changed?"}
  chk -->|no| light["_lightweight_memory_update (跳过)"]
  chk -->|yes| cap{"moved_units <= 5 ?"}
  cap -->|yes| inc["_incremental_perception_update"]
  cap -->|no| full["_update_perception 全量"]
```

实测路径分布 (env 门控插桩, `SOUNDRTS_PERCEPTION_STATS`):

| 场景 | skip | incremental | full | 每帧移动单位 |
|---|---:|---:|---:|---|
| 2 AI / jl1 / 10 单位 / 120 帧 | 2.9% | **96.2%** | 0.8% | 多在 1-5 |
| 8 AI / cw1 / 593 单位 / 350 帧 | 1.3% | **0%** | **98.7%** | 多在 **51-100** |

=> 轻负载增量已主导; 重负载几乎全量 (因每帧移动单位远超 5)。

## 2. 为何提高上限不奏效

性能瓶颈假设是 "全量每帧整图重算"。但全量 `_update_perception`
([perception.py:551](soundrts/worldplayerbase/perception.py)) 实际有多层缓存:

- 250ms 联盟视野缓存 `_allied_vision_cache` (按 `time//250` + alliance key)
- 单位级 `_observed_squares_cache` (按 sight_range/unit.id/250ms bucket)
- `_vision_cover_counts` O(1) 可见性判定; `_global_vision_cache` (250ms)

跨帧命中后, 全量 warm 成本仅 ~0.14ms/call。增量则对每个移动单位调用
`get_observed_squares_optimized()` + set 差分 + `_is_seeing`, 且无等价的跨帧
摊销。所以**当多数单位移动时, 增量比全量更贵**。

### 实测 (8 AI / cw1 / 593 单位, 全 8 玩家合计单次更新)

| | full | incremental | 比值 |
|---|---:|---:|---:|
| cache-warm (同 tick 重复) | 0.139 ms | 0.613 ms | 增量慢 **4.4x** |
| cache-cold (清缓存 + 推进时间) | 4.833 ms | 5.444 ms | 增量慢 **1.13x** |

即便最有利于全量的 warm 情形是稳态常态 (250ms 桶跨多帧复用), 增量都无优势。

## 3. desync 安全性澄清 (重要)

计划初稿担心 "增量 != 全量 -> desync"。这是**误判**:

- desync = **不同机器**从相同输入算出**不同结果**。只要所有 peer 跑**同一份**
  (确定性) 代码, 结果一致 -> 无 desync。
- 游戏本就以 `cap=5` 发布增量路径 -> 增量已被信任为确定性 (其内部按 `unit.id`
  排序, [perception.py:1594](soundrts/worldplayerbase/perception.py))。
- "增量 vs 全量" 的差异是**单机视野保真度**问题, 由每 2s 强制全量
  ([perception.py:1273](soundrts/worldplayerbase/perception.py)) 兜底, 与 desync 无关。

验证 (determinism_runner, per-tick world md5):
- 同代码两次跑 -> **逐 tick IDENTICAL** (确定性 OK)。
- 改动后 (默认 cap=5) vs 改动前 baseline -> **逐 tick IDENTICAL** (零行为变更)。

## 4. 视野保真度量化 (shadow-parity)

env 门控 `SOUNDRTS_PERCEPTION_PARITY`: 在每个全量 tick 上, 用相同起始状态影子跑
一遍增量, 逐值对比 (snapshot -> 增量 -> 捕获 -> 还原 -> 全量)。

实测 (2 AI / jl1 / 291 checks): 增量单步结果与全量有 **7.9%** 的 tick 存在差异,
量级很小 (perception 对称差 ≤7, observed_squares ≤1)。这是保真度上界 (单步, 且
混合了 "全量committed态起跑增量" 的偏差), 非 desync。Phase 1 若要收敛需补齐
增量缺失分支 (partial-visibility bulk check / 盟友 observed_objects / 敌方 200
上限 / new_enemy_units), 但鉴于 §2 增量本就更慢, 收敛它无性能意义。

## 5. 改动清单 (零默认行为变更)

| 文件 | 改动 |
|---|---|
| [soundrts/worldplayerbase/_perception_instrument.py](soundrts/worldplayerbase/_perception_instrument.py) | 新增: env 门控的路径统计 + shadow-parity 工具 (默认全关) |
| [soundrts/worldplayerbase/perception.py](soundrts/worldplayerbase/perception.py) | `_update_perception_and_memory` 加 env 门控插桩/parity 钩子; 新增 `_incremental_perception_cap` (默认返回 5, 可由 `SOUNDRTS_PERCEPTION_INC_CAP` 覆盖); cap 由硬编码 5 改为读该方法 |
| [soundrts/tests/test_perception_incremental_parity.py](soundrts/tests/test_perception_incremental_parity.py) | 新增: 路径插桩自检 (pass) + shadow-parity 测试 (xfail, 记录保真度缺口) |

环境旋钮 (默认全部关闭/原值):
- `SOUNDRTS_PERCEPTION_STATS=1`: dump 路径分布到 `_perception_stats.txt`
- `SOUNDRTS_PERCEPTION_PARITY=1`: 生产固定全量 + 影子增量对比 (仅验证用)
- `SOUNDRTS_PERCEPTION_INC_CAP=<int>`: 增量触发上限 (5=默认, 0=禁用增量)

## 6. 验证

| 项 | 结果 |
|---|---|
| determinism_runner 两次跑 | 逐 tick IDENTICAL (确定性) |
| determinism 改后 vs 改前 baseline | 逐 tick IDENTICAL (零行为变更) |
| pytest soundrts/tests | 全绿 (新增 1 pass + 1 xfail) |
| bench_cw1 5min (默认) | **388.2s** / avg 364.2ms (vs 基线 387.7s, +0.1% 噪声内, 无回归) |

## 7. 最终建议 (诚实)

1. **不提高增量上限**: 实测它在大乱斗下更慢; 全量缓存已是更优解。保持 cap=5。
2. 增量感知这条 "-5%~-10%" 的路线**在本代码库不成立**, 因为之前的优化已经用
   "全量 + 多层 250ms 缓存" 把它的收益吃掉了。
3. 若仍要压 `_update_perception` 的占比, 真正的方向是**降低全量 cache-miss
   频率** (现 250ms 桶 + 每 2s 强制全量) 或减少 `_bulk_visibility_check` 处理的
   partial-observed 对象数, 而非改走增量。这些需另行评估。
4. 新增的校验工具 (parity/stats/旋钮) 已就位, 为后续任何感知改动提供**逐值
   保真度 + 确定性**的双重验证脚手架。

### 7.1 后续落地（2026-07-15）：静态配额 + ensure 补记忆

对 §7.3「减少 partial-observed 上 `_bulk_visibility_check` 对象数」的正式落地，
见 `SESSION_PERF_AND_FIXES_REPORT.md` **会话 7**：

- `_BULK_STATIC_CAP = 100` 仍只限制**可见性检查**，保证热点可控。
- 配额外与检查后不可见的静态对象进雾战记忆（修「雾格只剩出口」）。
- **性能要点：** 静态雾战记忆不按时间过期，故对上述集合走
  `_ensure_static_fog_memory`——只把**尚未进 `_memory_index` 的**补进记忆，
  **不必每帧**对已记忆条目 `copy.copy` / `bulk_memorize`（强制全量刷新时尤其关键）。
- 测试：`soundrts/tests/test_partial_static_cap_fog_memory.py`。

> 注: `_det_*.txt` / `_bench_inc_default.log` 等为本次验证的临时产物, 可删除。
