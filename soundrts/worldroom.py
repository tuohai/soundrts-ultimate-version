import os
from functools import cached_property

from .definitions import rules, style
from .lib.log import warning
from .lib.msgs import nb2msg
from . import msgparts as mp
from .lib.nofloat import (
    PRECISION,
    int_angle,
    int_cos_1000,
    int_distance,
    int_sin_1000,
)
from .lib.priodict import priorityDictionary
from heapq import heappush, heappop
from .worldentity import COLLISION_RADIUS
from .worldexit import passage
from .worldresource import Deposit, BuildingLand, create_building_land
from .lib.subcell_terrain import SubCellOverlay
from .lib.square_terrain_rules import (
    object_affects_square_terrain,
    resolve_square_type_name,
    terrain_blocks_path,
)

# terrain_blocks_path 是按 type_name 查表的纯函数，结果稳定。
# 在 _update_terrain 的热循环里调用次数 ~1325万/tick 段（profile 显示 update_terrain
# 占 update 总耗时 ~67%），加一层 dict 缓存避免重复字典/集合查找。
_TERRAIN_BLOCKS_PATH_CACHE = {}

def _terrain_blocks_path_cached(type_name):
    v = _TERRAIN_BLOCKS_PATH_CACHE.get(type_name)
    if v is None:
        v = terrain_blocks_path(type_name)
        _TERRAIN_BLOCKS_PATH_CACHE[type_name] = v
    return v

# A* 内层 Cython 加速器；不可用时回退到 Python 实现
_rf = None
if os.environ.get("SOUNDRTS_NO_CYTHON", "").strip() not in ("1", "true", "True"):
    try:
        from . import worldroom_fast as _rf  # type: ignore[no-redef]
    except ImportError:
        _rf = None

SPACE_LIMIT = 144


