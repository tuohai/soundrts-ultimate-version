"""Generic rules-driven hero primary attributes (Strength / Agility / Intelligence,
or any author-chosen names) for Warcraft III-like heroes.

Rules syntax::

    def paladin
    class soldier
    attribute strength 22 2
    attribute agility 14 1
    attribute intelligence 16 3
    attr_bonus strength hp_max 25 mdg 1
    attr_bonus agility mdf 1
    attr_bonus intelligence mana_max 15
    xp_thresholds 200 500 900 1400
    is_revivable 1
    revival_time 40
    revival_cost 100 0 0

At each level-up, every ``attribute <name> <base> <per_level>`` increases by
``per_level``, then each ``attr_bonus <name> <stat> <amount>`` line grants the
cumulative delta ``(current_value - base) * amount`` on top of any previously
applied attribute bonus (idempotent, deterministic, works with save/load).

``revival_cost`` is paid from the player's stock when a revivable hero's corpse
resurrects; if the player cannot pay, the corpse remains until they can.

No attribute names or game concepts are hardcoded in the engine.
"""
from .lib.nofloat import PRECISION
from .lib.log import warning


def get_attribute_specs(entity):
    """Parse ``attribute`` rows on the unit class into ``{name: (base, per_level)}``."""
    specs = {}
    cls = type(entity)
    for row in (getattr(cls, "hero_attributes", None) or getattr(cls, "attribute", None) or ()):
        if len(row) >= 3:
            try:
                specs[str(row[0])] = (float(row[1]), float(row[2]))
            except (TypeError, ValueError):
                warning("invalid attribute row in %s: %r", cls.__name__, row)
    return specs


def get_attribute_bonuses(entity):
    """Parse ``attr_bonus`` rows into ``{name: [(stat, amount), ...]}``."""
    bonuses = {}
    cls = type(entity)
    for row in (getattr(cls, "hero_attribute_bonuses", None) or getattr(cls, "attr_bonus", None) or ()):
        if len(row) >= 3:
            name = str(row[0])
            for stat, amount in zip(row[1::2], row[2::2]):
                try:
                    bonuses.setdefault(name, []).append((str(stat), float(amount)))
                except (TypeError, ValueError):
                    warning("invalid attr_bonus row in %s: %r", cls.__name__, row)
    return bonuses


def _numeric(value):
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0.0


def apply_attribute_bonuses(unit):
    """Recompute derived stats from the unit's current primary attributes."""
    specs = get_attribute_specs(unit)
    bonuses = get_attribute_bonuses(unit)
    if not specs or not bonuses:
        return
    applied = getattr(unit, "_attr_bonus_applied", None)
    if applied is None:
        applied = {}
        unit._attr_bonus_applied = applied
    for name, values in specs.items():
        base, _per_level = values
        current = _numeric(getattr(unit, "hero_attr_values", {}).get(name, base))
        delta = current - base
        rows = bonuses.get(name, ())
        old_delta = applied.get(name, 0.0)
        diff = delta - old_delta
        if not diff:
            continue
        for stat, amount in rows:
            cur = _numeric(getattr(unit, stat, 0))
            # PRECISION-scaled stats use x1000 integers; plain int stats (e.g.
            # population_cost) are stored directly.  Scale increments by the
            # same factor as the current value's magnitude when needed.
            scale = PRECISION if abs(cur) >= PRECISION else 1
            inc = int(round(amount * diff * scale))
            setattr(unit, stat, cur + inc)
            if stat == "hp_max":
                unit.hp = min(unit.hp + inc, getattr(unit, "hp_max", unit.hp))
            elif stat == "mana_max":
                unit.mana = min(unit.mana + inc, getattr(unit, "mana_max", unit.mana))
        applied[name] = delta
    unit.hero_attr_values = {n: _numeric(getattr(unit, "hero_attr_values", {}).get(n, v[0])) for n, v in specs.items()}


def on_level_up(unit):
    """Called by ``apply_level_stat_bonuses`` once per level gained."""
    specs = get_attribute_specs(unit)
    if not specs:
        return
    values = dict(getattr(unit, "hero_attr_values", None) or {})
    for name, (base, per_level) in specs.items():
        values[name] = _numeric(values.get(name, base)) + per_level
    unit.hero_attr_values = values
    apply_attribute_bonuses(unit)


def on_spawn(unit):
    """Initialise attribute values when a hero is created."""
    specs = get_attribute_specs(unit)
    if not specs:
        return
    unit.hero_attr_values = {name: base for name, (base, _pl) in specs.items()}
    unit._attr_bonus_applied = {}
    apply_attribute_bonuses(unit)


def can_pay_revival_cost(player, unit):
    cost = getattr(type(unit), "revival_cost", None) or ()
    if not cost:
        return True
    n = len(player.resources)
    for i, amount in enumerate(cost):
        if i >= n:
            break
        if player.resources[i] < amount:
            return False
    return True


def pay_revival_cost(player, unit):
    cost = getattr(type(unit), "revival_cost", None) or ()
    for i, amount in enumerate(cost):
        if i < len(player.resources):
            player.resources[i] -= amount
    try:
        player.notify("resources_update")
    except Exception:
        pass
