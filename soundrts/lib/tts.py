"""Screen-reader TTS via accessible_output2 (争渡 / NVDA / JAWS / …).

When a dedicated screen reader is active, it takes over the game's
**primary** voice duties (menus, player ops, out-of-match alerts) so
Nuance/SAPI primary does not fight the reader. In-match passive lines
still use ``game_tts`` secondary.
"""
from __future__ import annotations

import threading
import time
from queue import Queue
from typing import Callable, List, Optional, Tuple

import accessible_output2.outputs.auto

from .log import exception


# Backends that are bare system TTS — not a dedicated screen reader.
_SYSTEM_TTS_NAMES = frozenset({"sapi5", "sapi", "speech dispatcher", "e_speak"})


class _TTS:

    _end_time = None

    def __init__(self, wait_delay_per_character):
        self.o = accessible_output2.outputs.auto.Auto()
        self._wait_delay_per_character = wait_delay_per_character

    def IsSpeaking(self):
        if self._end_time is None:
            return False
        return self._end_time > time.time()

    def Speak(self, text, interrupt=True):
        self.o.output(text, interrupt=interrupt)
        delay = max(0.05, float(self._wait_delay_per_character or 0.05))
        duration = len(text) * delay
        nb_digits = sum(c.isdigit() for c in text)
        try:
            from soundrts import parameters

            digit_bonus = parameters.d.get("tts_digit_coefficient", 1) - 1
            duration += nb_digits * digit_bonus * delay
        except Exception:
            pass
        duration = max(0.5, duration)
        now = time.time()
        if interrupt or self._end_time is None or self._end_time < now:
            self._end_time = now + duration
        else:
            self._end_time += duration

    def Stop(self):
        self.o.output("", interrupt=True)
        self._end_time = None


_tts = None
_is_speaking = False
_pending_speak = 0
_sr_cache: Optional[bool] = None
_sr_cache_at = 0.0
_SR_CACHE_TTL = 2.0
# Reader-key muzzle (speaker == "tts"): see muzzle_reader_for_key().
_reader_cache: Optional[bool] = None
_reader_cache_at = 0.0
_muzzle_until = 0.0
_last_muzzle_at = 0.0

_queue: Queue[Tuple[Callable, List]] = Queue()


def using_screen_reader() -> bool:
    """True when the screen reader owns the primary voice.

    The player's choice in Options → voice libraries → speaker wins:
    ``tts`` always keeps the game voice (even with a reader running),
    ``screen_reader`` always hands over, and ``auto`` (default) detects
    whether AO2 talks through a dedicated screen reader (not bare SAPI).
    """
    global _sr_cache, _sr_cache_at
    try:
        from .. import config

        speaker = (getattr(config, "speaker", "auto") or "auto").strip().lower()
        if speaker == "tts":
            return False
        if speaker == "screen_reader":
            return True
    except Exception:
        pass
    now = time.time()
    if _sr_cache is not None and (now - _sr_cache_at) < _SR_CACHE_TTL:
        return _sr_cache
    active = False
    try:
        if _tts is not None and getattr(_tts, "o", None) is not None:
            out = _tts.o.get_first_available_output()
            if out is not None:
                name = (getattr(out, "name", None) or type(out).__name__ or "").lower()
                active = bool(name) and name not in _SYSTEM_TTS_NAMES and "sapi" not in name
    except Exception:
        active = False
    _sr_cache = active
    _sr_cache_at = now
    return active


def _reader_running() -> bool:
    """True when a dedicated screen reader is actually running.

    Unlike :func:`using_screen_reader` this ignores the ``speaker``
    choice: with ``speaker == "tts"`` the reader does not own primary
    speech, but it is still running and still echoes typed keys.
    """
    global _reader_cache, _reader_cache_at
    now = time.time()
    if _reader_cache is not None and (now - _reader_cache_at) < _SR_CACHE_TTL:
        return _reader_cache
    active = False
    try:
        if _tts is not None and getattr(_tts, "o", None) is not None:
            out = _tts.o.get_first_available_output()
            if out is not None:
                name = (getattr(out, "name", None) or type(out).__name__ or "").lower()
                active = bool(name) and name not in _SYSTEM_TTS_NAMES and "sapi" not in name
    except Exception:
        active = False
    _reader_cache = active
    _reader_cache_at = now
    return active


def speaker_is_game_tts() -> bool:
    """True when the game voice (not the reader) is the speaker.

    ``speaker == "tts"`` always qualifies; ``auto`` qualifies when no
    dedicated reader is detected -- but then a reader is not running
    either, so there is nothing to muzzle.
    """
    try:
        from .. import config

        speaker = (getattr(config, "speaker", "auto") or "auto").strip().lower()
    except Exception:
        speaker = "auto"
    if speaker == "screen_reader":
        return False
    if speaker == "tts":
        return True
    return not _reader_running()


def _cancel_reader_speech() -> None:
    """Cancel whatever the screen reader is saying right now.

    AO2 outputs have no ``silence()`` on the ``Auto`` wrapper, so talk
    to the active output directly: NVDA ``cancelSpeech``, ZDSR
    ``StopSpeak``, JAWS ``SayString("", 1)``, Dolphin ``Action(141)``,
    PC Talker ``PCTKVReset``. Falls back to an empty interrupt output,
    which every backend treats as "stop".
    """
    try:
        if _tts is None or getattr(_tts, "o", None) is None:
            return
        out = _tts.o.get_first_available_output()
        if out is None:
            return
        name = type(out).__name__.lower()
        try:
            if "nvda" in name:
                out.lib.nvdaController_cancelSpeech()
            elif "zdsr" in name:
                out.silence()
            elif "jaws" in name:
                out.object.SayString("", 1)
            elif "dolphin" in name:
                out.silence()
            elif "pctalker" in name or "pc_talker" in name:
                out.silence()
            elif "window" in name and "eye" in name:
                out.silence()
            else:
                out.speak("", interrupt=True)
        except Exception:
            try:
                out.speak("", interrupt=True)
            except Exception:
                pass
    except Exception:
        pass


