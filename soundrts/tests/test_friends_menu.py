# -*- coding: utf-8 -*-
"""Leaving the friends menu must return to the lobby, not another menu.

Regression (2026-12-13): ``ServerMenu._friends_menu`` asked the server
for "players" when the friends menu closed.  The lobby's ``srv_players``
opens the online players menu, so the answer opened a second menu on top
of the lobby: Esc closed the friends menu and landed in the players list,
which read as "an empty place where no key does anything".

Also: the online players menu must refresh in place when a "players"
answer arrives.  It used to open another players menu from inside its
own loop, so Esc never got back to the lobby.
"""

from __future__ import annotations

from soundrts import msgparts as mp
from soundrts.clientservermenu import FriendsMenu, OnlinePlayersMenu, ServerMenu
from soundrts.clientmedia import voice


def _silence_voice(monkeypatch):
    for name in ("item", "menu", "confirmation", "info", "update", "alert", "flush"):
        monkeypatch.setattr(voice, name, lambda *a, **k: None, raising=False)


class _FakeConnection:
    def __init__(self, lines=()):
        self.lines = list(lines)
        self.written = []

    def read_line(self):
        return self.lines.pop(0) if self.lines else None

    def write_line(self, line):
        self.written.append(line)


def test_friend_list_constant_is_the_menu_title():
    assert mp.FRIEND_LIST == [5972]


def test_leaving_friends_menu_does_not_ask_for_players(monkeypatch):
    connection = _FakeConnection()
    lobby = ServerMenu(connection)

    closed = []

    def fake_loop(self):
        closed.append(True)

    monkeypatch.setattr(FriendsMenu, "loop", fake_loop)
    lobby._friends_menu()
    assert closed == [True]
    # The lobby must not ask for "players" here: its answer opens a menu.
    assert "players" not in connection.written


def test_friends_menu_cancel_leaves_the_loop(monkeypatch):
    _silence_voice(monkeypatch)
    menu = FriendsMenu(_FakeConnection())
    menu.social = {"friends": ["alice"], "requests": [], "blocked": []}
    menu.update_menu(menu.make_menu())
    assert menu.choices[-1][0] == mp.CANCEL
    menu._leave()
    assert menu.end_loop is True


def test_single_section_has_no_heading():
    """One group: no dead "friends" entry before the names."""
    menu = FriendsMenu(_FakeConnection())
    menu.social = {"friends": ["alice", "bob"], "requests": [], "blocked": []}
    labels = [c[0] for c in menu.make_menu().choices]
    assert labels[:2] == [["alice"], ["bob"]]
    assert mp.SOCIAL_FRIENDS not in labels


def test_several_sections_keep_their_headings():
    menu = FriendsMenu(_FakeConnection())
    menu.social = {"friends": ["alice"], "requests": ["carol"], "blocked": ["eve"]}
    labels = [c[0] for c in menu.make_menu().choices]
    for title in (mp.FRIEND_REQUESTS, mp.SOCIAL_FRIENDS, mp.SOCIAL_BLOCKED):
        assert title in labels


def test_friend_actions_offer_details():
    """A friend entry offers details too, like an online player does."""
    written = []
    menu = FriendsMenu(_FakeConnection())
    menu.server = type(
        "S", (), {"write_line": staticmethod(lambda line: written.append(line))}
    )()
    opened = []

    def fake_open(login, entries, title):
        opened.extend(entries)

    menu._open = fake_open
    menu._friend_actions("alice")
    labels = [label for label, _ in opened]
    assert mp.PLAYER_ACTION_DETAILS in labels
    # and the entry really asks for the details
    action = [entry[1] for entry in opened if entry[0] == mp.PLAYER_ACTION_DETAILS][0]
    action[0](*action[1:])
    assert written == ["player_info alice"]


def test_players_answer_refreshes_the_list_in_place(monkeypatch):
    _silence_voice(monkeypatch)
    opened = []
    monkeypatch.setattr(
        OnlinePlayersMenu, "loop", lambda self: opened.append(self)
    )
    menu = OnlinePlayersMenu(_FakeConnection(), menu_type="submenu")
    menu.update_menu(menu.make_menu())
    menu.srv_players(["kof,lobby,,0,,1", "other,lobby,,0,friend,0"])
    # A refresh, never a nested menu.
    assert opened == []
    assert [p["login"] for p in menu.online_players] == ["kof", "other"]


def test_lobby_srv_players_still_opens_the_list(monkeypatch):
    _silence_voice(monkeypatch)
    opened = []
    monkeypatch.setattr(
        OnlinePlayersMenu, "loop", lambda self: opened.append(self)
    )
    lobby = ServerMenu(_FakeConnection())
    lobby.srv_players(["kof,lobby,,0,,1"])
    assert len(opened) == 1
    assert [p["login"] for p in opened[0].online_players] == ["kof"]
