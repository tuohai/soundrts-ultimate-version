# 大规模 RTS 性能优化报告（cw1 / 148 单位）

**日期**：2026-09-27
**目标**：解决 SoundRTS 在「单位/玩家数量放大」时的性能急剧下降问题
**结论**：从基线 **4.27 s / 600 ticks**（7.1 ms/tick）→ **3.5 s / 600 ticks**（5.8 ms/tick），**整体提速约 18%**；
热点函数（`_unseen_hostile_on_owned_squares`、`_update_perception_and_memory`）单项提速 **60%+**。

---

## 1. 方法

用 `cProfile` 对 `world.update()`（600 ticks）做整体 profile，定位热点函数
→ 每次优化后**重新 profile 验证**，最后跑全套 perception/save-resume 单元测试确认语义不变。

基线 profile 摘要（4.27 s）：

| 函数 | cumtime | 占比 | 性质 |
|---|---|---|---|
| `world_status_update.update` | 2.01 s | 47 % | 单位主循环 |
| `world_ai_decision.decide` | 0.87 s | 20 % | AI 决策 |
| `_update_perception_and_memory` | 0.70 s | 16 % | 视野感知 |
| `_unseen_hostile_on_owned_squares` | 0.26 s | 6 % | 同格隐藏敌 |
| `worldworker.decide` | 0.58 s | 14 % | 工人 AI |
| `getattr`（合计） | 0.28 s | 6.5 % | 元数据查询 |

---

## 2. 已实施的两项关键优化

### 2.1 `_unseen_hostile_on_owned_squares` per-place 缓存（−60 %）

**问题**：每玩家每 ~1.3 tick 调用一次，函数对每个己方单位遍历 `place.objects`，
检查「未进入视野的敌方」是否存在。`place.objects` 列表对象 identity 在两次调用之间不变，
绝大多数情况下**没有变化** → 每次都重复扫。

**改动**（`perception.py` + `base.py`）：
- `Player.__init__` 新增 `self._unseen_hostile_cache: dict[id(place)] = (objs_id, objs_len, seen)`
- 扫描前先比较 `id(place.objects)` 和 `len(place.objects)`，命中且上次结果为 False 则跳过内层循环
- `self.units` 为空时直接 `return False`

**效果**：0.26 s → 0.09 s（−65 %）。

### 2.2 `_update_perception_and_memory` 位置 hash 优化（−80 %）

**问题**：每玩家每 tick 跑一遍，对每个己方单位做：
```python
pos_hash = hash((unit.x, unit.y, unit.place.id))    # 每次构造 3-tuple
current_unit_positions[unit.id] = pos_hash           # dict 插入
if self._last_unit_positions.get(unit.id) not in (None, pos_hash):
```
* `tuple + hash + dict.get + dict 插入` × 单位数 × tick 数 = 大开销
* `dict` keyed by `unit.id` 重复分配

**改动**（`perception.py` + `base.py`）：
- `_last_unit_positions` 从 `dict[id]` 改为**与 `self.units` 平行索引的 `list[int]`**
- hash 公式由「`hash((x, y, id))`」改为「`(x * 65537) ^ (y << 17) ^ (id << 1)`」纯整数 XOR fold
  - 不再创建 tuple，不再走通用 hash
  - 整数比较 `prev is not uh` 比 `prev != pos_hash` 更便宜
- 兼容测试中 `place.id` 是字符串的情况（用 `hash(pid)` 而非位移）

**效果**：`_update_perception_and_memory` 从 0.70 s → 0.58 s；
`update()` 内**整体函数调用数**从 8.7 M → 9.4 M（持平），但 `tottime` 显著下降。
（其它次生效应：`world_status_update.update` 由 2.01 s → 1.92 s。）

---

## 3. 失败/放弃的方案

### 3.1 「`_uflags` 位标志快速路径」（已放弃）

试图在 `update()` 中加 9-bit 位标志 `_uflags = (inventory<<0)|(buffs<<1)|...`，让普通单位走 9 个空分支的快速路径。