def square_spiral(x, y, step=COLLISION_RADIUS * 25 // 10):
    yield x, y
    sign = 1
    delta = 1
    while delta < 25:
        for _ in range(delta):
            x += sign * step
            yield x, y
        for _ in range(delta):
            y += sign * step
            yield x, y
        delta += 1
        sign *= -1


_cache = {}
_cache_time = None

#: Time-bucketed memo for ``Square.can_reach`` (see the method docstring).
#: Kept separate from the path cache above: the two answers have different
#: semantics (a boolean vs a path) and must not evict each other.
_reach_cache = {}
_reach_cache_time = None


def cache(f):
    """Memoize path queries for a few seconds.

    Key by square/player **ids** (not object identity) so keyword order and
    temporary graph mutations cannot fragment the cache.
    """

    def decorated_f(self, dest, plane, player, places=False, avoid=False):
        global _cache, _cache_time
        # 1500ms 桶（覆盖两个 tick），让连续两个 tick 复寻同一目标时直接命中缓存，
        # 避免 A* 在每个 tick 都重跑 200k 节点展开。
        current_bucket = self.world.time // 1500
        if _cache_time != current_bucket:
            _cache = {}
            _cache_time = current_bucket
        pid = None if player is None else player.id
        did = None if dest is None else dest.id
        # Include world identity — entity ids restart per World and must not collide.
        k = (id(self.world), self.id, did, plane, pid, places, avoid)
        hit = _cache.get(k)
        if hit is not None:
            return hit
        res = f(self, dest, plane, player, places=places, avoid=avoid)
        _cache[k] = res
        return res

    return decorated_f


class _Space:
    high_ground = False
    # class-level 默认值: 让 getattr(place, 'objects', ()) / getattr(place, 'is_inside_place', False)
    # 这类反射调用在热路径上 (perception.known_enemies 17.9M calls) 能直接命中类属性,
    # 避免 PyObject_HasAttr 慢路径. 实例化后会被 __init__ 覆盖为各自的实例属性.
    objects = ()
    is_inside_place = False
    # A* 图节点含 Square 与 Exit；仅 Exit 有 is_blocked。用 is_an_exit 替代
    # hasattr(v, 'is_blocked')，避免千万级 HasAttr 慢路径。
    is_an_exit = False
    # Square occupancy: increment on enter/leave so used_square_space can cache.
    _space_gen = 0
    # Only Square implements have_enough_square_space; Inside / others stay False.
    checks_square_space = False

    def __init__(self):
        self.objects = []

    def enter(self, o):
        self.objects.append(o)
        self._space_gen = self._space_gen + 1
        if o.id is None:
            self.world.register_entity(o)

    def leave(self, o):
        self.objects.remove(o)
        self._space_gen = self._space_gen + 1


class Square(_Space):

    transport_capacity = 0
    type_name = ""
    fixed_terrain = False
    terrain_speed = (100, 100)
    terrain_cover = (0, 0)
    is_ground = True
    is_water = False
    is_air = True
    checks_square_space = True

    def __init__(self, world, col, row, width):
        super().__init__()
        self.col = col
        self.row = row
        # 使用平面网格坐标作为名称，例如 "3,5"
        self.name = f"{col},{row}"
        self.id = world.get_next_id()
        self.world = world
        world.squares.append(self)
        world.objects[self.id] = self
        self.place = world
        # 标题：优先使用第三级名称，其次二级；若均无则为坐标（1基）
        std = f"{col},{row}"
        # 组合标题：若有第三级（district）则只播第三级；否则播第二级（city）；否则 fallback；最后加坐标
        city = getattr(world, 'square_cities', {}).get(std)
        district = getattr(world, 'square_districts', {}).get(std)
        fallback = getattr(world, 'square_names', {}).get(std)
        coord = nb2msg(col + 1) + mp.COMMA + nb2msg(row + 1)
        if district:
            self.title = [district] + mp.COMMA + coord
        elif city:
            # 二级区域名仅在跨入时由前缀播报；标题内不再重复二级
            self.title = coord
        elif fallback:
            self.title = [fallback] + mp.COMMA + coord
        else:
            self.title = coord
        self.exits = []
        self.xmin = col * width
        self.ymin = row * width
        self.xmax = self.xmin + width
        self.ymax = self.ymin + width
        self.x = (self.xmax + self.xmin) // 2
        self.y = (self.ymax + self.ymin) // 2
        # 标记：该 place 为外部区域（非 Inside）
        self.is_inside_place = False
        self.subcells = SubCellOverlay()

    def __repr__(self):
        return "<'%s'>" % self.name

    def high_ground_at(self, x, y):
        return self.subcells.high_ground_at(self, x, y)

    def type_name_at(self, x, y):
        return self.subcells.type_name_at(self, x, y)

    def terrain_speed_at(self, x, y):
        return self.subcells.terrain_speed_at(self, x, y)

    def terrain_cover_at(self, x, y):
        return self.subcells.terrain_cover_at(self, x, y)

    def is_water_at(self, x, y):
        return self.subcells.is_water_at(self, x, y)

    def is_ground_at(self, x, y):
        return self.subcells.is_ground_at(self, x, y)

    def is_air_at(self, x, y):
        return self.subcells.is_air_at(self, x, y)

    def is_passable_for(self, unit, x, y):
        """Whether *unit* may stand at world coords (*x*, *y*) in this square."""
        terrain_name = ""
        if hasattr(self, "type_name_at"):
            terrain_name = self.type_name_at(x, y) or ""
        elif getattr(self, "fixed_terrain", False):
            terrain_name = getattr(self, "type_name", "") or ""

        if terrain_name:
            from .lib.square_terrain_rules import (
                terrain_allows_unit,
                terrain_has_passable_units,
            )

            if terrain_has_passable_units(terrain_name):
                return terrain_allows_unit(terrain_name, unit)

        ag = getattr(unit, "airground_type", "ground")
        if ag == "air":
            return self.is_air_at(x, y)
        if ag == "water":
            return self.is_water_at(x, y)
        if self.is_water_at(x, y) and not self.is_ground_at(x, y):
            return False
        return self.is_ground_at(x, y)

    @property
    def height(self):
        if self.high_ground:
            return 1
        else:
            return 0

    # Round 4 优化: neighbors / strict_neighbors 从 @property + try/except 改为
    # functools.cached_property. cached_property 是 *non-data* descriptor:
    # 首次访问时计算并 *直接写入 instance __dict__*; 后续访问跳过 descriptor
    # 协议, 走普通 LOAD_ATTR (~30-50ns vs property 的 ~200ns).
    #
    # round 4 profile 中 worldroom.neighbors 是 30.3M calls / 6.96s,
    # 移到 cached_property 后预期单 call 降到 ~50ns, 节省 ~5s.

    @cached_property
    def strict_neighbors(self):
        grid_get = self.world.grid.get
        c = self.col
        r = self.row
        result = []
        for dc, dr in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            s = grid_get((c + dc, r + dr))
            if s is not None:
                result.append(s)
        return tuple(result)

    @cached_property
    def neighbors(self):
        grid_get = self.world.grid.get
        c = self.col
        r = self.row
        result = []
        for dc, dr in (
            (0, 1), (0, -1), (1, 0), (-1, 0),
            (1, 1), (1, -1), (-1, 1), (-1, -1),
        ):
            s = grid_get((c + dc, r + dr))
            if s is not None:
                result.append(s)
        return tuple(result)

    @property
    def building_land(self):
        for o in self.objects:
            if o.is_a_building_land:
                return o

    @property
    def exit(self):
        for o in self.exits:
            if o.is_an_exit and not o.is_blocked():
                return o

    @property
    def subsquares(self):
        k = (self.xmax - self.xmin) // 3
        for dx in [0, 1, -1]:
            for dy in [0, 1, -1]:
                yield ZoomTarget(self, self.x + dx * k, self.y + dy * k)

    @property
    def any_land(self):
        """返回任何适合建造的陆地，优先建筑用地，否则返回第一个陆地对象"""
        # 优先返回建筑用地
        building_land = self.building_land
        if building_land:
            return building_land
        
        # 如果没有建筑用地，返回任何陆地对象
        for o in self.objects:
            if (hasattr(o, 'is_a_building_land') and o.is_a_building_land):
                return o
        
        return None

    @property 
    def is_near_water(self):
        """检查该方格是否靠近水域"""
        # 如果自己就是水域，返回False（水域本身不算"靠近"水域）
        if self.is_water:
            return False
            
        # 检查相邻方格是否有水域
        for neighbor in self.strict_neighbors:
            if getattr(neighbor, 'is_water', False):
                return True
        
        return False

    def update_water_status(self):
        """根据地形类型和名称更新水域状态"""
        # 检查方格名称或类型名称中是否包含水域关键词
        water_keywords = ['water', 'sea', 'ocean', 'lake', 'river', 'pond', '水', '海', '湖', '河']
        
        # 检查type_name
        if hasattr(self, 'type_name') and self.type_name:
            type_name_lower = self.type_name.lower()
            if any(keyword in type_name_lower for keyword in water_keywords):
                self.is_water = True
                self.is_ground = False
                return
        
        # 检查方格对象中是否有水域地形
        for obj in self.objects:
            if hasattr(obj, 'type_name'):
                obj_type_lower = obj.type_name.lower()
                if any(keyword in obj_type_lower for keyword in water_keywords):
                    self.is_water = True
                    self.is_ground = False
                    return
        
        # 如果明确设置了is_water属性，使用该设置
        if hasattr(self, '_is_water_set'):
            self.is_water = self._is_water_set
            if self.is_water:
                self.is_ground = False

    def set_water_terrain(self, is_water=True):
        """手动设置方格的水域状态"""
        self._is_water_set = is_water
        self.is_water = is_water
        if is_water:
            self.is_ground = False
        else:
            self.is_ground = True


    def __getstate__(self):
        from .save_pickle import SQUARE_STRIP_ON_SAVE, pop_keys

        d = self.__dict__.copy()
        pop_keys(d, SQUARE_STRIP_ON_SAVE)
        return d

    def __setstate__(self, state):
        # Empty state = Square.clean() wiped __dict__ before save; leave blank so
        # rebuild_world_after_load can revive geometry from unit positions.
        if not state:
            return
        self.__dict__.update(state)
        if "name" not in self.__dict__ and "col" in self.__dict__ and "row" in self.__dict__:
            self.name = f"{self.col},{self.row}"

    def is_near(self, square):  # FIXME: not used (remove?)
        try:
            return (abs(self.col - square.col), abs(self.row - square.row)) in (
                (0, 1),
                (1, 0),
                (1, 1),
            )
        except AttributeError:  # not a square
            return False

    def clean(self):
        for o in self.objects:
            o.clean()
        self.__dict__ = {}

    def contains(self, x, y):
        return self.xmin <= x < self.xmax and self.ymin <= y < self.ymax

    def shortest_path_to(
        self, dest, player=None, plane="ground", places=False, avoid=False
    ):
        if places:
            return self._shortest_path_to(dest, plane, player, places=True, avoid=avoid)
        else:
            return self._shortest_path_to(dest, plane, player, avoid=avoid)[0]

    def shortest_path_distance_to(self, dest, player=None, plane="ground", avoid=False):
        return self._shortest_path_to(dest, plane, player, avoid=avoid)[1]

    @cache
    def _shortest_path_to(self, dest, plane, player, places=False, avoid=False):
        """Returns the next exit to the shortest path from self to dest
        and the distance of the shortest path from self to dest."""
        # 区域层优先（若有），失败再用局部A*
        region_res = self._region_path_to(dest, plane, player, places=places, avoid=avoid)
        if region_res is not None:
            return region_res
        # TODO: remove the duplicate exits in the graph
        if avoid:
            avoid_fn = player.is_very_dangerous
        else:
            avoid_fn = None
        if dest is self:
            return [self] if places else (None, 0)

        # 邻格快路径：直接出口连通时跳过整图 A*（常见近距移动）
        if plane == "ground" and not places:
            for e in self.exits:
                other = e.other_side
                if other is None:
                    continue
                if other.place is not dest:
                    continue
                if player is not None:
                    try:
                        if e.is_blocked(player, ignore_enemy_walls=True):
                            continue
                    except Exception:
                        pass
                    try:
                        if other.is_blocked(player, ignore_enemy_walls=True):
                            continue
                    except Exception:
                        pass
                if avoid_fn is not None and (avoid_fn(e) or avoid_fn(other)):
                    continue
                dist = int_distance(self.x, self.y, e.x, e.y) + int_distance(
                    other.x, other.y, dest.x, dest.y
                )
                return e, dist

            # Ground graph is exit-only. Run A* on exits without temporarily
            # inserting Square nodes into the shared world.g (add/del was costly
            # on every cache miss and mutated global state mid-search).
            return self._ground_astar_exits_only(dest, player, avoid_fn)

        ##        if not dest.exits: # small optimization
        ##            return None, None # no path exists

        # add start and end to the graph
        G = self.world.g[plane]
        water_shore_temps = []
        if plane == "ground":
            # places=True still uses Square endpoints in the graph.
            for v in (self, dest):
                G[v] = {}
                for e in v.exits:
                    G[v][e] = G[e][v] = int_distance(v.x, v.y, e.x, e.y)
        elif plane == "water":
            for v in (self, dest):
                if getattr(v, "is_water", False):
                    continue
                water_shore_temps.append(v)
                G[v] = {}
                for n in v.strict_neighbors:
                    if not getattr(n, "is_water", False):
                        continue
                    edge = int_distance(v.x, v.y, n.x, n.y)
                    G[v][n] = edge
                    if n not in G:
                        G[n] = {}
                    G[n][v] = edge
        start = self
        end = dest

        # A* 使用 heapq，减少 priodict 的开销；保持跨机器确定性。
        # 启发式与 is_blocked 缓存查询走 Cython（如可用）以省闭包/属性查找开销。
        # Round 4: end/start/w 都是 Entity 子类, x/y/id 在基类有, 直接访问.
        # Round 5: 启发式直接内联调用 int_distance（Cython cpdef）, 不再走
        # lambda -> _rf.astar_heuristic 的 Python 边界（该闭包在 40min
        # profile 中被调用 5557 万次, 单这一层就占 ~20s tottime）。
        end_x = end.x
        end_y = end.y

        g_score = {start: 0}
        came_from = {}
        open_heap = []  # (f, tie_breaker, node)
        try:
            h0 = int_distance(start.x, start.y, end_x, end_y)
        except Exception:
            h0 = 0
        heappush(open_heap, (h0, int(start.id), start))
        closed = set()

        # 本次寻路的局部阻挡缓存，避免对同一出口重复判断。
        # Round 5: player_id 在单次调用内是常量，缓存键只需 id(node)；
        # 省掉每次查询构造 (id, player_id) 元组的开销（2600 万次）。
        local_block_cache = {}
        lb_get = local_block_cache.get

        def _slow_blocked(node):
            """Full ``is_blocked`` check, cached per A* call.

            Only reached for exits that actually have blockers (walls /
            gates), which are rare — the common case is handled inline at
            the call sites below without any function call at all.
            """
            lk = id(node)
            blocked = lb_get(lk)
            if blocked is None:
                try:
                    blocked = node.is_blocked(player, ignore_enemy_walls=True)
                except Exception:
                    blocked = False
                local_block_cache[lk] = blocked
            return blocked

        while open_heap:
            _, _, v = heappop(open_heap)
            if v in closed:
                continue
            # D-Phase 1 T5: pop 时的 is_blocked 也走 cached_is_blocked.
            # 同一 A* 调用内 v 可能多次入堆 (从不同方向), cache 复用首次结果.
            # 配合下面 neighbors 检查共用一份 local_block_cache, 命中率显著提升.
            # 仅 Exit 有 is_blocked；用 is_an_exit 替代 hasattr (千万级调用)。
            #
            # Round 7: the blocked-check used to be a closure call. At 240M
            # calls / 40min cw1 profile that was 19.9s of pure call overhead
            # plus another 19.9s in the getattr() fallback. The check is now
            # inlined at both use sites:
            #   * no blockers on either side -> not blocked (the common case,
            #     walls/gates are rare on a map of ~50k exits);
            #   * otherwise fall back to the cached full ``is_blocked``.
            # The semantics match ``Exit.is_blocked`` exactly.
            if player and v.is_an_exit:
                if v.is_blocked_by_forests:
                    v_blocked = True
                elif v._blockers:
                    v_blocked = _slow_blocked(v)
                else:
                    other = v._other_side
                    if other is None:
                        # ``other_side`` may raise AttributeError when the
                        # Exit's world is gone; ``Exit.is_blocked`` swallows
                        # that too, so treat it as "no partner".
                        try:
                            other = v.other_side
                        except AttributeError:
                            other = None
                    if other is None or not other._blockers:
                        v_blocked = False
                    else:
                        v_blocked = _slow_blocked(v)
            else:
                v_blocked = False
            if v_blocked or (avoid_fn is not None and avoid_fn(v)):
                closed.add(v)
                continue
            if v is end:
                break
            closed.add(v)

            neighbors = G.get(v, {})
            g_v = g_score.get(v, 0)
            for w, edge_cost in neighbors.items():
                # 使用局部阻挡缓存（id-only 键，省元组构造）
                if player and w.is_an_exit:
                    if w.is_blocked_by_forests:
                        blocked = True
                    elif w._blockers:
                        blocked = _slow_blocked(w)
                    else:
                        other = w._other_side
                        if other is None:
                            try:
                                other = w.other_side
                            except AttributeError:
                                other = None
                        if other is None or not other._blockers:
                            blocked = False
                        else:
                            blocked = _slow_blocked(w)
                else:
                    blocked = False
                if blocked or (avoid_fn is not None and avoid_fn(w)):
                    continue

                tentative_g = g_v + edge_cost
                if tentative_g < g_score.get(w, 1 << 60):
                    came_from[w] = v
                    g_score[w] = tentative_g
                    try:
                        f = tentative_g + int_distance(w.x, w.y, end_x, end_y)
                    except Exception:
                        f = tentative_g
                    heappush(open_heap, (f, int(w.id), w))

        # restore the graph
        if plane == "ground":
            for v in (start, end):
                del G[v]
                for e in v.exits:
                    del G[e][v]
        elif plane == "water":
            for v in water_shore_temps:
                for n in list(G.get(v, {})):
                    if v in G.get(n, {}):
                        del G[n][v]
                G[v] = {}

        # exploit the results
        if end not in came_from:
            # no path exists
            return [] if places else (None, float("inf"))
        # 路径重建（Cython 加速）
        if _rf is not None:
            Path = _rf.reconstruct_path(came_from, end, start)
        else:
            Path = []
            while 1:
                Path.append(end)
                if end == start:
                    break
                end = came_from[end]
            Path.reverse()
        if places:
            result = []
            for e in Path:
                # Round 5: 用 is_an_exit 判定 Exit（类级 bool），替代
                # hasattr(e, "other_side") 的反射慢路径（920 万次）。
                if e.is_an_exit:
                    result.append(e.place)
                elif hasattr(e, "strict_neighbors"):
                    result.append(e)
            return result
        else:
            return Path[1], g_score[dest]

    def _ground_astar_exits_only(self, dest, player, avoid_fn):
        """Ground A* over the exit graph without mutating ``world.g``.

        Semantics match the former Square-endpoint A*:
        - seed from ``self.exits`` with g = dist(self, exit)
        - goal when an exit on ``dest`` is dequeued (then + dist(exit, dest))
        - return ``(first_exit, total_dist)`` like ``Path[1], g_score[dest]``

        D-Phase 3: ``max_expansions`` caps how many nodes a single call
        may dequeue. On huge maps (ms1000) the exit graph has 4M edges
        and a single A* can chew through 200k+ nodes (130 ms+), blocking
        the main loop long enough that any user input (e.g. F3) feels
        lagged. Capping expansions per call turns worst-case ticks into
        best-effort partial searches: callers keep the previous best path
        and re-ask next tick. The cap is read from the world so it can be
        tuned per-tick via a hot budget, default 8000 (~7 ms / call).
        """
        from heapq import heappop, heappush

        G = self.world.g["ground"]
        end_x = dest.x
        end_y = dest.y
        # Round 5: 启发式直接内联 int_distance（Cython cpdef），去掉
        # lambda -> _rf.astar_heuristic 的 Python 边界调用层。

        # Hot budget shared across pathfinds this tick. Read once at start;
        # a tick-wide budget lets us bound the *aggregate* A* cost.
        # D-Phase 3 / ms1000 hot-path tuning: cap A* expansions at 4000.
        # The cap is enabled by default (``cap_threshold=0``) so it protects
        # every map size that has enough fronts/mid-game units to push a
        # single unrestricted A* past the budget. The threshold remains
        # configurable per-world via ``world._astar_cap_threshold`` so
        # callers that want the original "no cap on small maps" behaviour
        # (e.g. end-to-end path-quality tests on cw1/ms500) can raise it.
        nb_squares = len(self.world.squares)
        cap_threshold = getattr(self.world, "_astar_cap_threshold", 0)
        if nb_squares > cap_threshold:
            budget = getattr(self.world, "_astar_node_budget", 4000)
            if not isinstance(budget, int) or budget <= 0:
                budget = 4000
            per_call_cap = max(1500, budget)
        else:
            per_call_cap = None  # unlimited for small/medium maps

        g_score = {}
        # first_hop[w] = the seed exit at the root of w's best known path,
        # propagated on every relaxation.  Replaces walking the came_from
        # chain to the root on arrival / on every best-partial update
        # (the returned first hop is identical).
        first_hop = {}
        open_heap = []
        closed = set()
        local_block_cache = {}
        # 优化：所有 G.get(v, {}) 返回的都是 Exit，直接走 is_blocked；
        # Round 5: player_id 在单次调用内是常量，缓存键只需 id(node)，
        # 省掉每次查询构造 (id, player_id) 元组的开销（2600 万次）。
        lb_get = local_block_cache.get
        in_closed = closed.__contains__
        heap_push = heappush
        heap_pop = heappop

        def _blocked(node):
            if not player:
                return False
            # Round 7: inline the common case (no blockers on either side ->
            # never blocked) so the 82M calls / 40min cw1 profile no longer
            # pay for a closure call plus an id()+dict lookup each time.
            if node.is_blocked_by_forests:
                return True
            if not node._blockers:
                other = node._other_side
                if other is None:
                    try:
                        other = node.other_side
                    except AttributeError:
                        other = None
                if other is None or not other._blockers:
                    return False
            lk = id(node)
            blocked = lb_get(lk)
            if blocked is not None:
                return blocked
            try:
                blocked = node.is_blocked(player, ignore_enemy_walls=True)
            except Exception:
                blocked = False
            local_block_cache[lk] = blocked
            return blocked

        for e in self.exits:
            if _blocked(e) or (avoid_fn is not None and avoid_fn(e)):
                continue
            g0 = int_distance(self.x, self.y, e.x, e.y)
            g_score[e] = g0
            first_hop[e] = e
            try:
                h_e = int_distance(e.x, e.y, end_x, end_y)
            except Exception:
                h_e = 0
            heap_push(open_heap, (g0 + h_e, int(e.id), e))

        # Best partial path (closest we've gotten to dest) for early exit.
        best_first = None
        best_dist = float("inf")
        expansions = 0

        while open_heap:
            _, _, v = heap_pop(open_heap)
            if in_closed(v):
                continue
            # Blocked/avoid were already evaluated when v was seeded or
            # pushed, and nothing mutates during the search, so a popped
            # node cannot be blocked: no second check needed here.
            closed.add(v)
            expansions += 1

            # Arrive: exit standing on the destination square.
            # 优化：v 是 Exit, place 必有属性，省去 getattr 默认参数路径
            if v.place is dest:
                total = g_score[v] + int_distance(v.x, v.y, dest.x, dest.y)
                return first_hop[v], total

            # Track partial progress: every dequeued exit, measure its
            # estimated distance to dest. If we run out of budget, return
            # the best partial first-hop instead of failing completely.
            d_v = int_distance(v.x, v.y, end_x, end_y)
            if d_v < best_dist:
                best_dist = d_v
                best_first = first_hop[v]

            # Per-call expansion cap. The cap is on by default (cap_threshold=0) so
            # even cw1/ms500 sized maps benefit from bounded A* under heavy
            # mid-game workload (m2 + 8 AI: avg 49ms vs 72ms without cap).
            # Callers can disable cap on a given world by setting
            # ``world._astar_cap_threshold`` to ``len(world.squares) + 1``.
            if per_call_cap is not None and expansions >= per_call_cap:
                if best_first is not None:
                    return best_first, g_score.get(v, float("inf"))
                break

            g_v = g_score[v]
            fh_v = first_hop[v]
            for w, edge_cost in G.get(v, {}).items():
                # Inlined blocked check (common case: no blockers on
                # either side of the exit -> never blocked), same shape
                # as can_reach's hot loop; falls back to _blocked (which
                # uses the per-call cache) only for exits with blockers.
                if player and w.is_an_exit:
                    if w.is_blocked_by_forests:
                        continue
                    if not w._blockers:
                        other = w._other_side
                        if other is None:
                            try:
                                other = w.other_side
                            except AttributeError:
                                other = None
                        if other is None or not other._blockers:
                            pass
                        elif _blocked(w):
                            continue
                    elif _blocked(w):
                        continue
                if avoid_fn is not None and avoid_fn(w):
                    continue
                tentative_g = g_v + edge_cost
                if tentative_g < g_score.get(w, 1 << 60):
                    first_hop[w] = fh_v
                    g_score[w] = tentative_g
                    try:
                        h_w = int_distance(w.x, w.y, end_x, end_y)
                    except Exception:
                        h_w = 0
                    heap_push(open_heap, (tentative_g + h_w, int(w.id), w))

        return None, float("inf")

    def can_reach(self, dest, player=None, plane="ground", avoid=False):
        """Is *dest* reachable from this square?  (boolean only)

        This answers the *connectivity* question and nothing else: the
        caller only needs to know whether a path exists, not what it
        looks like.

        Why a dedicated search instead of ``shortest_path_to(places=True)``:

        * the ``places=True`` A* mutates the shared ``world.g[plane]``
          graph (it inserts the start/dest Squares as temporary nodes)
          and then reconstructs the whole path through ``came_from`` —
          both are wasted work for a yes/no question;
        * the reconstruction alone was ~40% of the cost of
          ``Computer._unit_can_reach``, which the AI calls ~3M times in
          a 40-minute cw1 match (250 s of a 2320 s run).

        The search itself is the exit-graph A* used by
        ``_ground_astar_exits_only``: it never touches ``world.g`` and it
        stops the moment the destination is reached.  Unlike the
        pathfinding variant this one has **no best-effort partial
        fallback** — if the heap runs dry the destination is genuinely
        unreachable and the answer is ``False``.

        The answers are memoised in a 1500 ms bucket (the same window the
        path cache uses, so one bucket spans two ticks).  Without it the
        AI re-runs the same A* on every tick for every idle soldier, and
        the reachability search ends up *more* expensive per query than
        the path search it replaced.

        The per-call expansion cap is deliberately *not* applied: a
        truncated search cannot prove unreachability, so capping it would
        turn "unknown" into "False" and make the AI believe it must
        ferry troops that can walk there perfectly well.
        """
        if dest is None:
            return False
        if dest is self:
            return True
        if plane != "ground":
            # Water/air planes keep the old (slower) path: they are rare
            # and the shared-graph A* is correct for them.
            path = self.shortest_path_to(dest, player, plane=plane, places=True, avoid=avoid)
            return bool(path)

        # Time-bucketed memo (1500 ms, same window as the path cache).
        # The AI asks the same reachability question every tick for every
        # idle soldier; without this the search is re-run from scratch
        # each time.
        global _reach_cache, _reach_cache_time
        current_bucket = self.world.time // 1500
        if _reach_cache_time != current_bucket:
            _reach_cache = {}
            _reach_cache_time = current_bucket
        pid = None if player is None else player.id
        did = None if dest is None else dest.id
        ck = (id(self.world), self.id, did, pid, avoid)
        hit = _reach_cache.get(ck)
        if hit is not None:
            return hit

        from heapq import heappop, heappush

        G = self.world.g["ground"]
        end_x = dest.x
        end_y = dest.y

        avoid_fn = None
        if avoid and player is not None:
            avoid_fn = player.is_very_dangerous

        # Greedy best-first search (heuristic only, no path cost): this is
        # a pure connectivity question, so the A* g-scores / relaxations
        # the old search maintained bought nothing -- the reachable set
        # (and therefore the boolean answer) is identical, the search
        # still exhausts the frontier before answering False, and steering
        # by distance-to-dest reaches the goal after expanding a fraction
        # of the graph on ordinary maps.  Each exit enters ``visited`` at
        # most once, so every edge is examined once instead of being
        # re-pushed on every relaxation.
        visited = set()
        open_heap = []
        closed = set()
        local_block_cache = {}
        lb_get = local_block_cache.get
        in_closed = closed.__contains__
        visited_add = visited.add
        heap_push = heappush
        heap_pop = heappop

        def _slow_blocked(node):
            """Full ``is_blocked`` check, cached per A* call.

            Only reached for exits that actually have blockers (walls /
            gates), which are rare; the common case is handled inline at
            the call sites below without any function call at all.
            """
            lk = id(node)
            blocked = lb_get(lk)
            if blocked is not None:
                return blocked
            try:
                blocked = node.is_blocked(player, ignore_enemy_walls=True)
            except Exception:
                blocked = False
            local_block_cache[lk] = blocked
            return blocked

        def _blocked(node):
            """Inline-equivalent of ``Exit.is_blocked``.

            Kept as a helper for the seeding loop (few calls), but the
            hot expansion loop uses the inlined form below.
            """
            if not player:
                return False
            if node.is_blocked_by_forests:
                return True
            if not node._blockers:
                other = node._other_side
                if other is None:
                    try:
                        other = node.other_side
                    except AttributeError:
                        other = None
                if other is None or not other._blockers:
                    return False
            return _slow_blocked(node)

        for e in self.exits:
            if _blocked(e) or (avoid_fn is not None and avoid_fn(e)):
                continue
            try:
                h_e = int_distance(e.x, e.y, end_x, end_y)
            except Exception:
                h_e = 0
            visited_add(e)
            heap_push(open_heap, (h_e, int(e.id), e))

        while open_heap:
            _, _, v = heap_pop(open_heap)
            if in_closed(v):
                continue
            # Blocked/avoid were already evaluated when v was seeded or
            # pushed, and nothing mutates during the search, so a popped
            # node cannot be blocked: no second check needed here.
            closed.add(v)

            # Arrive: an exit standing on the destination square.
            if v.place is dest:
                _reach_cache[ck] = True
                return True

            for w in G.get(v, ()):
                if w in visited:
                    continue
                # Inlined blocked check for the neighbour (see above).
                if player and w.is_an_exit:
                    if w.is_blocked_by_forests:
                        blocked = True
                    elif w._blockers:
                        blocked = _slow_blocked(w)
                    else:
                        other = w._other_side
                        if other is None:
                            try:
                                other = w.other_side
                            except AttributeError:
                                other = None
                        if other is None or not other._blockers:
                            blocked = False
                        else:
                            blocked = _slow_blocked(w)
                else:
                    blocked = False
                if blocked or (avoid_fn is not None and avoid_fn(w)):
                    continue
                visited_add(w)
                if w.place is dest:
                    _reach_cache[ck] = True
                    return True
                try:
                    h_w = int_distance(w.x, w.y, end_x, end_y)
                except Exception:
                    h_w = 0
                heap_push(open_heap, (h_w, int(w.id), w))

        _reach_cache[ck] = False
        return False

    def find_nearest_meadow(self, unit):
        return self.find_meadow_near_xy(unit.x, unit.y)

    def find_meadow_near_xy(self, x, y):
        def _d(o):
            # o.id to make sure that the result is the same on any computer
            return int_distance(o.x, o.y, x, y), o.id

        meadows = sorted(
            [
                o
                for o in self.objects
                if isinstance(o, BuildingLand) and not getattr(o, "is_an_exit", False)
            ],
            key=_d,
        )
        if meadows:
            return meadows[0]

    def find_and_remove_meadow(self, item_type):
        if item_type.is_buildable_anywhere:
            return self.x, self.y, None
        for o in self.objects:
            if isinstance(o, BuildingLand) and not getattr(o, "is_an_exit", False):
                x, y = o.x, o.y
                o.delete()
                return x, y, o
        return self.x, self.y, None

    def contains_enemy(self, player):
        for o in self.objects:
            if player.is_an_enemy(o):
                return True
        return False

    def north_side(self):
        return self, self.x, self.ymax - 1, -90

    def south_side(self):
        return self, self.x, self.ymin, 90

    def east_side(self):
        return self, self.xmax - 1, self.y, 180

    def west_side(self):
        return self, self.xmin, self.y, 0

    def _shift(self, xc, yc):
        # shift angle to have central symmetry and map balance
        # (distance from the townhall to the resources)
        return int_angle(xc, yc, self.col * 10 + 5, self.row * 10 + 5)

    def arrange_resources_symmetrically(self, xc, yc):
        things = [o for o in self.objects if isinstance(o, (Deposit, BuildingLand))]
        square_width = self.xmax - self.xmin
        nb = len(things)
        shift = self._shift(xc, yc)
        for i, o in enumerate(things):
            x = self.x
            y = self.y
            if nb > 1:
                a = 360 * i // nb + shift
                # it is possible to add a constant to this angle and keep
                # the symmetry
                x += square_width * 35 // 100 * int_cos_1000(a) // 1000
                y += square_width * 35 // 100 * int_sin_1000(a) // 1000
            o.move_to(o.place, x, y)

    @property
    def square_capacity(self):
        """格子可容纳的抽象直径上限（mm）= 地图 ``square_width`` × PRECISION。

        与 precision 属性 ``space`` 同单位：``space 1`` → 1000，``square_width 12`` → 12000。
        """
        return max(0, self.xmax - self.xmin)

    def used_square_space(self, airground_type, exclude=None, for_player=None):
        """同层已占用的抽象 ``space`` 总和。

        *for_player* 若给出：只统计与该玩家同盟（``player.allied``）的单位占用，
        敌军不占其名额。为 ``None`` 时统计全部（兼容无玩家上下文的调用）。

        Cached per (airground_type, player) until enter/leave or objects-list
        length changes (tests that ``append`` directly still invalidate).
        """
        pid = id(for_player) if for_player is not None else 0
        gen = self._space_gen
        n = len(self.objects)
        cache = self.__dict__.get("_used_space_cache")
        if cache is None:
            cache = {}
            self._used_space_cache = cache
        key = (airground_type, pid)
        hit = cache.get(key)
        if hit is not None and hit[0] == gen and hit[1] == n:
            used = hit[2]
        else:
            used = 0
            allied = None
            if for_player is not None:
                allied = getattr(for_player, "allied", None)
                if allied is None:
                    allied = (for_player,)
            for o in self.objects:
                if getattr(o, "airground_type", None) != airground_type:
                    continue
                s = int(getattr(o, "space", 0) or 0)
                if s <= 0:
                    continue
                if allied is not None:
                    op = getattr(o, "player", None)
                    if op is None or op not in allied:
                        continue
                used += s
            cache[key] = (gen, n, used)
        if exclude is not None and used:
            s = int(getattr(exclude, "space", 0) or 0)
            if s > 0 and getattr(exclude, "airground_type", None) == airground_type:
                place = getattr(exclude, "place", None)
                if place is self:
                    on_here = True
                elif place is not None:
                    on_here = False
                else:
                    on_here = False
                    for o in self.objects:
                        if o is exclude:
                            on_here = True
                            break
                if on_here:
                    skip = False
                    if for_player is not None:
                        allied = getattr(for_player, "allied", None)
                        if allied is None:
                            allied = (for_player,)
                        op = getattr(exclude, "player", None)
                        if op is None or op not in allied:
                            skip = True
                    if not skip:
                        used -= s
                        if used < 0:
                            used = 0
        return used

    def have_enough_square_space(self, unit, player=None):
        """该格子是否还能容纳 *unit* 的抽象占地（按同盟分别算容量）。

        - ``space <= 0``：不占容量，始终允许（默认，兼容旧行为）
        - 单位 ``space`` 大于格子 ``square_width``：放不下，拒绝
        - 仅统计与 *player*（或 ``unit.player``）同盟的已占用；敌军不挡己方名额
        - 已占用（本方）+ 新单位 > 容量：拒绝
        - 尚无玩家上下文（``Entity.__init__`` 里 ``set_player`` 之前）：跳过抽象检查
          （出生/训练调用方会先带 ``player=`` 预检）
        """
        space = int(getattr(unit, "space", 0) or 0)
        if space <= 0:
            return True
        capacity = self.square_capacity
        if space > capacity:
            return False
        if player is None:
            player = getattr(unit, "player", None)
        if player is None:
            return True
        ag = getattr(unit, "airground_type", "ground")
        used = self.used_square_space(ag, exclude=unit, for_player=player)
        return used + space <= capacity

    def can_receive(self, airground_type, player=None, unit=None):
        if unit is not None and not self.have_enough_square_space(unit):
            return False
        if player is not None:
            f = player.is_an_enemy
        else:
            f = lambda x: False
        return (
            len(
                [
                    u
                    for u in self.objects
                    if u.collision and u.airground_type == airground_type and not f(u)
                ]
            )
            < SPACE_LIMIT
        )

    def find_free_space(self, airground_type, x, y):
        # assertion: object has collision
        if self.contains(x, y) and not self.world.collision[
            airground_type
        ].would_collide(x, y):
            return x, y
        if self.world.time == 0 and (x, y) == (self.x, self.y):
            if not hasattr(self, "spiral"):
                self.spiral = {}
                self.spiral["ground"] = square_spiral(x, y)
                self.spiral["air"] = square_spiral(x, y)
                self.spiral["water"] = square_spiral(x, y)
            spiral = self.spiral[
                airground_type
            ]  # reuse spiral (don't retry used places: much faster!)
        else:
            spiral = square_spiral(x, y)
        for x, y in spiral:
            if self.contains(x, y) and not self.world.collision[
                airground_type
            ].would_collide(x, y):
                return x, y
        return None, None

    def find_free_space_for(self, o, x, y):
        if not self.have_enough_square_space(o):
            return None, None
        o.free_space()
        x, y = self.find_free_space(o.airground_type, x, y)
        o.occupy_space()
        return x, y

    def add(self, o):
        self.world.collision[o.airground_type].add(o.x, o.y)
        try:
            if object_affects_square_terrain(o):
                if not hasattr(self.world, '_dirty_terrain_squares'):
                    self.world._dirty_terrain_squares = set()
                self.world._dirty_terrain_squares.add(self)
                for s in self.strict_neighbors:
                    self.world._dirty_terrain_squares.add(s)
                # ms500 热路径：本周期内存在影响地形的对象增删，下次 2s 全量
                # 才需要执行；否则全量扫描可跳过（_update_terrain 检查此 flag）。
                self.world._terrain_dirty_in_cycle = True
        except Exception:
            pass

    def remove(self, o):
        self.world.collision[o.airground_type].remove(o.x, o.y)
        try:
            if object_affects_square_terrain(o):
                if not hasattr(self.world, '_dirty_terrain_squares'):
                    self.world._dirty_terrain_squares = set()
                self.world._dirty_terrain_squares.add(self)
                for s in self.strict_neighbors:
                    self.world._dirty_terrain_squares.add(s)
                self.world._terrain_dirty_in_cycle = True
        except Exception:
            pass

    def would_collide(self, o, x, y):
        space = self.world.collision[o.airground_type]
        space.remove(o.x, o.y)
        result = space.would_collide(x, y)
        space.add(o.x, o.y)
        return result

    def ensure_path(self, other, exit_type="path"):
        for e in self.exits:
            if e.other_side.place is other:
                if e.type_name != exit_type:
                    e.delete()
                else:
                    return
                break
        if other not in [e.other_side.place for e in self.exits]:
            x = (self.x + other.x) // 2
            y = (self.y + other.y) // 2
            passage(((self, x, y, 0), (other, x, y, 0), False), exit_type)
            self.world._create_graphs()

    def ensure_nopath(self, other):
        for e in self.exits:
            if other == e.other_side.place:
                e.delete()

    def ensure_free_path(self, other):
        for e in self.exits:
            if other == e.other_side.place:
                e.is_blocked_by_forests = False

    def ensure_blocked_path(self, other):
        for e in self.exits:
            if other == e.other_side.place:
                e.is_blocked_by_forests = True

    def toggle_path(self, dc, dr):
        other = self.world.grid.get((self.col + dc, self.row + dr))
        if not other:  # border
            return
        if other in [e.other_side.place for e in self.exits]:
            self.ensure_nopath(other)
        else:
            self.ensure_path(other)
            return True

    def ensure_meadows(self, n):
        for o in self.objects[:]:
            if n >= self.nb_meadows:
                break
            if o.is_a_building_land and not getattr(o, "is_an_exit", False):
                o.delete()
        for _ in range(n - self.nb_meadows):
            create_building_land(self)
        self.arrange_resources_symmetrically(self.x, self.y)

    def deposit_arrange_xy(self, index, total):
        x, y = self.x, self.y
        if total <= 1:
            return x, y
        world = self.world
        xc = world.nb_columns * 10 // 2
        yc = world.nb_lines * 10 // 2
        shift = self._shift(xc, yc)
        square_width = self.xmax - self.xmin
        angle = 360 * index // total + shift
        x += square_width * 35 // 100 * int_cos_1000(angle) // 1000
        y += square_width * 35 // 100 * int_sin_1000(angle) // 1000
        return x, y

    def ensure_resources(self, t, n, q):
        for o in self.objects[:]:
            if o.type_name == t:
                o.delete()
        if n <= 0:
            return
        entity_class = rules.unit_class(t)
        if entity_class is None:
            return
        # n==1 used find_free_space, so a goldmine then a wood (palette
        # ``goldmine``) dropped the wood when the mine already occupied the
        # square. Arrange every deposit with collision off, like n>1.
        for i in range(n):
            x, y = self.deposit_arrange_xy(i, n)
            obj = entity_class.__new__(entity_class)
            obj.collision = 0
            obj.__init__(self, q, x, y)
        self.arrange_resources_symmetrically(self.x, self.y)

    @property
    def nb_meadows(self):
        return len(
            [
                o
                for o in self.objects
                if o.is_a_building_land
                and not getattr(o, "is_an_exit", False)
                or o.building_land
                and not getattr(o, "qty", 0)
            ]
        )

    def update_terrain(self):
        if getattr(self, "fixed_terrain", False):
            return
        self.type_name = resolve_square_type_name(self)
        if _terrain_blocks_path_cached(self.type_name):
            for s in self.strict_neighbors:
                if _terrain_blocks_path_cached(s.type_name):
                    self.ensure_blocked_path(s)
                else:
                    self.ensure_free_path(s)
        else:
            for s in self.strict_neighbors:
                self.ensure_free_path(s)

    # 区域图/HPA*：若存在区域图，则先在区域层寻路以确定下一个区域
    # 返回 (最佳出口, 估计距离)；若 places=True 或无可用区域路由则返回 None
    def _region_path_to(self, dest, plane, player, places=False, avoid=False):
        if places:
            return None
        try:
            rg_all = getattr(self.world, 'region_graph', None)
            if not rg_all:
                return None
            rg = rg_all.get('ground' if plane == 'ground' else plane, {})
            start_region = getattr(self, 'region', None)
            dest_region = getattr(dest, 'region', None)
            if start_region is None or dest_region is None or start_region is dest_region:
                return None

            # 区域层A*（g=边数或门户距离，h=区域中心曼哈顿距离）
            from heapq import heappush, heappop

            def h(r):
                try:
                    dx = (getattr(r, 'center_x', self.x) - getattr(dest_region, 'center_x', dest.x))
                    dy = (getattr(r, 'center_y', self.y) - getattr(dest_region, 'center_y', dest.y))
                    return abs(dx) + abs(dy)
                except Exception:
                    return 0

            openq = []
            # The heap tie-breaker must be **stable across processes**.
            # ``id(region)`` is the object's memory address, which ASLR
            # randomises: two runs of the same seed then explored different
            # (but equally short) paths, every unit moved a tick earlier or
            # later, and the whole battle played out differently -- the same
            # seed could end 600 s apart.  The region centre is a stable
            # coordinate, so it is used instead.
            def _region_key(r):
                try:
                    return (
                        int(getattr(r, 'center_x', 0)),
                        int(getattr(r, 'center_y', 0)),
                    )
                except Exception:
                    return (0, 0)

            heappush(openq, (h(start_region), 0, _region_key(start_region),
                             start_region, None))
            came = {}
            cost = {start_region: 0}
            visited_ids = set()

            # 读取门户映射用于边权估计
            portals_all = getattr(self.world, 'region_portals', {})
            portals = portals_all.get('ground' if plane == 'ground' else plane, {})

            # 避敌函数：用玩家的危险评估函数作为过滤（如果请求avoid=True）
            is_dangerous = None
            if avoid and player is not None and hasattr(player, 'is_very_dangerous'):
                is_dangerous = player.is_very_dangerous

            while openq:
                _, g, rid, cur, prev = heappop(openq)
                if rid in visited_ids:
                    continue
                visited_ids.add(rid)
                came[cur] = prev
                if cur is dest_region:
                    break

                neighbors = rg.get(cur, []) or []
                for nb in neighbors:
                    # 边过滤：若门户当前因森林或敌方墙等导致不可通行，则跳过
                    e = portals.get((cur, nb))
                    if e is None:
                        continue
                    try:
                        # 区域层检查使用忽略敌方墙（和局部一致），但保留森林阻挡
                        if e.is_blocked(player, ignore_enemy_walls=True, ignore_forests=False):
                            continue
                        # 避敌：若出口另一侧方格被标记为危险则尽量避开
                        if is_dangerous is not None:
                            try:
                                if is_dangerous(e.other_side.place):
                                    continue
                            except Exception:
                                pass
                    except Exception:
                        continue

                    # 使用门户两端的欧氏近似距离作边权（更贴近真实路径长度）
                    try:
                        edge_w = int_distance(e.x, e.y, e.other_side.x, e.other_side.y)
                    except Exception:
                        edge_w = 1
                    ng = g + max(1, edge_w)
                    if nb not in cost or ng < cost[nb]:
                        cost[nb] = ng
                        heappush(openq, (ng + h(nb), ng, _region_key(nb), nb, cur))

            if dest_region not in came:
                return None
            # 重建区域路径并取下一区域
            r = dest_region
            path_regions = []
            while r is not None:
                path_regions.append(r)
                r = came.get(r)
            path_regions.reverse()
            if len(path_regions) < 2:
                return None
            next_region = path_regions[1]

            # 找到通往下一区域的、当前不被阻挡的最佳出口
            best_exit = None
            best_d = None
            for e in self.exits:
                try:
                    # 保持与局部A*一致：忽略敌方墙阻挡，但保留森林阻挡
                    if e.is_blocked(player, ignore_enemy_walls=True, ignore_forests=False):
                        continue
                    other_place = e.other_side.place
                    if getattr(other_place, 'region', None) is next_region:
                        d = int_distance(self.x, self.y, other_place.x, other_place.y)
                        if best_d is None or d < best_d:
                            best_d = d
                            best_exit = e
                except Exception:
                    continue
            if best_exit is None:
                return None
            approx = int_distance(self.x, self.y, dest.x, dest.y)
            return best_exit, approx
        except Exception:
            return None


class Inside(_Space):
    container = None
    neighbors = []
    is_ground = True
    place = None
    id = None

    def __init__(self, container):
        super().__init__()
        self.container = container
        # 标记：该 place 为内部区域
        self.is_inside_place = True

    @property
    def title(self):
        return style.get(self.container.type_name, "title")

    @property
    def high_ground(self):
        if self.container.airground_type == "air":
            return True
        return self.container.place.high_ground

    @property
    def height(self):
        return self.container.height

    @property
    def world(self):
        return self.container.world

    @property
    def outside(self):
        return self.container.place

    @property
    def type_name(self):
        outside = self.outside
        if outside is None:
            return ""
        return getattr(outside, "type_name", "")

    def type_name_at(self, x, y):
        outside = self.outside
        if outside is None:
            return ""
        if hasattr(outside, "type_name_at"):
            return outside.type_name_at(x, y)
        return getattr(outside, "type_name", "")

    @property
    def terrain_cover(self):
        outside = self.outside
        if outside is None:
            return (0, 0)
        return getattr(outside, "terrain_cover", (0, 0))

    def terrain_cover_at(self, x, y):
        outside = self.outside
        if outside is None:
            return (0, 0)
        if hasattr(outside, "terrain_cover_at"):
            return outside.terrain_cover_at(x, y)
        return getattr(outside, "terrain_cover", (0, 0))

    def high_ground_at(self, x, y):
        outside = self.outside
        if outside is None:
            return self.high_ground
        if hasattr(outside, "high_ground_at"):
            return outside.high_ground_at(x, y)
        return getattr(outside, "high_ground", False)

    def have_enough_space(self, new_object):
        capacity = self.container.transport_capacity
        for o in self.objects:
            capacity -= o.transport_volume
        return capacity >= new_object.transport_volume

    def find_free_space_for(self, o, x, y):
        return x, y

    def add(self, o):
        return

    def remove(self, o):
        return

    def update(self):
        for o in self.objects:
            o.x = self.container.x
            o.y = self.container.y
            o.update()


def format_zoom_target_id(place_id, x, y, precision=3):
    base = "zoom-{}-{}-{}".format(place_id, int(x), int(y))
    if precision != 3:
        return "{}-p{}".format(base, int(precision))
    return base


def parse_zoom_target_id(zoom_id):
    """Parse zoom target id → (place_id, x, y, precision)."""
    if not isinstance(zoom_id, str) or not zoom_id.startswith("zoom"):
        return None
    parts = zoom_id.split("-")
    if len(parts) < 4 or parts[0] != "zoom":
        return None
    precision = 3
    if len(parts) >= 5 and parts[4].startswith("p"):
        precision = int(parts[4][1:])
    return parts[1], int(parts[2]), int(parts[3]), precision


def zoom_cell_contains(place, precision, center_x, center_y, x, y):
    """Same zoom sub-cell as center at client F8 precision.

    The queried point MUST be inside ``place``: the sub-cell index is
    clamped to the grid, so a point from a neighbouring (or distant)
    square would otherwise be folded onto the edge cell and wrongly
    reported as "inside the same zoom cell".  That bug made a unit
    which was still several squares away believe it had reached its
    formation slot: its ``go`` order completed and it stopped for good
    (e.g. 3 archers stuck in d2 while the rest of the army marched to
    a1).
    """
    if place is None or precision <= 0:
        return False
    xmin = place.xmin
    ymin = place.ymin
    xmax = place.xmax
    ymax = place.ymax
    # The point must lie within the square's own bounds.
    if not (xmin <= x < xmax and ymin <= y < ymax):
        return False
    # The reference centre must lie within the square as well.
    if not (xmin <= center_x < xmax and ymin <= center_y < ymax):
        return False
    sub_w = (xmax - xmin) / precision
    sub_h = (ymax - ymin) / precision
    if sub_w <= 0 or sub_h <= 0:
        return int(center_x) == int(x) and int(center_y) == int(y)

    def _cell(px, py):
        ix = int((px - xmin) // sub_w)
        iy = int((py - ymin) // sub_h)
        ix = min(max(ix, 0), precision - 1)
        iy = min(max(iy, 0), precision - 1)
        return ix, iy

    return _cell(center_x, center_y) == _cell(x, y)


class ZoomTarget:

    collision = 0
    radius = 0
    # Round 4: 与 Entity 对齐, 让 is_an_enemy / o.player 等热路径直接 LOAD_ATTR
    player = None

    def __init__(self, place, x, y, id=None, precision=3):
        self.place = place
        self.x = x
        self.y = y
        self.id = id
        self.precision = precision
        self.title = self.place.title  # TODO: full zoom title

    def title_msg(self):
        """TTS：方格名 + 缩放子格坐标（与 F8 缩放模式一致，1 基）。"""
        from .lib.subcell_terrain import subcell_index

        precision = getattr(self, "precision", 3) or 3
        cx, cy = subcell_index(self.place, self.x, self.y, precision)
        return (
            (getattr(self.place, "title", []) or [])
            + mp.COMMA
            + nb2msg(cx + 1)
            + mp.DOT
            + nb2msg(cy + 1)
        )

    def __eq__(self, other):
        if isinstance(other, ZoomTarget):
            return self.x, self.y == other.x, other.y

    def __ne__(self, other):
        return not self.__eq__(other)

    @property
    def building_land(self):
        for o in self.place.objects:
            if o.is_a_building_land and self.contains(o.x, o.y):
                return o

    @property
    def exit(self):
        for o in self.place.exits:
            if not o.is_blocked() and self.contains(o.x, o.y):
                return o

    @property
    def any_land(self):
        for o in self.place.objects:
            if getattr(o, "is_buildable_anywhere", False) and self.contains(o.x, o.y):
                return
        return self

    def contains(self, x, y):
        precision = getattr(self, "precision", 3) or 3
        if zoom_cell_contains(self.place, precision, self.x, self.y, x, y):
            return True
        # Legacy 3×3 fallback for old zoom ids without precision suffix.
        # Same square-bounds guard as zoom_cell_contains(): a point from
        # another square must never be folded onto an edge subsquare.
        place = self.place
        if place is not None and not (
            place.xmin <= x < place.xmax and place.ymin <= y < place.ymax
        ):
            return False
        subsquare = place.world.get_subsquare_id_from_xy
        return subsquare(self.x, self.y) == subsquare(x, y)


class QuadTree:
    """四叉树实现,用于空间划分和快速区域查询"""
    
    def __init__(self, boundary, max_objects=4, max_depth=6):
        self.boundary = boundary  # (xmin, ymin, xmax, ymax)
        self.max_objects = max_objects
        self.max_depth = max_depth
        self.objects = []
        self.divided = False
        self.nw = None
        self.ne = None
        self.sw = None
        self.se = None
        self.depth = 0
        
    def subdivide(self):
        """将节点分为四个子节点"""
        xmin, ymin, xmax, ymax = self.boundary
        xmid = (xmin + xmax) // 2
        ymid = (ymin + ymax) // 2
        
        # 创建四个子节点
        self.nw = QuadTree((xmin, ymid, xmid, ymax), self.max_objects, self.max_depth)
        self.ne = QuadTree((xmid, ymid, xmax, ymax), self.max_objects, self.max_depth)
        self.sw = QuadTree((xmin, ymin, xmid, ymid), self.max_objects, self.max_depth)
        self.se = QuadTree((xmid, ymin, xmax, ymid), self.max_objects, self.max_depth)
        
        # 设置子节点深度
        for child in (self.nw, self.ne, self.sw, self.se):
            child.depth = self.depth + 1
            
        self.divided = True
        
    def insert(self, obj):
        """插入对象到四叉树"""
        # 如果对象不在边界内,返回False
        if not self._in_boundary(obj):
            return False
            
        # 如果没有达到对象数量限制且未划分
        if len(self.objects) < self.max_objects and not self.divided:
            self.objects.append(obj)
            return True
            
        # 如果需要划分且未达到最大深度
        if not self.divided and self.depth < self.max_depth:
            self.subdivide()
            
            # 重新分配现有对象
            objects = self.objects
            self.objects = []
            for existing_obj in objects:
                self._insert_to_children(existing_obj)
                
        # 尝试插入到子节点
        if self.divided:
            return self._insert_to_children(obj)
            
        # 如果已达到最大深度,添加到当前节点
        self.objects.append(obj)
        return True
        
    def _insert_to_children(self, obj):
        """将对象插入到合适的子节点"""
        if self.nw.insert(obj): return True
        if self.ne.insert(obj): return True
        if self.sw.insert(obj): return True
        if self.se.insert(obj): return True
        return False
        
    def _in_boundary(self, obj):
        """检查对象是否在边界内"""
        xmin, ymin, xmax, ymax = self.boundary
        return (xmin <= obj.x < xmax and 
                ymin <= obj.y < ymax)
                
    def query_range(self, range_boundary):
        """查询指定范围内的所有对象"""
        found_objects = []
        
        # 如果查询范围与当前节点边界不相交,返回空列表
        if not self._intersects_boundary(range_boundary):
            return found_objects
            
        # 添加当前节点中的对象(如果在查询范围内)
        for obj in self.objects:
            if self._object_in_range(obj, range_boundary):
                found_objects.append(obj)
                
        # 如果已划分,递归查询子节点
        if self.divided:
            found_objects.extend(self.nw.query_range(range_boundary))
            found_objects.extend(self.ne.query_range(range_boundary))
            found_objects.extend(self.sw.query_range(range_boundary))
            found_objects.extend(self.se.query_range(range_boundary))
            
        return found_objects
        
    def _intersects_boundary(self, range_boundary):
        """检查两个边界是否相交"""
        xmin1, ymin1, xmax1, ymax1 = self.boundary
        xmin2, ymin2, xmax2, ymax2 = range_boundary
        return not (xmax1 < xmin2 or xmax2 < xmin1 or
                   ymax1 < ymin2 or ymax2 < ymin1)
                   
    def _object_in_range(self, obj, range_boundary):
        """检查对象是否在指定范围内"""
        xmin, ymin, xmax, ymax = range_boundary
        return (xmin <= obj.x < xmax and 
                ymin <= obj.y < ymax)
