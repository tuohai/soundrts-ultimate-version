import copy

from .definitions import rules
from .lib.nofloat import PRECISION, to_int
from .worldentity import Entity


class Deposit(Entity):

    resource_type = None
    is_deposit = True
    resource_regen = 0
    extraction_time = None  # 提取时间
    extraction_qty = None  # 提取量
    deposit_volume = 0  # 默认储量（萃取建筑建成时，地图 qty 为 1 则用此值）
    gather_slots = 0  # >0：同时开采工人上限（WC3 金矿入口=1）；0=不限制
    gather_max_workers = 0  # >0：AI 最多派往该点的工人数（WC3 金矿=5）；0=不限
    gather_trip_interval_ms = 0  # 两名工人进入同一采集点的最小间隔（毫秒）
    gather_from_shore = 0  # 1=地面工人可从相邻陆格采集水路矿床（岸边鱼）
    # 生成后多久自动消失（毫秒）。0 = 永不消失（默认，保持旧行为）。
    # 狩猎动物留下的食物尸体（food_carcass / food_livestock）用它设置时限。
    deposit_decay = 0
    type_name = "deposit"  # 添加type_name属性
    is_a = ()
    expanded_is_a = ()

    @classmethod
    def interpret(cls, d):
        """解析 ``deposit_decay``（规则里写的是**秒**）。"""
        if "deposit_decay" in d:
            raw = d["deposit_decay"]
            if isinstance(raw, (list, tuple)):
                raw = raw[0] if raw else 0
            try:
                d["deposit_decay"] = int(float(raw) * PRECISION)
            except (TypeError, ValueError):
                d["deposit_decay"] = 0

    def is_a_type(self, type_name):
        cls = type(self)
        if getattr(cls, "type_name", None) == type_name:
            return True
        is_a = getattr(cls, "is_a", ()) or ()
        if type_name in is_a:
            return True
        expanded = getattr(cls, "expanded_is_a", ()) or ()
        return type_name in expanded

    def __init__(self, square, qty, x=None, y=None):
        if isinstance(qty, str):
            self.qty = to_int(qty)
        elif isinstance(qty, int):
            self.qty = qty if qty >= PRECISION else qty * PRECISION
        else:
            self.qty = 0
        self.qty_max = self.qty
        Entity.__init__(self, square, x, y)
        self._register_map_capacity()
        self._apply_decay_limit()

    def _apply_decay_limit(self):
        """按 ``deposit_decay`` 设置自动消失的时间。

        规则里写的是秒，这里换算成毫秒。0 = 永不消失。
        时间从矿床**生成的那一刻**算起（狩猎尸体就是从动物死亡那一刻算）。

        规则驱动例外：``no_decay`` 为真时（狩猎尸体且击杀者玩家拥有
        ``food_deposit_no_decay 1``，女真），不设置时限。
        """
        if getattr(self, "no_decay", False):
            return
        decay = getattr(type(self), "deposit_decay", 0) or 0
        if decay <= 0:
            return
        world = getattr(self, "world", None)
        now = getattr(world, "time", None)
        if now is None:
            return
        self.time_limit = now + decay

    def _register_map_capacity(self, qty=None):
        world = getattr(self, "world", None)
        if world is None:
            return
        caps = getattr(world, "map_deposit_capacity", None)
        if caps is None:
            return
        resource_index = rules.parse_resource_type(self.resource_type)
        if resource_index is None:
            resource_index = 0
        amount = self.qty_max if qty is None else qty
        if 0 <= resource_index < len(caps) and amount > 0:
            caps[resource_index] += amount

    def _register_regen_capacity(self, qty):
        self._register_map_capacity(qty)

    def extract_resource(self, qty):
        # Fog memory is a copy.copy with time_stamp. Gathering through it
        # would deplete the snapshot then delete() the copy, which warns and
        # moves the live deposit. Always extract from the real object.
        if getattr(self, "is_memory", False):
            real = getattr(self, "initial_model", None)
            if (
                real is not None
                and real is not self
                and getattr(real, "place", None) is not None
            ):
                return real.extract_resource(qty)
            return 0
        actual_qty = min(qty, self.qty)
        self.qty -= actual_qty
        self.notify(f"qty_update,{self.qty}")
        if self.qty <= 0:
            self.die()
        return actual_qty

    def die(self):
        place, x, y = self.place, self.x, self.y
        self.notify("exhausted")
        self.delete()
        if self.building_land:
            self.building_land.move_to(place, x, y)

    def update(self):
        pass  # necessary to allow slow update

    def slow_update(self):
        if self.resource_regen and self.qty < self.qty_max:
            old_qty = self.qty
            self.qty = min(self.qty + self.resource_regen, self.qty_max)
            self._register_regen_capacity(self.qty - old_qty)
        if hasattr(self, 'time_limit') and self.time_limit is not None and self.place.world.time >= self.time_limit:
            self.delete()
        if hasattr(self, 'unit') and hasattr(self.unit, 'is_revivable') and self.unit.is_revivable:
            if not hasattr(self, '_revival_debug_printed'):
                self._revival_debug_printed = True

            if self.place.world.time >= self._time_of_revival:
                if hasattr(self.unit, 'altar') and self.unit.altar:
                    self.move_to(self.unit.altar)
                self.resurrect()
                return


