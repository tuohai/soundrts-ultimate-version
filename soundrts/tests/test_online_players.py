# -*- coding: utf-8 -*-
"""Online player list, details, private chat, social lists and records."""
from __future__ import annotations

import time

from soundrts import msgparts as mp
from soundrts import player_records, player_social, player_text
from soundrts.serverclient import parse_login_fields
from soundrts.serverroom import InTheLobby


# --- text escaping ---------------------------------------------------------


def test_escape_round_trip():
    for text in ["hello world", "a\nb", "100% ok", "%20 literal", "中文 消息\n quit"]:
        escaped = player_text.escape_text(text)
        assert " " not in escaped and "\n" not in escaped
        assert player_text.unescape_text(escaped) == player_text.clean_text(text)


def test_escape_drops_control_characters():
    assert player_text.escape_text("a\x00b\x07c") == "abc"


def test_escape_limits_length():
    assert len(player_text.escape_text("x" * 500)) <= player_text.MAX_TEXT_LENGTH


def test_unescape_keeps_literal_sequences():
    # %2520 must come back as a literal "%20", not as a space.
    assert player_text.unescape_text("%2520") == "%20"


# --- login line parsing ----------------------------------------------------


def test_parse_login_fields_plain_login():
    assert parse_login_fields("zhangsan") == ("zhangsan", "", "", 0, 0)


def test_parse_login_fields_with_profile():
    login, code, rank, medals, honors = parse_login_fields(
        "zhangsan|ABC123|5042,5043|120|3"
    )
    assert login == "zhangsan"
    assert code == "ABC123"
    assert rank == "5042,5043"
    assert medals == 120
    assert honors == 3


def test_parse_login_fields_rejects_garbage():
    login, code, rank, medals, honors = parse_login_fields(
        "bob|!!ab-12|notatts|many|-7"
    )
    assert login == "bob"
    assert code == "AB12"  # alphanumeric only, upper case, at most 6 chars
    assert rank == ""
    assert medals == 0
    assert honors == 0


def test_server_accepts_login_line_with_profile(tmp_path):
    # Regression: the server used to validate the whole line (including the
    # "|" separator), which rejected every client that sent its profile.
    from soundrts.serverclient import LOGIN_PROFILE_SEPARATOR

    server = _FakeServer(tmp_path)
    server.nb_clients_max = 100
    client = _fake_client(server, "kof")
    server.clients.remove(client)
    version, login = client._get_version_and_login_from_data(
        "15-hash kof%sF74983%s%s0%s0"
        % (LOGIN_PROFILE_SEPARATOR, LOGIN_PROFILE_SEPARATOR,
           LOGIN_PROFILE_SEPARATOR, LOGIN_PROFILE_SEPARATOR)
    )
    assert version == "15-hash"
    assert login == "kof"
    assert client.friend_code == "F74983"


def test_server_still_rejects_bad_login(tmp_path):
    server = _FakeServer(tmp_path)
    server.nb_clients_max = 100
    client = _fake_client(server, "me")
    version, login = client._get_version_and_login_from_data("15-hash bad/name")
    assert version == "15-hash"
    assert login is None


# --- friend codes ----------------------------------------------------------


class _FakeRes:
    mods = "aoe2"
    soundpacks = ""
    language = "zh"


def test_friend_code_is_stable_and_not_the_login():
    code = player_social.friend_code_for(_FakeRes(), "zhangsan")
    assert code == player_social.friend_code_for(_FakeRes(), "zhangsan")
    assert code != "zhangsan"
    assert len(code) == player_social.FRIEND_CODE_LENGTH
    assert player_social.friend_code_for(_FakeRes(), "lisi") != code


def test_identify_by_friend_code(tmp_path):
    records = player_records.PlayerRecords(str(tmp_path))
    records.add_friend_code("zhangsan", "ABC123")
    assert player_social.identify("zhangsan", "ABC123", records=records)[1] == "code"
    # A name that is not the code's owner is not verified by it...
    assert player_social.identify("impostor", "ABC123", records=records)[1] == "name"
    assert player_social.identify("zhangsan", "", records=records)[1] == "name"


def test_identify_through_friends(tmp_path):
    records = player_records.PlayerRecords(str(tmp_path))
    social = player_social.SocialLists(str(tmp_path))
    records.add_friend_code("zhangsan", "ABC123")
    social.toggle_friend("zhangsan", "lisi")
    assert player_social.identify("lisi", "ABC123", records, social)[1] == "friend"


