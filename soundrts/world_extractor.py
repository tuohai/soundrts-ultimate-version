"""Extractor buildings that deplete a deposit reserve (StarCraft-style gas).

Keywords (rules.txt):
  is_an_extractor 1          — building consumes a transferred deposit reserve
  depleted_production_qty N  — per-trip yield after the reserve hits 0 (0 = stop)
  deposit_volume N           — default reserve on the deposit type (map qty ``1`` = use this)

StarCraft gas extractors: workers gather from the building (qty from rules;
SC2 uses extraction_qty 4 / depleted 2). Geyser reserve is on ``source_qty``.
Prefer ``auto_production 0`` so trips debit the reserve directly via
Building.extract_resource. ``gather_slots 3`` caps concurrent extractors
(4th waits) like SC gas saturation.

Related: requires_deposit, resource_type, extraction_qty, is_gather, gather_slots.
"""

from .lib.nofloat import PRECISION


def resolve_deposit_source_qty(deposit):
    """Return the display-unit reserve to transfer onto an extractor building."""
    qty = getattr(deposit, "qty", 0) or 0
    display = qty // PRECISION if qty else 0
    default_vol = int(getattr(deposit, "deposit_volume", 0) or 0)
    # Map convention: ``geyser 1`` is a build-site marker; use deposit_volume.
    if display <= 1 and default_vol > 0:
        return default_vol
    if display > 0:
        return display
    return default_vol


def transfer_extractor_source(building, deposit):
    """Copy deposit reserves onto the building, then caller deletes the deposit."""
    if not getattr(building, "is_an_extractor", 0):
        return
    source = resolve_deposit_source_qty(deposit)
    building.source_qty = source
    building.source_qty_max = source
    # Mirror reserve onto resource_qty so trip gather / UI see remaining gas.
    building.resource_qty = source
    building._resource_qty_frac = 0
    if source > 0:
        building.notify(f"source_qty_update,{source}")
        building.notify(f"qty_update,{source}")


def extractor_source_ready(building):
    """True once the deposit reserve has been transferred onto the building."""
    return getattr(building, "is_an_extractor", 0) and hasattr(
        building, "source_qty_max"
    )


def is_extractor_source_depleted(building):
    return extractor_source_ready(building) and getattr(building, "source_qty", 0) <= 0


def extractor_can_still_yield(building):
    """True while workers can still take trips (full or depleted rate)."""
    if not getattr(building, "is_an_extractor", 0):
        return False
    if not extractor_source_ready(building):
        return False
    if int(getattr(building, "source_qty", 0) or 0) > 0:
        return True
    return depleted_production_qty_of(building) > 0


def depleted_production_qty_of(building):
    return int(getattr(type(building), "depleted_production_qty", 0) or 0)


def gather_slots_of(target):
    """Max concurrent workers extracting from target; 0 = unlimited."""
    n = getattr(target, "gather_slots", None)
    if n is None:
        n = getattr(type(target), "gather_slots", 0)
    try:
        return int(n or 0)
    except (TypeError, ValueError):
        return 0


def worker_holds_gather_slot(unit, target):
    """True while the worker is actively extracting (occupies a gather slot)."""
    if unit is None or target is None:
        return False
    orders = getattr(unit, "orders", None) or []
    if not orders:
        return False
    order = orders[0]
    if getattr(order, "keyword", None) != "gather":
        return False
    if getattr(order, "target", None) is not target:
        return False
    return getattr(order, "mode", None) == "gather"


def count_gather_slot_holders(target, exclude=None):
    """How many workers currently occupy gather slots on ``target``."""
    if target is None:
        return 0
    place = getattr(target, "place", None)
    world = getattr(place, "world", None) if place is not None else None
    if world is None:
        world = getattr(target, "world", None)
    if world is None:
        return 0
    n = 0
    for player in getattr(world, "players", ()) or ():
        for unit in getattr(player, "units", ()) or ():
            if unit is exclude:
                continue
            if worker_holds_gather_slot(unit, target):
                n += 1
    return n


def gather_slot_available(target, unit=None):
    """True if ``unit`` may start extracting now (unlimited or free slot)."""
    slots = gather_slots_of(target)
    if slots <= 0:
        return True
    return count_gather_slot_holders(target, exclude=unit) < slots


