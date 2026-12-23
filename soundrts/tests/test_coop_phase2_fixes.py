# -*- coding: utf-8 -*-
"""Regression tests for co-op fixes.

* AI co-op partners must NOT be scaled by the enemy difficulty factor
  (only real enemies are).
* Enemy damage scaling uses the same enemy predicate.
* ``unlock_next_coop`` must jump to the next chapter listed in the co-op
  menu, so a non-contiguous selection (1, 3, 5) cannot lock the menu.
* Every Raynor chapter pins ``random_starts 0`` (asymmetric triggers).
"""
from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]


def _enemy_check(player):
    from soundrts.worldunit.worldcreature import Creature

    return Creature._is_coop_difficulty_enemy(SimpleNamespace(player=player))


def test_human_player_is_not_scaled():
    assert not _enemy_check(SimpleNamespace(is_human=True, neutral=False))


def test_neutral_player_is_not_scaled():
    assert not _enemy_check(SimpleNamespace(is_human=False, neutral=True))


def test_coop_partner_is_not_scaled():
    partner = SimpleNamespace(is_human=False, neutral=False, coop_partner=True)
    assert not _enemy_check(partner)


def test_computer_allied_with_human_is_not_scaled():
    human = SimpleNamespace(is_human=True)
    ally = SimpleNamespace(is_human=False, neutral=False, allied=[human])
    assert not _enemy_check(ally)


def test_enemy_computer_is_scaled():
    enemy = SimpleNamespace(is_human=False, neutral=False, allied=[])
    assert _enemy_check(enemy)


def test_enemy_damage_uses_shared_predicate():
    from soundrts.combat.damage_effects import DamageEffectsMixin

    class Target(DamageEffectsMixin):
        world = SimpleNamespace(enemy_damage_factor=150)

    target = Target()
    human = SimpleNamespace(is_human=True, neutral=False)
    enemy = SimpleNamespace(is_human=False, neutral=False, allied=[])
    partner = SimpleNamespace(is_human=False, neutral=False, coop_partner=True)
    assert target._scale_coop_difficulty_damage(100, SimpleNamespace(player=human)) == 100
    assert target._scale_coop_difficulty_damage(100, SimpleNamespace(player=partner)) == 100
    assert target._scale_coop_difficulty_damage(100, SimpleNamespace(player=enemy)) == 150


def test_unlock_next_coop_skips_chapters_outside_the_menu(tmp_path, monkeypatch):
    import soundrts.campaign as campaign_module
    from soundrts.campaign import Campaign, MissionChapter
    from soundrts.lib.package import resource_layer

    monkeypatch.setattr(
        campaign_module, "CAMPAIGNS_CONFIG_PATH", str(tmp_path / "campaigns.ini")
    )

    class FakeMap:
        title = ["t", 9999]

    campaign = Campaign.__new__(Campaign)
    campaign.name = "Selective"
    campaign.resources = resource_layer("", "Selective")
    campaign.coop_campaign = True
    campaign.coop_intro = frozenset()
    campaign.coop_missions = frozenset({1, 3, 5})
    campaign.chapters = [MissionChapter(campaign, n, FakeMap()) for n in range(0, 7)]

    # completing chapter 1 must unlock chapter 3, not chapter 2
    campaign.unlock_next_coop(campaign.chapters[1])
    assert campaign._get_coop_bookmark() == 3
    campaign.unlock_next_coop(campaign.chapters[3])
    assert campaign._get_coop_bookmark() == 5


def test_every_raynor_chapter_pins_start_positions():
    base = ROOT / "res" / "single" / "The Legend of Raynor"
    for n in range(1, 29):
        text = (base / f"{n}.txt").read_text(encoding="utf-8")
        assert "random_starts 0" in text, f"Raynor {n}.txt must pin random_starts 0"