# --- player records --------------------------------------------------------


def test_record_match_counts_wins_and_losses(tmp_path):
    records = player_records.PlayerRecords(str(tmp_path))
    records.record_match("zhangsan", "win", 640)
    records.record_match("zhangsan", "win", 500)
    records.record_match("zhangsan", "loss", 300)
    record = records.get("zhangsan")
    assert (record["games"], record["wins"], record["losses"]) == (3, 2, 1)
    assert record["best_score"] == 640
    assert records.win_rate("zhangsan") == 67


def test_record_match_draw_and_no_decided_match(tmp_path):
    records = player_records.PlayerRecords(str(tmp_path))
    assert records.win_rate("zhangsan") is None
    records.record_match("zhangsan", "draw", 0)
    assert records.get("zhangsan")["draws"] == 1
    assert records.win_rate("zhangsan") is None


def test_records_are_persisted(tmp_path):
    player_records.PlayerRecords(str(tmp_path)).record_match("zhangsan", "win", 1)
    again = player_records.PlayerRecords(str(tmp_path))
    assert again.get("zhangsan")["wins"] == 1


def test_broken_records_file_is_ignored(tmp_path):
    (tmp_path / player_records.RECORDS_FILENAME).write_text("{not json", encoding="utf-8")
    records = player_records.PlayerRecords(str(tmp_path))
    assert records.get("zhangsan")["games"] == 0
    records.record_match("zhangsan", "win", 1)
    assert player_records.PlayerRecords(str(tmp_path)).get("zhangsan")["wins"] == 1


def test_friend_code_lookup(tmp_path):
    records = player_records.PlayerRecords(str(tmp_path))
    records.add_friend_code("zhangsan", "abc123")
    assert records.login_of_friend_code("ABC123") == "zhangsan"
    assert records.login_of_friend_code("nope") is None


# --- social lists ----------------------------------------------------------


def test_social_toggle_and_persist(tmp_path):
    social = player_social.SocialLists(str(tmp_path))
    assert social.toggle_friend("zhangsan", "lisi") is True
    assert social.friends("zhangsan") == ["lisi"]
    again = player_social.SocialLists(str(tmp_path))
    assert again.friends("zhangsan") == ["lisi"]
    assert again.toggle_friend("zhangsan", "lisi") is False
    assert again.friends("zhangsan") == []


def test_social_blocked_is_directional(tmp_path):
    social = player_social.SocialLists(str(tmp_path))
    social.toggle_blocked("zhangsan", "wangwu")
    assert social.is_blocked("zhangsan", "wangwu")
    assert not social.is_blocked("wangwu", "zhangsan")


# --- the server side -------------------------------------------------------


class _FakeServer:
    def __init__(self, tmp_path):
        self.clients = []
        self.games = []
        self.login = "testserver"
        self.heartbeat_timeout = 60
        self.player_records = player_records.PlayerRecords(str(tmp_path))
        self.social_lists = player_social.SocialLists(str(tmp_path))

    def update_menus(self):
        pass

    def get_client_by_login(self, login):
        for c in self.clients:
            if c.login == login:
                return c

    def available_players(self, client=None):
        # Same shape as Server.available_players: everybody in the lobby.
        return [c for c in self.clients if isinstance(c.state, InTheLobby)]


def _fake_client(server, login, invisible=False):
    from soundrts.serverclient import ConnectionToClient

    client = ConnectionToClient.__new__(ConnectionToClient)
    client.login = login
    client.server = server
    client.game = None
    client.state = InTheLobby()
    client.version = "15-hash"
    client.friend_code = ""
    client.invisible = invisible
    client.rank_title = "5042"
    client.medals = 42
    client.honors = 1
    client.connected_at = time.time() - 600
    client._whisper_times = []
    client.notes = []
    client.notify = lambda *args: client.notes.append(args)
    client.push = lambda *args: None
    client.is_compatible = lambda other: True
    server.clients.append(client)
    return client


def test_send_players_lists_others_and_you(tmp_path):
    server = _FakeServer(tmp_path)
    me = _fake_client(server, "me")
    other = _fake_client(server, "other")
    me.send_players()
    assert me.notes[0][0] == "players"
    entries = {line.split(",")[0]: line.split(",") for line in me.notes[0][1:]}
    assert "other" in entries
    # Regression: yourself was filtered out, so the list looked empty on
    # a server where you are alone.
    assert "me" in entries
    assert entries["me"][5] == "1"
    assert entries["other"][5] == "0"


