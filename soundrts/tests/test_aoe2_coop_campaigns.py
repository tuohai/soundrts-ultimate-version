# -*- coding: utf-8 -*-
"""AoE2 co-op campaign regression tests (phase 3).

The AoE2 campaigns share ONE map file per chapter between solo and co-op
(AoE2 DE style: no ``N.coop.txt``).  These tests guard the three pieces
that make that work:

* ``campaign.txt`` declares ``coop_campaign 1`` and a curated chapter
  whitelist (``coop_missions``) instead of opening everything;
* every whitelisted chapter map has a second player slot, a second
  ``player`` spawn line, and a ``trigger player2 (timer 0) (alliance 1)``;
* solo loading of those maps keeps the original numbers (the
  Raynor-specific co-op de-intensification must not touch AoE2 maps).
"""
from __future__ import annotations

from pathlib import Path

import pytest

from soundrts.campaign import Campaign, ensure_chapter_map
from soundrts.campaign_map_mode import adapt_definition_for_solo
from soundrts.lib.resource import res

ROOT = Path(__file__).resolve().parents[2]
AOE2_SINGLE = ROOT / "mods" / "aoe2" / "single"

COOP_CAMPAIGNS = {
    "William Wallace": {6, 7},
    "Joan of Arc": {2, 5},
    "El Cid": {2, 6},
}


@pytest.fixture(scope="module")
def aoe2_campaigns():
    saved_mods = res.mods
    res.set_mods("aoe2")
    try:
        yield {c.name: c for c in res.campaigns()}
    finally:
        # Leaving the mod active pollutes every later module's style/rules
        # (e.g. test_stat_tts_names then reads AoE2 titles instead of base).
        res.set_mods(saved_mods)


@pytest.mark.parametrize("name,expected", sorted(COOP_CAMPAIGNS.items()))
def test_campaign_declares_curated_coop_chapters(aoe2_campaigns, name, expected):
    campaign = aoe2_campaigns[name]
    assert campaign.supports_coop() is True
    assert campaign.coop_campaign is True
    assert campaign.coop_intro == frozenset({0})
    assert campaign.coop_missions == frozenset(expected)


@pytest.mark.parametrize("name,expected", sorted(COOP_CAMPAIGNS.items()))
def test_no_duplicated_coop_map_files(name, expected):
    """Co-op must reuse the solo ``N.txt``: no parallel ``N.coop.txt``."""
    coop_files = list((AOE2_SINGLE / name).glob("*.coop.txt"))
    assert coop_files == []


@pytest.mark.parametrize("name,chapters", sorted(COOP_CAMPAIGNS.items()))
def test_coop_chapter_maps_have_two_player_slots(aoe2_campaigns, name, chapters):
    campaign = aoe2_campaigns[name]
    for n in sorted(chapters):
        chapter = campaign.chapter(n)
        assert chapter is not None, f"{name} has no chapter {n}"
        mission_map = ensure_chapter_map(chapter)
        definition = mission_map.definition
        assert mission_map.nb_players_max == 2, f"{name}/{n} must allow 2 players"
        assert "random_starts 0" in definition, (
            f"{name}/{n} must pin spawn slots (asymmetric story units)"
        )
        player_lines = [
            line for line in definition.splitlines() if line.strip().startswith("player ")
        ]
        assert len(player_lines) == 2, (
            f"{name}/{n} needs exactly two ``player`` spawn lines, got {len(player_lines)}"
        )
        assert "trigger player2 (timer 0) (alliance 1)" in definition, (
            f"{name}/{n} must put player2 in the human team"
        )


@pytest.mark.parametrize("name,chapters", sorted(COOP_CAMPAIGNS.items()))
def test_non_selected_chapters_stay_solo(aoe2_campaigns, name, chapters):
    campaign = aoe2_campaigns[name]
    for chapter in campaign.chapters:
        if chapter.number in chapters or chapter.number == 0:
            continue
        if not hasattr(chapter, "map"):
            continue
        assert ensure_chapter_map(chapter).nb_players_max == 1, (
            f"{name}/{chapter.number} is not in coop_missions and must stay solo"
        )


def test_solo_adapt_keeps_aoe2_numbers_verbatim(aoe2_campaigns):
    """The Raynor co-op reversals (x1.6 / x1.75 / x1.5) must not touch AoE2 maps.

    AoE2 co-op chapters are hand-authored: their player start values,
    resource amounts and enemy garrisons are the authored numbers.  A map
    that merely declares ``nb_players_max 2`` (without the Raynor co-op
    marker) must be returned with its numeric lines unchanged.
    """
    campaign = aoe2_campaigns["William Wallace"]
    raw = ensure_chapter_map(campaign.chapter(6)).definition
    assert "co-op: 1-2 human allies" not in raw
    solo = adapt_definition_for_solo(raw)
    solo_lines = solo.splitlines()
    first_player = next(
        line for line in raw.splitlines() if line.strip().startswith("player ")
    )
    assert first_player in solo_lines, "solo adapt changed the main player line"
    for line in raw.splitlines():
        if line.strip().startswith(("goldmines ", "woods ", "computer_only ")):
            assert line in solo_lines, f"solo adapt changed: {line}"
    assert "nb_players_max" not in solo
    assert "trigger player2 (" not in solo


def test_coop_faction_is_applied_to_every_slot():
    """``ServerGame._apply_coop_map_faction`` pins the map's player_faction."""
    from soundrts.serverroom import Game

    source = (ROOT / "soundrts" / "serverroom.py").read_text(encoding="utf-8")
    assert "_apply_coop_map_faction" in source
    block = source.split("def _apply_coop_map_faction")[1].split("\n    def ")[0]
    assert "player_faction" in block
    assert "p.faction = faction" in block
    # called from the co-op start path
    start_block = source.split("def _start(self)")[1].split("\n    def ")[0]
    assert "self._apply_coop_map_faction()" in start_block


def test_el_cid_chapters_keep_their_player_faction():
    """El Cid switches civilisation between chapters; each map pins its own."""
    expected = {2: "spanish", 4: "saracens", 6: "spanish"}
    for n, faction in expected.items():
        text = (AOE2_SINGLE / "El Cid" / f"{n}.txt").read_text(encoding="utf-8")
        assert f"player_faction {faction}" in text, (
            f"El Cid/{n}.txt must pin player_faction {faction}"
        )
