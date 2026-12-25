import os

from ..lib.nofloat import (
    PRECISION,
    int_angle,
    int_cos_1000,
    int_distance,
    int_sin_1000,
    square_of_distance,
    to_int,
)
from ..worldentity import Entity
from ..world_build_rules import building_can_operate

# D-Phase 1: 内层 Cython 加速器 (失败时自动 fallback 到 Python).
_fast = None
if os.environ.get("SOUNDRTS_NO_CYTHON", "").strip() not in ("1", "true", "True"):
    try:
        from . import world_ai_decision_fast as _fast  # type: ignore[no-redef]
    except ImportError:
        _fast = None

# VIRTUAL_TIME_INTERVAL 用于 sight cache bucket; world.time 是毫秒,
# 一个 tick = VIRTUAL_TIME_INTERVAL ms, sight 在一个 tick 内不会变.
from ..definitions import VIRTUAL_TIME_INTERVAL as _VTI

# D-Phase 1 T4: ai_mode 字符串 → int 映射. 在模块顶层 build dict,
# decide() 每帧每单位查一次 (1.1M calls/5min), dict.get 比字符串比较省 ~3-5x.
# 注: 与 world_ai_decision_fast.pyx 里的 AI_MODE_* 常量必须一致.
if _fast is not None:
    _AI_MODE_MAP = {
        "offensive": _fast.AI_MODE_OFFENSIVE,
        "chase": _fast.AI_MODE_CHASE,
        "defensive": _fast.AI_MODE_DEFENSIVE,
        "guard": _fast.AI_MODE_GUARD,
    }
    _AI_MODE_OTHER = _fast.AI_MODE_OTHER
else:
    _AI_MODE_MAP = {"offensive": 0, "chase": 1, "defensive": 2, "guard": 3}
    _AI_MODE_OTHER = 4
