"""Generic rules-driven economic upkeep (Warcraft III-style income tax).

Declared in ``parameters`` (or on a ``class faction``) with::

    upkeep_tiers 50 30 80 60
    upkeep_resources resource1

``upkeep_tiers`` is a list of ``(population_threshold_percent, tax_percent)``
pairs.  On each slow update, a player's current upkeep percentage is computed
from ``used_population / available_population()``.  ``Player.store`` applies
that percentage as a deduction to *gathered* income on the listed resource
slots; starting resources, tributes and trigger grants are untouched.

The engine knows nothing about Warcraft, food or heroes — every threshold and
resource slot comes from rules.txt.
"""
from .definitions import rules, MAX_NB_OF_RESOURCE_TYPES


def _pairs(raw):
    if not raw:
        return ()
    items = [str(x) for x in raw]
    out = []
    i = 0
    while i + 1 < len(items):
        try:
            threshold = int(items[i])
            tax = int(items[i + 1])
        except ValueError:
            i += 1
            continue
        out.append((threshold, tax))
        i += 2
    return tuple(out)


def upkeep_config(player):
    """Return ``(tiers, taxed_slots)`` for *player*, or ``((), ())`` if disabled."""
    faction = getattr(player, "faction", None)
    tiers = ()
    raw_slots = None
    if faction:
        tiers = _pairs(rules.get(faction, "upkeep_tiers"))
        raw_slots = rules.get(faction, "upkeep_resources")
    if not tiers:
        tiers = _pairs(rules.get("parameters", "upkeep_tiers"))
        if raw_slots is None:
            raw_slots = rules.get("parameters", "upkeep_resources")
    if not tiers:
        return (), ()
    if raw_slots is None:
        raw_slots = ("resource1",)
    if isinstance(raw_slots, str):
        raw_slots = raw_slots.split()
    if raw_slots and isinstance(raw_slots[0], (list, tuple)):
        # ``string_list_properties`` merges repeated lines as lists of tokens
        raw_slots = [tok for row in raw_slots for tok in row]
    taxed = []
    for token in raw_slots or ():
        idx = rules.parse_resource_type(token)
        if idx is None:
            try:
                idx = int(str(token).replace("resource", "")) - 1
            except (ValueError, TypeError):
                continue
        if 0 <= idx < MAX_NB_OF_RESOURCE_TYPES and idx not in taxed:
            taxed.append(idx)
    return tiers, tuple(taxed)


def upkeep_percent(player):
    """Current upkeep tax percentage for *player* (0 = no tax)."""
    tiers, _slots = upkeep_config(player)
    if not tiers:
        return 0
    capacity = player.available_population()
    if capacity <= 0:
        return 0
    used = getattr(player, "used_population", 0)
    pct = int(used * 100 // capacity)
    tax = 0
    for threshold, value in tiers:
        if pct >= threshold:
            tax = max(tax, value)
    return max(0, min(100, tax))


def apply_upkeep_tick(player):
    """Recompute and cache ``player.upkeep_percent`` on the slow (1 s) tick."""
    tiers, _slots = upkeep_config(player)
    player.upkeep_enabled = bool(tiers)
    player.upkeep_percent = upkeep_percent(player) if tiers else 0
    return player.upkeep_percent


def tax_gathered_income(player, resource_index, qty):
    """Return the amount actually stored after upkeep on gathered income."""
    if not getattr(player, "upkeep_enabled", False):
        return qty
    tiers, slots = upkeep_config(player)
    if not tiers or resource_index not in slots:
        return qty
    tax = getattr(player, "upkeep_percent", 0)
    if tax <= 0:
        return qty
    return qty * (100 - min(100, tax)) // 100
