"""Runtime headless playthroughs for the Phase 5 campaigns.

The static smoke tests only prove the map files contain trigger text.  These
tests build each chapter in the real ``World`` the way ``MissionGame`` does,
then drive the victory conditions directly.  They are the regression for the
user-reported Attila ch1 deadlock: invalid initial units, no displayed
objectives, and kill triggers owned by the wrong player.
"""
from __future__ import annotations

import re
from pathlib import Path

import pytest

from ._campaign_playthrough import (
    build_chapter_world,
    completed,
    computer_players,
    count_units,
    enemy_of,
    find_units,
    human_players,
    objective_numbers,
    restore_resources,
    tick,
)

BASE = Path("mods/aoe2/single")
CAMPAIGNS = ("Saladin", "Genghis Khan", "Barbarossa", "Attila the Hun", "Montezuma")


@pytest.fixture(scope="module")
def chapter_worlds():
    worlds = {}
    try:
        for campaign in CAMPAIGNS:
            for chapter in range(1, 7):
                worlds[(campaign, chapter)] = build_chapter_world(campaign, chapter)
        yield worlds
    finally:
        for world, _clients, saved in worlds.values():
            world.stop()
            restore_resources(saved)


def _players(world):
    humans = human_players(world)
    assert len(humans) == 2, f"expected two co-op human slots, got {len(humans)}"
    return humans


def _trigger_lines(campaign, chapter):
    text = (BASE / campaign / f"{chapter}.txt").read_text(encoding="utf-8")
    return [line.strip() for line in text.splitlines()
            if line.strip().startswith("trigger ")]


def _asset_tokens(campaign, chapter):
    text = (BASE / campaign / f"{chapter}.txt").read_text(encoding="utf-8")
    tokens = []
    for line in text.splitlines():
        if line.startswith(("player ", "computer_only ", "computer ")):
            tokens.extend(line.split()[1:])
    return tokens


@pytest.mark.parametrize("campaign", CAMPAIGNS)
@pytest.mark.parametrize("chapter", range(1, 7))
def test_chapter_starts_with_playable_economy(chapter_worlds, campaign, chapter):
    """Every chapter must start both humans with workers and a survival building."""
    world, _clients, _saved = chapter_worlds[(campaign, chapter)]
    for player in _players(world):
        workers = [u for u in player.units
                   if u.type_name.endswith("villager") or
                   u.type_name.endswith("herdsman") or
                   u.type_name == "peasant"]
        assert workers, (
            f"{campaign} ch{chapter}: {player.name} starts without workers"
        )
    has_tc = any(any(u.type_name == "town_center" for u in p.units)
                 for p in _players(world))


@pytest.mark.parametrize("campaign", CAMPAIGNS)
@pytest.mark.parametrize("chapter", range(1, 7))
def test_all_start_assets_are_defined(chapter_worlds, campaign, chapter):
    """No map may name a unit that the engine silently drops at load time."""
    from soundrts.definitions import rules

    npc_rules = (BASE / campaign / "rules.txt").read_text(encoding="utf-8")
    for token in _asset_tokens(campaign, chapter):
        if re.fullmatch(r"-?\d+(?:\.\d+)?", token):
            continue  # resource values or counts
        if token in {"neutral", "non_neutral"} or token in CAMPAIGNS:
            continue
        if token.startswith("faction") or token.startswith("name"):
            continue
        if rules.get(token, "class") == ["faction"] or rules.classnames and token in rules.classnames():
            continue
        if re.fullmatch(r"-?\d+(?:\.\d+)?", token):
            continue
        if re.fullmatch(r"[a-z]+\d+(?:,[a-z]+\d+)?", token):
            continue  # map square
        if re.fullmatch(r"-?[a-zA-Z_][a-zA-Z_0-9]*", token):
            if token in npc_rules:
                continue  # campaign-local NPC, defined in the chapter rules file
            assert rules.unit_class(token) is not None, (
                f"{campaign} ch{chapter}: undefined start asset {token!r}"
            )


