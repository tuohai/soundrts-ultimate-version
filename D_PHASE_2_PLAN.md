# D-Phase 2 实施计划 (现行)

> 作者: 当前 worker session.  
> 起始基线: 5min cw1 + 14 AI = **498.6 s real** (D-Phase 1 完成态).  
> 当前 pytest: **3019 passed** in 2.47 s.  
> 当前 _bench60 smoke: **32.4 s real / 137 ms avg / 0 silent exc**.

---

## 1. 用户目标 vs 数据现实

用户目标: 498.6 s → **200–250 s (2–3x)**, i.e. -50% to -60%.

前一会话 (`D_PHASE_2_FEASIBILITY.md` / `D_PHASE_2_ROADMAP.md`) 经 cProfile 数据分析
后**否定**了"mixin → cdef class = 2–3x"假设. 关键反证:

| 项 | 数值 | tt% (498.6 s) |
|---|---:|---:|
| `getattr` 全部调用 | 19.1 s | 3.8% |
| `hasattr` 全部调用 | 6.6 s | 1.3% |
| **mixin / attribute lookup 合计** | **25.7 s** | **5.2%** |

即使完全消除 attribute lookup, 理论上限仍只是 -5.2%. 真正的 hot path 是
**方法体本身** + **调用外部 Python 对象 (Player / Square / Action) 的方法**.

### 1.1 本计划的实际目标

诚实陈述: 用户目标 (-50%) **数学上不可能** 通过纯 Cython 优化达到. 真正能拿到 >30%
的途径只有: (a) 算法变更 — incremental perception, batch known_enemies pre-filter;
(b) 放松约束 — AI 决策间隔从 100 ms 提高 (用户明确禁止).

本计划设定 **三档目标**, 按 ROI 顺序逐步推进, 用户决定何时停:

| 档位 | 目标 | 累计 | 工作量 (估) | 触发停止条件 |
|---|---:|---:|---|---|
| **Tier-A (保底)** | -8% to -12% | 440-460 s | 3-5 天 | 完成 §3.1-§3.4 后 bench |
| **Tier-B (拼一下)** | -15% to -22% | 390-425 s | 5-8 天 | Tier-A 不达 -8% 则停 |
| **Tier-C (算法层)** | -25% to -35% | 325-375 s | 8-15 天 | Tier-B 不达 -15% 则停 |

**Tier 之间的判停规则** (来自用户 spec):
> 如果 5min bench 加速 < 30% 但工作量已超 50% 估时, 暂停, 在 final report 里诚实
> 陈述卡点和建议.

按 Tier-A + Tier-B 累计上限 -22%, 接近用户 abort 阈值 -30%; 即使 Tier-A+B 都完成
后, 若结果 < 25%, **就停下并出最终报告**, 不进入 Tier-C 高风险变更.

---

## 2. 不会做的事 (与前会话路线图的差异)

前一 ROADMAP 提议的 **PR2-PR8 (合并剩余 7 个 mixin 到 Creature)** 本计划**不做**.
理由:

1. 数据上限仅 5%; 7 个 PR × 数百行 复制粘贴 = 高错误率, 收益不成比例.
2. 一旦合并, 子类 (Worker/Soldier/Building) 测试覆盖必须重做.
3. 当前 mixin 结构对游戏脚本/插件友好, 合并后维护性下降.
4. PR1 (`CreatureProductionAndBuilding`) 已合并验证流程通顺, 没必要继续合.

如果 Tier-A/B 后再有时间, 可考虑做 PR4 (`CreatureStatusUpdate`, 含顶层 `update`
dispatch) — 这是 7 个里唯一可能有 1-2% 影响的.

---

## 3. Tier-A: 函数体 Cython 化 (保底 -8% to -12%)

每步都是 **PR-sized**: 改一个文件 → 编译 → pytest → _bench60 → 提交描述.

### 3.1 `_near_enough_to_aim` whole-function cpdef wrap (~ -2%)

**位置**: `soundrts/worldunit/world_movement.py:269`, 3.0M calls/5min, 10.8 s tottime,
22.4 s cumtime.

**做法**: 在 `soundrts/worldunit/movement_fast.pyx` (已存在) 添加:
```cython
cpdef bint near_enough_to_aim(self, target):
    # full function body, takes self/target as PyObject
    # accesses self.x, self.y, self.radius, etc.
    # calls self._get_melee_damage_vs(target) / _get_ranged_damage_vs(target)
    ...
```

caller (`world_movement.py`) 改为 thin Python wrapper:
```python
def _near_enough_to_aim(self, target):
    if _fast is not None:
        return _fast.near_enough_to_aim(self, target)
    # ... existing Python body ...
```

**收益估**: 函数体本身 cython 化省 frame setup + 字节码 dispatch + local var LOAD_FAST,
约 5-8 s, **≈ -1.0% to -1.6%**.

