"""Alliance chat: the marker that tells the client which channel a line is.

A team line arrives as "<login> (alliance) says <text>".  The client files
it under the "team_say" kind (so the team chat window can show it again)
and shows the plain login, without the marker.  A public line stays under
"say", unchanged.
"""

from __future__ import annotations

import pytest

from soundrts import chat_log, msgparts as mp
from soundrts.lib.msgs import encode_msg


@pytest.fixture(autouse=True)
def _clean_chat_log():
    chat_log.clear()
    yield
    chat_log.clear()


def _srv_msg(parts, method="srv_msg"):
    """Run the chat-log bookkeeping of a GameInterface server message.

    The spoken part is the only thing stubbed: a bare object stands in for
    the interface, so no pygame window or sound device is needed.
    """
    from soundrts.clientgame import game_interface_base as gib

    class _Voice:
        def info(self, *unused):
            pass

        def confirmation(self, *unused):
            pass

    interface = gib.GameInterface.__new__(gib.GameInterface)
    with pytest.MonkeyPatch.context() as m:
        m.setattr(gib, "voice", _Voice())
        getattr(gib.GameInterface, method)(interface, encode_msg(parts))


def test_a_team_line_is_filed_under_team_say():
    _srv_msg(["tom"] + mp.TEAM_SAYS_MARKER + mp.SAYS + ["follow", "me"])
    entries = chat_log.messages(("team_say",))
    assert len(entries) == 1
    _t, kind, text = entries[0]
    assert kind == "team_say"
    # The marker is not shown to the reader (the text after it is kept).
    assert text.startswith("tom")
    assert chat_log.msg_text(mp.TEAM_SAYS_MARKER) not in text
    assert "4287" not in text


def test_a_public_line_stays_under_say():
    _srv_msg(["tom"] + mp.SAYS + ["hello"])
    entries = chat_log.messages(("say",))
    assert len(entries) == 1
    # Same shape as before this change: the login part is prefixed.
    assert entries[0][2].startswith("tom")
    assert "hello" in entries[0][2]
    assert not chat_log.messages(("team_say",))


def test_a_chat_line_sent_as_an_important_message_is_kept_too():
    # In a match the other players' chat arrives as voice_important: the
    # F7 list was empty because only srv_msg filed the lines.
    _srv_msg(["tom"] + mp.SAYS + ["hello"], method="srv_voice_important")
    entries = chat_log.messages(("say",))
    assert len(entries) == 1
    assert entries[0][2].startswith("tom")
    assert "hello" in entries[0][2]


def test_a_team_line_sent_as_an_important_message_is_filed_under_team_say():
    _srv_msg(
        ["tom"] + mp.TEAM_SAYS_MARKER + mp.SAYS + ["follow", "me"],
        method="srv_voice_important",
    )
    entries = chat_log.messages(("team_say",))
    assert len(entries) == 1
    assert entries[0][2].startswith("tom")
    assert not chat_log.messages(("say",))


def test_a_non_chat_important_message_is_not_recorded():
    # Alliance notices share the voice_important path: they must not
    # clutter the chat list.
    _srv_msg(mp.ALLIANCE_ACCEPTED_WITH + ["tom"], method="srv_voice_important")
    assert chat_log.messages() == []