def count_workers_assigned_to_gather_target(target, exclude=None, limit=None):
    """Workers with an active gather order aimed at ``target`` (any mode).

    ``limit`` (optional) stops the scan as soon as the count reaches it;
    callers that only compare against a cap get the same boolean answer
    for a fraction of the walk.  Without ``limit`` the exact count is
    returned, as before.
    """
    if target is None:
        return 0
    if limit is not None and limit <= 0:
        return 0
    # Direct attribute reads (try/except keeps the old getattr-default
    # behaviour for duck-typed stubs): this scans every unit of every
    # player per call and was the top getattr caller in the cw1 profile
    # (7.8M getattr calls / 2min).
    try:
        place = target.place
    except AttributeError:
        place = None
    world = None
    if place is not None:
        try:
            world = place.world
        except AttributeError:
            world = None
    if world is None:
        try:
            world = target.world
        except AttributeError:
            return 0
    if world is None:
        return 0
    try:
        players = world.players or ()
    except AttributeError:
        players = ()
    n = 0
    for player in players:
        try:
            punits = player.units or ()
        except AttributeError:
            continue
        for unit in punits:
            if unit is exclude:
                continue
            try:
                orders = unit.orders
            except AttributeError:
                continue
            if not orders:
                continue
            order = orders[0]
            try:
                if order.keyword != "gather":
                    continue
                if order.target is target:
                    n += 1
                    if limit is not None and n >= limit:
                        return n
            except AttributeError:
                continue
    return n


def assigned_counts_by_target(targets, world=None, exclude=None):
    """One-pass ``{id(target): count}`` of active gather orders.

    Equivalent to calling :func:`count_workers_assigned_to_gather_target`
    for every target, but walks every unit once instead of once per
    target.  Targets match by identity (``order.target is t``), exactly
    like the per-target counter.  ``exclude`` (a single unit) is skipped,
    mirroring the per-target counter.
    """
    counts = {}
    wanted = set()
    for t in targets or ():
        if t is not None:
            wanted.add(id(t))
            counts[id(t)] = 0
    if not wanted:
        return counts
    if world is None:
        # Resolve world the same way the per-target counter does.
        for t in targets or ():
            if t is None:
                continue
            try:
                place = t.place
            except AttributeError:
                place = None
            if place is not None:
                try:
                    world = place.world
                except AttributeError:
                    world = None
            if world is None:
                try:
                    world = t.world
                except AttributeError:
                    world = None
            if world is not None:
                break
    if world is None:
        return counts
    try:
        players = world.players or ()
    except AttributeError:
        players = ()
    for player in players:
        try:
            punits = player.units or ()
        except AttributeError:
            continue
        for unit in punits:
            if unit is exclude:
                continue
            try:
                orders = unit.orders
            except AttributeError:
                continue
            if not orders:
                continue
            order = orders[0]
            try:
                if order.keyword != "gather":
                    continue
                tgt = order.target
            except AttributeError:
                continue
            key = id(tgt)
            if key in wanted:
                counts[key] += 1
    return counts


def gather_target_wants_more_workers(target, unit=None, assigned=None):
    """AI helper: respect gather_slots/gather_max_workers when assigning workers.

    ``gather_slots`` caps how many workers may extract *simultaneously*
    (WC3 gold-mine entry == 1, SC gas == 3). ``gather_max_workers`` caps how
    many workers the AI should assign to the point in total (WC3 gold mine
    == 5): extras rotate through the single entry slot instead of piling up
    inside the mine. Manual orders may still exceed the AI cap and queue.
    """
    slots = gather_slots_of(target)
    if slots <= 0:
        slots = 0
    max_workers = gather_max_workers_of(target)
    if assigned is None:
        # No cap at all: the answer is always True and the expensive
        # all-players scan can be skipped entirely (the common case for
        # plain deposits).
        if slots <= 0 and max_workers <= 0:
            return True
        # Only the smallest cap matters for the boolean answer.
        cap = slots if max_workers <= 0 else max_workers
        assigned = count_workers_assigned_to_gather_target(
            target, exclude=unit, limit=cap
        )
    if max_workers > 0 and assigned >= max_workers:
        return False
    if slots <= 0:
        return True
    # Without an explicit worker cap, never assign more workers than slots
    # (legacy SC-gas behaviour). With a cap, rotation through the slots is
    # intentional, so only the cap above limits assignment.
    if max_workers <= 0 and assigned >= slots:
        return False
    return True


