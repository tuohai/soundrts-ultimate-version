"""Configurable build rules: power fields, creep marks, build modes, addons."""

from .definitions import rules
from .lib.log import warning
from .lib.nofloat import PRECISION
from .worldupgrade.effect_bonus_parse import split_effect_bonus_args


def _type_name(obj):
    if isinstance(obj, str):
        return obj
    return getattr(obj, "type_name", None) or getattr(obj, "__name__", None)


def _unit_class(type_name):
    if type_name is None:
        return None
    if not isinstance(type_name, str):
        return type_name
    try:
        return rules.unit_class(type_name)
    except (KeyError, AttributeError, TypeError):
        return None


def resolve_trainable_unit_type(player, type_name):
    """AoE2-style: produce the highest unlocked form in a ``can_upgrade_to`` line.

    Only ``line_upgrade`` / ``no_auto_upgrade`` forms replace the train slot
    (after that form is in ``player.upgrades``). Plain morph targets such as
    archer→darkarcher stay on the unit's upgrade menu and do not rewrite
    barracks ``can_train``.
    """
    if not type_name:
        return type_name
    current = type_name
    seen = set()
    upgrades = getattr(player, "upgrades", ()) or () if player is not None else ()
    while current and current not in seen:
        seen.add(current)
        cls = _unit_class(current)
        if cls is None:
            break
        nexts = getattr(cls, "can_upgrade_to", ()) or ()
        if not nexts:
            break
        if not isinstance(nexts, (list, tuple)):
            nexts = [nexts]
        advanced = None
        for nxt in nexts:
            if not nxt:
                continue
            ncls = _unit_class(nxt)
            if ncls is None:
                continue
            needs_research = int(getattr(ncls, "line_upgrade", 0) or 0) or int(
                getattr(ncls, "no_auto_upgrade", 0) or 0
            )
            if not needs_research:
                continue
            if nxt not in upgrades:
                continue
            if player is None:
                break
            reqs = getattr(ncls, "requirements", ()) or ()
            try:
                if not player.has_all(reqs):
                    continue
            except Exception:
                continue
            advanced = nxt
            break
        if advanced is None:
            break
        current = advanced
    return current


def _upgrade_parent_type_name(type_name):
    """Parent that lists *type_name* in ``can_upgrade_to`` (line production root walk)."""
    cls = _unit_class(type_name)
    if cls is None:
        return None
    for parent in getattr(cls, "is_a", ()) or ():
        pcls = _unit_class(parent)
        if pcls is None:
            continue
        ups = getattr(pcls, "can_upgrade_to", ()) or ()
        if not isinstance(ups, (list, tuple)):
            ups = [ups]
        if type_name in ups:
            return parent
    return None


def line_train_root_type_name(type_name):
    """Base unit of a morph line (militia for champion, etc.)."""
    current = type_name
    seen = set()
    while current and current not in seen:
        seen.add(current)
        parent = _upgrade_parent_type_name(current)
        if parent is None:
            break
        current = parent
    return current


def unit_train_cost(unit_cls_or_name):
    """Resource cost to *train* a unit (not morph/research upgrade cost).

    Prefer explicit ``train_cost``; else walk the upgrade line to the root and
    use that unit's ``cost`` (AoE2: all sword-line tiers train at militia price).
    """
    name = _type_name(unit_cls_or_name)
    cls = _unit_class(name) if isinstance(unit_cls_or_name, str) else unit_cls_or_name
    if cls is None and name:
        cls = _unit_class(name)
    if cls is None:
        return (0,)
    explicit = getattr(cls, "train_cost", None)
    if explicit is not None and explicit != 0 and explicit != ():
        if isinstance(explicit, (list, tuple)):
            if any(explicit):
                return tuple(explicit)
        else:
            return explicit
    root_name = line_train_root_type_name(name or _type_name(cls))
    root = _unit_class(root_name) if root_name else cls
    cost = getattr(root, "cost", None)
    if cost is None:
        cost = getattr(cls, "cost", (0,))
    return tuple(cost) if isinstance(cost, (list, tuple)) else cost


def unit_train_time(unit_cls_or_name):
    """Train duration; same root-walk rule as :func:`unit_train_cost`."""
    name = _type_name(unit_cls_or_name)
    cls = _unit_class(name) if isinstance(unit_cls_or_name, str) else unit_cls_or_name
    if cls is None and name:
        cls = _unit_class(name)
    if cls is None:
        return 0
    explicit = getattr(cls, "train_time", None)
    if explicit:
        # A declared ``train_time`` overrides the line-root duration.
        # 0 means "not declared" (the class default), so it falls through to
        # the line-root walk below.
        try:
            return int(explicit)
        except (TypeError, ValueError):
            pass
    root_name = line_train_root_type_name(name or _type_name(cls))
    root = _unit_class(root_name) if root_name else cls
    return getattr(root, "time_cost", getattr(cls, "time_cost", 0)) or 0


def _faction_train_equivalent(player, type_name):
    """Map a train slot through the player's race table (e.g. peasant → chinese_villager)."""
    if not type_name or player is None:
        return type_name
    equiv = getattr(player, "equivalent", None)
    if not callable(equiv):
        return type_name
    try:
        mapped = equiv(type_name)
    except Exception:
        return type_name
    return mapped or type_name


def _faction_build_equivalent(player, type_name):
    """Raw race-table shell for buildings (ignore AI producibility fallbacks).

    ``Player.equivalent`` may keep semantic names (``barracks``) so AI ``get``
    matches villager ``can_build``. Build placement still needs the civ shell
    (``portuguese_barracks``) from ``rules.get(faction, name)``.
    """
    if not type_name or player is None:
        return type_name
    faction = getattr(player, "faction", None)
    if not faction:
        return type_name
    try:
        mapped = rules.get(faction, type_name)
    except Exception:
        return type_name
    if mapped:
        return mapped[0] or type_name
    return type_name


def _resolve_can_train_list(player, can_train):
    """Map each train slot to the highest unlocked line form (and race equivalent)."""
    if isinstance(can_train, dict):
        out = {}
        for name, count in can_train.items():
            resolved = resolve_trainable_unit_type(player, name)
            resolved = _faction_train_equivalent(player, resolved)
            try:
                count = max(1, int(count))
            except (TypeError, ValueError):
                count = 1
            out[resolved] = max(out.get(resolved, 1), count)
        return out
    out = []
    seen = set()
    for name in can_train or ():
        resolved = resolve_trainable_unit_type(player, name)
        resolved = _faction_train_equivalent(player, resolved)
        if resolved in seen:
            continue
        seen.add(resolved)
        out.append(resolved)
    return tuple(out)


def _resolve_build_menu_list(player, can_build):
    """Build menu: line-upgrade only — keep semantic rules names (farm, aoe_castle).

    Race shells (``teuton_farm`` / ``chinese_castle``) are applied later when the
    build order is issued via ``resolve_buildable_type``.
    """
    out = []
    seen = set()
    for name in can_build or ():
        resolved = resolve_trainable_unit_type(player, name)
        if resolved in seen:
            continue
        seen.add(resolved)
        out.append(resolved)
    return tuple(out)


def resolve_buildable_type(player, type_name):
    """Semantic build name → highest line form → race shell (no civ hardcoding)."""
    if not type_name:
        return type_name
    resolved = resolve_trainable_unit_type(player, type_name)
    return _faction_build_equivalent(player, resolved)


def menu_allows_build(unit, type_name):
    """True if *type_name* is on the build menu or is a race shell of a menu entry."""
    if unit is None or not type_name:
        return False
    menu = effective_can_build(unit) or ()
    if not menu:
        # Stubs / tests may put a plain list on the instance (no rules class).
        inst = getattr(unit, "__dict__", None) or {}
        raw = inst.get("can_build")
        if raw:
            menu = tuple(raw.keys()) if isinstance(raw, dict) else tuple(raw)
    if type_name in menu:
        return True
    player = getattr(unit, "player", None)
    if player is None or not callable(getattr(player, "equivalent", None)):
        return False
    try:
        if player.equivalent(type_name) in menu:
            return True
    except Exception:
        pass
    for semantic in menu:
        try:
            if player.equivalent(semantic) == type_name:
                return True
        except Exception:
            continue
    return False


def resolved_train_type_class(player, type_or_name):
    """Unit class to spawn after line upgrades (AoE2 DE queue remap).

    ``player`` may be None (no upgrades). Returns the original class when the
    type is already the highest unlocked form or cannot be resolved.
    """
    if type_or_name is None:
        return None
    if isinstance(type_or_name, str):
        name = type_or_name
        cls = _unit_class(name)
    else:
        cls = type_or_name
        name = getattr(cls, "type_name", None) or getattr(cls, "__name__", None)
    if not name:
        return cls
    resolved = resolve_trainable_unit_type(player, name)
    if not resolved or resolved == name:
        return cls
    new_cls = _unit_class(resolved)
    return new_cls if new_cls is not None else cls


def remap_queued_train_orders_for_line_upgrade(player, target_type_name):
    """Rewrite in-progress / queued ``train`` orders on the same line.

    AoE2 DE: researching Onager turns queued Mangonels into Onagers. Cost and
    remaining time stay as paid at queue time (line-root price).
    """
    if player is None or not target_type_name:
        return
    target_root = line_train_root_type_name(str(target_type_name))
    for unit in list(getattr(player, "units", ()) or ()):
        for order in list(getattr(unit, "orders", ()) or ()):
            if getattr(order, "keyword", None) != "train":
                continue
            if getattr(order, "is_complete", False) or getattr(
                order, "is_impossible", False
            ):
                continue
            otype = getattr(order, "type", None)
            if otype is None:
                continue
            name = getattr(otype, "type_name", None) or getattr(otype, "__name__", None)
            if not name:
                continue
            if line_train_root_type_name(name) != target_root:
                continue
            new_cls = resolved_train_type_class(player, otype)
            if new_cls is None:
                continue
            new_name = getattr(new_cls, "type_name", None) or getattr(
                new_cls, "__name__", None
            )
            if new_name and new_name != name:
                order.type = new_cls


