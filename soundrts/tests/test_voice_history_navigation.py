"""F5 / F6 history navigation (TTS): replay past messages, then walk forward.

Regression tests for the 1.5.2.8 fixes:

* ``previous()`` on a fresh game must replay the **last** message, not the
  first one (``current`` sits at the end of the list).
* An interrupted line's leftover parts must be dropped, or ``update()``
  takes them for the end of the replayed line and advances past it, making
  F5 unable to walk back.
"""
from __future__ import annotations

import os
import sys
import warnings
from unittest import mock

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

_saved_argv = sys.argv
sys.argv = [sys.argv[0]]
try:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        import soundrts.lib.voice as voice_mod
        from soundrts.lib import game_tts
        from soundrts.lib.message import Message
finally:
    sys.argv = _saved_argv


class FakeChannel:
    """Minimal VoiceChannel: records plays, never busy, queue is inspectable."""

    _tts_channel = game_tts.PRIMARY

    def __init__(self):
        self.played = []
        self._queue = []

    def play(self, msg, *, tts_channel=None, parallel_primary=False):
        self.played.append((msg, tts_channel))

    def stop(self, *, tts_channel=None):
        self._queue = []

    def clear_queue(self):
        self._queue = []

    def update(self):
        pass

    def get_busy(self):
        return False

    def is_almost_done(self):
        return False


def _make_voice():
    v = voice_mod._Voice()
    v.lock = mock.MagicMock()
    v.lock.__enter__ = mock.MagicMock(return_value=None)
    v.lock.__exit__ = mock.MagicMock(return_value=False)
    v.channel = FakeChannel()
    v.msgs = [
        Message([1], said=True, tts_channel=game_tts.PRIMARY),
        Message([2], said=True, tts_channel=game_tts.PRIMARY),
        Message([3], said=True, tts_channel=game_tts.PRIMARY),
    ]
    v.current = len(v.msgs)
    v.active = False
    v.history = False
    v.speech_enabled = True
    v.muted = False
    return v


def test_f5_replays_last_message_when_nothing_pending():
    v = _make_voice()
    v.previous()
    # Last message (index 2) replayed, in history mode.
    assert v.current == 2
    assert v.history is True
    assert v.channel.played[-1][0].list_of_sound_numbers == [3]


def test_f5_walks_backward_through_history():
    v = _make_voice()
    v.previous()
    v.previous()
    assert v.current == 1
    v.previous()
    assert v.current == 0
    # At the oldest message F5 stays there.
    v.previous()
    assert v.current == 0


def test_f6_walks_forward_after_f5():
    v = _make_voice()
    v.previous()  # 2
    v.previous()  # 1
    # Simulate the replayed line having finished speaking.
    v.active = False
    v.say_next(history_only=True)
    assert v.current == 2
    # End of history: F6 exits history mode instead of looping.
    v.active = False
    v.say_next(history_only=True)
    assert v.history is False


def test_f5_drops_interrupted_line_leftovers():
    v = _make_voice()
    v.channel._queue = ["leftover-part"]
    v.previous()
    assert v.channel._queue == []


def test_f5_keeps_new_queued_message_after_replay():
    v = _make_voice()
    # A new message arrives while browsing history: it must not be lost.
    v.msgs.append(Message([4], said=False, tts_channel=game_tts.PRIMARY))
    v.previous()
    # F5 replays the message before the new one...
    assert v.current == 2
    # ...and the new line is still pending, to be spoken when history ends.
    assert v.msgs[3].said is False
    v.active = False
    v.history = False
    v.update()
    assert v.channel.played[-1][0].list_of_sound_numbers == [4]