class BuildingLand(Entity):

    is_a_building_land = True
    is_a = ()
    expanded_is_a = ()
    collision = 0

    def is_a_type(self, type_name):
        cls = type(self)
        if getattr(cls, "type_name", None) == type_name:
            return True
        is_a = getattr(cls, "is_a", ()) or ()
        if type_name in is_a:
            return True
        expanded = getattr(cls, "expanded_is_a", ()) or ()
        return type_name in expanded

    @classmethod
    def is_building_land_type(cls, type_name):
        if getattr(cls, "type_name", None) == type_name:
            return True
        is_a = getattr(cls, "is_a", ()) or ()
        if type_name in is_a:
            return True
        expanded = getattr(cls, "expanded_is_a", ()) or ()
        return type_name in expanded


from .lib.building_land import (  # noqa: E402
    building_land_class,
    building_land_type_names,
    building_land_types,
    create_building_land,
    default_building_land_type,
    is_building_land,
    nb_by_square_land_type,
    normalize_building_land_type_name,
    recreate_building_land,
)


class Corpse(Entity):

    type_name = "corpse"
    is_corpse = True
    collision = 0

    def __init__(self, unit):
        self.unit = copy.copy(unit)
        if hasattr(self.unit, "_corpse_created"):
            try:
                delattr(self.unit, "_corpse_created")
            except Exception:
                pass
        Entity.__init__(self, unit.place, unit.x, unit.y)
        self.time_limit = self.place.world.time + 300 * PRECISION
        if self.unit.is_revivable:
            self.time_limit = float("inf")
            self._time_of_revival = (
                self.place.world.time + unit.revival_time
            )
        else:
            self.time_limit = self.place.world.time + unit.corpse_decay

    def update(self):
        pass  # necessary to allow slow update

    def slow_update(self):
        if hasattr(self, 'unit') and hasattr(self.unit, 'is_revivable') and self.unit.is_revivable:
            if not hasattr(self, '_revival_debug_printed'):
                self._revival_debug_printed = True

            player_in_game = True
            if hasattr(self.unit, 'player') and self.unit.player is not None:
                if not self.unit.player.is_playing:
                    player_in_game = False

            if player_in_game and self.place.world.time >= self._time_of_revival:
                # Rules-driven hero revival cost (``revival_cost`` on the unit
                # type).  If the player cannot pay, wait until they can.
                try:
                    from .world_hero_attributes import can_pay_revival_cost, pay_revival_cost

                    if not can_pay_revival_cost(self.unit.player, self.unit):
                        self._time_of_revival = self.place.world.time + 2 * PRECISION
                        return
                except Exception:
                    pass
                try:
                    from .world_hero_attributes import pay_revival_cost

                    pay_revival_cost(self.unit.player, self.unit)
                except Exception:
                    pass
                if hasattr(self.unit, 'altar') and self.unit.altar:
                    self.move_to(self.unit.altar)
                self.resurrect()
                return
            elif not player_in_game and self.time_limit == float("inf"):
                self.time_limit = self.place.world.time + 300 * PRECISION

        if self.time_limit is not None and self.place.world.time >= self.time_limit:
            self.delete()

    def die(self, attacker):
        pass

    def resurrect(self):
        if hasattr(self, 'unit') and self.unit:
            self.unit.resurrect(self)
        else:
            print("无法复活：尸体没有关联单位")
            self.delete()