**风险**: 低. 函数纯算术 + 简单查 dict, 无副作用.

### 3.2 `_get_melee_damage_vs` / `_get_ranged_damage_vs` whole-function cpdef (~ -1.5%)

**位置**: `soundrts/combat/damage_calculation.py:41` / `:70`, 6.4M + 6.4M calls/5min.
合计 ~9.4 s tottime (主要被 `_near_enough_to_aim` / `can_attack_if_in_range` 调).

**做法**: 在 `soundrts/combat/combat_fast.pyx` 添加:
```cython
cpdef int get_melee_damage_vs(self_obj, target):
    # take self/target as Python objects
    # the body that's currently in damage_calculation.py
    ...
```

**注意**: 因为这是 Mixin 方法 (`DamageCalculationMixin._get_melee_damage_vs`),
caller 端调用通过 `self._get_melee_damage_vs(target)`. 改写成 cpdef 之后,
mixin 方法变 thin wrapper 即可保 MRO.

**收益估**: -1% to -1.5%.

### 3.3 `_bulk_visibility_check` 内层 place 循环 Cython 化 (~ -3%)

**位置**: `soundrts/worldplayerbase/perception.py:861`, 250 行, 14k calls/5min,
42.5 s tottime / 48.7 s cumtime.

**做法**: **不**整体 cython 化 (250 行难维护). 只抽出最内层 (line 921-1110)
里的:
- 按 place 分组循环 (line 921)
- 对每个 place 的 covering_units 检查 (line 949-981)
- 隐形/可见对象分桶 (line 986-1003)

抽到新 cpdef `perception_fast.pyx::bulk_visibility_check_inner(...)`, 接收
`objects_by_place / observed_places / current_time / time_bucket / cls.*` 等参数,
返回 `(visible_objects, invisible_objects)`.

**收益估**: 12-18 s = -2.4% to -3.6%.

**风险**: 中. 该函数有 6 层缓存交互, 改的时候必须保持外层 cache 行为完全一致.

### 3.4 `can_attack_if_in_range` cache 路径 + 早 return Cython (~ -1.5%)

**位置**: `soundrts/combat/targeting.py:254`, 4.3M calls/5min, 21.8 s tottime.

**做法**: 注意到函数大部分时间在前 30 行 (cache lookup + 早 return + place/hp check).
后面 weapon-instance 判断分支 (line 320-381) 在 typical RTS 单位上**永远不进**
(只有装备 weapon_instances 的特殊单位才入), 是冷路径.

抽出 hot path 前 30 行到 `combat_fast.pyx::can_attack_quick_check(self, other) -> (bool|None)`:
- 返回 True/False 表示已确定; None 表示需 Python 慢路径继续.

caller 端:
```python
def can_attack_if_in_range(self, other):
    if _cf is not None:
        r = _cf.can_attack_quick_check(self, other)
        if r is not None:
            return r
    # ... 原 Python 慢路径 ...
```

**收益估**: 6-10 s = -1.2% to -2.0%.

### 3.5 Tier-A 验收

完成 §3.1-§3.4 后:
- pytest: 必须 3019 passed (不允许新增 failure)
- _bench60: silent exc = 0
- 5min cw1: bench 一次, 期望 460-470 s = -6% to -8%

**若实测 < -6%**, 转 §6 失败处置流程.

---

## 4. Tier-B: 算法层小变更 + 数据预处理 (拼一下 -15% to -22% 累计)

只在 Tier-A 达成的基础上进行.

### 4.1 `known_enemies` 调用点降频 (~ -3% to -5%)

**位置**: `soundrts/worldplayerbase/perception.py:49`, 20.3M calls/5min.

**观察**: `decide()` line 191 + `_choose_enemy()` line 53 + several others 都调
`known_enemies(place)`. 实际 result 只在 250 ms 失效, 但 `_known_enemies_time`
是 per-place dict. 调用者每次都查一遍 dict.

**做法**: caller 端持有 frame-level cache:
```python
# in decide() at top, cache once per frame
frame_known_cache = {}
for square in squares_in_sight:
    e = frame_known_cache.get(square)
    if e is None:
        e = self.player.known_enemies(square)
        frame_known_cache[square] = e
    ...
```

或者在 `Player` 上加一个 `_frame_known_enemies` dict, decide 帧开始时清零, 同 player
+ 同 place + 同帧的 known_enemies 直接返回 cached list.

**收益估**: 减少 50% 调用 = 10 s 节省 = **-2%**.

### 4.2 `_bulk_memorize` incremental update (~ -2%)

**位置**: `perception.py:1111`, 22k calls/5min, 15.8 s tottime.

**做法**: 当前每帧全量 rebuild memorized set. 改为 incremental: 只处理 newly
visible / newly invisible deltas. 需保持 序列化兼容.

