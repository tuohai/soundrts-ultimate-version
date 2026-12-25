"""Adapt shared campaign ``N.txt`` maps for solo vs co-op play.

Co-op authoring tools (e.g. ``tools/generate_raynor_coop_maps.py``) bake co-op
layout and enemy intensification into the on-disk map. Solo campaign must strip
those artifacts at load time so difficulty comes from ``coop_difficulty.py``
(``difficulty`` / ``coop_difficulty`` + player count), not from map file edits.
"""
from __future__ import annotations

import math
import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .mapfile import Map

INT_RE = re.compile(r"^[0-9]+$")
GRID_REF_RE = re.compile(r"^[a-z][0-9]+$", re.IGNORECASE)

COOP_MARKER = "; co-op: 1-2 human allies (AoE-style cooperative campaign)"
PARTNER_ECONOMY_MARKER = "; co-op symmetric partner economy"
SOLO_PINNED_START_MARKER = "; solo: keep pinned start"
SOLO_NO_DEINTENSIFY_MARKER = "; solo: do not deintensify"

ALLIANCE_TRIGGERS = frozenset(
    {
        "trigger player1 (timer 0) (alliance 1)",
        "trigger player2 (timer 0) (alliance 1)",
        "trigger computers (timer 0) (alliance 2)",
    }
)


def is_coop_authored_map(definition: str) -> bool:
    return COOP_MARKER in definition or "nb_players_max 2" in definition


def _is_generated_coop_alliance_block(lines: list[str], i: int) -> bool:
    """Return True when lines[i:i+3] is the generator's co-op alliance block.

    The co-op map generator emits exactly three opening alliance triggers::

        trigger player1 (timer 0) (alliance 1)
        trigger player2 (timer 0) (alliance 1)
        trigger computers (timer 0) (alliance 2)

    Hand-authored AoE2 chapters also use ``trigger player1 (timer 0)
    (alliance 1)`` for the human slot while placing *objectives* in the same
    trigger list.  Deleting it unconditionally removed the objective block in
    Attila the Hun ch. 1 and several other campaigns, so solo play showed no
    objectives on F9.  Only the complete generated block may be stripped.
    """
    return (
        i + 2 < len(lines)
        and all(lines[i + j].strip() in ALLIANCE_TRIGGERS for j in range(3))
        and {lines[i + j].strip() for j in range(3)} == ALLIANCE_TRIGGERS
    )




def _is_grid_ref(token: str) -> bool:
    return bool(GRID_REF_RE.match(token.strip()))


def _deintensify_computer_only_line(line: str) -> str:
    """Reverse ``intensify_computer_only_line`` (×1.5 ceil) from co-op map tool."""
    parts = line.split()
    if len(parts) < 3 or parts[0] != "computer_only":
        return line
    i = 1
    while i < len(parts) and INT_RE.match(parts[i]):
        i += 1
    if i >= len(parts):
        return line

    prefix = parts[:i]
    items = parts[i:]
    out_items: list[str] = []
    pending_count: int | None = None

    def flush_unit(unit_tok: str) -> None:
        nonlocal pending_count
        count = pending_count if pending_count is not None else 1
        pending_count = None
        new_count = max(1, int(round(count / 1.5)))
        if new_count > 1:
            out_items.append(str(new_count))
        out_items.append(unit_tok)

    for tok in items:
        if tok in ("neutral", "non_neutral"):
            out_items.append(tok)
            continue
        if _is_grid_ref(tok):
            out_items.append(tok)
            continue
        if tok.startswith("-"):
            out_items.append(tok)
            continue
        if INT_RE.match(tok):
            pending_count = int(tok)
            continue
        flush_unit(tok)

    return " ".join(prefix + out_items)


def _restore_player_start_values(line: str) -> str:
    parts = line.split()
    if not parts or parts[0] != "player" or len(parts) < 3:
        return line
    if not (INT_RE.match(parts[1]) and INT_RE.match(parts[2])):
        return line
    try:
        res = max(5, int(round(int(parts[1]) / 1.6)))
        pop = max(5, int(round(int(parts[2]) / 1.6)))
    except ValueError:
        return line
    return f"player {res} {pop} " + " ".join(parts[3:])