def _gather_attr_int(target, name):
    n = getattr(target, name, None)
    if n is None:
        n = getattr(type(target), name, 0)
    try:
        return int(n or 0)
    except (TypeError, ValueError):
        return 0


def gather_max_workers_of(target):
    """Max workers the AI assigns to target in total; 0 = no explicit cap."""
    return _gather_attr_int(target, "gather_max_workers")


def gather_trip_interval_ms_of(target):
    """Min ms between two entries into the same gather point; 0 = no pacing."""
    return _gather_attr_int(target, "gather_trip_interval_ms")


def gather_entry_allowed(target, unit, now_ms):
    """True if ``unit`` may enter extraction now (slot free + trip pacing).

    WC3 gold mines admit one worker at a time and pace entries so the mine
    completes at most one trip per interval (1 s inside). The pace stamps
    are stored on the deposit instance (``_last_gather_entry_ms``), shared
    by every worker targeting this exact mine instance.
    """
    if not gather_slot_available(target, unit):
        return False
    interval = gather_trip_interval_ms_of(target)
    if interval <= 0:
        return True
    # AI gather_time percent scales the extraction cadence (50 = twice as
    # fast); the entry pace must scale with it or high-difficulty AIs would
    # wait at the mine mouth for the unscaled interval.
    player = getattr(unit, "player", None) if unit is not None else None
    pct = getattr(player, "ai_gather_time_percent", 100) if player else 100
    try:
        pct = int(pct)
    except (TypeError, ValueError):
        pct = 100
    if pct != 100:
        interval = int(interval * (pct if pct > 0 else 10) / 100.0)
        if interval <= 0:
            return True
    last = getattr(target, "_last_gather_entry_ms", None)
    if last is None:
        return True
    try:
        return int(now_ms) - int(last) >= interval
    except (TypeError, ValueError):
        return True


def stamp_gather_entry(target, now_ms):
    """Record an extraction entry on ``target`` (arms the pacing gate)."""
    try:
        target._last_gather_entry_ms = int(now_ms)
    except (TypeError, ValueError):
        pass


def effective_resource_volume_max(building):
    """Buffer cap; when the source is depleted, shrink to one depleted trip."""
    base = int(getattr(building, "resource_volume_max", 0) or 0)
    if not is_extractor_source_depleted(building):
        return base
    depleted = depleted_production_qty_of(building)
    if depleted > 0:
        return depleted
    return base


def base_production_qty_for(building):
    """Class production_qty, or depleted rate when the source is empty.

    Farms carry an extra per-instance food bonus from the researched mill
    techs (AoE2 Horse Collar / Heavy Plow / Crop Rotation).  The class value
    does not know about that bonus, so it is added here.  The bonus is read
    from a dedicated attribute rather than from ``production_qty`` itself,
    because the latter also carries the player's global production bonuses,
    which are applied separately by the caller (adding them twice would
    double-count them).
    """
    unit_class = type(building)
    if is_extractor_source_depleted(building):
        return depleted_production_qty_of(building)
    farm_bonus = int(getattr(building, "_farm_food_bonus_granted", 0) or 0)
    base = int(getattr(building, "_farm_base_production_qty", 0) or 0)
    if base <= 0:
        base = int(getattr(unit_class, "production_qty", 0) or 0)
    if base <= 0:
        # No class value: fall back to the instance value (minus the farm
        # bonus, which is added back below).
        base = max(
            0, int(getattr(building, "production_qty", 0) or 0) - farm_bonus
        )
    return base + farm_bonus


def apply_extractor_production(building, requested_qty):
    """Debit the source reserve and return the actual display qty to produce.

    When the reserve is empty, returns ``depleted_production_qty`` (may be 0).
    """
    if not extractor_source_ready(building):
        return requested_qty

    source = int(getattr(building, "source_qty", 0) or 0)
    if source > 0:
        actual = min(max(0, int(requested_qty)), source)
        building.source_qty = source - actual
        building.notify(f"source_qty_update,{building.source_qty}")
        if building.source_qty <= 0:
            building.source_qty = 0
            building.notify("source_depleted")
            depleted = depleted_production_qty_of(building)
            building.production_qty = depleted
            vol = effective_resource_volume_max(building)
            if vol > 0 and getattr(building, "resource_qty", 0) > vol:
                building.resource_qty = vol
                building.notify(f"qty_update,{building.resource_qty}")
        return actual

    return depleted_production_qty_of(building)