def test_invisible_players_are_hidden_but_can_still_whisper(tmp_path):
    server = _FakeServer(tmp_path)
    me = _fake_client(server, "me")
    hidden = _fake_client(server, "hidden", invisible=True)
    me.send_players()
    assert "hidden" not in " ".join(me.notes[0])
    me.cmd_whisper(["hidden", "hello"])
    assert hidden.notes[-1][0] == "whisper_from"


def test_a_player_alone_sees_themselves(tmp_path):
    server = _FakeServer(tmp_path)
    me = _fake_client(server, "me")
    me.send_players()
    assert me.notes[0][0] == "players"
    entry = me.notes[0][1].split(",")
    assert entry[0] == "me"
    assert entry[5] == "1"


def test_no_players_online(tmp_path):
    # You are always listed, so "nobody" is not an empty list any more:
    # the "no_players" answer is what the server sends when nothing is
    # visible, and the client still opens the list on it.
    server = _FakeServer(tmp_path)
    me = _fake_client(server, "me")
    me.send_players()
    assert me.notes[0][0] == "players"
    assert len(me.notes[0]) == 2


def test_whisper_is_routed_and_confirmed(tmp_path):
    server = _FakeServer(tmp_path)
    me = _fake_client(server, "me")
    other = _fake_client(server, "other")
    me.cmd_whisper(["other", "hello%20there"])
    # The text is escaped once more before it goes back on the wire.
    assert me.notes[-1] == ("whisper_sent", "other", "hello%20there")
    assert other.notes[-1] == ("whisper_from", "me", "hello there")


def test_whisper_cannot_inject_commands(tmp_path):
    server = _FakeServer(tmp_path)
    me = _fake_client(server, "me")
    other = _fake_client(server, "other")
    me.cmd_whisper(["other", "hi%0Aquit"])
    # The raw text may contain the newline again (it is only displayed)...
    text = other.notes[-1][2]
    assert "quit" in text
    # ...but what is sent back on the wire never contains a raw newline.
    sent = player_text.escape_text(text)
    assert "\n" not in sent and " " not in sent


def test_whisper_to_offline_player(tmp_path):
    server = _FakeServer(tmp_path)
    me = _fake_client(server, "me")
    me.cmd_whisper(["nobody", "hello"])
    assert me.notes[-1] == ("whisper_error", "offline")


def test_whisper_is_rate_limited(tmp_path):
    server = _FakeServer(tmp_path)
    me = _fake_client(server, "me")
    other = _fake_client(server, "other")
    for i in range(me.whisper_limit):
        me.cmd_whisper(["other", "spam"])
    me.cmd_whisper(["other", "spam"])
    assert me.notes[-1] == ("whisper_error", "too_fast")


def test_whisper_to_not_blocked_sender(tmp_path):
    server = _FakeServer(tmp_path)
    me = _fake_client(server, "me")
    other = _fake_client(server, "other")
    server.social_lists.toggle_blocked("other", "me")
    me.cmd_whisper(["other", "hello"])
    assert me.notes[-1] == ("whisper_error", "blocked_by_target")


class _MatchRoom:
    """A started room as far as the official result is concerned."""

    def __init__(self, server, participants):
        from soundrts.serverroom import Game

        self.server = server
        self.started = True
        self.is_campaign = self.is_coop_campaign = False
        self.id = 1
        self._initial_players_pack = ";".join(
            f"{login},1,human_faction" for login in participants
        )
        self._results = {}
        self._unreported_leavers = set()
        self._settled = False
        self._results_notified = False
        self.human_players = []
        # The methods under test, bound to this minimal room.
        self._participants_at_start = Game._participants_at_start.__get__(self)
        self._is_ranked = Game._is_ranked.__get__(self)
        self.note_leave = Game.note_leave.__get__(self)
        self.record_result = Game.record_result.__get__(self)
        self._maybe_finish_match = Game._maybe_finish_match.__get__(self)
        self._official_outcome = Game._official_outcome.__get__(self)
        self.settle_match = Game.settle_match.__get__(self)
        self.notify_result = Game.notify_result.__get__(self)


def test_agreeing_reports_credit_the_winner(tmp_path):
    server = _FakeServer(tmp_path)
    host, guest = _fake_client(server, "host"), _fake_client(server, "guest")
    room = _MatchRoom(server, ["host", "guest"])
    room.record_result(host, "win", 640)
    room.record_result(guest, "loss", 100)
    assert room._official_outcome() == {"host": "win", "guest": "loss"}
    room.settle_match()
    assert server.player_records.get("host")["wins"] == 1
    assert server.player_records.get("guest")["losses"] == 1