class CreatureAIDecision(Entity):
    # Round 4: class-level defaults 避免 decide 每帧 hasattr 检查.
    # decide 被每帧每单位调 (1.10M calls/5min); 每个 None sentinel 用 LOAD_ATTR
    # 一次即可判断是否计算过, 比 hasattr 慢路径快 3-4x.
    _last_decide_time = 0
    # update() skips calling decide until world.time reaches this.
    # Set after a real decide / interval skip; cleared on take_order / ai_mode.
    _next_decide_time = 0
    _cached_has_attack = None
    _cached_counterattack_enabled = None
    # D-Phase 2: counterattack_enabled class default = False, 替代 hot path
    # 上 getattr(self, 'counterattack_enabled', False). decide 调 1M+ /5min.
    counterattack_enabled = False
    # last_attacker class default = None, 替代 hasattr fallback.
    _has_yielded = False
    _herd_leader = None
    herdable = 0
    flee_on_hit = 0
    pursue_attacker = 0
    pursue_leash_range = 0
    agro_on_sight = 1
    last_attacker = None

    def _is_neutral_target(self, other):
        # Entity.player class default None; Player.neutral always exists.
        try:
            p = other.player
        except AttributeError:
            return False
        return p is not None and p.neutral

    def _is_wildlife_animal(self, other):
        """Living huntable/herdable/claimable unit (wild or owned livestock)."""
        if other is None or other is self:
            return False
        # Round 6: Entity declares hp / player / is_huntable / herdable /
        # claimable as class-level defaults, so plain attribute loads replace
        # the getattr reflection. The try/except keeps the old "missing
        # attribute -> default" behaviour for duck-typed objects.
        try:
            if other.hp <= 0 or other.player is None:
                return False
            return bool(other.is_huntable or other.herdable or other.claimable)
        except AttributeError:
            return False

    def _is_approach_only_target(self, other):
        """Default/go should approach, not fight: neutrals and wildlife/livestock."""
        return self._is_neutral_target(other) or self._is_wildlife_animal(other)

    @staticmethod
    def _rules_flag_truthy(value):
        if value in (1, "1", True):
            return True
        if isinstance(value, list) and value and str(value[0]) in ("1", "true", "True"):
            return True
        return False

    @staticmethod
    def _rules_int_attr(unit, name, default=0):
        raw = getattr(unit, name, None)
        if raw is None:
            raw = getattr(type(unit), name, default)
        if isinstance(raw, list):
            raw = raw[0] if raw else default
        try:
            return int(raw)
        except (TypeError, ValueError):
            return default

    def _has_pursue_attacker(self):
        cached = self.__dict__.get("_cached_has_pursue_attacker")
        if cached is not None:
            return cached
        raw = getattr(self, "pursue_attacker", None)
        if raw is None:
            raw = getattr(type(self), "pursue_attacker", 0)
        result = CreatureAIDecision._rules_flag_truthy(raw)
        self._cached_has_pursue_attacker = result
        return result

    def _pursue_target_too_far(self, target=None):
        """True when target is beyond ``pursue_leash_range`` (mm). 0 = unlimited."""
        leash = CreatureAIDecision._rules_int_attr(self, "pursue_leash_range", 0)
        if leash <= 0:
            return False
        target = target if target is not None else self.last_attacker
        if target is None or self.place is None:
            return False
        if getattr(target, "place", None) is None:
            return True
        return square_of_distance(self.x, self.y, target.x, target.y) > leash * leash

    def _clear_pursue_aggro(self, return_home=True):
        """Forget chase target (AoE2-style deaggro) and optionally walk home."""
        self.last_attacker = None
        action = getattr(self, "action", None)
        if action is not None and action.__class__.__name__ == "AttackAction":
            action.complete()
        if not return_home or self.speed <= 0:
            return False
        origin = getattr(self, "_wander_origin", None)
        if origin is None and self.place is not None:
            self._wander_origin = (self.place, self.x, self.y)
            origin = self._wander_origin
        origin_place = origin[0] if origin else None
        if origin_place is not None and getattr(origin_place, "id", None) is not None:
            self.take_order(["go", origin_place.id], imperative=True)
            return True
        return False

    def _flee_on_hit_enabled(self):
        cached = self.__dict__.get("_cached_flee_on_hit_enabled")
        if cached is not None:
            return cached
        flee_raw = getattr(self, "flee_on_hit", None)
        if flee_raw is None:
            flee_raw = getattr(type(self), "flee_on_hit", 0)
        result = CreatureAIDecision._rules_flag_truthy(flee_raw)
        self._cached_flee_on_hit_enabled = result
        return result

    def _attacker_is_owner_or_ally(self, attacker=None):
        """True when the hit comes from this unit's owner/allies (e.g. slaughtering sheep)."""
        attacker = attacker if attacker is not None else self.last_attacker
        if attacker is None:
            return False
        ap = getattr(attacker, "player", None)
        op = self.player
        if ap is None or op is None:
            return False
        if ap is op:
            return True
        return ap in getattr(op, "allied", ())

    def _flee_from_attacker(self):
        """受击后向远离攻击者的相邻方格逃跑（鹿、羊等狩猎动物）。"""
        if self.speed <= 0 or self.place is None:
            return False
        attacker = self.last_attacker
        if attacker is None or attacker.place is None:
            return False
        # Owned livestock: owner/ally attacks are slaughter, not a threat to flee from.
        if getattr(self, "_attacker_is_owner_or_ally", None) and self._attacker_is_owner_or_ally(attacker):
            self.last_attacker = None
            return False
        possible_squares = [s for s in self.place.exits if s.other_side]
        if not possible_squares:
            return False
        ax, ay = attacker.x, attacker.y
        best = max(
            possible_squares,
            key=lambda s: square_of_distance(
                s.other_side.place.x, s.other_side.place.y, ax, ay
            ),
        )
        self._herd_leader = None
        self.notify("flee")
        self.take_order(["go", best.other_side.place.id], imperative=True)
        # Consume the hit trigger. Otherwise last_attacker sticks forever and
        # flee_on_hit re-flees every decide() (looks like permanent defensive retreat).
        self.last_attacker = None
        return True

    @staticmethod
    def _is_wildlife_unit(unit=None):
        """狩猎动物或可驱赶牲畜（帝国时代式野生动物）。"""
        if unit is None:
            unit = CreatureAIDecision
        # Round 6: Entity declares is_huntable / herdable as class defaults.
        return bool(unit.is_huntable or unit.herdable)

    def _wildlife_wander(self):
        """野生动物在出生点附近随机徘徊（帝国时代式行为）。"""
        if not CreatureAIDecision._is_wildlife_unit(self):
            return False
        # Fighting / chasing (boar lure) must not be interrupted by a wander go.
        if getattr(self, "last_attacker", None) is not None:
            return False
        # Owned livestock (after claim) must not wander as Gaia wildlife.
        player = getattr(self, "player", None)
        if player is not None and not getattr(player, "neutral", False):
            return False
        if self.speed <= 0 or self.place is None or self.orders:
            return False
        if getattr(self, "_herd_leader", None) is not None:
            return False

        origin = getattr(self, "_wander_origin", None)
        if origin is None:
            self._wander_origin = (self.place, self.x, self.y)
            origin = self._wander_origin
        origin_place, ox, oy = origin
        wander_range = getattr(type(self), "wander_range", 0) or 12000
        max_dist_sq = wander_range * wander_range

        dist_sq = square_of_distance(self.x, self.y, ox, oy)
        if dist_sq > max_dist_sq:
            if origin_place is not None:
                self.take_order(["go", origin_place.id], imperative=True)
                return True
            return False

        if self.world.random.randint(0, 99) >= 12:
            return False

        possible_squares = [s for s in self.place.exits if s.other_side]
        if not possible_squares:
            return False

        valid = []
        for s in possible_squares:
            dest = s.other_side.place
            if square_of_distance(dest.x, dest.y, ox, oy) <= max_dist_sq:
                valid.append(s)
        if not valid:
            return False

        chosen = self.world.random.choice(valid)
        self.take_order(["go", chosen.other_side.place.id], imperative=True)
        return True

    def _maintain_herd_follow(self):
        """可驱赶动物持续跟随牧民（直接移动，不依赖中立玩家的视野解析）。"""
        leader = getattr(self, "_herd_leader", None)
        if leader is None:
            return
        if getattr(leader, "place", None) is None or getattr(leader, "hp", 0) <= 0:
            self._herd_leader = None
            self._herd_follow_place = None
            return
        herd_player = getattr(self, "_herd_player", None)
        leader_player = getattr(leader, "player", None)
        if (
            herd_player is not None
            and leader_player is not None
            and leader_player is not herd_player
            and leader_player not in getattr(herd_player, "allied", ())
        ):
            self._herd_leader = None
            self._herd_follow_place = None
            return
        if self.place is None or self.speed <= 0:
            return
        max_leash = getattr(type(self), "herd_leash_range", 0)
        if max_leash > 0:
            dist = int_distance(self.x, self.y, leader.x, leader.y)
            if dist > max_leash:
                self._herd_leader = None
                self._herd_follow_place = None
                return
        leader_place = leader.place
        prev_place = getattr(self, "_herd_follow_place", None)
        if self.place is leader_place:
            self._herd_follow_place = leader_place
            if (
                self._near_enough(leader)
                and not getattr(leader, "action_target", None)
            ):
                if self.action_target is not None:
                    self.stop()
                return
            following_leader = (
                self.action_target is not None
                and getattr(self.action_target, "id", None) == getattr(leader, "id", None)
            )
            if self.is_idle or not following_leader:
                self.cancel_all_orders()
                self.start_moving_to(leader, avoid=False)
            return
        if prev_place is not leader_place or self.is_idle:
            self._herd_follow_place = leader_place
            self.cancel_all_orders()
            self.start_moving_to(leader, avoid=False)

    @staticmethod
    def _same_unit_target(a, b):
        if a is None or b is None:
            return False
        try:
            return a.id == b.id
        except AttributeError:
            return getattr(a, "id", None) == getattr(b, "id", None)

    def _player_ordered_attack_on(self, other):
        """玩家是否对该单位下达了明确攻击意图的命令。

        - ``attack``（普通或强制）：允许伤害中立/可猎杀目标
        - ``go`` 仅在 ``imperative`` 时视为强制攻击（Ctrl+退格 / 强制 go）
        """
        orders = self.orders
        if not orders:
            return False
        order = orders[0]
        try:
            _target = order.target
        except AttributeError:
            _target = None
        if not CreatureAIDecision._same_unit_target(_target, other):
            return False
        try:
            keyword = order.keyword
        except AttributeError:
            keyword = None
        if keyword == "attack":
            return True
        try:
            _imperative = order.is_imperative
        except AttributeError:
            _imperative = False
        return bool(_imperative) and keyword == "go"
    # D-Phase 2 §4.3: decision_cache 现在用 (id, bucket) tuple key 替代
    # f"decision_{id}_{bucket}" 字符串 (decide 调 1.1M 次, f-string format
    # 每次 ~1us = ~1s 浪费). 同时 _decision_cache_bucket 用 sentinel 跟踪
    # 当前 bucket, bucket 变化时整体 clear, 防止 dict 无限增长.
    _decision_cache = {}
    _decision_cache_bucket = -1

    def decide(self):
        """优化的单位AI决策逻辑"""
        # Unbound decide(stub) tests may not inherit CreatureAIDecision defaults.
        # Round 6: try/except AttributeError is a zero-cost fast path in
        # CPython 3.11+ and avoids the getattr() call overhead. decide() is
        # called ~2.4M times / 10min cw1 profile with ~6 getattr calls each.
        try:
            if self._has_yielded:
                return
        except AttributeError:
            pass
        try:
            herdable = self.herdable
        except AttributeError:
            herdable = 0
        if herdable:
            try:
                leader = self._herd_leader
            except AttributeError:
                leader = None
            if leader is not None:
                try:
                    if leader.place is not None and leader.hp > 0:
                        return
                except AttributeError:
                    pass
        # 动态降频：根据单位状态/AI模式调整决策频率，减少重负载路径调用
        current_time = self.world.time
        dt = current_time - self._last_decide_time
        # Absolute floor (attacker/orders path uses 80ms). Skip work on sub-floor gaps.
        if dt < 80:
            self._next_decide_time = self._last_decide_time + 80
            return

        # D-Phase 1 T4: interval 计算抽到 Cython (1.1M calls/5min).
        # offensive/chase=150, defensive=200, 其他=400; speed<=0 加 300;
        # last_attacker → min(interval, 80); orders → max(80, interval-70).
        ai_mode_id = _AI_MODE_MAP.get(self.ai_mode, _AI_MODE_OTHER)
        if _fast is not None:
            interval = _fast.compute_decide_interval(
                ai_mode_id,
                self.speed,
                self.last_attacker is not None,
                bool(self.orders),
            )
        else:
            if ai_mode_id == 0 or ai_mode_id == 1:  # offensive / chase
                interval = 150
            elif ai_mode_id == 2:  # defensive
                interval = 200
            else:
                interval = 400
            if self.speed <= 0:
                interval += 300
            if self.last_attacker is not None and interval > 80:
                interval = 80
            if self.orders:
                interval -= 70
                if interval < 80:
                    interval = 80

        if dt < interval:
            self._next_decide_time = self._last_decide_time + interval
            return
        self._last_decide_time = current_time
        self._next_decide_time = current_time + interval

        # Round 6: check ``last_attacker`` FIRST. It is None for the vast
        # majority of decide() calls, so the short-circuit skips the
        # _flee_on_hit_enabled() / _has_pursue_attacker() helper calls
        # (~2.4M calls each / 10min cw1 profile).
        if self.last_attacker is not None:
            if self._flee_on_hit_enabled():
                if self._flee_from_attacker():
                    return

            # pursue_attacker + pursue_leash_range: outrun → forget and go home
            if self._has_pursue_attacker():
                if self._pursue_target_too_far():
                    self._clear_pursue_aggro(return_home=True)
                    return

        # Only wildlife units ever wander; check the flags inline before
        # paying for the _wildlife_wander() call.
        try:
            is_wildlife = self.is_huntable or herdable
        except AttributeError:
            is_wildlife = herdable
        if is_wildlife and self._wildlife_wander():
            return

        # 如果在载具内，选择载具位置的敌人
        if self.is_inside:
            # 获取容器的实际位置（确保是Square对象而不是Inside对象）
            container_place = self.place.container.place
            # 如果容器也在另一个容器内，需要找到最终的Square位置
            while True:
                try:
                    _cont = container_place.container
                    _outside = container_place.outside
                except AttributeError:
                    break
                if _cont is None or _outside is None:
                    break
                container_place = _outside
            self._choose_enemy(container_place)
            return

        # 单位在过场 (in transit) 时 self.place 为 None (见 world_movement.py
        # 与 worldbase.resurrect). 后续目标选择 / balance / 逃跑逻辑全部假定
        # self.place 是合法 Square; place 为 None 时直接跳过本帧决策, 否则
        # known_enemies(None) 会在 place.objects 处抛 AttributeError.
        if self.place is None:
            return

        # 默认/持续自动探索：若该单位（按 rules.txt 配置 auto_explore，或玩家
        # 手动开启）启用了自动探索，且当前空闲且可移动，则下达 auto_explore
        # 标准命令。回车启用时不是强制的，其它命令立刻顶掉探索；Ctrl+回车启用
        # 时带 imperative，普通命令排在后面。开关仍开着，空闲后本钩子再下一道。
        # auto_explore 默认 False（类属性），绝大多数单位此处只是一次假值判断。
        if self.auto_explore and self.speed > 0 and not self.orders:
            try:
                _auto_imp = self.auto_explore_imperative
            except AttributeError:
                _auto_imp = False
            self.take_order(
                ["auto_explore"],
                imperative=bool(_auto_imp),
            )
            return

        # 决策缓存: bucket 与进攻间隔对齐 (150ms).
        decision_bucket = current_time // 150
        # The cache lives on the world, not on the class: a live match and a
        # spectator rebuild share unit ids, so a class-level cache made the
        # spectator reuse the live world's attack target (and diverge).
        try:
            world = self.world
        except AttributeError:
            world = None
        if world is None:
            world_cache = None
        else:
            try:
                world_cache = world._decision_cache
            except AttributeError:
                world_cache = None
        if world_cache is None:
            decision_cache = self.__class__._decision_cache
            if self.__class__._decision_cache_bucket != decision_bucket:
                self.__class__._decision_cache = {}
                self.__class__._decision_cache_bucket = decision_bucket
                decision_cache = self.__class__._decision_cache
        else:
            if world._decision_cache_bucket != decision_bucket:
                world._decision_cache = {}
                world._decision_cache_bucket = decision_bucket
            decision_cache = world._decision_cache
        cache_key = (self.id, decision_bucket)
        if cache_key in decision_cache:
            # 恢复上一次的决策
            decision = decision_cache[cache_key]

            # 如果是攻击决策，应用之前的攻击目标
            if decision.get('action') == 'attack' and decision.get('target'):
                target = decision['target']
                # 确保目标仍然有效；中立单位仅在有强制攻击命令时才继续。
                # 额外校验目标仍是敌人：可被夺取的建筑一旦被占领即转为友方，
                # 此时必须停止攻击，避免对自己人下达无效的攻击/占领命令。
                valid = (
                    target.place is not None and target.hp > 0
                    and self.is_an_enemy(target)
                    and (not self._is_approach_only_target(target)
                         or self._player_ordered_attack_on(target))
                )
                # PERF PITFALL (1.4.5.7 / SESSION_PERF 会话 9):
                # 1.3.8.1 only sticks when action_target.menace > 0.
                # Do NOT restore "any living is_creature enemy sticks" — farms
                # (menace 0) must fall through so _choose_enemy can switch to
                # combat units. Fighting menace>0 still early-returns (hot path).
                _tmenace = 0
                if valid:
                    try:
                        _tmenace = target.menace
                    except AttributeError:
                        _tmenace = 0
                if valid and _tmenace:
                    self._attack(target)
                    return
                if not valid:
                    return
                # valid but menace==0: fall through

            # 如果是逃跑决策且时间未过期，继续逃跑
            elif decision.get('action') == 'flee' and current_time - decision.get('time', 0) < 3000:
                # 避免重复逃跑计算，直接执行上次的逃跑命令
                if decision.get('escape_square'):
                    self.take_order(["go", decision['escape_square'].id], imperative=True)
                    return

        # Already engaged on a living *menacing* enemy: skip expensive re-scan.
        # PERF PITFALL (1.4.5.7 / SESSION_PERF 会话 9): stick ONLY if menace > 0.
        # Buildings are is_creature too; farms/townhalls have menace 0 — sticking
        # to them prevents switching to attacking combat units (1.3.8.1 parity).
        # Same-square engage: only is_an_enemy / neutral，不跑 can_attack→near_enough。
        # menace is 5s-cached → cheap; common path (fighting units) still early-returns.
        try:
            action = self.action
        except AttributeError:
            action = None
        cur = None
        if action is not None:
            try:
                cur = action.target
                if (
                    cur is not None
                    and cur.is_creature
                    and cur.place is not None
                    and cur.hp > 0
                    and self.is_an_enemy(cur)
                ):
                    pass
                else:
                    cur = None
            except AttributeError:
                cur = None
        if cur is not None:
            if True:
                if self._is_approach_only_target(cur):
                    if not self._player_ordered_attack_on(cur):
                        cur = None
                if cur is not None and cur.menace:
                    if cur.place is self.place:
                        decision_cache[cache_key] = {"action": "attack", "target": cur}
                        return
                    if self.can_attack(cur):
                        decision_cache[cache_key] = {"action": "attack", "target": cur}
                        return
                    # 追击：已锁定敌人则由 AttackAction 跨格跟随，勿在此下 go
                    if self.ai_mode == "chase" and self.speed > 0:
                        decision_cache[cache_key] = {"action": "attack", "target": cur}
                        return

        # 仅防御模式下的撤退判断：其他模式不撤退
        if (self.ai_mode == "defensive"
                and self.speed > 0  # 可以移动的单位
                and not self._must_hold()  # 不是被命令固定位置
                and self.player.enemy_menace(self.place) > 0  # cheap gate before balance
                and self.player.balance(self.place, self._previous_square, mult=10) < 5  # 战力不平衡
                and not (getattr(self.world, "treaty_until_time", 0) > 0 and self.world.time < self.world.treaty_until_time)):  # 条约期不逃跑

            # 计算逃跑
            possible_squares = [s for s in self.place.exits if s.other_side]

            # 找到威胁最小的安全区域
            if possible_squares:
                safest_square = min(
                    possible_squares,
                    key=lambda s: self.player.enemy_menace(s.other_side.place)
                )

                # 缓存逃跑决策
                decision_cache[cache_key] = {
                    'action': 'flee',
                    'time': current_time,
                    'escape_square': safest_square.other_side.place
                }

                # 执行逃跑
                self.notify("flee")
                self.take_order(["go", safest_square.other_side.place.id], imperative=True)
                return

        # 优化：缓存攻击能力检查，避免重复属性访问
        # (_cached_has_attack class default None; None 表示首次计算)
        if self._cached_has_attack is None:
            self._cached_has_attack = (self.mdg > 0) or (self.rdg > 0)

        if not self._cached_has_attack:
            return

        # 站岗模式处理：不主动攻击，但遭受攻击时反击
        # D-Phase 2: counterattack_enabled 现是 class default = False, 直接读取.
        # 站岗模式不主动攻击敌人，只在遭受攻击后反击
        if self.ai_mode == "guard":
            # ``agro_on_sight`` + 阵型：发现敌人时优先就位（stand_ground），
            # 不主动跨格追击；保留反击路径给 last_attacker 兜底。
            from ..world_formation import formations_enabled
            if (
                int(self.agro_on_sight or 0) == 1
                and formations_enabled()
            ):
                target = self._stand_ground_target()
                if target is not None:
                    decision_cache[cache_key] = {
                        "action": "attack",
                        "target": target,
                    }
                    self._attack(target)
                    return
            if (self.last_attacker is not None and self.last_attacker.place is not None and
                self.counterattack_enabled and
                CreatureAIDecision._can_reach_attacker(self, self.last_attacker)):
                # 站岗模式下，如果遭受攻击且反击开关开启，才进行反击
                # 缓存反击决策
                decision_cache[cache_key] = {
                    'action': 'attack',
                    'target': self.last_attacker
                }

                # 攻击
                self._attack(self.last_attacker)
            return  # 站岗模式不主动攻击，只有遭受攻击时才反击

        # 追击模式：锁定敌人后由 AttackAction 跨格持续跟随（不下 go 命令）
        if self.ai_mode == "chase":
            # 先扫当前格，再扫邻格；不再做全视野 BFS（cw1 上 known_enemies
            # 从 decide 打出约 1700 万次，_get_squares_in_sight ~10s）。
            closest_enemy = self._pick_chase_enemy()
            if closest_enemy is not None:
                self._attack(closest_enemy)
                decision_cache[cache_key] = {
                    "action": "attack",
                    "target": closest_enemy,
                }
                return

            # 后备：本格选敌；邻格仅有威胁时锁定已知敌人并 AttackAction 追击
            if self._choose_enemy(self.place):
                last_target = self.action.target if (self.action is not None
                                                     and hasattr(self.action, 'target')) else None
                if last_target:
                    decision_cache[cache_key] = {
                        'action': 'attack',
                        'target': last_target
                    }
                return

            if self.speed > 0:
                threatening_neighbors = [
                    place for place in self.place.neighbors
                    if self.player.enemy_menace(place) > 0
                ]
                if threatening_neighbors:
                    target_place = max(
                        threatening_neighbors,
                        key=lambda p: self.player.enemy_menace(p),
                    )
                    menace_enemy = self._first_chaseable_enemy_in(target_place)
                    if menace_enemy is not None:
                        self._attack(menace_enemy)
                        decision_cache[cache_key] = {
                            "action": "attack",
                            "target": menace_enemy,
                        }
            return

        # 防御模式处理：根据威胁值决定是攻击还是逃跑
        if self.ai_mode == "defensive":
            # 计算当前区域的威胁平衡
            if self.player.enemy_menace(self.place) <= 0:
                return
            threat_balance = self.player.balance(self.place, self._previous_square, mult=1)
            
            # 如果威胁值低于己方（threat_balance > 0），攻击敌人
            if threat_balance > 0:
                if self._choose_enemy(self.place):
                    last_target = self.action.target if (self.action is not None
                                                         and hasattr(self.action, 'target')) else None

                    # 缓存攻击决策
                    if last_target:
                        decision_cache[cache_key] = {
                            'action': 'attack',
                            'target': last_target
                        }
                    return
            # 如果威胁值高于己方（threat_balance <= 0），逃跑逻辑已经在上面处理了
            return

        # 进攻模式处理：主动攻击敌人
        if self.ai_mode == "offensive" or self.player.smart_units:
            # 尝试选择当前位置的敌人
            if self._choose_enemy(self.place):
                last_target = self.action.target if (self.action is not None
                                                     and hasattr(self.action, 'target')) else None

                # 缓存攻击决策
                if last_target:
                    decision_cache[cache_key] = {
                        'action': 'attack',
                        'target': last_target
                    }
                return

            # 如果当前区域没有敌人，检查是否应该追击敌人
            # 进攻模式需要检查反击开关 (D-Phase 2: class default 替代 getattr)
            if self.counterattack_enabled:
                threatening_neighbors = [
                    place for place in self.place.neighbors
                    if self.player.enemy_menace(place) > 0
                ]

                if threatening_neighbors:
                    # 选择威胁最大的相邻区域
                    target_place = max(
                        threatening_neighbors,
                        key=lambda p: self.player.enemy_menace(p)
                    )

                    # 移动到目标区域
                    if self.can_move_to(target_place):
                        # 使用已有的 go 命令移动
                        self.take_order(["go", target_place.id], forget_previous=True)
                        return
    def _get_squares_in_sight(self):
        """获取单位视野范围内的所有区域.

        D-Phase 1 T1: 帧级 cache + Cython 化 BFS.
        - bucket = world.time // VIRTUAL_TIME_INTERVAL, 同 bucket 内复用结果
        - cache miss 时调 _fast.bfs_squares_in_sight (Cython, fallback Python)
        - sight_range 不变 + place 不变 + 同帧 → 同结果, 安全
        """
        place = self.place
        sight_range = self.sight_range

        # 同 unit 在同帧重复调 _get_squares_in_sight 的场景: cache hit
        world = place.world
        bucket = world.time // _VTI
        cache = world._sights_cache
        if world._sights_cache_bucket != bucket:
            cache.clear()
            world._sights_cache_bucket = bucket
        key = (id(place), sight_range)
        cached = cache.get(key)
        if cached is not None:
            return cached

        # Cython 加速版 (与 Python 版本语义等价)
        if _fast is not None:
            result = _fast.bfs_squares_in_sight(place, sight_range)
        else:
            result = self._py_bfs_squares_in_sight(place, sight_range)

        cache[key] = result
        return result

    @staticmethod
    def _py_bfs_squares_in_sight(start_place, sight_range):
        """Python fallback for D-Phase 1 T1 BFS — 与 cython 版语义一致."""
        squares = {start_place}
        if sight_range <= 1:
            return squares
        if sight_range <= 2:
            for p in start_place.neighbors:
                squares.add(p)
            return squares
        visited = {start_place}
        queue = [(start_place, 0)]
        qi = 0
        qlen = 1
        while qi < qlen:
            current_place, distance = queue[qi]
            qi += 1
            if distance >= sight_range:
                continue
            for neighbor in current_place.neighbors:
                if neighbor not in visited:
                    visited.add(neighbor)
                    squares.add(neighbor)
                    queue.append((neighbor, distance + 1))
                    qlen += 1
        return squares

    def _is_chaseable_enemy(self, obj):
        """追击可选目标：敌对、可伤、非中立；不要求当前格/射程内。"""
        # Entity class defaults (place/player/is_vulnerable/hp) + is_inside
        # property make direct reads exact; duck-typed stubs keep the old
        # missing-attribute behaviour via try/except.
        try:
            if obj is None or obj.place is None:
                return False
            if not obj.player or not obj.is_vulnerable:
                return False
            if obj.is_inside or obj.hp <= 0:
                return False
        except AttributeError:
            return False
        if not self.is_an_enemy(obj) or self._is_approach_only_target(obj):
            return False
        # 武器根本上打不了的类型（如纯近战对空）不追
        if not self.can_attack_if_in_range(obj):
            return False
        return True

    def _first_chaseable_enemy_in(self, square):
        if square is None:
            return None
        for enemy in self.player.known_enemies(square):
            if self._is_chaseable_enemy(enemy):
                return enemy
        for obj in square.objects:
            if self._is_chaseable_enemy(obj):
                return obj
        return None

    def _pick_chase_enemy(self):
        """当前格优先，其次邻格；不要求 can_attack（跨格由 AttackAction 跟随）。"""
        closest_enemy = None
        closest_distance = float("inf")

        def _consider(enemy):
            nonlocal closest_enemy, closest_distance
            if not self._is_chaseable_enemy(enemy):
                return
            dist_squared = (self.x - enemy.x) ** 2 + (self.y - enemy.y) ** 2
            if dist_squared < closest_distance:
                closest_distance = dist_squared
                closest_enemy = enemy

        for enemy in self.player.known_enemies(self.place):
            _consider(enemy)
        if closest_enemy is None:
            for obj in self.place.objects:
                _consider(obj)
        if closest_enemy is None:
            for square in self.place.neighbors:
                for enemy in self.player.known_enemies(square):
                    _consider(enemy)
                if closest_enemy is None:
                    for obj in square.objects:
                        _consider(obj)
                if closest_enemy is not None:
                    break
        return closest_enemy

    def in_attack_range(self, target):
        """检查目标是否在攻击射程内"""
        if target is None:
            return False

        self._sync_inside_combat_coords(target)
        try:
            target_place = self._combat_target_place(target)

            # 添加从低地攻击高地的限制
            if (hasattr(self, 'place') and target_place is not None
                    and self.place is not None):
                attacker_high = (
                    self.place.high_ground_at(self.x, self.y)
                    if hasattr(self.place, "high_ground_at")
                    else self.place.high_ground
                )
                target_high = (
                    target_place.high_ground_at(target.x, target.y)
                    if hasattr(target_place, "high_ground_at")
                    else target_place.high_ground
                )
                if (not attacker_high and target_high and
                    target.airground_type == "ground" and
                    not ((hasattr(self, 'mdg_projectile') and self.mdg_projectile == 1) or
                         (hasattr(self, 'rdg_projectile') and self.rdg_projectile == 1))):
                    return False

            dist2 = square_of_distance(self.x, self.y, target.x, target.y)
            collision = self.radius + target.radius

            # 如果是近战单位（射程为0），只要在同一个区域就视为在攻击范围内
            if (self.mdg_range == 0 and self.mdg > 0) or (self.rdg_range == 0 and self.rdg > 0):
                return target_place is self.place

            if self.mdg_range > 0:
                max_range2 = (self.mdg_range + collision) ** 2
                if dist2 <= max_range2:
                    return True

            if self.rdg_range > 0:
                max_range2 = (self.rdg_range + collision) ** 2
                if dist2 <= max_range2:
                    return True

            return False
        finally:
            self._restore_inside_combat_coords(target)
    # D-Phase 1 T3: 删除上面的 def can_attack(target) 死代码 — Python 后定义
    # 的同名方法覆盖前者, line 394-432 早就不会被调用 (game 一直在跑下面这个).
    # 只保留 line 434 这个 "without moving to another square" 版本.
    def _can_reach_attacker(self, attacker) -> bool:
        """Can this unit actually retaliate against *attacker* right now?

        A guard unit may only counterattack an attacker it can reach: the
        attacker must be on the unit's own square, or already inside weapon
        range (an archer can shoot a tower in the next square).

        Without this check a guard unit that was hit by a distant attacker
        builds an ``AttackAction`` on a target it can never reach.  That
        action never completes, and because ``update()`` skips
        ``_execute_orders()`` while an ``AttackAction`` is running, the unit's
        own attack/go orders are starved forever (the unit stands still
        although the player ordered it to move and attack).

        Returns True when reachability cannot be determined, so that units
        which do not implement the range check keep their old behaviour.
        """
        if attacker is None:
            return False
        try:
            attacker_place = attacker.place
        except AttributeError:
            attacker_place = None
        if attacker_place is None:
            return False
        try:
            my_place = self.place
        except AttributeError:
            my_place = None
        if my_place is not None and attacker_place is my_place:
            return True
        # Different square: only reachable if it is already within weapon
        # range (ranged units shooting at a neighbouring tower).
        try:
            near_enough = self._near_enough_to_aim
        except AttributeError:
            near_enough = None
        if not callable(near_enough):
            return True  # cannot tell -> keep the old behaviour
        try:
            reachable = bool(near_enough(attacker))
        except Exception:
            return True  # cannot tell -> keep the old behaviour
        if reachable:
            return True
        # Out of reach: forget the attacker so the next decide() does not
        # rebuild the same dead-end action.  Being hit again re-arms it.
        try:
            _last = self.last_attacker
        except AttributeError:
            _last = None
        if _last is attacker:
            self.last_attacker = None
        return False

    def _stand_ground_target(self):
        """Stand ground: first enemy already in true weapon range. Never walk."""
        candidates = []
        try:
            last = self.last_attacker
        except AttributeError:
            last = None
        if last is not None:
            candidates.append(last)
        try:
            action = self.action
        except AttributeError:
            action = None
        cur = None
        if action is not None:
            try:
                cur = action.target
            except AttributeError:
                cur = None
        if cur is not None:
            candidates.append(cur)
        try:
            place = self.place
        except AttributeError:
            place = None
        if place is not None:
            known = ()
            try:
                player = self.player
            except AttributeError:
                player = None
            if player is not None:
                try:
                    known = player.known_enemies(place) or ()
                except Exception:
                    known = ()
            if known:
                candidates.extend(known)
            else:
                try:
                    candidates.extend(place.objects or ())
                except AttributeError:
                    pass
        seen = set()
        for enemy in candidates:
            if enemy is None:
                continue
            eid = id(enemy)
            if eid in seen:
                continue
            seen.add(eid)
            if enemy is self:
                continue
            try:
                if int(enemy.hp or 0) <= 0:
                    continue
                if enemy.place is None:
                    continue
            except AttributeError:
                continue
            try:
                if not self.is_an_enemy(enemy):
                    continue
            except Exception:
                continue
            if self._is_approach_only_target(enemy) and not self._player_ordered_attack_on(
                enemy
            ):
                continue
            if not self._near_enough_to_aim(enemy):
                continue
            return enemy
        return None

    def can_attack(self, other):  # without moving to another square
        if other is None or other.place is None or other.hp <= 0:
            return False
        # Protoss (etc.): unpowered buildings neither train nor shoot
        # Entity(class)/Creature(class) defaults; try/except for duck stubs.
        try:
            _is_bldg = self.is_a_building
            _loses_pw = self.loses_power_without_field
        except AttributeError:
            _is_bldg = False
            _loses_pw = 0
        if _is_bldg and _loses_pw:
            if not building_can_operate(self):
                return False
        if not self.is_an_enemy(other):
            return False
        # 进攻/防御/追击等 AI 不主动攻击中立/野生动物；仅明确攻击命令例外
        if self._is_approach_only_target(other):
            if not self._player_ordered_attack_on(other):
                return False
        # World.__init__ always sets treaty_until_time (world_core.py);
        # try/except keeps duck-typed test worlds working without getattr.
        try:
            treaty_until = self.world.treaty_until_time or 0
        except AttributeError:
            treaty_until = 0
        if treaty_until > 0 and self.world.time < treaty_until:
            op = other.player
            if op is not None and self.player.player_is_an_enemy(op):
                # 对齐帝国时代 2 决定版 Treaty 模式：野生动物可正常攻击。
                from ..worldplayerbase.base import is_wildlife_unit
                if not (is_wildlife_unit(other) or is_wildlife_unit(self)):
                    return False
        if not self.can_attack_if_in_range(other):
            return False
        # D-Phase 1 T3: damage 本地变量缓存. mdg_range / rdg_range 一般固定;
        # 3.6M calls/5min, 原版每次 self._get_melee/ranged_damage_vs 调用都
        # 走 method dispatch + dict lookup, 本地变量后 hot path 上 LOAD_FAST 即可.
        mdg_range = self.mdg_range
        rdg_range = self.rdg_range
        is_same_place = other.place is self.place
        # 如果是近战单位（射程为0）且在同一区域，允许攻击
        if is_same_place and (mdg_range == 0 or rdg_range == 0):
            try:
                minimal = self.minimal_damage
            except AttributeError:
                minimal = 0
            if mdg_range == 0:
                if self._get_melee_damage_vs(other) > 0 or minimal > 0:
                    return True
            if rdg_range == 0:
                if self._get_ranged_damage_vs(other) > 0 or minimal > 0:
                    return True
        if self.speed and is_same_place:
            return True
        # 超距快速拒绝，避免进入 _near_enough_to_aim 的 damage_vs 重路径
        # （cw1 上 near_enough 约 300 万次 / 35s cum）。高度加成最多垫 3 格。
        max_range = mdg_range if mdg_range >= rdg_range else rdg_range
        if max_range > 0:
            try:
                collision = self.radius + other.radius
            except Exception:
                collision = 0
            limit = max_range + collision + 3000
            dx = self.x - other.x
            dy = self.y - other.y
            if dx * dx + dy * dy > limit * limit:
                return False
        return self._near_enough_to_aim(other)

    def immediate_order_toggle_ai_mode(self):
        """切换 AI 模式的顺序：offensive -> defensive -> guard -> chase -> offensive"""
        modes = ["offensive", "defensive", "guard", "chase"]
        current_index = modes.index(self.ai_mode)
        next_index = (current_index + 1) % len(modes)
        next_mode = modes[next_index]
        self.ai_mode = next_mode
        player = getattr(self, "player", None)
        if player is not None and hasattr(player, "on_unit_ai_mode_changed"):
            player.on_unit_ai_mode_changed(next_mode)
        self.notify("order_ok")
    def immediate_order_toggle_counterattack(self):
        """处理反击开关命令"""
        # 切换反击状态
        self.counterattack_enabled = not self.counterattack_enabled

        # 发送状态变更通知
        if self.counterattack_enabled:
            self.notify("counterattack_enabled")
        else:
            self.notify("counterattack_disabled")

        # 发送命令完成通知
        self.notify("order_ok")