# -*- coding: utf-8 -*-
"""Lines read between menus must never be dropped.

Regression (2026-12-10): ``_ServerMenu._poll_official_result`` read lines
from the connection to find the "official_result" line, but discarded
every other line it read on the way.  After a match:

* the refreshed "invitations" line was lost, so the lobby menu kept
  showing an accept-invitation entry for a room that no longer existed;
* the "players" answer was lost, so the online players menu opened empty
  and had nothing to select -- only Enter and the right arrow did
  anything, and there was no way back.
"""

from __future__ import annotations

from soundrts.clientservermenu import _ServerMenu


class _FakeConnection:
    def __init__(self, lines):
        self.lines = list(lines)
        self.written = []
        self._pending_lines = []

    def read_line(self):
        return self.lines.pop(0) if self.lines else None

    def write_line(self, line):
        self.written.append(line)


class _Menu(_ServerMenu):
    def srv_invitations(self, args):
        self.seen_invitations = args

    def srv_players(self, args):
        self.seen_players = args

    def srv_official_result(self, args):
        self.seen_result = args


def test_poll_keeps_the_lines_it_reads_along_the_way():
    connection = _FakeConnection(
        ["invitations 1,host,map", "players a,lobby,,0,", "official_result win 1"]
    )
    menu = _Menu(connection, menu_type="submenu")
    menu._poll_official_result()
    assert menu.seen_invitations == ["1,host,map"]
    assert menu.seen_players == ["a,lobby,,0,"]
    assert menu.seen_result == ["win", "1"]


def test_poll_handles_many_lines_without_a_result():
    connection = _FakeConnection(["invitations ", "players b,lobby,,0,"])
    menu = _Menu(connection, menu_type="submenu")
    menu._poll_official_result()
    assert menu.seen_invitations == []
    assert menu.seen_players == ["b,lobby,,0,"]
    assert not hasattr(menu, "seen_result")


def test_chat_poll_handles_only_chat_lines_and_puts_the_others_back():
    """While the chat is open, its echo is shown; menus are left to the owner.

    A line like "say" is safe to handle from a nested menu, but a line that
    opens or closes a menu is not: it is put back, in order, for the menu
    that owns the connection.
    """
    connection = _FakeConnection(
        ["say tom hello", "invitations 1,host,map", "say bob hi"]
    )
    menu = _Menu(connection, menu_type="submenu")
    handled = []
    menu.srv_say = handled.append
    menu.poll_chat_lines()
    assert handled == [["tom", "hello"], ["bob", "hi"]]
    # The non-chat line is kept, in front of the queue, for the owner.
    assert connection._pending_lines == ["invitations 1,host,map"]


def test_chat_poll_without_chat_lines_leaves_the_queue_untouched():
    connection = _FakeConnection(["players a,lobby,,0,"])
    menu = _Menu(connection, menu_type="submenu")
    menu.poll_chat_lines()
    assert connection._pending_lines == ["players a,lobby,,0,"]