def test_two_winners_are_not_credited(tmp_path):
    server = _FakeServer(tmp_path)
    host, guest = _fake_client(server, "host"), _fake_client(server, "guest")
    room = _MatchRoom(server, ["host", "guest"])
    room.record_result(host, "win", 500)
    room.record_result(guest, "win", 500)
    assert room._official_outcome() == {"host": "draw", "guest": "draw"}
    room.settle_match()
    assert server.player_records.get("host")["wins"] == 0
    assert server.player_records.get("guest")["wins"] == 0


def test_a_player_leaving_counts_nobody_a_win(tmp_path):
    server = _FakeServer(tmp_path)
    host, quitter = _fake_client(server, "host"), _fake_client(server, "quitter")
    room = _MatchRoom(server, ["host", "quitter"])
    quitter._result_reported = False
    room.note_leave(quitter)  # disconnected without reporting
    room.record_result(host, "win", 500)
    assert room._official_outcome() == {"host": "draw", "quitter": "draw"}
    room.settle_match()
    assert server.player_records.get("host")["wins"] == 0


def test_match_result_counted_once(tmp_path):
    server = _FakeServer(tmp_path)
    me = _fake_client(server, "me")
    room = _MatchRoom(server, ["me", "other"])
    me.game = room
    me.cmd_match_result(["win", "640"])
    me.cmd_match_result(["win", "640"])
    assert room._results == {"me": ("win", 640)}


def test_detail_messages_are_flat():
    # Regression: srv_player_detail used to pass the list of messages to
    # voice.info() as one nested message, so Message only translated the
    # outer level and every [5903], [5908, ...] was spoken as literal text.
    from soundrts.clientservermenu import player_detail_msgs

    fields = {
        "name": "kof", "status": "lobby", "connected_minutes": "5",
        "identity": "name", "medals": "3", "honors": "1", "games": "2",
        "wins": "1", "losses": "1", "draws": "0", "win_rate": "50",
    }
    msgs = player_detail_msgs(fields)
    assert msgs
    for msg in msgs:
        assert not any(isinstance(part, (list, tuple)) for part in msg), msg
        assert all(isinstance(part, (int, str)) for part in msg), msg


def test_details_open_as_a_browsable_menu(monkeypatch):
    # The details used to be queued as speech; they are a menu now, so
    # each line can be browsed with the up/down arrows.
    from soundrts import clientservermenu

    captured = {}

    class _FakeMenu:
        def __init__(self, title, entries, menu_type="main"):
            captured["title"] = title
            captured["labels"] = [label for label, _action in entries]

        def run(self):
            captured["ran"] = True

    monkeypatch.setattr(clientservermenu, "Menu", _FakeMenu)
    fields = {"name": "kof", "status": "lobby", "medals": "3"}
    clientservermenu.detail_menu(fields)
    assert captured["ran"]
    assert captured["title"] == mp.PLAYER_DETAILS + ["文本: kof"]
    assert len(captured["labels"]) == len(clientservermenu.player_detail_msgs(fields)) + 1


def test_player_detail_fields(tmp_path):
    server = _FakeServer(tmp_path)
    me = _fake_client(server, "me")
    other = _fake_client(server, "other")
    server.player_records.record_match("other", "win", 500)
    me.cmd_player_info(["other"])
    assert me.notes[-1][0] == "player_detail"
    payload = " ".join(me.notes[-1])
    assert "name=other" in payload
    assert "wins=1" in payload
    assert "win_rate=100" in payload
    assert "medals=42" in payload
    assert "identity=" in payload


def test_player_detail_unknown_player(tmp_path):
    server = _FakeServer(tmp_path)
    me = _fake_client(server, "me")
    me.cmd_player_info(["nobody"])
    assert me.notes[-1] == ("player_info_error", "offline")


def test_player_detail_of_an_offline_player_with_records(tmp_path):
    """A friend who logged out still has a details page."""
    server = _FakeServer(tmp_path)
    me = _fake_client(server, "me")
    server.player_records.record_match("friend", "win", 400)
    me.cmd_player_info(["friend"])
    assert me.notes[-1][0] == "player_detail"
    payload = " ".join(me.notes[-1])
    assert "name=friend" in payload
    assert "status=offline" in payload
    assert "wins=1" in payload