def apply_unit_line_upgrade(player, target_type_name):
    """Unlock a line form, morph field units, and remap queued trains.

    Generic (no hardcoded unit names): any type can be unlocked this way.
    Typically triggered by researching a unit marked ``line_upgrade 1``, or by
    ``effect unit_line_upgrade <type>``.
    """
    if player is None or not target_type_name:
        return
    target_name = str(target_type_name)
    if not hasattr(player, "upgrades") or player.upgrades is None:
        player.upgrades = []
    if target_name not in player.upgrades:
        player.upgrades.append(target_name)

    target_cls = _unit_class(target_name)
    if target_cls is None:
        return

    from .worldphase import Phase

    for unit in list(getattr(player, "units", ()) or ()):
        if getattr(unit, "type_name", None) == target_name:
            continue
        ups = getattr(unit, "can_upgrade_to", ()) or ()
        if not isinstance(ups, (list, tuple)):
            ups = [ups]
        if target_name not in ups:
            continue
        try:
            Phase._instant_morph(unit, target_cls)
        except Exception as e:
            warning(
                "unit_line_upgrade morph %s -> %s failed: %s",
                getattr(unit, "type_name", unit),
                target_name,
                e,
            )

    remap_queued_train_orders_for_line_upgrade(player, target_name)


def is_unfinished_building(unit):
    """True for a construction placeholder that is not yet a completed building."""
    return getattr(unit, "type_name", None) == "buildingsite"


def effective_can_build(unit):
    """Villager build menu: semantic rules names + highest unlocked line form.

    Race shells are *not* applied here (AoE2-style menu shows farm / aoe_castle).
    ``BuildOrder`` calls ``resolve_buildable_type`` when placing the building.
    """
    if unit is None or is_unfinished_building(unit):
        return ()
    cls = _unit_type(unit)
    raw = _raw_class_attr(cls, "_rules_can_build", None)
    if raw is None or raw == ():
        raw = _raw_class_attr(cls, "can_build", ()) or ()
    names = list(_resolve_build_menu_list(getattr(unit, "player", None), raw) or ())
    player = getattr(unit, "player", None)
    upgrades = getattr(player, "upgrades", ()) or () if player is not None else ()
    out = []
    for name in names:
        bcls = _unit_class(name)
        if bcls is not None and int(getattr(bcls, "line_upgrade", 0) or 0):
            if name not in upgrades:
                continue
        out.append(name)
    return tuple(out)


def _expanded_type_names(type_name):
    names = {type_name}
    stack = [type_name]
    while stack:
        current = stack.pop()
        cls = _unit_class(current)
        if cls is None:
            continue
        for parent in getattr(cls, "is_a", ()) or ():
            if parent not in names:
                names.add(parent)
                stack.append(parent)
    return names


def type_matches(unit_or_class, allowed_types):
    """Return True if unit type matches any name in allowed_types (is_a chain)."""
    if not allowed_types:
        return False
    if isinstance(allowed_types, str):
        allowed_types = (allowed_types,)
    type_name = _type_name(unit_or_class)
    if type_name is None:
        return False
    expanded = _expanded_type_names(type_name)
    if getattr(unit_or_class, "expanded_is_a", None):
        expanded.update(unit_or_class.expanded_is_a)
    return bool(expanded.intersection(allowed_types))


def provides_build_field_type(unit_or_class):
    value = getattr(unit_or_class, "provides_build_field", "") or ""
    if not value or value == "0":
        return None
    return value


def requires_build_field_type(unit_or_class):
    value = getattr(unit_or_class, "requires_build_field", "") or ""
    if not value or value == "0":
        return None
    return value


def build_field_persists(unit_or_class):
    return bool(getattr(unit_or_class, "build_field_persists", 0))


def build_field_spreads(unit_or_class):
    return bool(getattr(unit_or_class, "build_field_spreads", 0))


