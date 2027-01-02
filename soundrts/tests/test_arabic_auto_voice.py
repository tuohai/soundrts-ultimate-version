"""Automatic voice selection when the interface is in Arabic."""
from __future__ import annotations

import os

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import soundrts.config as config
from soundrts.lib import game_tts, voice_libs
from soundrts.lib.resource import res


class Token:
    def __init__(self, description, language=None):
        self.description = description
        self.language = language

    def GetDescription(self):
        return self.description

    def GetAttribute(self, name):
        if self.language is None:
            raise OSError(name)
        return self.language


class Voices(list):
    @property
    def Count(self):
        return len(self)

    def Item(self, i):
        return self[i]


class SpVoice:
    def __init__(self, *tokens):
        self.tokens = Voices(tokens)
        self.Voice = tokens[0]

    def GetVoices(self):
        return self.tokens


ZIRA = Token("Microsoft Zira Desktop - English (United States)", "409")
HUIHUI = Token("Microsoft Huihui Desktop - Chinese (Simplified)", "804")
HODA = Token("Microsoft Hoda Desktop - Arabic (Egypt)", "C01")
NAMED_ONLY = Token("Some Arabic Voice")


@pytest.fixture
def ui(monkeypatch):
    def set_language(lang):
        monkeypatch.setattr(res, "language", lang)

    monkeypatch.setattr(game_tts, "_arabic_voice_installed", None)
    return set_language


@pytest.mark.parametrize("voice", [HODA, NAMED_ONLY])
def test_arabic_ui_picks_an_arabic_voice(ui, voice):
    ui("ar")
    sp = SpVoice(ZIRA, HUIHUI, voice)
    assert game_tts._apply_voice_token(sp, "auto")
    assert sp.Voice is voice


def test_other_languages_are_unchanged(ui):
    ui("fr")
    sp = SpVoice(ZIRA, HODA, HUIHUI)
    assert game_tts._apply_voice_token(sp, "auto")
    assert sp.Voice is HUIHUI


def _in_match_channel(monkeypatch, sp, secondary="auto"):
    monkeypatch.setattr(config, "secondary_voice_enabled", 1)
    monkeypatch.setattr(voice_libs, "load_from_config", lambda: None)
    monkeypatch.setitem(voice_libs._profiles["secondary"], "voice", secondary)
    monkeypatch.setattr(game_tts, "_in_match", True)
    monkeypatch.setattr(game_tts._init_event, "is_set", lambda: True)
    monkeypatch.setattr(game_tts, "_run_on_worker", lambda fn, *a, **k: fn(sp, *a))
    return game_tts.passive_channel()


def test_alerts_use_the_primary_library_without_an_arabic_voice(ui, monkeypatch):
    ui("ar")
    assert _in_match_channel(monkeypatch, SpVoice(ZIRA)) == game_tts.PRIMARY


def test_alerts_use_the_secondary_library_with_an_arabic_voice(ui, monkeypatch):
    ui("ar")
    assert _in_match_channel(monkeypatch, SpVoice(ZIRA, HODA)) == game_tts.SECONDARY


def test_a_voice_chosen_by_the_player_is_respected(ui, monkeypatch):
    ui("ar")
    channel = _in_match_channel(monkeypatch, SpVoice(ZIRA), ZIRA.description)
    assert channel == game_tts.SECONDARY


def test_other_languages_keep_the_secondary_library(ui, monkeypatch):
    ui("fr")
    assert _in_match_channel(monkeypatch, SpVoice(ZIRA)) == game_tts.SECONDARY