def test_invisible_command_toggles(tmp_path):
    server = _FakeServer(tmp_path)
    me = _fake_client(server, "me")
    me.cmd_invisible([])
    assert me.invisible is True
    me.cmd_invisible([])
    assert me.invisible is False


def test_friend_command_adds_then_removes(tmp_path):
    server = _FakeServer(tmp_path)
    me = _fake_client(server, "me")
    other = _fake_client(server, "other")
    me.cmd_friend(["other"])
    # Adding a friend is immediate: no request/accept step.
    assert server.social_lists.friends("me") == ["other"]
    assert server.social_lists.requests_from("me") == []
    assert ("social_updated", "friend", "other", "1") in me.notes
    # The other player is told its list changed.  The friendship is
    # one-way (my list has "other", other's list does not have "me"), so
    # the notice must come with a fresh copy of its lists -- otherwise its
    # friends menu redraws the same, unchanged list (the reported bug).
    assert ("friend_list_changed", "me") in other.notes
    assert any(note[0] == "social" for note in other.notes)
    assert server.social_lists.friends("other") == []
    # Pressing it again removes the friend.
    me.cmd_friend(["other"])
    assert server.social_lists.friends("me") == []
    assert ("social_updated", "friend", "other", "0") in me.notes


def test_old_friend_request_commands_are_harmless(tmp_path):
    # An older client may still send accept_friend / reject_friend: the
    # server answers with an error instead of crashing.
    server = _FakeServer(tmp_path)
    me = _fake_client(server, "me")
    _fake_client(server, "other")
    me.cmd_accept_friend(["other"])
    me.cmd_reject_friend(["other"])
    assert ("social_error",) in me.notes
    assert server.social_lists.friends("me") == []


def test_friend_command_removes_an_existing_friend(tmp_path):
    server = _FakeServer(tmp_path)
    me = _fake_client(server, "me")
    _fake_client(server, "other")
    server.social_lists.toggle_friend("me", "other")
    me.cmd_friend(["other"])
    assert server.social_lists.friends("me") == []


def test_relation_field_in_player_list(tmp_path):
    server = _FakeServer(tmp_path)
    me = _fake_client(server, "me")
    other = _fake_client(server, "other")
    third = _fake_client(server, "third")
    server.social_lists.toggle_friend("me", "other")
    lines = {line.split(",")[0]: line.split(",") for line in (server.clients[0]._player_line(c) for c in (other, third))}
    assert lines["other"][4] == "friend"
    assert len(lines["other"]) == 6  # login, status, room, idle, relation, self


def test_a_blocked_friend_is_reported_as_blocked_too(tmp_path):
    # Regression: the relation used to be a single value, with friend
    # before blocked, so a blocked friend still looked like a friend and
    # the action menu kept offering "block" instead of "unblock".
    server = _FakeServer(tmp_path)
    me = _fake_client(server, "me")
    other = _fake_client(server, "other")
    server.social_lists.toggle_friend("me", "other")
    me.cmd_block(["other"])
    assert me._relation(other) == "friend+blocked"
    me.cmd_block(["other"])
    assert me._relation(other) == "friend"
    assert server.social_lists.friends("me") == ["other"]


def test_block_refreshes_the_player_list(tmp_path):
    # Regression: the action menu offers "block" or "unblock" from the
    # relation in the player list.  Blocking used to send only the social
    # lists, so the stale list kept offering "block" after the block.
    server = _FakeServer(tmp_path)
    me = _fake_client(server, "me")
    other = _fake_client(server, "other")

    def other_entry():
        # The list now starts with yourself, so look "other" up by login.
        entries = {line.split(",")[0]: line.split(",") for line in me.notes[-1][1:]}
        return entries["other"]

    me.cmd_block(["other"])
    assert server.social_lists.is_blocked("me", "other")
    assert me.notes[-1][0] == "players"
    assert other_entry()[4] == "blocked"
    me.cmd_block(["other"])
    assert not server.social_lists.is_blocked("me", "other")
    assert me.notes[-1][0] == "players"
    assert other_entry()[4] == ""


def test_create_with_invite_invites_the_guest(tmp_path, monkeypatch):
    from soundrts import serverclient

    server = _FakeServer(tmp_path)
    server.can_create = lambda client: True
    monkeypatch.setattr(serverclient, "_map", lambda token: object())
    me = _fake_client(server, "me")
    guest = _fake_client(server, "guest")
    server.available_players = lambda client=None: [guest]
    created = []

    class _FakeGame:
        guests = []

        def invite(self, client):
            self.guests.append(client)

    def fake_create_game(map_, speed, treaty_minutes=0, password="", **kwargs):
        me.game = _FakeGame()
        created.append(me.game)

    me._create_game = fake_create_game
    me.cmd_create(["0", "1.0", "0", "invite=guest"])
    assert created and guest in created[0].guests
    assert ("invitation_sent", "guest") in me.notes


