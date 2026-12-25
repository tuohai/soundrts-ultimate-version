"""玩家资源和单位管理模块"""

from ..definitions import rules, MAX_NB_OF_RESOURCE_TYPES
from ..lib.nofloat import PRECISION
from ..lib.log import warning


class ResourcesManager:
    """资源和单位管理器"""
    
    def __init__(self, player):
        self.player = player
        player.upkeep_percent = 0

    def free_project_resources_if_no_worker_on_project(self):
        for project in self.player.budget:
            if self._no_worker_on_project(project):
                self.player.free_resources(project)

    def _no_worker_on_project(self, project):
        for u in self.player.units:
            if u.must_build(project):
                return False
        return True


class ResourcesMixin:
    """资源管理相关的方法混入类"""

    def _update_storage_bonus(self):
        self.storage_bonus = [0] * MAX_NB_OF_RESOURCE_TYPES
        for u in self.units:
            for res, bonus in enumerate(u.storage_bonus):
                self.storage_bonus[res] = max(self.storage_bonus[res], bonus)

    def _update_allied_upgrades(self):
        from ..world_build_rules import apply_unit_line_upgrade
        from ..worldupgrade import is_an_upgrade

        for p in self.allied:
            for upgrade_name in p.upgrades:
                cls = rules.unit_class(upgrade_name)
                if cls is None:
                    continue
                while self.level(upgrade_name) < p.level(upgrade_name):
                    before = self.level(upgrade_name)
                    if is_an_upgrade(cls):
                        cls.upgrade_player(self)
                    elif int(getattr(cls, "line_upgrade", 0) or 0):
                        # man_at_arms etc. are soldier types stored in
                        # player.upgrades after research; they have no
                        # upgrade_player.
                        apply_unit_line_upgrade(self, upgrade_name)
                    else:
                        break
                    if self.level(upgrade_name) <= before:
                        break

    def _update_menace(self):
        from ..worldunit import Soldier
        self._menace = sum(
            u.menace for u in self.units if u.speed > 0 and isinstance(u, Soldier)
        )

    def _update_actual_speed(self):
        from ..worldaction import AttackAction
        from .base import VERY_SLOW
        from ..lib.nofloat import to_int
        from ..lib.square_terrain_rules import terrain_list_value

        # AoE2 DE building auras (Caravanserai): trade carts inside the aura
        # radius move faster. The import used to sit *inside* the per-unit
        # loop, so every unit of every player paid a module lookup on every
        # tick (119k ticks x units). Hoist it out of the loop.
        from ..world_aura import apply_speed_aura

        # terrain_list_value re-walks the unit's speed_on_terrain tokens and
        # re-resolves terrain inheritance for every lookup. Units standing
        # on the same terrain share the result, so cache per
        # (terrain, id(token-list)) for the duration of this call; token
        # lists are rules-owned and stable for the match. The cache stores
        # the already-converted int (to_int asserts str + float-parses on
        # every call), so the per-unit path is a dict hit + assignment.
        _terrain_speed_cache = {}
        _ts_get = _terrain_speed_cache.get
        _MISS = object()

        # Fast path: when the world has no aura building at all (the common
        # case — cw1 has none), apply_speed_aura can only return 0 after a
        # per-unit cache probe + aura_buildings() walk. The registry is
        # re-synced per tick, so re-checking it once per player per call is
        # equivalent to checking it per unit.
        try:
            _has_aura = bool(self.world._aura_buildings)
        except AttributeError:
            _has_aura = False

        for u in self.units:
            try:
                base_speed = u.speed
                action = u.action
                if isinstance(action, AttackAction) and action.target:
                    base_speed = u._get_speed_vs(action.target)

                place = u.place
                if place is None:
                    # 原语义: 非水面单位在此走 place.terrain_speed 抛错 →
                    # except 分支回退 u.speed（非 _get_speed_vs 结果）。
                    if u.airground_type == "water":
                        u.actual_speed = base_speed
                    else:
                        raise AttributeError("place is None")
                else:
                    sot = u.speed_on_terrain
                    if not sot:
                        terrain_speed_int = None
                    else:
                        _ck = (place.type_name, id(sot))
                        terrain_speed_int = _ts_get(_ck, _MISS)
                        if terrain_speed_int is _MISS:
                            raw = terrain_list_value(place.type_name, sot)
                            terrain_speed_int = (
                                to_int(raw) if raw is not None else None
                            )
                            _terrain_speed_cache[_ck] = terrain_speed_int
                    if terrain_speed_int is not None:
                        u.actual_speed = terrain_speed_int
                    elif u.airground_type == "water":
                        u.actual_speed = base_speed
                    else:
                        u.actual_speed = (
                            base_speed
                            * place.terrain_speed[
                                0 if u.airground_type == "ground" else 1
                            ]
                            // 100
                        )
                if base_speed:
                    u.actual_speed = max(u.actual_speed, VERY_SLOW)  # never stuck
                # AoE2 DE 建筑光环（商队驿站 Caravanserai）：光环范围内的贸易车
                # 移动速度 +N%（数据来自 rules.txt 的 aura_* 行）。
                if _has_aura:
                    apply_speed_aura(u)
            except Exception:
                u.actual_speed = getattr(u, "speed", 0)

        # Groups once per player update — was wrongly nested inside the unit loop
        # (O(units × groups) and rewrote speeds many times per tick).
        for g in self.groups.values():
            if g:
                actual_speed = min(member.actual_speed for member in g)
                for member in g:
                    member.actual_speed = actual_speed

    def _update_drowning(self):
        for u in self.units[:]:
            # Entity declares is_a_building = False as a class default.
            if u.is_a_building:
                continue
            if u.is_vulnerable and u.airground_type == "ground":
                place = u.place
                # place may be None (unit in transit) -> treat as ground.
                if place is not None and not place.is_ground:
                    u.die()

    def pay(self, cost):
        for i, c in enumerate(cost):
            self.resources[i] -= c

    def unpay(self, cost):
        self.pay([-c for c in cost])

    def _reserve_resources(self, project):
        # Snapshot the amount actually charged: the order's cost may change
        # later (age-up discounts, techs, civ bonuses).  Refunding a *different*
        # amount than the one that was taken creates or destroys resources.
        cost = tuple(project.cost)
        self.pay(cost)
        try:
            project.reserved_cost = cost
        except Exception:
            pass
        self.budget.append(project)

    def resources_are_reserved(self, project):
        return project in self.budget

    def reserve_resources_if_needed(self, project):
        if not self.resources_are_reserved(project):
            self._reserve_resources(project)

    def free_resources(self, project):
        if project in self.budget:
            # Refund exactly what was reserved (falls back to the current cost
            # for projects reserved before this snapshot existed).
            cost = getattr(project, "reserved_cost", None)
            if cost is None:
                cost = tuple(project.cost)
            self.unpay(cost)
            self.budget.remove(project)

    def store(self, resource_type, qty):
        """将资源添加到玩家库存
        
        resource_type: 可以是字符串形式(如"resource1")或整数形式(如0)
        qty: 资源数量，内部单位(已乘以1000)
        """
        # 检查参数有效性
        if resource_type is None or qty is None:
            return
            
        # 解析资源类型
        resource_index = rules.parse_resource_type(resource_type)
        if resource_index is None:
            resource_index = 0  # 默认为resource1 (金子)
            
        # 应用存储加成并更新资源
        storage_bonus = self.storage_bonus[resource_index]
        try:
            from ..world_upkeep import tax_gathered_income

            qty = tax_gathered_income(self, resource_index, qty)
        except Exception:
            pass
        # 添加到玩家资源
        self.resources[resource_index] += qty + storage_bonus
        # 更新统计信息 - 保持内部单位一致性
        self.stats.add("gathered", resource_index, qty + storage_bonus)

    def consumed_resources(self):
        return [
            self.gathered_resources[i] - self.resources[i]
            for i, c in enumerate(self.resources)
        ]

    def update_resources(self):
        """更新资源相关状态"""
        self._update_storage_bonus()
        self._update_allied_upgrades()
        self._update_actual_speed()
        self._update_menace()
        self._update_drowning()

    def _update_counterattacks(self):
        nearby_attacker_places = {}
        for attacker_place in self._counterattack_places:
            for neighbor in attacker_place.neighbors:
                if neighbor not in self._counterattack_places:
                    nearby_attacker_places[neighbor] = attacker_place
        self._counterattack_places = []
        for unit in self.units:
            if unit.place in nearby_attacker_places:
                unit.counterattack(nearby_attacker_places[unit.place])

    def on_unit_attacked(self, unit, attacker):
        if attacker in self.perception and attacker.place not in self._counterattack_places:
            self._counterattack_places.append(attacker.place)

    def send_alert(self, square, sound):
        self.push("alert", square.id, sound)