**收益估**: -1.5% to -2.5%.

**风险**: 中-高. 难点在保持 perception state 一致性 (RTS desync 风险).

### 4.3 `decide()` 的 decision cache 优化 (~ -2%)

**位置**: `world_ai_decision.py:101-126`, decision_cache 当前以 string key
(`f"decision_{self.id}_{current_time // 100}"`) 存. 字符串 format 每帧 1M+ 次很贵.

**做法**: 改成 tuple key `(self.id_int, current_time // 100)`. 或者更激进, 直接用
instance dict `self._decision_cached` + bucket timestamp.

**收益估**: 5-10 s = -1% to -2%.

### 4.4 Tier-B 验收

5min cw1 期望 **400-430 s** (-14% to -20%).

**若实测 -15% 累计达成**, 即可写最终报告.  
**若实测 < -15%**, 转 §6 失败处置.

---

## 5. Tier-C: 高风险算法 / CreatureCore 实验 (-25% to -35% 累计)

**只在 Tier-A+B 累计 >= -22% 但 < -30% 时尝试**. 若 Tier-A+B 已 >= -25%, 直接出报告.

### 5.1 CreatureCore cdef sidecar 实验 (估 -2% to -5%)

按用户原 spec 中的 hybrid 方案:
1. 创建 `soundrts/worldunit/creature_core.pyx`, 定义 `cdef class CreatureCore`
   with hot fields (x, y, hp, mdg, rdg, mdg_range, rdg_range, sight_range, speed,
   place, player, ai_mode_id, _last_decide_time 等 ~20-30 个).
2. `Creature.__init__` 末尾 `self._core = CreatureCore(self)`.
3. 把 *Cython 内层* 函数 (3.1/3.2/3.3/3.4 改造的) 改为接受 `creature._core` 作为
   typed argument, 内层用 `core.x` 替代 `<self>.x`.
4. **Python 层不改 self.xxx** (除非 _core 真能加速, 否则 self.x = ... = self._core.x = ...
   同步写很贵).

**关键风险**:
- `__setstate__` / pickle: cdef class 必须实现 `__reduce__`.
- weakref 循环: `core.owner = weakref.ref(creature)` 避免循环.
- save game 兼容: 需手测 save/load.

**预期实际收益**: 因为 Python 层 `self.x` 不变, 只有 cython 内层加速, 收益 ~3%.

### 5.2 perception incremental rebuild (估 -5% to -10%)

把 `_update_perception` (1.14M calls 顶层 dispatch) 改为 dirty-bit 驱动:
- 每帧只对 `dirty_units` 重算 visibility.
- unit 移动 / 死亡时 mark dirty.

**风险**: 极高, RTS 同步逻辑改动. **强烈推荐 abort 比试这个**.

---

## 6. 失败处置 (Tier 不达预期时)

按 §1.1 的 stop 规则:

```
if tier_A_actual < -6%:
    abort, write D_PHASE_2_REPORT.md, recommend revisit fundamentals
elif tier_A_actual >= -6% and tier_B_actual_delta < -7%:
    stop at tier_B, write report
elif tier_A+B accumulated < -15%:
    abort tier_C, write report
elif tier_A+B accumulated >= -25%:
    skip tier_C (saturated), write report
else:
    attempt tier_C with high-risk warning in report
```

无论哪种结局, 最终都出 `D_PHASE_2_REPORT.md` 含:
- 改了什么文件
- 前后 cProfile top-10 对比
- 验证步骤
- 已知风险
- 用户后续选项建议

---

## 7. 执行顺序与里程碑

```
Day 1 (本会话剩余):
  ☑ 写 D_PHASE_2_PLAN.md (本文件)
  ☑ 确认 baseline pytest + _bench60
  □ 实施 §3.1 _near_enough_to_aim cpdef wrap
  □ 实施 §3.2 _get_*_damage_vs cpdef wrap
  □ pytest + _bench60 验证
  □ commit (description: "D-Phase 2 Tier-A 3.1+3.2")

Day 2:
  □ 实施 §3.3 _bulk_visibility_check 内层 Cython
  □ 实施 §3.4 can_attack_if_in_range hot path Cython
  □ pytest + _bench60 验证
  □ 5min cw1 bench → 写 PHASE_2_PROGRESS.md
  □ 决策: 继续 Tier-B 或 stop

Day 3-4 (如继续):
  □ §4.1 known_enemies 调用降频
  □ §4.2 decision cache string key 改 tuple
  □ pytest + _bench60 + 5min cw1
  □ 决策: 继续 Tier-C 或 stop

Day 5+ (如继续):
  □ Tier-C, 高风险变更, 谨慎

最后一天:
  □ 写 D_PHASE_2_REPORT.md
```

每阶段结束以 5min cw1 bench 结果为依据决定是否继续.