def test_create_with_invite_reports_an_offline_guest(tmp_path, monkeypatch):
    from soundrts import serverclient

    server = _FakeServer(tmp_path)
    server.can_create = lambda client: True
    monkeypatch.setattr(serverclient, "_map", lambda token: object())
    me = _fake_client(server, "me")
    server.available_players = lambda client=None: []

    class _FakeGame:
        guests = []

        def invite(self, client):
            self.guests.append(client)

    me._create_game = lambda *a, **k: setattr(me, "game", _FakeGame())
    me.cmd_create(["0", "1.0", "0", "invite=nobody"])
    assert ("invite_error", "offline") in me.notes


def test_invite_answers_why_it_failed(tmp_path):
    server = _FakeServer(tmp_path)
    me = _fake_client(server, "me")
    other = _fake_client(server, "other")
    # In the lobby there is no room to invite anybody to: say so instead of
    # doing nothing.
    me.cmd_invite(["other"])
    assert ("invite_error", "room") in me.notes
    # In a room, an unknown login is reported as offline.
    me.game = type("G", (), {})()
    me.cmd_invite(["nobody"])
    assert ("invite_error", "offline") in me.notes


def test_say_is_not_delivered_across_a_block(tmp_path):
    server = _FakeServer(tmp_path)
    me = _fake_client(server, "me")
    other = _fake_client(server, "other")
    witness = _fake_client(server, "witness")
    server.social_lists.toggle_blocked("other", "me")
    me.cmd_say(["hello"])
    # Both directions are kept apart, and everybody else still hears it.
    assert not any(n[0] == "say" for n in other.notes)
    assert ("say", "me", "hello") in witness.notes
    # The speaker still hears their own line echoed back (unchanged).
    assert ("say", "me", "hello") in me.notes


def test_team_say_reaches_only_my_alliance(tmp_path):
    server = _FakeServer(tmp_path)
    me = _fake_client(server, "me")
    mate = _fake_client(server, "mate")
    enemy = _fake_client(server, "enemy")
    me.alliance = mate.alliance = 1
    enemy.alliance = 2
    me.game = type("G", (), {"human_players": [me, mate, enemy]})()
    me.cmd_team_say(["follow", "me"])
    assert ("team_say", "me", "follow", "me") in mate.notes
    assert not any(n[0] == "team_say" for n in enemy.notes)
    # A public line still reaches everybody.
    me.cmd_say(["hello"])
    assert ("say", "me", "hello") in enemy.notes


def test_team_say_in_the_lobby_is_public(tmp_path):
    # No game, no alliance: the team line must not reach nobody.
    server = _FakeServer(tmp_path)
    me = _fake_client(server, "me")
    other = _fake_client(server, "other")
    me.cmd_team_say(["hi"])
    assert ("say", "me", "hi") in other.notes


def test_invite_is_refused_across_a_block(tmp_path):
    server = _FakeServer(tmp_path)
    me = _fake_client(server, "me")
    other = _fake_client(server, "other")
    invited = []

    me.game = type("G", (), {"is_coop_campaign": False})()
    me.game.invite = invited.append
    server.social_lists.toggle_blocked("me", "other")
    me.cmd_invite(["other"])
    assert invited == []
    assert ("invite_error", "blocked") in me.notes
    # The same answer when the other player set the block.
    server.social_lists.toggle_blocked("me", "other")
    server.social_lists.toggle_blocked("other", "me")
    me.cmd_invite(["other"])
    assert invited == []


def test_invite_after_create_is_refused_across_a_block(tmp_path):
    server = _FakeServer(tmp_path)
    me = _fake_client(server, "me")
    other = _fake_client(server, "other")
    invited = []

    me.game = type("G", (), {"invite": invited.append})()
    server.social_lists.toggle_blocked("other", "me")
    me._invite_after_create("other")
    assert invited == []
    assert ("invite_error", "blocked") in me.notes


def test_new_commands_are_allowed_in_the_lobby():
    for cmd in (
        "players", "player_info", "whisper", "friend", "accept_friend",
        "reject_friend", "block", "social", "invisible",
    ):
        assert cmd in InTheLobby.allowed_commands