def muzzle_reader_for_key() -> bool:
    """Silence the reader's key echo while the game voice speaks.

    When the game TTS is the speaker (Options → speaker → tts) and a
    dedicated reader (NVDA / 争渡 / JAWS / …) is running, the reader
    reads every letter/digit the player presses -- speech echo for a
    plain pygame window that has no editable text. No AO2 backend
    exposes "turn off keyboard echo", so cancel the reader's current
    utterance instead; the echo is a single character and cancelling
    it leaves the reader silent in the game window.

    The cancel is repeated for a short window (the echo may be queued
    a frame after the keypress) and throttled so holding a key down
    cannot flood the reader. Returns True when a cancel was issued.
    """
    global _muzzle_until, _last_muzzle_at
    try:
        if not speaker_is_game_tts():
            return False
        if not _reader_running():
            return False
    except Exception:
        return False
    now = time.time()
    if now - _last_muzzle_at < 0.08:
        # Too soon after the previous cancel: the muzzle window is
        # already armed, and the repeat pump will cancel again.
        return False
    _last_muzzle_at = now
    _muzzle_until = now + 0.6
    _cancel_reader_speech()
    return True


def pump_reader_muzzle() -> None:
    """Repeat the cancel while a muzzle window is armed.

    A letter echo is usually spoken within a frame of the keypress,
    but the reader may queue it slightly later; cancelling again for
    ~0.6 s after the keypress covers that without a busy loop. When
    the game TTS itself just started speaking through the reader
    backend (speaker == "screen_reader"), nothing is cancelled:
    :func:`speaker_is_game_tts` already gates that off.
    """
    global _muzzle_until
    now = time.time()
    if now > _muzzle_until:
        return
    try:
        if not speaker_is_game_tts() or not _reader_running():
            _muzzle_until = 0.0
            return
    except Exception:
        return
    _cancel_reader_speech()


def is_letter_or_digit_key(key: int) -> bool:
    """True for pygame key codes of A-Z, 0-9 and the keypad digits.

    pygame-ce: ``K_0``..``K_9`` are 48..57, ``K_a``..``K_z`` are
    97..122, ``K_KP0``..``K_KP9`` are 1073741922..1073741931. Plain
    ranges are used so this works without importing pygame.
    """
    try:
        key = int(key)
    except Exception:
        return False
    return (48 <= key <= 57) or (97 <= key <= 122) or (1073741922 <= key <= 1073741931)


def muzzle_for_pygame_key(key: int, mod: int = 0) -> bool:
    """Muzzle the reader for a letter/digit keydown (no Ctrl/Alt chord)."""
    # KMOD_CTRL = 0x0040 | 0x0080, KMOD_ALT = 0x0100 | 0x0200 (pygame-ce)
    if mod & 0x03C0:
        return False
    if not is_letter_or_digit_key(key):
        return False
    return muzzle_reader_for_key()


def is_speaking():
    if _pending_speak > 0:
        return True
    if _is_speaking:
        return True
    try:
        if _tts is not None and _tts.IsSpeaking():
            return True
    except Exception:
        pass
    return False


def _speak(text, interrupt=True):
    global _pending_speak
    try:
        with _lock:
            try:
                _tts.Speak(text, interrupt=interrupt)
            except Exception:
                exception("error during _tts.Speak('%s')", text)
    finally:
        with _lock:
            _pending_speak = max(0, _pending_speak - 1)


def speak(text: str, interrupt: bool = True):
    global _is_speaking, _pending_speak
    assert isinstance(text, str)
    with _lock:
        _pending_speak += 1
        _is_speaking = True
    _queue.put((_speak, [text, interrupt]))


def _stop():
    global _is_speaking, _pending_speak
    with _lock:
        try:
            if _tts is not None:
                _tts.Stop()
        except Exception:
            pass
        _is_speaking = False
        _pending_speak = 0


def stop():
    _queue.put((_stop, []))


def _init_com_for_this_thread():
    try:
        import pythoncom
    except ImportError:
        pass
    else:
        pythoncom.CoInitialize()


def _loop():
    global _pending_speak
    _init_com_for_this_thread()
    while True:
        cmd, args = _queue.get()
        if not _queue.empty() and cmd is _speak and (not args or args[-1] is True):
            with _lock:
                _pending_speak = max(0, _pending_speak - 1)
            continue
        try:
            cmd(*args)
        except Exception:
            exception("")


def _loop2():
    global _is_speaking
    while True:
        time.sleep(0.1)
        with _lock:
            if _is_speaking and not _tts.IsSpeaking() and _pending_speak <= 0:
                _is_speaking = False


def init(wait_delay_per_character):
    global _tts, _lock, _pending_speak, _is_speaking, _sr_cache, _sr_cache_at
    _lock = threading.Lock()
    _tts = _TTS(wait_delay_per_character)
    _pending_speak = 0
    _is_speaking = False
    _sr_cache = None
    _sr_cache_at = 0.0
    t = threading.Thread(target=_loop)
    t.daemon = True
    t.start()
    t = threading.Thread(target=_loop2)
    t.daemon = True
    t.start()
