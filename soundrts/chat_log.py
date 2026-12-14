"""The chat messages of this client, kept so they can be browsed again.

Messages used to be spoken once and forgotten.  The chat panel (F7)
shows them in a list, so every message that is spoken is also recorded
here.  The log is shared by the lobby and the match: both processes use
the same entry point, so a player sees the same list wherever they are.

The list is bounded: the oldest messages are dropped first, so a long
session cannot grow it without limit.
"""

from __future__ import annotations

import time

from .lib.sound_cache import sounds

MAX_MESSAGES = 300

# (time, kind, text) -- kind is "say", "whisper", "system"...
_messages: list[tuple[float, str, str]] = []
# Bumped on every change, so a view (the F7 list) can tell when to rebuild
# itself without comparing the whole list.
_revision = 0


def revision() -> int:
    """A number that changes whenever the messages change."""
    return _revision


def msg_text(parts) -> str:
    """The spoken text of a voice message, as plain text.

    Numbers are looked up in the current language's tts layer, which is
    exactly what the voice would say for them.
    """
    words = []
    for part in parts or []:
        if isinstance(part, int):
            words.append(sounds.translate_sound_number(part) or str(part))
        elif isinstance(part, (list, tuple)):
            words.append(msg_text(part))
        else:
            words.append(str(part))
    return " ".join(w for w in words if w)


def add(text: str, kind: str = "say", login: str = "") -> None:
    """Record one message (already plain text, in the player's language).

    ``login`` is the speaker; the list shows every line as
    ``login: text``, like the lobby's ``srv_say`` lines.
    """
    text = (text or "").strip()
    if not text:
        return
    global _revision
    if login:
        text = "%s: %s" % (login, text)
    _messages.append((time.time(), kind, text))
    del _messages[:-MAX_MESSAGES]
    _revision += 1


def messages(kinds=None) -> list[tuple[float, str, str]]:
    """All recorded messages, oldest first.

    ``kinds`` (e.g. ``("whisper",)``) keeps only those message kinds, so the
    private chat window shows the private conversation without the public
    one mixed in.
    """
    if kinds is None:
        return list(_messages)
    return [m for m in _messages if m[1] in kinds]


def append(text: str, kind: str = "say") -> None:
    """Record a message without deduplicating it (a repeated line too)."""
    _messages.append((time.time(), kind, (text or "").strip()))
    del _messages[:-MAX_MESSAGES]


def clear() -> None:
    global _revision
    _messages.clear()
    _revision += 1


def last(n: int = 1) -> list[tuple[float, str, str]]:
    return _messages[-n:] if n else []