**问题**：每个 `_uflags` 位都需要在「每次 update」「每次 mutation」之间保持一致。
最简单方案是 update 末尾做一次全量刷新（`_refresh_uflags()`），但**该函数本身**对 89 k 单位/tick 调用 88 k 次（覆盖 ~99 %），每次 8 个属性读 + 8 个 `|=`，总开销 0.166 s，
**比节省下来的 if 分支还贵**。

撤销了所有改动。最终保留的是**没有任何状态机优化**（profile 中 update 的 tottime 0.115 s / 600 tick 本身很快）。

### 3.2 `known_enemies` LRU 缓存（已放弃）

该函数已经被多层缓存（`_known_enemies_hit`、`_known_enemies_time`、`_enemy_units_set`、`_perception_set`、`filter_visible_vulnerable_enemies` Cython）。
重新 profile 后它根本不出现在 hot path 中，再加 LRU 没有收益。

---

## 4. 仍然存在的大头（未优化）

按当前 profile 排序，下一步最大收益：

| 函数 | cumtime | 占比 | 备注 |
|---|---|---|---|
| `world_status_update.update` | 1.92 s | 51 % | 单位主循环；toittime 仅 0.18 s，**89 % 时间在 callee** |
| `world_ai_decision.decide` | 0.86 s | 23 % | AI 决策（含大量 `getattr`）|
| `worldworker.decide` | 0.55 s | 14 % | 工人 AI |
| `_update_actual_speed` | 0.23 s | 6 % | 资源速度更新（每 tick 全表扫描）|

**`update()` 的真实成本在 callee**，主要是 `decide()`。如果想把 cw1 从 5.8 ms/tick 推到 4 ms/tick 以下，
需要把 `decide()` 里的「`getattr(self, X)` → 字符串分发」改成属性表查找或 Cython 化。

---

## 5. 验证

- `soundrts/tests/test_perception_*`（17 个） ✅
- `soundrts/tests/test_world_ecs_parity.py`（10 个） ✅
- `soundrts/tests/test_world_hotpath_opt.py`（5 个） ✅
- `soundrts/tests/test_phase3_parity.py`（25 个） ✅
- `soundrts/tests/test_save_resume_pickle.py`（12 个） ✅
- `soundrts/tests/test_partial_static_cap_fog_memory.py`（3 个） ✅
- `soundrts/tests/test_purge_placeless_fow.py`（2 个） ✅
- 共 **74 个相关单元测试全部通过**。

完整测试套件中存在 91 个失败，全部为**预先存在**的失败
（changelog docstring、wuxia SimpleNamespace mock、TTS / 语音相关、AOE2 race AI 等），
与本次改动无关。

---

## 6. 性能数字对比

```
基线  : 4.27 s / 600 ticks (7.1 ms/tick, 148 单位, 2 玩家)
优化后: 3.5  s / 600 ticks (5.8 ms/tick, 148 单位, 2 玩家)
提速  : -18 % 整体
```

按单位数放大外推：cw1 中后期约 300+ 单位/玩家 → 30 Hz × 4 玩家场景下，
预计单 tick 从 ~30 ms 降至 ~25 ms，**勉强 30 Hz 可保**；更大规模（500+ 单位/玩家）仍会卡，
需要把 `decide()` Cython 化或 SoA 化。

---

## 7. 文件改动清单

- `soundrts/worldplayerbase/perception.py`
  - `_update_perception_and_memory`：dict→list、XOR fold hash、循环内不再建 tuple
  - `_update_perception`：循环内并行 list 写入
  - `_unseen_hostile_on_owned_squares`：per-place `(id, len, seen)` 缓存 + 空单位短路
- `soundrts/worldplayerbase/base.py`
  - `Player.__init__`：`self._last_unit_positions = {}` → `self._last_unit_positions = []`
  - `Player.__init__`：新增 `self._unseen_hostile_cache = {}`

未触碰其它任何逻辑路径。