def _restore_resource_amount(line: str) -> str:
    parts = line.split()
    if len(parts) < 3 or parts[0] not in ("goldmines", "woods"):
        return line
    if not INT_RE.match(parts[1]):
        return line
    try:
        amount = max(1, int(round(int(parts[1]) / 1.75)))
    except ValueError:
        return line
    return f"{parts[0]} {amount} " + " ".join(parts[2:])


def adapt_definition_for_solo(definition: str) -> str:
    """Strip co-op-only map edits so solo uses baseline layout/enemy counts.

    Only maps produced by the Raynor co-op generator carry the numeric
    multipliers (player start values x1.6, resource amounts x1.75, enemy
    garrisons x1.5) that the ``_restore_*`` helpers below reverse.  A map
    that merely declares ``nb_players_max 2`` (e.g. a hand-authored AoE2
    campaign chapter with an added partner slot) must keep its numbers
    verbatim: dividing them would corrupt the solo chapter.
    """
    if not is_coop_authored_map(definition):
        return definition

    generated = COOP_MARKER in definition
    no_deintensify = SOLO_NO_DEINTENSIFY_MARKER in definition
    lines = definition.splitlines()
    out: list[str] = []
    player_kept = False
    skip_partner_block = False

    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if stripped.startswith("nb_players_min ") or stripped.startswith("nb_players_max "):
            i += 1
            continue
        # Only generated co-op maps randomise starts; hand-authored campaign
        # chapters use ``random_starts 0`` to pin the player to ``a1``.
        # Removing it here sends the player to the partner slot with the
        # faction's generic fallback army (3 peasants + scout), which is
        # militarily meaningless in scenarios like Attila ch. 1.
        # A chapter that explicitly pins its start (see the ``; solo: keep
        # pinned start`` marker in Raynor ch. 28) must keep ``random_starts 0``
        # so puzzle items and spawn-specific triggers stay reachable.
        keep_pinned_start = SOLO_PINNED_START_MARKER in definition
        if generated and stripped.startswith("random_starts ") and not (
            keep_pinned_start and stripped == "random_starts 0"
        ):
            i += 1
            continue
        if _is_generated_coop_alliance_block(lines, i):
            i += 3
            continue
        if stripped.startswith("; co-op duo version;"):
            i += 1
            continue
        if stripped.startswith("; solo:") or stripped.startswith("; co-op"):
            i += 1
            continue
        if stripped.startswith("; co-op alliances at start"):
            i += 1
            continue

        if stripped == PARTNER_ECONOMY_MARKER:
            skip_partner_block = True
            i += 1
            continue
        if skip_partner_block:
            if stripped.startswith("; ") or stripped.startswith("player "):
                skip_partner_block = False
            elif stripped.startswith("woods ") or stripped.startswith("additional_meadows "):
                i += 1
                continue
            else:
                skip_partner_block = False

        if stripped.startswith("trigger player2 ("):
            i += 1
            continue

        if stripped.startswith("player "):
            if player_kept:
                i += 1
                continue
            player_kept = True
            out.append(_restore_player_start_values(line) if generated else line)
            i += 1
            continue

        if stripped.startswith("computer_only "):
            out.append(
                _deintensify_computer_only_line(line)
                if generated and not no_deintensify
                else line
            )
            i += 1
            continue

        if stripped.startswith("goldmines ") or stripped.startswith("woods "):
            out.append(_restore_resource_amount(line) if generated else line)
            i += 1
            continue

        out.append(line)
        i += 1

    result = "\n".join(out)
    if definition.endswith("\n"):
        result += "\n"
    return result


def map_for_solo_campaign(map_: "Map") -> "Map":
    """Return a ``Map`` copy whose definition is adapted for single-player."""
    from .mapfile import Map

    adapted_def = adapt_definition_for_solo(map_.definition or "")
    if adapted_def == (map_.definition or ""):
        return map_

    solo = Map()
    solo.name = map_.name
    solo.buffer_name = map_.buffer_name
    solo.resources = map_.resources
    solo.definition = adapted_def
    solo._load_header()
    solo.buffer = adapted_def.encode("utf-8", errors="replace")
    return solo
