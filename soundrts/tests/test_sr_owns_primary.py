"""When a screen reader is active, primary speech goes through AO2, not Nuance."""

from pathlib import Path
from unittest import mock


def test_tts_exposes_using_screen_reader():
    text = Path("soundrts/lib/tts.py").read_text(encoding="utf-8")
    assert "def using_screen_reader" in text
    assert "_SYSTEM_TTS_NAMES" in text


def test_speaker_setting_overrides_detection(monkeypatch):
    """Options → voice libraries → speaker: tts keeps the game voice even
    with a reader running; screen_reader always hands over."""
    import soundrts.config as config
    import soundrts.lib.tts as tts

    monkeypatch.setattr(tts, "_sr_cache", None)
    monkeypatch.setattr(tts, "_sr_cache_at", 0.0)
    monkeypatch.setattr(config, "speaker", "screen_reader")
    assert tts.using_screen_reader() is True

    monkeypatch.setattr(tts, "_sr_cache", None)
    monkeypatch.setattr(tts, "_sr_cache_at", 0.0)
    monkeypatch.setattr(config, "speaker", "tts")
    assert tts.using_screen_reader() is False


def test_game_tts_primary_delegates_to_ao2_when_sr(monkeypatch):
    import soundrts.lib.game_tts as game_tts

    calls = []

    class FakeAo2:
        @staticmethod
        def using_screen_reader():
            return True

        @staticmethod
        def speak(text, interrupt=True):
            calls.append(("speak", text, interrupt))

        @staticmethod
        def stop():
            calls.append(("stop",))

        @staticmethod
        def is_speaking():
            return False

    monkeypatch.setattr(game_tts, "nuance_tts", mock.Mock(), raising=False)
    import soundrts.lib.tts as ao2_mod

    monkeypatch.setattr(ao2_mod, "using_screen_reader", FakeAo2.using_screen_reader)
    monkeypatch.setattr(ao2_mod, "speak", FakeAo2.speak)
    monkeypatch.setattr(ao2_mod, "stop", FakeAo2.stop)
    monkeypatch.setattr(ao2_mod, "is_speaking", FakeAo2.is_speaking)

    game_tts.speak("菜单测试", interrupt=True, channel=game_tts.PRIMARY)
    assert any(c[0] == "speak" and c[1] == "菜单测试" for c in calls)
    assert game_tts.last_spoken(game_tts.PRIMARY) == "菜单测试"


def test_game_tts_secondary_does_not_delegate_to_ao2(monkeypatch):
    import soundrts.lib.game_tts as game_tts
    import soundrts.lib.tts as ao2_mod

    ao2_calls = []

    monkeypatch.setattr(ao2_mod, "using_screen_reader", lambda: True)
    monkeypatch.setattr(
        ao2_mod, "speak", lambda *a, **k: ao2_calls.append(("speak", a, k))
    )

    nuance_calls = []

    class FakeNuance:
        @staticmethod
        def is_nuance_voice(voice_id):
            return True

        @staticmethod
        def speak(*args, **kwargs):
            nuance_calls.append((args, kwargs))

        @staticmethod
        def stop():
            pass

        @staticmethod
        def set_audio_device(*_a, **_k):
            pass

        @staticmethod
        def is_speaking():
            return False

    monkeypatch.setattr(game_tts, "nuance_tts", FakeNuance, raising=False)

    import soundrts.lib.voice_libs as voice_libs

    monkeypatch.setattr(voice_libs, "load_from_config", lambda: None)
    monkeypatch.setattr(voice_libs, "get_voice", lambda ch: "nuance:test")
    monkeypatch.setattr(voice_libs, "get_rate", lambda ch: 50)
    monkeypatch.setattr(voice_libs, "get_volume", lambda ch: 80)
    monkeypatch.setattr(voice_libs, "get_pitch", lambda ch: 50)
    monkeypatch.setattr(voice_libs, "get_device", lambda ch: "default")
    monkeypatch.setattr(voice_libs, "sapi_rate_from_100", lambda r: 0)

    game_tts.set_in_match(True)
    try:
        game_tts.speak("伤亡提示", interrupt=True, channel=game_tts.SECONDARY)
        import time

        time.sleep(0.05)
    finally:
        game_tts.set_in_match(False)

    assert not ao2_calls
    assert nuance_calls or game_tts.last_spoken(game_tts.SECONDARY) == "伤亡提示"


def test_letter_digit_key_detection():
    import soundrts.lib.tts as tts

    assert tts.is_letter_or_digit_key(97)  # a
    assert tts.is_letter_or_digit_key(122)  # z
    assert tts.is_letter_or_digit_key(48)  # 0
    assert tts.is_letter_or_digit_key(57)  # 9
    assert tts.is_letter_or_digit_key(1073741922)  # KP0
    assert tts.is_letter_or_digit_key(1073741931)  # KP9
    assert not tts.is_letter_or_digit_key(13)  # Return
    assert not tts.is_letter_or_digit_key(27)  # Escape
    assert not tts.is_letter_or_digit_key(1073741881)  # KP_ENTER


def test_muzzle_cancels_reader_only_for_game_tts_speaker(monkeypatch):
    """speaker=tts + reader running: a letter keydown cancels the reader."""
    import soundrts.config as config
    import soundrts.lib.tts as tts

    import time

    cancels = []
    monkeypatch.setattr(tts, "_cancel_reader_speech", lambda: cancels.append(1))
    monkeypatch.setattr(tts, "_reader_cache", True)
    monkeypatch.setattr(tts, "_reader_cache_at", time.time())
    monkeypatch.setattr(tts, "_last_muzzle_at", 0.0)
    monkeypatch.setattr(tts, "_muzzle_until", 0.0)
    monkeypatch.setattr(config, "speaker", "tts")
    assert tts.muzzle_for_pygame_key(97, 0) is True  # a
    assert cancels

    # Ctrl chords are reader commands, not game hotkeys: leave them alone.
    cancels.clear()
    monkeypatch.setattr(tts, "_last_muzzle_at", 0.0)
    assert tts.muzzle_for_pygame_key(99, 0x0040) is False  # Ctrl+c
    assert not cancels

    # Non-letter keys do nothing.
    monkeypatch.setattr(tts, "_last_muzzle_at", 0.0)
    assert tts.muzzle_for_pygame_key(13, 0) is False
    assert not cancels


def test_muzzle_off_when_screen_reader_is_speaker(monkeypatch):
    """speaker=screen_reader: the reader owns speech, never muzzle it."""
    import soundrts.config as config
    import soundrts.lib.tts as tts

    import time

    cancels = []
    monkeypatch.setattr(tts, "_cancel_reader_speech", lambda: cancels.append(1))
    monkeypatch.setattr(tts, "_reader_cache", True)
    monkeypatch.setattr(tts, "_reader_cache_at", time.time())
    monkeypatch.setattr(tts, "_last_muzzle_at", 0.0)
    monkeypatch.setattr(config, "speaker", "screen_reader")
    assert tts.muzzle_for_pygame_key(97, 0) is False
    assert not cancels
    tts.pump_reader_muzzle()
    assert not cancels
