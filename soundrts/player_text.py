"""Player-written text travelling through the server protocol.

The connection protocol is line based: one command per line, fields
separated by spaces.  Any text a player types (a chat message, a note)
therefore has to be escaped before it is sent, or a message containing a
newline would be executed as a second command ("say hi\\nquit"), and a
message containing a space would shift every following field.

Escaping rules (``escape_text`` / ``unescape_text``):

* ``%`` -> ``%25`` (first, so nothing is doubly unescaped)
* a space -> ``%20``
* a newline or a carriage return -> ``%0A``

The escaped text never contains a space, ``\\r`` or ``\\n``, so it is one
field, on one line, and ``unescape_text`` gives back exactly what was
typed.  Control characters other than ``\\t`` are dropped.
"""

from __future__ import annotations

MAX_TEXT_LENGTH = 200

_ESCAPES = {
    "%": "%25",
    " ": "%20",
    "\n": "%0A",
    "\r": "%0A",
}


def clean_text(text, max_length: int = MAX_TEXT_LENGTH) -> str:
    """Drop control characters and limit the length."""
    result = []
    for ch in str(text or ""):
        if ch in "\n\r":
            result.append(" ")
            continue
        if ch == "\t":
            result.append(" ")
            continue
        if not ch.isprintable():
            continue
        result.append(ch)
    return "".join(result)[:max_length]


def escape_text(text, max_length: int = MAX_TEXT_LENGTH) -> str:
    text = clean_text(text, max_length)
    return "".join(_ESCAPES.get(ch, ch) for ch in text)


def unescape_text(text) -> str:
    text = str(text or "")
    # Ordered replacement: %0A and %20 first, %25 last, so "%2520" gives
    # back a literal "%20" and not a space.
    text = text.replace("%0A", "\n").replace("%0D", "")
    text = text.replace("%20", " ")
    text = text.replace("%25", "%")
    return text