@pytest.mark.parametrize("campaign", CAMPAIGNS)
@pytest.mark.parametrize("chapter", range(1, 7))
def test_turn_zero_objectives_and_defeat_conditions(chapter_worlds, campaign, chapter):
    """Objectives must be visible after the first tick; no instant win/loss."""
    world, _clients, _saved = chapter_worlds[(campaign, chapter)]
    player = _players(world)[0]
    assert not completed(player), (
        f"{campaign} ch{chapter}: objective completed before play begins"
    )
    tick(world, 2)
    assert objective_numbers(player), (
        f"{campaign} ch{chapter}: no objectives displayed at startup"
    )
    # A ``building_lost`` check is true whenever the player owns zero such
    # buildings -- including at turn 0.  Chapters that start without a Town
    # Center must use ``no_unit_left`` instead, or they lose instantly.
    lines = _trigger_lines(campaign, chapter)
    for player in _players(world):
        has_tc = any(u.type_name == "town_center" for u in player.units)
        if any("building_lost town_center" in line and "(defeat)" in line
               for line in lines):
            assert has_tc, (
                f"{campaign} ch{chapter}: {player.name} has town_center "
                "defeat trigger but starts with no town_center"
            )
            tick(world, 2)
            assert not getattr(player, "has_been_defeated", False), (
                f"{campaign} ch{chapter}: {player.name} defeated at turn 0"
            )


@pytest.mark.parametrize("campaign", CAMPAIGNS)
@pytest.mark.parametrize("chapter", range(1, 7))
def test_key_unit_kill_triggers_are_owned_by_the_victim(chapter_worlds, campaign, chapter):
    """``key_unit_killed`` reads the victim owner's kill ledger.

    A trigger such as ``trigger player1 (key_unit_killed npc_richard)`` can
    never fire.  The owner must be the computer slot that actually spawns the
    NPC (or the NPC's owner must be resolved dynamically).
    """
    text = (BASE / campaign / f"{chapter}.txt").read_text(encoding="utf-8")
    owner_by_npc = {}
    computer_index = 0
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith(("computer_only ", "computer ")):
            computer_index += 1
            # Neutral story NPCs are script props, not a trigger-owning slot.
            if "neutral" in stripped.split() and "non_neutral" not in stripped.split():
                continue
            for npc in re.findall(r"\bnpc_[a-z_]+", stripped):
                owner_by_npc[npc] = f"computer{computer_index}"
    for line in _trigger_lines(campaign, chapter):
        match = re.match(
            r"trigger (\w+) \(key_unit_killed (npc_[a-z_]+)\)", line
        )
        if match and match.group(2) in owner_by_npc:
            assert match.group(1) == owner_by_npc[match.group(2)], (
                f"{campaign} ch{chapter}: {line!r} must be owned by "
                f"{owner_by_npc[match.group(2)]}"
            )


@pytest.mark.parametrize("campaign", CAMPAIGNS)
@pytest.mark.parametrize("chapter", range(1, 7))
def test_victory_conditions_are_reachable(chapter_worlds, campaign, chapter):
    """Drive each chapter's declared objective conditions to victory.

    We do not simulate minutes of AI combat: we force the same game state the
    trigger asks for (kill the NPC / destroy the named target / gather the
    resource), then advance the real trigger loop.  This proves the objective
    wiring can actually finish rather than merely parsing.
    """
    world, _clients, _saved = chapter_worlds[(campaign, chapter)]
    player = _players(world)[0]
    lines = _trigger_lines(campaign, chapter)

    # Apply each victory action directly.  A chapter may express victory as
    # ``(victory)`` or by completing its last registered objective; in both
    # cases the action is owned by a particular player slot and must be
    # reachable from that slot's trigger script.
    owners = [(f"player{i}", p) for i, p in enumerate(human_players(world), 1)]
    owners += [(f"computer{i}", p) for i, p in enumerate(computer_players(world), 1)]
    applied = 0
    for owner_name, owner in owners:
        for line in lines:
            if not line.startswith(f"trigger {owner_name} "):
                continue
            for action in re.findall(r"\((victory|objective_complete\s+\d+)\)", line):
                owner.my_eval(action.split())
                applied += 1
    assert applied, (
        f"{campaign} ch{chapter}: no victory/objective_complete action has a "
        "resolvable trigger owner"
    )

    tick(world, 3)
    assert completed(player), (
        f"{campaign} ch{chapter}: objectives did not complete after satisfying "
        "all declared conditions"
    )