def build_field_spread_squares(unit_or_class):
    """菌毯每秒蔓延格数；未写时启用蔓延的单位默认为 1。"""
    rate = getattr(unit_or_class, "build_field_spread_squares", 0) or 0
    if rate <= 0:
        return 1 if build_field_spreads(unit_or_class) else 0
    if rate >= PRECISION:
        return int(rate // PRECISION)
    return int(rate)


def requires_build_field_on_square(building_type):
    return bool(getattr(building_type, "requires_build_field_on_square", 0))


def requires_deposit_type(unit_or_class):
    """Return deposit type_name required to build on (e.g. geyser), or None."""
    value = getattr(unit_or_class, "requires_deposit", "") or ""
    if not value or value == "0":
        return None
    return value


def deposit_on_square(square, deposit_type):
    """First deposit of deposit_type on square, or None."""
    if square is None or not deposit_type:
        return None

    for obj in getattr(square, "objects", ()):
        if (
            getattr(obj, "type_name", None) == deposit_type
            and getattr(obj, "place", None) is not None
            and rules.get(obj.type_name, "class") == ["deposit"]
        ):
            return obj
    return None


def deposit_build_target_ok(player, deposit, building_type):
    """True if deposit is a valid build site for building_type."""
    required = requires_deposit_type(building_type)
    if not required:
        return False
    if getattr(deposit, "type_name", None) != required:
        return False
    if getattr(deposit, "place", None) is None:
        return False
    return build_field_ok(
        player,
        deposit.place,
        deposit.x,
        deposit.y,
        building_type,
    )


def loses_power_without_field(unit_or_class):
    return bool(getattr(unit_or_class, "loses_power_without_field", 0))


def build_field_radius_squares(unit_or_class):
    """供能半径，单位为地图格子数（与 rules 中 build_field_radius 6 一致）。"""
    radius = getattr(unit_or_class, "build_field_radius", 0) or 0
    if radius <= 0:
        return 0
    if radius >= PRECISION:
        return int(radius // PRECISION)
    return int(radius)


def build_field_radius_meters(unit_or_class):
    """供能半径（米），内部为与 rdg_range 相同的精度单位；0 表示不用米制。"""
    radius = getattr(unit_or_class, "build_field_radius_m", 0) or 0
    return int(radius)


def uses_meter_build_field(unit_or_class):
    return build_field_radius_meters(unit_or_class) > 0


def _build_field_target_xy(square, x=None, y=None):
    if x is not None and y is not None:
        return x, y
    return getattr(square, "x", 0), getattr(square, "y", 0)


def _point_in_meter_build_field(provider, tx, ty):
    radius = build_field_radius_meters(provider)
    if radius <= 0 or provider.place is None:
        return False
    from .lib.nofloat import square_of_distance

    return square_of_distance(provider.x, provider.y, tx, ty) <= radius * radius


def _squares_in_meter_build_field_range(unit):
    """米制供能/菌毯：标记中心落在半径内的连通格子。"""
    if not uses_meter_build_field(unit) or unit.place is None:
        return set()
    result = set()
    queue = [unit.place]
    seen = set()
    while queue:
        sq = queue.pop(0)
        if sq in seen:
            continue
        seen.add(sq)
        tx = getattr(sq, "x", getattr(unit, "x", 0))
        ty = getattr(sq, "y", getattr(unit, "y", 0))
        if not _point_in_meter_build_field(unit, tx, ty):
            continue
        result.add(sq)
        for neighbor in getattr(sq, "neighbors", ()):
            if neighbor not in seen:
                queue.append(neighbor)
    return result


def _squares_in_build_field_range(start_place, radius_squares):
    """从 start_place 出发，BFS 扩展 radius_squares 格（与视野 BFS 语义一致）。"""
    if start_place is None or radius_squares <= 0:
        return set()
    squares = {start_place}
    if radius_squares <= 1:
        return squares
    visited = {start_place}
    queue = [(start_place, 0)]
    qi = 0
    while qi < len(queue):
        current_place, distance = queue[qi]
        qi += 1
        if distance >= radius_squares:
            continue
        for neighbor in current_place.neighbors:
            if neighbor not in visited:
                visited.add(neighbor)
                squares.add(neighbor)
                queue.append((neighbor, distance + 1))
    return squares


def _square_for_build_target(world, place, x, y):
    if place is not None and hasattr(place, "neighbors"):
        return place
    if world is not None:
        return world.get_place_from_xy(x, y)
    return None


def _field_mark_key(player, field_type):
    return (player.id, field_type)


def _marked_squares(world, player, field_type):
    marks = getattr(world, "_build_field_marked_squares", None)
    if not marks:
        return set()
    return marks.get(_field_mark_key(player, field_type), set())


def mark_build_field_squares(world, player, field_type, squares):
    if world is None or player is None or not field_type or not squares:
        return
    if not hasattr(world, "_build_field_marked_squares"):
        init_world_build_rules(world)
    key = _field_mark_key(player, field_type)
    world._build_field_marked_squares.setdefault(key, set()).update(squares)


def paint_build_field_from_unit(unit):
    """将提供者当前供能范围内的格子写入持久地表标记（菌毯等）。"""
    field_type = provides_build_field_type(unit)
    if not field_type or unit.place is None:
        return
    radius = build_field_radius_squares(unit)
    squares = (
        _squares_in_build_field_range(unit.place, radius)
        if radius > 0
        else _squares_in_meter_build_field_range(unit)
    )
    if not squares:
        return
    mark_build_field_squares(unit.world, unit.player, field_type, squares)


def init_world_build_rules(world):
    world._build_field_provider_ids = set()
    world._build_field_marked_squares = {}


def _can_provide_build_field_now(unit):
    if not provides_build_field_type(unit):
        return False
    if (
        build_field_radius_squares(unit) <= 0
        and build_field_radius_meters(unit) <= 0
    ):
        return False
    if loses_power_without_field(unit) and not building_is_powered(unit):
        return False
    return True


def register_build_field_provider(unit):
    if not _can_provide_build_field_now(unit):
        return
    world = unit.world
    if not hasattr(world, "_build_field_provider_ids"):
        init_world_build_rules(world)
    world._build_field_provider_ids.add(unit.id)
    if build_field_persists(unit) or build_field_spreads(unit):
        paint_build_field_from_unit(unit)


def unregister_build_field_provider(unit):
    world = getattr(unit, "world", None)
    if world is None:
        return
    providers = getattr(world, "_build_field_provider_ids", None)
    if providers is not None:
        providers.discard(unit.id)


def has_live_build_field_on_square(
    world, square, player, field_type, exclude_unit_id=None, x=None, y=None
):
    """神族灵能场：仅活着的提供者按半径实时供能。"""
    if not field_type or player is None or square is None:
        return False
    providers = getattr(world, "_build_field_provider_ids", None)
    if not providers:
        return False
    tx, ty = _build_field_target_xy(square, x, y)
    radius_cache = {}
    meter_cache = {}
    for uid in list(providers):
        if exclude_unit_id is not None and uid == exclude_unit_id:
            continue
        unit = world.objects.get(uid)
        if unit is None or unit.player is not player:
            continue
        if unit.place is None:
            continue
        if not _can_provide_build_field_now(unit):
            continue
        ft = provides_build_field_type(unit)
        if ft != field_type:
            continue
        type_name = _type_name(unit)
        if type_name not in meter_cache:
            meter_cache[type_name] = build_field_radius_meters(unit)
        if meter_cache.get(type_name, 0) and _point_in_meter_build_field(unit, tx, ty):
            return True
        if uses_meter_build_field(unit):
            continue
        if type_name not in radius_cache:
            radius_cache[type_name] = build_field_radius_squares(unit)
        radius = radius_cache.get(type_name, 0)
        if radius and square in _squares_in_build_field_range(unit.place, radius):
            return True
    return False


def has_marked_build_field_on_square(world, square, player, field_type):
    """虫族菌毯：格子上是否有持久地表标记。"""
    if not field_type or player is None or square is None:
        return False
    return square in _marked_squares(world, player, field_type)


def has_build_field_at(world, x, y, player, field_type):
    square = world.get_place_from_xy(x, y) if world is not None else None
    return has_build_field_on_square(world, square, player, field_type)


def has_build_field_on_square(world, square, player, field_type):
    return has_live_build_field_on_square(
        world, square, player, field_type
    ) or has_marked_build_field_on_square(world, square, player, field_type)


def build_field_types_on_square(world, square, player):
    """Return sorted field type names active on square for player (live + marks)."""
    if world is None or square is None or player is None:
        return []
    types = set()
    marks = getattr(world, "_build_field_marked_squares", None)
    if marks:
        pid = player.id
        for (mark_pid, field_type), squares in marks.items():
            if mark_pid == pid and square in squares:
                types.add(field_type)
    providers = getattr(world, "_build_field_provider_ids", None)
    if providers:
        for uid in list(providers):
            unit = world.objects.get(uid)
            if unit is None or unit.player is not player or unit.place is None:
                continue
            if not _can_provide_build_field_now(unit):
                continue
            field_type = provides_build_field_type(unit)
            if not field_type:
                continue
            if uses_meter_build_field(unit):
                if _point_in_meter_build_field(
                    unit, getattr(square, "x", 0), getattr(square, "y", 0)
                ):
                    types.add(field_type)
                continue
            radius = build_field_radius_squares(unit)
            if radius and square in _squares_in_build_field_range(unit.place, radius):
                types.add(field_type)
    return sorted(types)


def _rules_subject_for_build_field(unit):
    """BuildingSite 用目标建筑类型判断供能/建造场需求。"""
    if getattr(unit, "type_name", None) == "buildingsite":
        building_type = getattr(unit, "type", None)
        if building_type is not None:
            return building_type
    return unit


def building_is_powered(unit):
    """神族断电：失去实时灵能场时停工、停供能。"""
    if unit is None or unit.place is None:
        return False
    required = requires_build_field_type(_rules_subject_for_build_field(unit))
    if not required:
        return True
    subject = _rules_subject_for_build_field(unit)
    if not loses_power_without_field(subject):
        return True
    exclude = unit.id if provides_build_field_type(subject) == required else None
    return has_live_build_field_on_square(
        unit.world,
        unit.place,
        unit.player,
        required,
        exclude_unit_id=exclude,
        x=unit.x,
        y=unit.y,
    )


def building_can_operate(unit):
    if not getattr(unit, "is_a_building", False):
        return True
    if is_unfinished_building(unit):
        return False
    if is_flying_building_unit(unit):
        return False
    return building_is_powered(unit)


def construction_can_progress(unit):
    """工地/自动施工：受断电影响时暂停进度。"""
    building_type = getattr(unit, "type", None)
    if building_type is None:
        return True
    if not requires_build_field_type(building_type):
        return True
    if not loses_power_without_field(building_type):
        return True
    return building_is_powered(unit)


def build_field_ok(player, place, x, y, building_type):
    required = requires_build_field_type(building_type)
    if not required:
        return True
    world = getattr(place, "world", None)
    if world is None and place is not None and hasattr(place, "grid"):
        world = place
    if world is None:
        return False
    square = _square_for_build_target(world, place, x, y)
    if square is None:
        return False
    if requires_build_field_on_square(building_type):
        return has_marked_build_field_on_square(world, square, player, required)
    return has_live_build_field_on_square(
        world, square, player, required, x=x, y=y
    )


def tick_build_fields(world):
    """每秒：菌毯蔓延 + 神族建筑断电状态刷新。"""
    if world is None:
        return
    providers = getattr(world, "_build_field_provider_ids", None)
    if providers:
        spread_done = set()
        for uid in list(providers):
            unit = world.objects.get(uid)
            if unit is None or not build_field_spreads(unit):
                continue
            if not _can_provide_build_field_now(unit):
                continue
            field_type = provides_build_field_type(unit)
            if not field_type:
                continue
            key = (unit.player.id, field_type)
            if key in spread_done:
                continue
            spread_done.add(key)
            marks = _marked_squares(world, unit.player, field_type)
            if not marks:
                paint_build_field_from_unit(unit)
                marks = _marked_squares(world, unit.player, field_type)
            layers = build_field_spread_squares(unit)
            for _ in range(layers):
                new_marks = set()
                for sq in list(marks):
                    for neighbor in sq.neighbors:
                        if neighbor not in marks:
                            new_marks.add(neighbor)
                if not new_marks:
                    break
                mark_build_field_squares(world, unit.player, field_type, new_marks)
                marks = _marked_squares(world, unit.player, field_type)

    for player in getattr(world, "players", []):
        for unit in list(getattr(player, "units", [])):
            if not getattr(unit, "is_a_building", False):
                continue
            if not provides_build_field_type(unit):
                continue
            if not loses_power_without_field(unit):
                continue
            was_registered = unit.id in providers
            should_register = _can_provide_build_field_now(unit)
            if should_register and not was_registered:
                register_build_field_provider(unit)
            elif not should_register and was_registered:
                unregister_build_field_provider(unit)


def worker_build_mode(worker):
    return getattr(worker, "build_mode", "assisted") or "assisted"


def building_self_constructs(building_type):
    return bool(getattr(building_type, "self_constructs", 0))


def building_sacrifices_worker(building_type, worker):
    if getattr(building_type, "build_sacrifices_worker", 0):
        return True
    return worker_build_mode(worker) == "sacrifice"


def worker_place_and_leave(worker, building_type):
    if worker_build_mode(worker) == "place_and_leave":
        return True
    if worker_build_mode(worker) == "sacrifice":
        return True
    return building_self_constructs(building_type)


DEFAULT_ADDON_OFFSET_X = 3500
# 飞行中贴近宿主降落插槽才允许对齐降落（go 到科技实验室会飞向插槽）
ADDON_REATTACH_TOLERANCE = 2500
ADDON_LANDING_APPROACH_DIST = ADDON_REATTACH_TOLERANCE + 500
# 降落后重组：宿主必须落在附件对齐坐标（比飞行贴近判定更严）
ADDON_LANDED_SLOT_TOLERANCE = 300


def is_addon_type(building_type):
    return bool(getattr(building_type, "is_addon", 0))


def is_addon_unit(unit):
    return is_addon_type(getattr(unit, "type", unit))


def _unit_type(unit):
    """Rules class for a world unit or client EntityView (unwrap ``.model``)."""
    if unit is None:
        return None
    # Client views forward most attrs via __getattr__, but units often have no
    # ``.type`` field — only ``type(unit)``. Unwrapping ``.model`` first keeps
    # build/train menu checks working on EntityView.
    try:
        model = unit.model
    except AttributeError:
        model = None
    if model is not None and model is not unit:
        return _unit_type(model)
    try:
        typed = unit.__dict__.get("type")
    except AttributeError:
        typed = None
    if typed is not None:
        return typed
    return type(unit)


def is_flying_building_unit(unit):
    """飞行中的人族生产建筑（带 ground_form 的空中形态）。"""
    if unit is None:
        return False
    return bool(getattr(_unit_type(unit), "ground_form", ""))


def is_ground_host_building(unit):
    """可挂附件的地面生产建筑（兵营/工厂/星港等）。"""
    if unit is None or not getattr(unit, "is_a_building", False):
        return False
    if getattr(unit, "airground_type", "ground") == "air":
        return False
    return bool(getattr(_unit_type(unit), "can_have_addon", ()) or ())


def is_flying_building_type(building_type):
    return bool(getattr(building_type, "ground_form", ""))


def is_ground_host_building_type(building_type):
    return bool(getattr(building_type, "can_have_addon", ()) or ())


def addon_side_offset_x(host):
    t = _unit_type(host)
    offset = getattr(host, "addon_offset_x", 0) or getattr(t, "addon_offset_x", 0)
    return _parse_addon_offset(offset)


def addon_side_offset_x_for_type(building_type):
    offset = getattr(building_type, "addon_offset_x", 0) or 0
    return _parse_addon_offset(offset)


def _parse_addon_offset(offset):
    if offset <= 0:
        return DEFAULT_ADDON_OFFSET_X
    if offset >= PRECISION:
        return int(offset)
    return int(offset * PRECISION)


def _ground_type_hosts_addon(ground_type, addon):
    allowed = getattr(_unit_type(addon), "addon_host_types", ()) or ()
    if not allowed:
        return False
    return type_matches(ground_type, allowed)


def find_orphan_addons_on_square(player, place, ground_type):
    """同格、无宿主、与即将落地的地面建筑类型兼容的孤立附件。"""
    if player is None or place is None or ground_type is None:
        return []
    orphans = []
    for unit in list(getattr(player, "units", [])):
        if not is_addon_unit(unit):
            continue
        if getattr(unit, "attached_host", None) is not None:
            continue
        if unit.place is not place:
            continue
        if getattr(unit, "hp", 0) <= 0:
            continue
        if not _ground_type_hosts_addon(ground_type, unit):
            continue
        orphans.append(unit)
    return orphans


def _aligned_host_coords_for_addon(ground_type, addon):
    offset = addon_side_offset_x_for_type(ground_type)
    return addon.x - offset, addon.y


def _coords_within_tolerance(x1, y1, x2, y2, tolerance=ADDON_REATTACH_TOLERANCE):
    return (
        abs(x1 - x2) <= tolerance
        and abs(y1 - y2) <= tolerance
    )


def _manhattan_distance(x1, y1, x2, y2):
    return abs(x1 - x2) + abs(y1 - y2)


def _flying_near_addon_landing(flying_unit, ground_type, addon):
    """飞行建筑已贴近宿主降落插槽时，才按插槽对齐降落（非实验室本体）。"""
    align_x, align_y = _aligned_host_coords_for_addon(ground_type, addon)
    return (
        _manhattan_distance(flying_unit.x, flying_unit.y, align_x, align_y)
        <= ADDON_LANDING_APPROACH_DIST
    )


def has_pending_orphan_addons_for_host(host):
    """同格仍有与宿主兼容、尚未挂接的孤立附件。"""
    if not is_ground_host_building(host):
        return False
    ground_type = _unit_type(host)
    for addon in find_orphan_addons_on_square(host.player, host.place, ground_type):
        if can_host_addon(host, _unit_type(addon)):
            return True
    return False


def go_target_for_flying_building_addon(unit, target):
    """飞行生产建筑 go 到附件时，改飞向宿主降落插槽（贴脸降落）。"""
    if unit is None or target is None:
        return target
    if not is_addon_unit(target) or not is_flying_building_unit(unit):
        return target
    ground_name = getattr(_unit_type(unit), "ground_form", "")
    if not ground_name:
        return target
    ground_cls = _unit_class(ground_name)
    if ground_cls is None and _type_name(_unit_type(unit)) == ground_name:
        ground_cls = _unit_type(unit)
    if ground_cls is None or not is_ground_host_building_type(ground_cls):
        return target
    if not _ground_type_hosts_addon(ground_cls, target):
        return target
    from .worldroom import ZoomTarget

    align_x, align_y = _aligned_host_coords_for_addon(ground_cls, target)
    return ZoomTarget(target.place, align_x, align_y, id=getattr(target, "id", None))


def landing_coords_for_ground_building(place, flying_unit, ground_type):
    """降落坐标：贴近附件插槽时对齐插槽；否则落在当前位置附近草地。

    若飞行单位已贴近脚下最近草地（例如 go 到起飞留下的草地），优先占用该草地，
    不因同格存在孤立附件而被吸附到别的草地（重组需 go 到科技实验室/插槽旁）。
    """
    if place is None or flying_unit is None:
        return None, None, None
    meadow_at_unit = (
        place.find_meadow_near_xy(flying_unit.x, flying_unit.y)
        if hasattr(place, "find_meadow_near_xy")
        else None
    )
    player = getattr(flying_unit, "player", None)
    orphans = (
        find_orphan_addons_on_square(player, place, ground_type) if player else []
    )
    eligible = [
        addon
        for addon in orphans
        if _flying_near_addon_landing(flying_unit, ground_type, addon)
    ]
    if eligible:
        addon = min(
            eligible,
            key=lambda a: abs(a.x - flying_unit.x) + abs(a.y - flying_unit.y),
        )
        align_x, align_y = _aligned_host_coords_for_addon(ground_type, addon)
        if meadow_at_unit is not None:
            dist_meadow = _manhattan_distance(
                flying_unit.x, flying_unit.y, meadow_at_unit.x, meadow_at_unit.y
            )
            dist_align = _manhattan_distance(
                flying_unit.x, flying_unit.y, align_x, align_y
            )
            if dist_meadow < dist_align:
                eligible = []
        if eligible:
            meadow = (
                place.find_meadow_near_xy(align_x, align_y)
                if hasattr(place, "find_meadow_near_xy")
                else None
            )
            if meadow is None and hasattr(place, "find_nearest_meadow"):
                meadow = place.find_nearest_meadow(flying_unit)
            if meadow is not None:
                return align_x, align_y, meadow
    if hasattr(place, "find_meadow_near_xy"):
        meadow = place.find_meadow_near_xy(flying_unit.x, flying_unit.y)
        if meadow is not None:
            return flying_unit.x, flying_unit.y, meadow
    if hasattr(place, "find_nearest_meadow"):
        meadow = place.find_nearest_meadow(flying_unit)
        if meadow is not None:
            return meadow.x, meadow.y, meadow
    return None, None, None


def addon_slot_coords(host):
    return host.x + addon_side_offset_x(host), host.y


def host_attached_addons(host):
    return [
        a
        for a in getattr(host, "attached_addons", []) or []
        if a is not None
        and getattr(a, "place", None) is not None
        and getattr(a, "hp", 1) > 0
    ]


def _normalize_train_list(values):
    if not values:
        return ()
    if isinstance(values, property):
        return ()
    if isinstance(values, dict):
        return tuple(values.keys())
    if isinstance(values, str):
        return (values,)
    return tuple(values)


def _raw_class_attr(cls, name, default=()):
    """Read rules class attr; skip @property descriptors inherited from Building."""
    for base in getattr(cls, "__mro__", (cls,)):
        if name in base.__dict__:
            val = base.__dict__[name]
            if isinstance(val, property):
                continue
            return val if val else default
    return default


def _rules_can_train_dict(cls):
    raw = _raw_class_attr(cls, "_rules_can_train", None)
    if isinstance(raw, dict):
        return raw
    raw = _raw_class_attr(cls, "can_train", ())
    if isinstance(raw, dict):
        return raw
    return {}


def _base_can_train(host):
    return _normalize_train_list(_rules_can_train_dict(_unit_type(host)) or _raw_class_attr(_unit_type(host), "can_train", ()))


def _base_can_research(host):
    return _raw_class_attr(_unit_type(host), "can_research", ())


def _addon_train_grants_for_host(addon, host):
    host_name = _type_name(host)
    at = _unit_type(addon)
    specific = getattr(at, f"addon_grants_train_{host_name}", ()) or ()
    generic = getattr(at, "addon_grants_train", ()) or ()
    return _normalize_train_list(specific) + _normalize_train_list(generic)


def _addon_research_grants_for_host(addon, host):
    return _normalize_train_list(
        getattr(_unit_type(addon), "addon_grants_research", ()) or ()
    )


def _player_can_train_override(player, type_name):
    """Per-building-type train batch overrides from ``effect bonus can_train``."""
    if player is None or not type_name:
        return None
    by_type = getattr(player, "_can_train_overrides_by_type", None)
    if by_type and type_name in by_type:
        return by_type[type_name]
    return None


def _merge_player_can_train_override(host, result):
    """Apply researched ``can_train`` bonuses stored on the player."""
    player = getattr(host, "player", None)
    override = _player_can_train_override(player, _type_name(host))
    if not override:
        return result
    if isinstance(result, dict):
        merged = dict(result)
    elif isinstance(result, tuple):
        merged = {name: 1 for name in result}
    else:
        return result
    train_names = set(_normalize_train_list(_base_can_train(host)))
    train_names.update(merged.keys())
    # A researched tech may unlock a unit the building could not train before
    # (AoE2 Goths: Anarchy -> Huskarl at the Barracks; Sicilians: First
    # Crusade -> Serjeant at the Town Center).  Those names only exist in the
    # override, so they must be merged in as well — filtering them out against
    # the building's *base* list silently dropped the unlock.
    train_names.update(override.keys())
    for name in train_names:
        if name in override:
            merged[name] = max(1, int(override[name]))
    if any(v != 1 for v in merged.values()):
        return merged
    return tuple(merged.keys()) if isinstance(result, tuple) else merged


def _team_shared_train_names(host, already):
    """Unit types an ally's team bonus lets this building train.

    AoE2: the Italian team bonus shares the Condottiero with every ally.
    The race def carries ``team_share_train <unit> [host types…]``; when the
    host types are omitted the unit is offered by any building of the same
    name as the civ's own (the Barracks for the Condottiero).
    """
    player = getattr(host, "player", None)
    if player is None:
        return ()
    try:
        from .world_civ_bonuses import team_share_train_entries
    except Exception:
        return ()
    host_name = _type_name(host)
    # The host *type* comes from the rules class (``briton_barracks`` is_a
    # ``barracks``), so the host filter has to look at the class, not at the
    # unit instance.
    cls = _unit_type(host)
    expanded = set(getattr(cls, "expanded_is_a", ()) or ())
    expanded.update(getattr(cls, "is_a", ()) or ())
    out = []
    for unit_type, hosts in team_share_train_entries(player):
        if unit_type in already or unit_type in out:
            continue
        if hosts:
            if not any(
                str(h) == host_name or str(h) in expanded for h in hosts
            ):
                continue
        out.append(unit_type)
    return out


def effective_can_train(host):
    """合并宿主基础训练列表与附件加成（科技实验室解锁、反应堆双产）。

    Also remaps each line to the highest unlocked ``can_upgrade_to`` form
    (AoE2: barracks trains Man-at-Arms after that upgrade/age unlock, not Militia).
    """
    if host is None or is_unfinished_building(host) or is_flying_building_unit(host):
        return ()
    base = _normalize_train_list(_base_can_train(host))
    train_names = list(base)
    # AoE2 Italian team bonus: allies of an Italian player can train the
    # Condottiero at their Barracks (``team_share_train condottiero
    # barracks`` on the Italian race def).
    train_names.extend(_team_shared_train_names(host, train_names))
    multipliers = {}
    for addon in host_attached_addons(host):
        for name in _addon_train_grants_for_host(addon, host):
            if name not in train_names:
                train_names.append(name)
        mult = getattr(_unit_type(addon), "addon_train_multiplier", 0) or 0
        if mult > 1:
            for name in train_names:
                multipliers[name] = max(multipliers.get(name, 1), int(mult))
    base_counts = _rules_can_train_dict(_unit_type(host))
    if multipliers or base_counts:
        result = {}
        for name in train_names:
            count = base_counts.get(name, 1)
            if name in multipliers:
                count = max(count, multipliers[name])
            result[name] = max(1, int(count))
        if multipliers or any(v != 1 for v in result.values()):
            merged = _merge_player_can_train_override(host, result)
            return _resolve_can_train_list(getattr(host, "player", None), merged)
    base_result = tuple(train_names)
    merged = _merge_player_can_train_override(host, base_result)
    return _resolve_can_train_list(getattr(host, "player", None), merged)


def effective_can_research(host):
    if host is None or is_unfinished_building(host) or is_flying_building_unit(host):
        return ()
    names = list(_normalize_train_list(_base_can_research(host)))
    for addon in host_attached_addons(host):
        for name in _addon_research_grants_for_host(addon, host):
            if name not in names:
                names.append(name)
    try:
        from .world_civ_bonuses import team_share_research_entries

        extra_rows = team_share_research_entries(getattr(host, "player", None))
    except Exception:
        extra_rows = []
    if extra_rows:
        known = set(names)
        for tech, hosts in extra_rows:
            if not tech or tech in known:
                continue
            if _host_accepts_shared_research(host, names, tech, hosts):
                names.append(tech)
                known.add(tech)
    return tuple(names)


def _host_accepts_shared_research(host, current_names, extra_name, host_types=()):
    """Attach a shared tech to matching buildings (host types, else same unit line)."""
    if host_types:
        tname = getattr(host, "type_name", "") or ""
        expanded = set(getattr(host, "expanded_is_a", ()) or ())
        host_cls = getattr(host, "cls", None) or type(host)
        expanded.update(getattr(host_cls, "expanded_is_a", ()) or ())
        for ht in host_types:
            ht = str(ht)
            if tname == ht or ht in expanded:
                return True
        return False
    cls = rules.unit_class(extra_name)
    lineage = {extra_name}
    if cls is not None:
        lineage.update(getattr(cls, "expanded_is_a", ()) or ())
    for n in current_names:
        if n in lineage:
            return True
    return False


def detach_addons_for_lift(host):
    """主建筑起飞：附件留在地面并解除关联。"""
    detached = []
    for addon in list(host_attached_addons(host)):
        detach_addon(host, addon)
        ax, ay = addon_slot_coords(host)
        if hasattr(addon, "move_to"):
            addon.move_to(host.place, ax, ay)
        else:
            addon.x, addon.y = ax, ay
        detached.append(addon)
    return detached


def _addon_near_host_slot(addon, host, tolerance=ADDON_REATTACH_TOLERANCE):
    ax, ay = addon_slot_coords(host)
    return (
        _manhattan_distance(addon.x, addon.y, ax, ay)
        <= tolerance
    )


def _host_landed_for_addon_reattach(host, addon):
    """宿主已落在该孤立附件的对接坐标（非仅同格或插槽近似）。"""
    align_x, align_y = _aligned_host_coords_for_addon(_unit_type(host), addon)
    return _coords_within_tolerance(
        host.x,
        host.y,
        align_x,
        align_y,
        tolerance=ADDON_LANDED_SLOT_TOLERANCE,
    )


def _host_has_addon_slot(host):
    current = host_attached_addons(host)
    addon_max = getattr(_unit_type(host), "addon_max", 1) or 1
    return len(current) < addon_max


def _iter_orphan_addons_for_host(host, require_near_slot=False):
    if not is_ground_host_building(host) or not _host_has_addon_slot(host):
        return
    if host.place is None or host.player is None:
        return
    candidates = []
    for unit in list(getattr(host.player, "units", [])):
        if not is_addon_unit(unit):
            continue
        if getattr(unit, "attached_host", None) is not None:
            continue
        if unit.place is not host.place:
            continue
        if getattr(unit, "hp", 0) <= 0:
            continue
        if not can_host_addon(host, _unit_type(unit)):
            continue
        if require_near_slot:
            if not _addon_near_host_slot(
                unit, host, tolerance=ADDON_LANDED_SLOT_TOLERANCE
            ):
                continue
            if not _host_landed_for_addon_reattach(host, unit):
                continue
        dist = abs(unit.x - host.x) + abs(unit.y - host.y)
        candidates.append((dist, unit))
    for _, unit in sorted(candidates, key=lambda item: item[0]):
        yield unit


def find_orphan_addon_for_host(host):
    """查找落点旁可接管的孤立附件（已完工、无宿主）。"""
    for unit in _iter_orphan_addons_for_host(host, require_near_slot=True):
        return unit
    return None


def try_reattach_orphan_addons(host):
    """主建筑降落：仅当落点与孤立附件插槽对齐时挂接（还原星际）。"""
    if not is_ground_host_building(host):
        return False
    reattached = False
    while _host_has_addon_slot(host):
        addon = find_orphan_addon_for_host(host)
        if addon is None:
            break
        if not can_host_addon(host, _unit_type(addon)):
            break
        attach_addon(host, addon)
        reattached = True
    if reattached and hasattr(host, "notify"):
        host.notify("addon_reattach")
    return reattached


def can_host_addon(host, addon_type):
    if host is None or not getattr(host, "is_a_building", False):
        return False
    if getattr(host, "player", None) is None:
        return False
    if is_flying_building_unit(host):
        return False
    if addon_type is not None:
        allowed = getattr(addon_type, "addon_host_types", ()) or ()
        if not type_matches(host, allowed):
            return False
    can_have = getattr(host, "can_have_addon", ()) or getattr(
        _unit_type(host), "can_have_addon", ()
    )
    if can_have and addon_type is not None:
        addon_name = _type_name(addon_type)
        if not _expanded_type_names(addon_name).intersection(can_have):
            return False
    current = [a for a in getattr(host, "attached_addons", []) if a.place is not None]
    addon_max = getattr(_unit_type(host), "addon_max", 1) or 1
    return len(current) < addon_max


def attach_addon(host, addon):
    if host is None or addon is None:
        return
    if not hasattr(host, "attached_addons"):
        host.attached_addons = []
    if addon not in host.attached_addons:
        host.attached_addons.append(addon)
    addon.attached_host = host
    if host.place is not None and hasattr(addon, "move_to"):
        ax, ay = addon_slot_coords(host)
        addon.move_to(host.place, ax, ay)


def detach_addon(host, addon):
    if host is None or addon is None:
        return
    addons = getattr(host, "attached_addons", None)
    if addons and addon in addons:
        addons.remove(addon)
    if getattr(addon, "attached_host", None) is host:
        addon.attached_host = None


def cleanup_build_rules_on_death(unit):
    place = getattr(unit, "place", None)
    if provides_build_field_type(unit) and build_field_persists(unit):
        paint_build_field_from_unit(unit)
    unregister_build_field_provider(unit)
    if bridge_terrain_type(_bridge_subject_type(unit)) and place is not None:
        refresh_bridge_terrain(place)
    if getattr(unit, "is_a_building", False):
        for addon in list(getattr(unit, "attached_addons", []) or []):
            if addon is not unit and addon.place is not None:
                addon.die()
        for addon in list(getattr(unit, "attached_addons", []) or []):
            detach_addon(unit, addon)
    host = getattr(unit, "attached_host", None)
    if host is not None:
        detach_addon(host, unit)


def bridge_terrain_type(unit_or_class):
    """Return terrain name applied when this building stands on water, or None."""
    value = getattr(unit_or_class, "bridge_terrain", "") or ""
    if isinstance(value, (list, tuple)):
        value = value[0] if value else ""
    if not value or value == "0":
        return None
    return value


def is_buildable_on_water_only_type(unit_or_class):
    return bool(getattr(unit_or_class, "is_buildable_on_water_only", 0))


def is_pure_water_square(square):
    """Water that blocks ground units (river/lake/ocean; not ford/bridge)."""
    if square is None:
        return False
    return getattr(square, "is_water", False) and not getattr(
        square, "is_ground", True
    )


def _bridge_subject_type(obj):
    if getattr(obj, "type_name", None) == "buildingsite":
        return getattr(obj, "type", obj)
    return getattr(obj, "type", type(obj))


def _bridge_terrain_providers(objects):
    """Completed bridge buildings that grant passage (not construction sites)."""
    for obj in objects or ():
        try:
            hp = getattr(obj, "hp", 1)
            if float(hp) <= 0:
                continue
        except (TypeError, ValueError):
            # Corrupt/non-numeric hp must not break footstep / overlay resolution.
            continue
        if getattr(obj, "type_name", None) == "buildingsite":
            continue
        name = bridge_terrain_type(_bridge_subject_type(obj))
        if name:
            yield name


def water_only_build_square_for(target):
    """Return the water square for a water-only build target, or None."""
    if target is None:
        return None
    if not is_buildable_on_water_only_type(_bridge_subject_type(target)):
        return None
    square = getattr(target, "place", None)
    if square is None or not is_pure_water_square(square):
        return None
    return square


def can_build_water_target_from_shore(target, worker):
    """True if *worker* on adjacent land may build a water-only target."""
    if worker is None or target is None:
        return False
    if getattr(target, "type_name", None) == "buildingsite":
        return False
    if getattr(worker, "airground_type", None) != "ground":
        return False
    if not is_buildable_on_water_only_type(_bridge_subject_type(target)):
        return False
    water_square = getattr(target, "place", None)
    if water_square is None or not getattr(water_square, "is_water", False):
        return False
    if worker.place is water_square and getattr(water_square, "is_ground", False):
        return True
    return worker_can_place_water_build(worker, water_square)


def square_has_bridge_building(square):
    """True if square already has a bridge/scaffold building or site."""
    if square is None:
        return False
    for obj in getattr(square, "objects", ()):
        if getattr(obj, "hp", 1) <= 0:
            continue
        if bridge_terrain_type(_bridge_subject_type(obj)):
            return True
    return False


def invalidate_world_regions(world):
    """Drop cached region graph so ground flood-fill picks up bridge changes."""
    if world is None:
        return
    if hasattr(world, "region_graph"):
        del world.region_graph
    if hasattr(world, "region_portals"):
        del world.region_portals
    for sq in getattr(world, "squares", ()):
        if hasattr(sq, "region"):
            sq.region = None


def square_has_construction_scaffold(square):
    """True if *square* is water with an active walk-on scaffold (BuildingSite)."""
    if square is None or not getattr(square, "_scaffold_terrain_saved", None):
        return False
    for obj in getattr(square, "objects", ()) or ():
        if getattr(obj, "type_name", None) != "buildingsite":
            continue
        if getattr(obj, "shore_land", None) is None:
            continue
        if getattr(obj, "hp", 1) <= 0:
            continue
        return True
    return False


def _scaffold_placed_from_shore(scaffold_square, shore_square):
    """True if *scaffold_square* has a walk-on scaffold placed from *shore_square*."""
    if not square_has_construction_scaffold(scaffold_square):
        return False
    for obj in getattr(scaffold_square, "objects", ()) or ():
        if getattr(obj, "type_name", None) != "buildingsite":
            continue
        if getattr(obj, "shore_land", None) is shore_square:
            return True
    return False


def scaffold_shore_land(scaffold_square):
    """Placer shore recorded on an active walk-on scaffold, or None."""
    if not square_has_construction_scaffold(scaffold_square):
        return None
    for obj in getattr(scaffold_square, "objects", ()) or ():
        if getattr(obj, "type_name", None) != "buildingsite":
            continue
        shore = getattr(obj, "shore_land", None)
        if shore is not None and getattr(obj, "hp", 1) > 0:
            return shore
    return None


def scaffold_go_forbidden(unit, dest_square):
    """Block ``go`` onto/off an unfinished span except via its placer shore."""
    if getattr(unit, "airground_type", None) != "ground":
        return False
    place = getattr(unit, "place", None)
    if place is None or dest_square is None or place is dest_square:
        return False

    if square_has_construction_scaffold(dest_square):
        shore = scaffold_shore_land(dest_square)
        if shore is None:
            return False
        if square_has_construction_scaffold(place):
            return True
        return place is not shore

    if square_has_construction_scaffold(place):
        shore = scaffold_shore_land(place)
        if shore is None:
            return False
        if square_has_construction_scaffold(dest_square):
            return True
        if not getattr(dest_square, "is_water", False):
            return dest_square is not shore
        return False

    return False


def _bridge_passage_allowed(a, b):
    """Whether an exit may exist between two squares (mirrors ``passage()``)."""
    if getattr(a, "is_water", False) != getattr(b, "is_water", False):
        return getattr(a, "is_ground", True) and getattr(b, "is_ground", True)
    if getattr(a, "is_water", False) and getattr(b, "is_water", False):
        if square_has_construction_scaffold(a) and square_has_construction_scaffold(b):
            return False
        if _bridge_square_active(a) and _scaffold_placed_from_shore(b, a):
            return True
        if _bridge_square_active(b) and _scaffold_placed_from_shore(a, b):
            return True
        if square_has_construction_scaffold(a) or square_has_construction_scaffold(b):
            return False
        return _bridge_square_active(a) and _bridge_square_active(b)
    return True


def _bridge_square_active(square):
    """True if *square* currently grants bridge passability."""
    return bool(getattr(square, "_bridge_terrain_voice", None))


def _passage_exit_type(a, b):
    """Exit style between two squares (bridge-to-bridge uses ``bridge``)."""
    if _bridge_square_active(a) and _bridge_square_active(b):
        return "bridge"
    return "path"


def is_scaffold_water_build_target(target):
    """Water-only BuildingSite with a recorded placer shore (walk-on build)."""
    if getattr(target, "type_name", None) != "buildingsite":
        return False
    if not is_buildable_on_water_only_type(_bridge_subject_type(target)):
        return False
    return getattr(target, "shore_land", None) is not None


def _apply_scaffold_passage(site):
    """Apply scaffold footing and shore-only exit for one site (no world sync)."""
    if site is None:
        return
    water = getattr(site, "place", None)
    shore = getattr(site, "shore_land", None)
    if water is None or shore is None:
        return
    if not is_buildable_on_water_only_type(_bridge_subject_type(site)):
        return
    from .lib.square_terrain_rules import DEFAULT_TERRAIN_SPEED, resolve_terrain_speed

    saved = getattr(water, "_scaffold_terrain_saved", None)
    if saved is None:
        water._scaffold_terrain_saved = {
            "is_ground": getattr(water, "is_ground", False),
            "terrain_speed": getattr(water, "terrain_speed", DEFAULT_TERRAIN_SPEED),
        }
    water.is_ground = True
    deck_name = bridge_terrain_type(_bridge_subject_type(site))
    water.terrain_speed = (
        resolve_terrain_speed(deck_name)
        if deck_name
        else getattr(water, "terrain_speed", DEFAULT_TERRAIN_SPEED)
    )
    deck_voice = deck_name
    water._scaffold_terrain_voice = deck_voice
    exit_type = _passage_exit_type(water, shore)
    water.ensure_path(shore, exit_type=exit_type)
    for neighbor in water.strict_neighbors:
        if neighbor is not shore:
            water.ensure_nopath(neighbor)


def resync_all_scaffold_passages(world):
    """Re-apply passage rules for every active water scaffold."""
    if world is None:
        return
    for player in getattr(world, "players", ()):
        for unit in getattr(player, "units", ()):
            if is_scaffold_water_build_target(unit):
                _apply_scaffold_passage(unit)


def refresh_scaffold_passage(site):
    """Scaffold: temporary ground on water, single exit to placer's shore only."""
    water = getattr(site, "place", None) if site is not None else None
    world = getattr(water, "world", None) if water is not None else None
    _apply_scaffold_passage(site)
    if world is not None:
        resync_all_scaffold_passages(world)
        invalidate_world_regions(world)
        if hasattr(world, "_create_graphs"):
            world._create_graphs()
        for player in getattr(world, "players", ()):
            for unit in getattr(player, "units", ()):
                if hasattr(unit, "_can_go_cache"):
                    unit._can_go_cache = {}


def clear_scaffold_passage(site):
    """Remove scaffold-only footing and the placer-shore link."""
    if site is None:
        return
    water = getattr(site, "place", None)
    shore = getattr(site, "shore_land", None)
    if water is None:
        return
    if shore is not None:
        water.ensure_nopath(shore)
    saved = getattr(water, "_scaffold_terrain_saved", None)
    if saved is not None:
        water.is_ground = saved["is_ground"]
        if "terrain_speed" in saved:
            water.terrain_speed = saved["terrain_speed"]
        del water._scaffold_terrain_saved
    if getattr(water, "_scaffold_terrain_voice", None):
        del water._scaffold_terrain_voice
    world = getattr(water, "world", None)
    if world is not None:
        invalidate_world_regions(world)
        if hasattr(world, "_create_graphs"):
            world._create_graphs()
        for player in getattr(world, "players", ()):
            for unit in getattr(player, "units", ()):
                if hasattr(unit, "_can_go_cache"):
                    unit._can_go_cache = {}


def _sync_bridge_passages(square):
    """Create/remove neighbor exits according to current terrain passability."""
    if square is None or not hasattr(square, "strict_neighbors"):
        return
    for neighbor in square.strict_neighbors:
        if _bridge_passage_allowed(square, neighbor):
            square.ensure_path(neighbor, exit_type=_passage_exit_type(square, neighbor))
        else:
            square.ensure_nopath(neighbor)


def refresh_bridge_terrain(square):
    """Apply or remove bridge passability from buildings on *square*."""
    if square is None:
        return
    world = getattr(square, "world", None)
    terrain_name = None
    providers = list(_bridge_terrain_providers(getattr(square, "objects", ())))
    if providers:
        terrain_name = providers[0]
    saved = getattr(square, "_bridge_terrain_saved", None)
    if terrain_name:
        from .lib.square_terrain_rules import (
            apply_terrain_map_flags,
            is_terrain_def,
            resolve_terrain_cover,
            resolve_terrain_speed,
        )

        if not is_terrain_def(terrain_name):
            warning("unknown bridge_terrain: %s", terrain_name)
            return
        if saved is None:
            square._bridge_terrain_saved = {
                "is_ground": square.is_ground,
                "is_water": square.is_water,
                "type_name": getattr(square, "type_name", "") or "",
                "terrain_speed": getattr(square, "terrain_speed", None),
                "terrain_cover": getattr(square, "terrain_cover", None),
            }
        apply_terrain_map_flags(square, terrain_name)
        square.terrain_speed = resolve_terrain_speed(terrain_name)
        square.terrain_cover = resolve_terrain_cover(terrain_name)
        square._bridge_terrain_voice = terrain_name
    elif saved is not None:
        square.is_ground = saved["is_ground"]
        square.is_water = saved["is_water"]
        if getattr(square, "fixed_terrain", False):
            square.type_name = saved["type_name"]
        if saved.get("terrain_speed") is not None:
            square.terrain_speed = saved["terrain_speed"]
        if saved.get("terrain_cover") is not None:
            square.terrain_cover = saved["terrain_cover"]
        square._bridge_terrain_voice = None
        del square._bridge_terrain_saved
    if terrain_name or saved is not None:
        _sync_bridge_passages(square)
        if saved is not None and not terrain_name:
            for neighbor in square.strict_neighbors:
                _sync_bridge_passages(neighbor)
        if world is not None:
            invalidate_world_regions(world)
            if hasattr(world, "_create_graphs"):
                world._create_graphs()
            for player in getattr(world, "players", ()):
                for unit in getattr(player, "units", ()):
                    if hasattr(unit, "_can_go_cache"):
                        unit._can_go_cache = {}


def worker_can_place_water_build(worker, water_square):
    """Worker may start a water-only build from the water cell or adjacent land."""
    if worker is None or water_square is None:
        return False
    if worker.place is water_square:
        return True
    if worker.place in water_square.strict_neighbors:
        if is_pure_water_square(water_square) and not is_pure_water_square(
            worker.place
        ):
            return True
    return False


def nearest_reachable_land_for_water_build(worker, water_square, avoid=False):
    """Best adjacent land square the worker can path to for placing a water build."""
    if worker is None or water_square is None or worker.place is None:
        return None
    if worker_can_place_water_build(worker, water_square):
        return worker.place
    best = None
    best_dist = None
    plane = getattr(worker, "airground_type", "ground")
    for neighbor in water_square.strict_neighbors:
        if is_pure_water_square(neighbor):
            continue
        dist = worker.place.shortest_path_distance_to(
            neighbor, player=worker.player, plane=plane, avoid=avoid
        )
        if dist == float("inf"):
            continue
        if best is None or dist < best_dist:
            best = neighbor
            best_dist = dist
    return best


def worker_can_reach_water_build(worker, water_square, avoid=False):
    return (
        nearest_reachable_land_for_water_build(worker, water_square, avoid=avoid)
        is not None
    )


def finalize_new_building(building, site=None):
    register_build_field_provider(building)
    if bridge_terrain_type(building) and building.place is not None:
        refresh_bridge_terrain(building.place)
    host = None
    if site is not None:
        host = getattr(site, "addon_host", None)
    if host is None:
        host = getattr(building, "addon_host", None)
    if host is not None and is_addon_type(building):
        attach_addon(host, building)
    _apply_farm_food_tech_bonuses(building)
    _auto_start_gas_production(building)
    _auto_enable_farm_cultivation(building)
    _apply_build_reward_resources(building)
    if is_unit_spawn_host(building):
        init_spawn_host_on_ready(building, notify=False)


def _apply_build_reward_resources(building):
    """Grant resources once when a building finishes construction.

    Rules-driven: a player may carry ``on_build_reward_resource`` (a dict
    ``{resource: amount}``) filled by ``effect bonus on_build_reward_resource
    ...`` rows.  Each finished building settles it exactly once -- the
    ``_build_reward_settled`` flag guards against the finalize path being
    reached twice for the same entity (e.g. addon attachment).
    """
    if getattr(building, "_build_reward_settled", False):
        return
    building._build_reward_settled = True
    player = getattr(building, "player", None)
    if player is None:
        return
    rewards = None
    try:
        rewards = player.get("on_build_reward_resource") if hasattr(player, "get") else getattr(player, "on_build_reward_resource", None)
    except Exception:
        rewards = None
    if not rewards:
        return
    for resource, amount in dict(rewards).items():
        try:
            qty = int(amount)
        except (TypeError, ValueError):
            continue
        if qty <= 0:
            continue
        try:
            player.store(resource, qty)
        except Exception:
            try:
                player.resources[resource] = player.resources.get(resource, 0) + qty
            except Exception:
                pass


def _auto_enable_farm_cultivation(building):
    """Farms (and other ``auto_cultivate`` gatherers) start in auto mode.

    AoE2 DE farms are renewable food: when the villager has harvested the
    175 food out of a farm, the farm must be replanted (60 wood) before it
    yields again.  In this engine that replanting is driven by
    ``AutoCultivateOrder``, which is only ever issued when the building's
    ``current_production_mode`` is ``"auto"``.

    The problem: a farm that is *built* (or placed on the map) starts with
    ``current_production_mode = None``.  ``world_status_update.py`` has no
    branch for ``production_mode is None``, so a depleted farm stayed
    permanently dead -- the player had to click "start automatic
    cultivate" on every single farm by hand, and any farm they forgot
    silently produced no more food forever.

    That made several campaign chapters unwinnable by construction (e.g.
    Joan of Arc ch. 2 needs 500 + 800 food to reach Castle Age, and the
    only renewable food source on that map is a farm).

    So: any building that declares ``auto_cultivate 1`` and ``is_gather 1``
    is switched to auto mode as soon as it exists, unless the player has
    explicitly stopped it (``_user_manually_stopped``).
    """
    if not getattr(building, "auto_cultivate", 0):
        return
    if not getattr(building, "is_gather", 0):
        return
    if getattr(building, "current_production_mode", None) is not None:
        # Already in "auto" or "manual" mode -- respect the explicit state.
        return
    if getattr(building, "_user_manually_stopped", False):
        return
    building.current_production_mode = "auto"


def _farm_food_tech_bonus_for(player):
    """Sum the farm food bonus of every mill tech the player has researched.

    AoE2 DE mill techs (马轭 / 重犁 / 轮作) each grant a flat food bonus to
    farms.  The bonus is declared in the rules as a normal effect row::

        effect bonus resource_volume_max 75
        effect_bonus_targets farm

    so the value is read back from the parsed ``effect`` rows here.  The
    bonus applies to *new* farms at full value and to *existing* farms at a
    proportionally reduced value (see ``_apply_farm_food_tech_bonuses``).
    """
    bonus = 0
    for tech_name in getattr(player, "upgrades", ()) or ():
        try:
            tech = rules.unit_class(tech_name)
        except Exception:
            tech = None
        if tech is None:
            continue
        bonus += _tech_farm_food_bonus(tech)
    return bonus


def _tech_farm_food_bonus(tech):
    """The farm food capacity bonus declared by a tech's effect rows.

    Reads the ``effect bonus resource_volume_max <n>`` rows that target
    ``farm``.  Rows without a target list are ignored: they may belong to a
    different building (e.g. a warehouse) and must not widen the farm.
    """
    effect = getattr(tech, "effect", None)
    if not effect:
        return 0
    rows = effect if isinstance(effect, list) and effect and isinstance(effect[0], list) else [effect]
    total = 0
    for row in rows:
        if not row:
            continue
        try:
            bonus_tokens, targets = split_effect_bonus_args(list(row[1:]))
        except Exception:
            continue
        if "farm" not in targets:
            continue
        tokens = list(bonus_tokens)
        i = 0
        while i + 1 < len(tokens):
            stat = str(tokens[i])
            value = tokens[i + 1]
            if stat == "resource_volume_max":
                try:
                    total += int(float(value))
                except (TypeError, ValueError):
                    pass
                i += 2
                continue
            i += 2
    return total


def is_farm_building(building):
    """True when *building* is a farm (the AoE2 food building)."""
    if building is None:
        return False
    # Prefer explicit farm line (is_a / type_name), skip other gather buildings.
    try:
        from .worldphase import Phase

        return Phase._unit_matches_single_target(building, "farm")
    except Exception:
        return getattr(building, "type_name", None) == "farm"


def _farm_food_tech_bonus_applied(building):
    """The flat tech bonus already folded into this farm's capacity."""
    return int(getattr(building, "_farm_food_bonus_applied", 0) or 0)


def _farm_base_capacity(building):
    """The farm's *pristine* food capacity (the rules value, 175).

    The instance value is not usable as a base: the generic upgrade engine
    already folds the researched mill-tech bonus into
    ``resource_volume_max`` (``effect bonus resource_volume_max 75``), so
    the instance carries 250 while the class still carries 175.  The class
    value is the only pristine source; it is cached on the instance so that
    repeated calls never drift.

    The class is looked up through the *rules registry* rather than through
    ``type(building)``: the registry is the single source of truth for the
    rules value, and it stays pristine even when the instance was created
    from a derived class (or from a test double that has no class-level
    ``resource_volume_max`` at all).  Falling back to the instance value in
    that case double-counted the bonus (175 -> 250 -> 325).
    """
    cached = int(getattr(building, "_farm_base_capacity", 0) or 0)
    if cached > 0:
        return cached
    base = 0
    # 1) The rules registry: the authoritative, never-bumped value.
    try:
        from .definitions import rules

        farm_cls = rules.unit_class("farm")
    except Exception:
        farm_cls = None
    for source in (farm_cls, type(building)):
        if source is None:
            continue
        try:
            value = int(getattr(source, "resource_volume_max", 0) or 0)
        except (TypeError, ValueError):
            continue
        if value > 0:
            base = value
            break
    if base <= 0:
        # 2) Last resort: the instance value.  Only safe when the bonus was
        # never folded in (no mill tech researched yet).
        try:
            base = int(getattr(building, "resource_volume_max", 0) or 0)
        except (TypeError, ValueError):
            base = 0
    if base > 0:
        building._farm_base_capacity = base
    return base


def _apply_farm_food_tech_bonuses(building):
    """AoE2 mill techs: Horse Collar / Heavy Plow / Crop Rotation on farms.

    The techs declare their bonus in the rules as a normal effect row::

        effect bonus resource_volume_max 75
        effect_bonus_targets farm

    and the farm lists them in ``can_use_tech``, so the *capacity* (the
    upper limit shown next to the stored food) grows by the **full** bonus:
    175 -> 250 for Horse Collar, 175 -> 375 for Heavy Plow, 175 -> 550 for
    Crop Rotation.  This is what DE does: the limit line is the upgraded
    capacity, not "current food + bonus".

    AoE2 DE ("New Farms provide +75 food.  Existing Farms provide a smaller
    food amount.") applies the *stored* bonus to farms that already stand
    proportionally reduced by the square of how much food is still in the
    farm::

        added = bonus * (remaining_food / capacity) ** 2

    So a farm that was already full gains the full bonus as stored food; an
    almost empty farm gains almost nothing (but still gets the bigger
    capacity).  A farm built *after* the research gets the full bonus (DE:
    "If the research is completed while a Farm is being built, the full food
    bonus applies to that Farm").

    The function is *idempotent*: the bonus already folded into the farm is
    tracked on the instance, so calling it again after another tech completes
    only grants the difference and never double-counts.  The capacity and
    the reseed yield are recomputed *absolutely* from the pristine class
    values, so they can never drift out of sync.
    """
    if building is None:
        return
    if not (
        int(getattr(building, "auto_cultivate", 0) or 0)
        or int(getattr(building, "is_gather", 0) or 0)
    ):
        return
    if not is_farm_building(building):
        return
    player = getattr(building, "player", None)
    if player is None:
        return

    bonus = _farm_food_tech_bonus_for(player)
    if bonus <= 0:
        # No mill tech researched (yet): nothing to fold into the farm.
        return

    base_capacity = _farm_base_capacity(building)
    if base_capacity <= 0:
        return

    # ``_farm_food_bonus_applied`` = the flat tech bonus that was *available*
    #                                when the farm was last updated.
    # ``_farm_food_bonus_granted`` = the tech bonus folded into the farm's
    #                                capacity / reseed yield.
    applied = _farm_food_tech_bonus_applied(building)
    new_bonus = bonus - applied

    # The capacity the farm had *before* this update.  It is the divisor of
    # the DE fill ratio, and it is also the ceiling for the stored food: a
    # farm that already carries the upgraded amount (250 after Horse Collar)
    # must not be clamped down to the pristine 175.
    previous_capacity = base_capacity + applied

    # How much food is stored in the farm right now.  ``resource_qty`` is a
    # *class* attribute (default 0), so a farm that was not filled yet has no
    # own value; that farm counts as "being built" and gets the full bonus.
    has_qty = "resource_qty" in getattr(building, "__dict__", {})
    current = int(getattr(building, "resource_qty", 0) or 0) if has_qty else 0
    if current < 0:
        current = 0
    if current > previous_capacity:
        current = previous_capacity

    if new_bonus > 0:
        if has_qty and previous_capacity > 0:
            fill = current / float(previous_capacity)
        else:
            # DE: a farm that is still being built gets the full bonus.
            fill = 1.0
        # DE: the granted amount scales with the *square* of the fill ratio.
        granted = int(new_bonus * fill * fill)
    else:
        granted = 0

    building._farm_food_bonus_applied = bonus
    building._farm_food_bonus_granted = bonus

    # ------------------------------------------------------------------
    # Capacity: the pristine base plus the *full* researched bonus.
    # ------------------------------------------------------------------
    try:
        from .world_civ_bonuses import apply_farm_food_team_pct

        capacity = apply_farm_food_team_pct(building, base_capacity + bonus)
    except Exception:
        capacity = base_capacity + bonus
    building.resource_volume_max = capacity

    # ------------------------------------------------------------------
    # Reseed yield: a farm is refilled to its capacity, so the yield per
    # cultivation cycle is the upgraded capacity as well.
    #
    # The *base* value is cached on the instance: it must always be the
    # pristine rules value (175), never the already-upgraded instance value,
    # otherwise every further tech would compound on top of the previous one.
    # ------------------------------------------------------------------
    base_production = int(getattr(building, "_farm_base_production_qty", 0) or 0)
    if base_production <= 0:
        base_production = int(getattr(type(building), "production_qty", 0) or 0)
    if base_production <= 0:
        base_production = int(getattr(building, "production_qty", 0) or 0)
    if base_production > 0:
        building._farm_base_production_qty = base_production
        production = base_production + bonus
        try:
            from .world_civ_bonuses import apply_farm_food_team_pct

            production = apply_farm_food_team_pct(building, production)
        except Exception:
            pass
        building.production_qty = production

    # A farm starts out full, so its initial fill must grow together with
    # the capacity (a farm built after Horse Collar holds 250, not 175).
    # ``resource_volume_start`` is only consulted at construction time.
    base_start = int(getattr(building, "_farm_base_volume_start", 0) or 0)
    if base_start <= 0:
        base_start = int(getattr(type(building), "resource_volume_start", 0) or 0)
    if base_start <= 0:
        base_start = int(getattr(building, "resource_volume_start", 0) or 0)
    if base_start > 0:
        building._farm_base_volume_start = base_start
        try:
            from .world_civ_bonuses import apply_farm_food_team_pct

            building.resource_volume_start = apply_farm_food_team_pct(
                building, base_start + bonus
            )
        except Exception:
            building.resource_volume_start = base_start + bonus

    # The stored food grows by the (reduced) amount the DE rule grants,
    # never above the new capacity.
    if has_qty:
        new_qty = current + granted
        if new_qty > capacity:
            new_qty = capacity
        building.resource_qty = new_qty
        building._resource_qty_frac = 0
        try:
            building.notify(f"qty_update,{building.resource_qty}")
        except Exception:
            pass


def refresh_player_farms_food_bonus(player):
    """Re-apply the farm food tech bonuses to every farm the player owns.

    Called when a farm tech (马轭 / 重犁 / 轮作) completes so that farms that
    were built *before* the research gain the bonus as well.
    """
    if player is None:
        return
    for building in list(getattr(player, "units", ()) or ()):
        try:
            if not is_farm_building(building):
                continue
            if not (
                int(getattr(building, "auto_cultivate", 0) or 0)
                or int(getattr(building, "is_gather", 0) or 0)
            ):
                continue
            _apply_farm_food_tech_bonuses(building)
        except Exception as e:
            from .lib.log import warning

            warning(
                "refresh_player_farms_food_bonus failed for %s: %s",
                getattr(building, "type_name", building),
                str(e),
            )


def _auto_start_gas_production(building):
    """Gas refineries (is_gather + auto_production) start producing on completion."""
    if not (
        getattr(building, "is_gather", 0)
        and getattr(building, "auto_production", 0)
        and requires_deposit_type(building)
    ):
        return
    if getattr(building, "is_producing", False):
        return
    building.current_production_mode = "auto"
    try:
        from .worldorders import AutoProduceOrder

        AutoProduceOrder(building, []).immediate_action()
    except Exception:
        pass


def spawns_unit_type(host):
    """Unit type name auto-spawned by this building, or None.

    Prefer ``spawns_unit``; if only ``larva_cap`` is set (legacy), default to ``larva``.
    """
    name = getattr(host, "spawns_unit", None) or ""
    if name and str(name) != "0":
        return str(name)
    if getattr(host, "larva_cap", 0):
        return "larva"
    return None


def is_unit_spawn_host(host):
    return spawns_unit_type(host) is not None


def spawn_host_cap(host):
    cap = getattr(host, "larva_cap", 0)
    if not cap:
        unit_type = getattr(host, "type_name", None)
        if unit_type:
            try:
                cls = rules.unit_class(unit_type)
                cap = getattr(cls, "larva_cap", 0) if cls is not None else 0
            except Exception:
                cap = 0
    return int(cap) if cap else 3


def spawn_host_interval(host):
    interval = getattr(host, "larva_spawn_time", 0)
    if not interval:
        unit_type = getattr(host, "type_name", None)
        if unit_type:
            try:
                cls = rules.unit_class(unit_type)
                interval = getattr(cls, "larva_spawn_time", 0) if cls is not None else 0
            except Exception:
                interval = 0
    if interval:
        return int(interval)
    from .lib.nofloat import to_int

    return to_int("15")


def count_spawned_on_square(host):
    place = getattr(host, "place", None)
    spawn_type = spawns_unit_type(host)
    if place is None or not spawn_type:
        return 0
    n = 0
    for obj in place.objects:
        if (
            getattr(obj, "type_name", None) == spawn_type
            and getattr(obj, "player", None) is host.player
            and obj.hp > 0
        ):
            n += 1
    return n


def count_spawned_for_player(host):
    """Living units of ``spawns_unit`` type owned by host.player (map-wide)."""
    spawn_type = spawns_unit_type(host)
    player = getattr(host, "player", None)
    if not spawn_type or player is None:
        return 0
    n = 0
    for obj in getattr(player, "units", ()) or ():
        if (
            getattr(obj, "type_name", None) == spawn_type
            and getattr(obj, "hp", 0) > 0
        ):
            n += 1
    return n


def spawn_player_cap(host):
    cap = getattr(host, "spawn_player_cap", 0)
    if not cap:
        unit_type = getattr(host, "type_name", None)
        if unit_type:
            try:
                cls = rules.unit_class(unit_type)
                cap = getattr(cls, "spawn_player_cap", 0) if cls is not None else 0
            except Exception:
                cap = 0
    return int(cap) if cap else 0


def spawn_unit_at_host(host, count=1, notify=True):
    spawn_type = spawns_unit_type(host)
    if not spawn_type or count <= 0:
        return 0
    unit_cls = rules.unit_class(spawn_type)
    if unit_cls is None:
        return 0
    place = host.place
    if place is None:
        return 0
    spawned = 0
    cap = spawn_host_cap(host)
    player_cap = spawn_player_cap(host)
    for _ in range(count):
        if count_spawned_on_square(host) >= cap:
            break
        if player_cap and count_spawned_for_player(host) >= player_cap:
            break
        x, y = host.x, host.y
        found = place.find_free_space("ground", x, y)
        if found[0] is not None:
            x, y = found[0], found[1]
        try:
            u = unit_cls(host.player, place, x, y)
            # Pasture/owned spawn: livestock should not flee when slaughtered by owner.
            if getattr(u, "herdable", 0) or getattr(u, "claimable", 0):
                u.flee_on_hit = 0
            if notify:
                u.notify("added")
            spawned += 1
        except Exception:
            break
    return spawned


def spawn_immediate_enabled(host):
    """True when rules set ``spawn_immediate 1`` (pasture-style first spawn)."""
    immediate = getattr(host, "spawn_immediate", None)
    if immediate is None:
        immediate = getattr(type(host), "spawn_immediate", 0)
    return immediate in (1, "1", True) or (
        isinstance(immediate, list)
        and immediate
        and str(immediate[0]) in ("1", "true", "True")
    )


def fill_spawn_host(host, notify=True):
    if not is_unit_spawn_host(host):
        return
    missing = spawn_host_cap(host) - count_spawned_on_square(host)
    player_cap = spawn_player_cap(host)
    if player_cap:
        missing = min(missing, max(0, player_cap - count_spawned_for_player(host)))
    if missing > 0:
        spawn_unit_at_host(host, missing, notify=notify)


def init_spawn_host_on_ready(host, notify=True):
    """Building finished or map-placed spawn host.

    - ``spawn_immediate 1`` (AoE2 pasture): spawn **one** unit and start the timer
    - otherwise (StarCraft hatchery): fill up to ``larva_cap`` immediately

    Idempotent for ``spawn_immediate``: ``Building.__init__`` and
    ``BuildingSite._complete_construction`` both call ``finalize_new_building``,
    so this must not spawn twice on the same host.
    """
    if not is_unit_spawn_host(host):
        return
    if spawn_immediate_enabled(host):
        if getattr(host, "_unit_spawn_time", None) is not None:
            return
        spawn_unit_at_host(host, 1, notify=notify)
        world = getattr(getattr(host, "player", None), "world", None)
        if world is None:
            world = getattr(host, "world", None)
        host._unit_spawn_time = getattr(world, "time", 0) if world is not None else 0
        return
    fill_spawn_host(host, notify=notify)


def tick_unit_spawns(world):
    if world is None:
        return
    for player in world.players:
        if not getattr(player, "is_playing", True):
            continue
        for unit in list(getattr(player, "units", ())):
            if not is_unit_spawn_host(unit) or unit.hp <= 0:
                continue
            if count_spawned_on_square(unit) >= spawn_host_cap(unit):
                continue
            player_cap = spawn_player_cap(unit)
            if player_cap and count_spawned_for_player(unit) >= player_cap:
                continue
            interval = spawn_host_interval(unit)
            last = getattr(unit, "_unit_spawn_time", None)
            if last is None:
                # migrate legacy timer attribute if present
                last = getattr(unit, "_larva_spawn_time", None)
            if last is None:
                # First tick only: spawn if immediate and square still empty
                # (init may already have spawned via finalize_new_building).
                if spawn_immediate_enabled(unit) and count_spawned_on_square(unit) == 0:
                    spawn_unit_at_host(unit, 1)
                unit._unit_spawn_time = world.time
                continue
            if world.time - last >= interval:
                if spawn_unit_at_host(unit, 1):
                    unit._unit_spawn_time = world.time


# Backward-compatible aliases (StarCraft hatchery/larva naming)
hatchery_larva_cap = spawn_host_cap
hatchery_larva_spawn_interval = spawn_host_interval
count_larva_on_square = count_spawned_on_square
spawn_larva_at_hatchery = spawn_unit_at_host
fill_hatchery_larva = fill_spawn_host
tick_hatchery_larva = tick_unit_spawns


def addon_build_target_coords(host, building_type, place):
    x, y = addon_slot_coords(host)
    if place is None:
        return x, y
    airground_type = getattr(building_type, "airground_type", "ground")
    found = place.find_free_space(airground_type, x, y)
    if found[0] is not None:
        return found
    return x, y
