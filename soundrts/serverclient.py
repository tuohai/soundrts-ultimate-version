import re
import sys
import time
from typing import TYPE_CHECKING

from . import config
from .batteries import asynchat
from .lib.log import exception, info, warning
from .lib.msgs import encode_msg, normalize_map_title_for_voice
from .lib.resource import res
from .liveness import Liveness
from .pack import pack_buffer

if TYPE_CHECKING:
    from .servermain import Server

from .serverroom import (
    Anonymous,
    Game,
    InTheLobby,
    OrganizingAGame,
    Playing,
    Spectating,
    WaitingForTheGameToStart,
    _State,
)


def _map(map_index_or_name):
    maps = res.multiplayer_maps()
    try:
        return maps[int(map_index_or_name)]
    except ValueError:
        for scenario in maps:
            if map_index_or_name in scenario.name:
                return scenario


#: Separator between the login and the optional profile fields in the
#: "login" line: ``<version> <login>|<friend code>|<rank>|<medals>|<honors>``.
#: It never appears in a valid login (``config.login_is_valid``), and an
#: older server sees the whole thing as one login and refuses it, which is
#: what the client expects from an incompatible server anyway.
LOGIN_PROFILE_SEPARATOR = "|"

#: Fields of the login line that are numbers.
_LOGIN_NUMBER_FIELDS = ("medals", "honors")


def parse_login_fields(login_and_profile):
    """Split ``login|code|rank|medals|honors`` into its parts.

    The rank title is itself a list of tts ids joined by commas, for
    example ``5042,5043``.  Missing trailing fields default to empty.
    """
    parts = str(login_and_profile or "").split(LOGIN_PROFILE_SEPARATOR)
    login = parts[0]
    code = parts[1] if len(parts) > 1 else ""
    rank = parts[2] if len(parts) > 2 else ""
    numbers = []
    for raw in parts[3:5]:
        try:
            numbers.append(max(0, int(raw)))
        except (TypeError, ValueError):
            numbers.append(0)
    while len(numbers) < 2:
        numbers.append(0)
    rank = ",".join(p for p in rank.split(",") if p.isdigit())[:60]
    code = "".join(c for c in code if c.isalnum())[:6].upper()
    return login, code, rank, numbers[0], numbers[1]


class ConnectionToClient(asynchat.async_chat):

    is_disconnected = False
    login = None
    version = None
    game = None
    #: Whether this match's result was already counted in the player records.
    _result_reported = False
    #: Selected faction (used for the rank the client reports).
    faction = None
    #: Set by the "invisible" command: hidden from the online player list.
    invisible = False
    #: Friend code claimed by the client at login (not a password).
    friend_code = ""
    #: Timestamps of the recent private messages (rate limiting).
    _whisper_times = None

    def __init__(self, server: "Server", connection_and_address) -> None:
        (connection, address) = connection_and_address
        asynchat.async_chat.__init__(self, connection)
        self.id = server.get_next_id()
        self.set_terminator(b"\n")
        self.server = server
        self.inbuffer = b""
        self.address = address
        self.state: _State = Anonymous()
        self.push(":")
        self.t1 = time.time()
        # When the server last heard something from this client.  The
        # heartbeat (see ``soundrts/liveness.py``) keeps this fresh for a
        # client that is merely waiting in the lobby; a client whose
        # network died stops refreshing it and is disconnected.
        self.liveness = Liveness()
        #: When the connection was accepted (the details show it).
        self.connected_at = time.time()
        #: Rank data reported by the client (display only, never trusted for
        #: anything but the player list).
        self.rank_title = ""
        self.medals = 0
        self.honors = 0

    @property
    def last_activity(self):
        """When the server last received anything from this client."""
        return self.liveness.last_seen

    def push(self, s):
        return asynchat.async_chat.push(self, s.encode("utf-8"))

    @property
    def name(self):
        return [self.login]

    def collect_incoming_data(self, data):
        self.inbuffer += data

    def _maybe_leave_stale_game(self, cmd_name):
        """Treat a lobby command from Playing as leaving a leftover room.

        The client can already be back in the server menu while this connection
        is still Playing, if ``quit_game`` never arrived. Without this, the
        room stays listed as in progress and lobby commands are rejected.
        """
        if not isinstance(self.state, Playing):
            return False
        if cmd_name not in InTheLobby.allowed_commands:
            return False
        if cmd_name in Playing.allowed_commands:
            return False
        warning("leaving stale game after lobby command: %s", cmd_name)
        try:
            self.cmd_quit_game([])
        except Exception as e:
            warning("stale quit_game: %s", e)
            self.state = InTheLobby()
            game = self.game
            if game is not None:
                try:
                    game.remove(self)
                except Exception:
                    pass
                self.game = None
        return True

    def _execute_command(self, data):
        args = data.decode("utf-8").split(" ")
        if args[0] not in self.state.allowed_commands:
            if not self._maybe_leave_stale_game(args[0]):
                warning("action not allowed: %s" % args[0])
                return
            if args[0] not in self.state.allowed_commands:
                warning("action not allowed: %s" % args[0])
                return
        cmd = "cmd_" + args[0]
        if hasattr(self, cmd):
            getattr(self, cmd)(args[1:])
        else:
            warning("action unknown: %s" % args[0])

    def found_terminator(self):
        # Any line received from the client proves it is still alive: its
        # packets are reaching the server, so the connection is not the
        # half-open one that leaves a ghost behind.  The heartbeat ("ping")
        # refreshes this for a client that is merely waiting in the lobby.
        #
        # A "ping" additionally proves that this client takes part in the
        # heartbeat protocol, which is what makes the watchdog judge it.
        # A client that never pings -- an older build -- is never judged,
        # because for it silence is the normal state.
        heartbeat = self.inbuffer.lstrip().startswith(b"ping")
        self.liveness.heard(heartbeat=heartbeat)
        data = self.inbuffer.replace(b"\r", b"")
        self.inbuffer = b""
        try:
            self._execute_command(data)
        except SystemExit:
            raise
        except:
            exception("error executing command: %s" % data)

    def handle_close(self):
        try:
            self.server.remove_client(self)
        except SystemExit:
            raise
        except:
            try:
                exception("error")
            except:
                pass
        self.close()

    def handle_error(self):
        if sys.exc_info()[0] in [SystemExit, KeyboardInterrupt]:
            sys.exit()
        else:
            self.handle_close()

    def send_invitations(self):
        self.push(
            "invitations %s\n"
            % " ".join(
                [
                    ",".join(
                        [
                            str(x)
                            for x in [g.id, g.admin.login]
                            + normalize_map_title_for_voice(
                                g.scenario.title, g.scenario.name
                            )
                        ]
                    )
                    for g in self.server.games
                    if self in g.guests
                ]
            )
        )

    def send_open_rooms(self):
        self.send_rooms()

    def send_rooms(self):
        packed = [
            g.room_pack()
            for g in self.server.games
            if g.is_listed_room(self)
        ]
        if packed:
            self.notify("rooms", *packed)
        else:
            self.notify("no_rooms")

    def notify(self, *args):
        if not self.is_disconnected:
            self.push(" ".join(map(str, args)) + "\n")

    def send_maps(self):
        if self.server.can_create(self):
            self.push(
                "maps %s\n"
                % " ".join(
                    [",".join([str(y) for y in x.title]) for x in res.multiplayer_maps()]
                )
            )
        else:
            self.push("maps \n")

    def is_compatible(self, client):
        return self.version == client.version

    # -- helpers shared by the player list, the details and the private chat --

    def _game_of(self, client):
        """The room (waiting or started) this client belongs to, or None."""
        game = getattr(client, "game", None)
        if game is not None:
            return game
        for g in self.server.games:
            if client in g.human_players or client in g.spectators:
                return g
        return None

    def _status_tts(self, client):
        """A short message describing what the client is doing right now."""
        from . import msgparts as mp

        state = getattr(client, "state", None)
        if isinstance(state, Playing):
            return mp.PLAYER_STATUS_PLAYING
        if isinstance(state, Spectating):
            return mp.PLAYER_STATUS_SPECTATING
        if isinstance(state, (WaitingForTheGameToStart, OrganizingAGame)):
            return mp.PLAYER_STATUS_IN_ROOM
        return mp.PLAYER_STATUS_WAITING

    def _status_name(self, client):
        """A machine-readable status for the details ("lobby", "playing"…)."""
        state = getattr(client, "state", None)
        if isinstance(state, Playing):
            return "playing"
        if isinstance(state, Spectating):
            return "spectating"
        if isinstance(state, (WaitingForTheGameToStart, OrganizingAGame)):
            return "room"
        return "lobby"

    def _is_idle(self, client):
        """No input for a while (the watchdog does not kick a waiting player)."""
        timeout = getattr(self.server, "heartbeat_timeout", 0) or 0
        if timeout <= 0:
            return False
        liveness = getattr(client, "liveness", None)
        if liveness is None:
            return False
        return liveness.silence_for() > timeout

    def _identity_status(self, client):
        """How sure we are that this login is who it says (see player_social)."""
        from .player_social import identify

        try:
            _login, status = identify(
                client.login,
                getattr(client, "friend_code", ""),
                records=getattr(self.server, "player_records", None),
                social=getattr(self.server, "social_lists", None),
            )
        except Exception:
            status = "name"
        return status

    def _identity_tts(self, status):
        from . import msgparts as mp

        if status == "code":
            return mp.PLAYER_VERIFIED_FRIEND_CODE
        if status == "friend":
            return mp.PLAYER_VERIFIED_FRIEND
        return mp.PLAYER_NAME_ONLY

    def _listed_clients(self, include_invisible=False):
        """Every client of the server, or only the visible ones."""
        result = []
        for c in self.server.clients:
            if not include_invisible and getattr(c, "invisible", False) and c is not self:
                continue
            result.append(c)
        return result

    def _player_line(self, client):
        """One player list entry: "login,status,room,idle,relation".

        Every field is always present (an empty room is an empty string), so
        the client can rely on the positions.
        """
        from . import msgparts as mp
        from .lib.msgs import encode_msg

        title = []
        game = self._game_of(client)
        if game is not None:
            try:
                title = list(game._open_room_title_parts())
            except Exception:
                title = [getattr(game.scenario, "name", "")]
        parts = [
            client.login,
            str(encode_msg(self._status_tts(client))),
            str(encode_msg(title)) if title else "",
            "1" if self._is_idle(client) else "0",
            self._relation(client),
            "1" if client is self else "0",
        ]
        return ",".join(parts)

    def _relation(self, client):
        """How this client is related to me, as "+"-joined tokens.

        Possible tokens: "req_in" (they asked to be my friend), "req_out"
        (I asked them), "friend", "blocked".  Several can be true at once:
        a friend can also be blocked, and dropping the block must not
        hide that we are friends -- an earlier version returned only the
        first match (friend before blocked), so the menu kept offering
        "block" for somebody who was already blocked.
        """
        social = getattr(self.server, "social_lists", None)
        if social is None:
            return ""
        target = client.login
        relations = []
        if target in social.requests_to(self.login):
            relations.append("req_in")
        if target in social.requests_from(self.login):
            relations.append("req_out")
        if target in social.friends(self.login):
            relations.append("friend")
        if target in social.blocked(self.login):
            relations.append("blocked")
        return "+".join(relations)

    def send_players(self):
        """Answer "players": the online player list (one line per player).

        The list includes yourself, marked "you" (``self`` field), so the
        player can check their own status and keep an eye on the menu even
        on a server where they are alone.
        """
        lines = [self._player_line(c) for c in self._listed_clients()]
        if lines:
            self.notify("players", *lines)
        else:
            self.notify("no_players")

    def _brief_profile(self, client):
        """Rank and medals as reported by the client (display only)."""
        rank = getattr(client, "rank_title", "") or ""
        return (
            str(getattr(client, "medals", 0) or 0),
            rank,
            str(getattr(client, "honors", 0) or 0),
        )

    def cmd_players(self, unused_args):        self.send_players()

    def cmd_ladder(self, unused_args):
        """ladder: the rank ladder (medals threshold and title ids).

        The client shows the rank that belongs to the server-recorded medals,
        with the same ladder as the rest of the game, instead of trusting a
        rank the client itself claimed.
        """
        from .achievements import achievements_enabled
        entries = []
        if achievements_enabled():
            try:
                from .titles import get_rank_ladder

                for rank in get_rank_ladder():
                    ids = [int(x) for x in (rank.title or [])]
                    entries.append(f"{int(rank.medals)}:{','.join(map(str, ids))}")
            except Exception:
                entries = []
        self.notify("ladder", *entries)

    def cmd_player_info(self, args):
        """player_info <login>: details about one player.

        Online players get live details.  A player who is offline but has
        records on this server (a friend who logged out, for instance)
        still gets the recorded profile -- otherwise "details" only worked
        from the online list, and a friend list entry had nothing to show.
        """
        from . import msgparts as mp

        login = args[0] if args else ""
        target = self.server.get_client_by_login(login)
        if target is not None and (
            getattr(target, "invisible", False) and target is not self
        ):
            target = None
        if target is not None:
            self.notify("player_detail", *self._detail_fields(target))
            return
        offline = self._offline_detail_fields(login)
        if offline is None:
            self.notify("player_info_error", "offline")
            return
        self.notify("player_detail", *offline)

    def _offline_detail_fields(self, login):
        """Recorded details of a player who is not connected, or None."""
        from .player_text import escape_text

        records = getattr(self.server, "player_records", None)
        if records is None or not login:
            return None
        if login not in records.logins():
            return None
        record = records.get(login)
        fields = [("name", escape_text(login)), ("status", "offline")]
        for key in ("games", "wins", "losses", "draws", "best_score"):
            fields.append((key, str(record.get(key, 0))))
        rate = records.win_rate(login)
        fields.append(("win_rate", "" if rate is None else str(rate)))
        games = int(record.get("games", 0) or 0)
        if games:
            fields.append(
                ("average_score", str(int(record.get("total_score", 0) / games)))
            )
        return [f"{k}={v}" for k, v in fields]

    def _detail_fields(self, target):
        """The "player_detail" payload: key,value pairs, all text escaped.

        Everything shown here comes from the server: its match records for
        the wins, the losses and the win rate, and the rank derived from
        them.  The rank and the medals the client sent at login are only an
        approximation (the client knows its own achievements); they are
        shown last, and the client labels them as such.
        """
        from .player_text import escape_text

        records = getattr(self.server, "player_records", None)
        fields = [("name", escape_text(target.login))]
        fields.append(("status", escape_text(self._status_name(target))))
        fields.append(("version", escape_text(getattr(target, "version", "") or "")))
        fields.append(
            ("compatible", "1" if target.is_compatible(self) else "0")
        )
        connected_at = getattr(target, "connected_at", None)
        if connected_at:
            fields.append(("connected_minutes", str(int((time.time() - connected_at) // 60))))
        game = self._game_of(target)
        if game is not None:
            try:
                title = " ".join(str(x) for x in game._open_room_title_parts())
            except Exception:
                title = getattr(game.scenario, "name", "")
            fields.append(("room", escape_text(title)))
            if getattr(game, "started", False):
                try:
                    fields.append(("match_minutes", str(game.nb_minutes)))
                except Exception:
                    pass
        fields.append(("identity", self._identity_status(target)))
        medals = getattr(target, "medals", 0) or 0
        rank = ""
        try:
            from .titles import get_current_rank

            current = get_current_rank(int(medals))
            if current is not None and current.title:
                rank = ",".join(str(x) for x in current.title)
        except Exception:
            rank = ""
        record = records.get(target.login) if records is not None else None
        if record is not None:
            for key in ("games", "wins", "losses", "draws", "best_score"):
                fields.append((key, str(record.get(key, 0))))
            rate = records.win_rate(target.login)
            fields.append(("win_rate", "" if rate is None else str(rate)))
            games = int(record.get("games", 0) or 0)
            if games:
                fields.append(
                    ("average_score", str(int(record.get("total_score", 0) / games)))
                )
        # The client-reported profile comes last: it is not verified by the
        # server, and the client says so when it speaks it.
        if rank:
            fields.append(("rank", escape_text(rank)))
        fields.append(("medals", str(medals)))
        fields.append(("honors", str(getattr(target, "honors", 0) or 0)))
        if getattr(target, "invisible", False):
            fields.append(("invisible", "1"))
        if self._is_idle(target):
            fields.append(("idle", "1"))
        return [f"{k}={v}" for k, v in fields]

    def report_match_result(self, game, outcome, score=0):
        """Hand this client's end-of-match report to the room.

        The room -- not the client -- decides the official result: it needs
        every participant's report to agree before crediting a win (see
        ``Game.settle_match``).  The client only says what it observed.
        """
        if game is None or not hasattr(game, "record_result"):
            return
        game.record_result(self, outcome, score)

    def cmd_match_result(self, args):
        """match_result <win|loss|draw> <score>: sent once, when the match ends.

        The room records it for the player's login.  Only the first report
        of a match counts (a client that quits twice must not count twice).
        """
        if self._result_reported:
            return
        outcome = args[0] if args else "draw"
        if outcome not in ("win", "loss", "draw"):
            outcome = "draw"
        try:
            score = max(0, int(args[1])) if len(args) > 1 else 0
        except (TypeError, ValueError):
            score = 0
        self._result_reported = True
        self.report_match_result(self.game, outcome, score)

    def cmd_whisper(self, args):
        """whisper <login> <escaped text>: a private message."""
        from . import msgparts as mp
        from .player_text import MAX_TEXT_LENGTH, unescape_text

        if not args:
            self.notify("whisper_error", "no_target")
            return
        target_login = args[0]
        text = unescape_text(" ".join(args[1:]))[:MAX_TEXT_LENGTH].strip()
        target = self.server.get_client_by_login(target_login)
        if target is None or target is self:
            self.notify("whisper_error", "offline")
            return
        if not text:
            self.notify("whisper_error", "empty")
            return
        social = getattr(self.server, "social_lists", None)
        if social is not None and social.is_blocked(self.login, target.login):
            self.notify("whisper_error", "blocked_target")
            return
        if social is not None and social.is_blocked(target.login, self.login):
            self.notify("whisper_error", "blocked_by_target")
            return
        if not self._whisper_allowed():
            self.notify("whisper_error", "too_fast")
            return
        from .player_text import escape_text

        self.notify("whisper_sent", escape_text(target.login), escape_text(text))
        target.notify("whisper_from", escape_text(self.login), text)

    #: At most this many private messages per window.
    whisper_limit = 5
    whisper_window = 10.0

    def _whisper_allowed(self):
        now = time.time()
        times = [t for t in (self._whisper_times or []) if now - t < self.whisper_window]
        if len(times) >= self.whisper_limit:
            self._whisper_times = times
            return False
        times.append(now)
        self._whisper_times = times
        return True

    def cmd_friend(self, args):
        """friend <login>: ask to be friends, or remove a friend."""
        self._toggle_social("friend", args)

    def cmd_block(self, args):
        """block <login>: block or unblock private messages from somebody."""
        self._toggle_social("block", args)

    def _toggle_social(self, kind, args):
        social = getattr(self.server, "social_lists", None)
        entry = args[0] if args else ""
        if social is None or not entry:
            self.notify("social_error")
            return
        if kind == "friend":
            self._friend_request(entry, social)
            return
        present = social.toggle_blocked(self.login, entry)
        self.notify("social_updated", kind, entry, "1" if present else "0")
        self._send_social()
        # The player list carries the relation ("blocked"), and the action
        # menu builds "block" or "unblock" from it: refresh it now, or the
        # menu would keep offering "block" right after the block.
        self.send_players()

    def _friend_request(self, login, social):
        """Add or remove a friend directly (no request/accept step).

        A friend list is a convenience, not a security boundary: on a
        server without accounts a two-way request proved nothing, and the
        other player can always refuse through the blocked list.
        """
        from .player_text import escape_text

        if login in social.friends(self.login):
            social.remove_friend(self.login, login)
            self.notify("social_updated", "friend", login, "0")
        elif social.add_friend(self.login, login):
            self.notify("social_updated", "friend", login, "1")
            target = self.server.get_client_by_login(login)
            if target is not None:
                # "friend_list_changed" only says "your list changed": the
                # target's own list did not (the friendship is one-way), so
                # send it a fresh copy of its lists instead, or its friends
                # menu would redraw without the new entry.
                target.notify("friend_list_changed", escape_text(self.login))
                target._send_social()
                target.send_players()
        else:
            self.notify("social_updated", "friend", login, "0")
        self._send_social()
        self.send_players()

    def _send_social(self):
        social = getattr(self.server, "social_lists", None)
        if social is None:
            return
        friends = social.friends(self.login)
        blocked = social.blocked(self.login)
        requests = social.requests_to(self.login)
        self.notify(
            "social",
            "friends=" + ",".join(friends) if friends else "friends=",
            "blocked=" + ",".join(blocked) if blocked else "blocked=",
            "requests=" + ",".join(requests) if requests else "requests=",
        )

    def cmd_accept_friend(self, args):
        """accept_friend <login>: kept for an older client, now a no-op.

        Friend requests are gone (a friend is added directly with
        ``friend <login>``), but a client from an older build still sends
        this.  Answering with an error is friendlier than silence.
        """
        self.notify("social_error")

    def cmd_reject_friend(self, args):
        """reject_friend <login>: kept for an older client, now a no-op."""
        self.notify("social_error")

    def cmd_social(self, unused_args):
        self._send_social()

    def cmd_invisible(self, unused_args):
        """Toggle being hidden from the online player list."""
        self.invisible = not getattr(self, "invisible", False)
        self.notify("invisible", "1" if self.invisible else "0")
        self.send_players()

    # "anonymous" commands

    def _unique_login(self, client_login):
        if client_login.startswith("ai_"):
            client_login = "player"
        login = client_login
        n = 2
        while login in [x.login for x in self.server.clients]:
            login = client_login + str(n)
            n += 1
        return login

    def _get_version_and_login_from_data(self, data):
        """Parse the login line.

        The line is ``<version> <login>``.
        """
        try:
            version, login = data.split(" ", 1)
        except Exception:
            warning("can't extract version and login: %s" % data)
            return None, None
        # The client may append profile fields to the login:
        # ``login|friend code|rank|medals|honors``.  Split first, then
        # validate the login part: an older client sends only
        # ``<version> <login>``, and the separator itself is never a
        # valid login character, so validating the raw line would always
        # reject a client that sends its profile.
        login, self.friend_code, self.rank_title, self.medals, self.honors = (
            parse_login_fields(login)
        )
        if not config.login_is_valid(login):
            warning("bad login: %s" % login)
            return version, None
        if len(self.server.clients) >= self.server.nb_clients_max:
            warning("refused client %s: too many clients." % login)
            return version, None
        return version, self._unique_login(login)

    @property
    def compatible_clients(self):
        return [c.login for c in self.server.clients if c.is_compatible(self)]

    def _send_server_status(self):
        self.notify("clients", *self.compatible_clients)
        for game in self.server.games:
            if game.started:
                self.notify("game", *game.short_status)

    def _accept_client_after_login(self):
        self.delay = time.time() - self.t1
        info(
            "new player: IP=%s login=%s version=%s delay=%s"
            % (self.address[0], self.login, self.version, self.delay)
        )
        # welcome client to server
        self.push("ok!\n")
        self.push(f"welcome {self.login} {self.server.login}\n")
        self.server.clients.append(self)
        # Remember the visit and the friend code (the player records are the
        # server's only memory of a name).
        try:
            self.server.player_records.touch(self.login)
            if self.friend_code:
                self.server.player_records.add_friend_code(self.login, self.friend_code)
        except Exception as e:
            warning("player records: %s", e)
        # move client to lobby
        self.state = InTheLobby()
        # alert lobby and game admins
        for c in self.server.available_players() + self.server.game_admins():
            if c.is_compatible(self):
                c.notify("logged_in", self.login)
        self._send_server_status()
        for g in self.server.games:
            g.notify_connection_of(self)
        self.server.log_status()

    def cmd_login(self, args):
        self.version, self.login = self._get_version_and_login_from_data(" ".join(args))
        if self.login is not None:
            self._accept_client_after_login()
            self.server.update_menus()
        else:
            info("incorrect login")
            self.handle_close()  # disconnect client

    # "in the lobby" commands

    def cmd_create(self, args: str) -> None:
        from .room_password import extract_password_token

        password, tokens = extract_password_token(args)
        map_index_or_name = tokens[0]
        speed = float(tokens[1])
        rest = tokens[2:]
        if rest and rest[0] == "public":
            rest = rest[1:]
        invite_login = ""
        remaining = []
        for token in rest:
            if token.startswith("invite=") and not invite_login:
                invite_login = token[len("invite="):]
            else:
                remaining.append(token)
        rest = remaining
        try:
            treaty_minutes = int(rest[0]) if rest else 0
        except Exception:
            treaty_minutes = 0
        if self.server.can_create(self):
            map_ = _map(map_index_or_name)
            if map_:
                self._create_game(map_, speed, treaty_minutes, password=password)
                if invite_login:
                    self._invite_after_create(invite_login)
        else:
            warning("game not created (max number reached)")
            self.notify("too_many_games")

    def cmd_create_random(self, args: str) -> None:
        """create_random <size> <nb_players> <monster> <layout> <template> <terrain>
        <team> <water> <treasure> <victory_mode> <seed> <speed> [treaty] [password=]"""
        from .randommap import make_map, parse_server_create_args

        # "invite=<login>" is an instruction to the server, not a map
        # setting: take it out before the map arguments are parsed.
        invite_login = ""
        kept = []
        for token in args:
            if token.startswith("invite=") and not invite_login:
                invite_login = token[len("invite="):]
            else:
                kept.append(token)
        args = kept

        if not self.server.can_create(self):
            warning("game not created (max number reached)")
            self.notify("too_many_games")
            return
        try:
            cfg, speed, password, treaty_minutes = parse_server_create_args(args)
            map_, seed = make_map(cfg)
        except Exception:
            warning("create_random: bad args")
            self.notify("too_many_games")
            return
        self._create_game(map_, speed, treaty_minutes, password=password)
        self.game.rmg_seed = seed
        if invite_login:
            self._invite_after_create(invite_login)

    def _invite_after_create(self, login):
        """Invite a player right after their invited room was created."""
        guest = self.server.get_client_by_login(login)
        if guest is None:
            self.notify("invite_error", "offline")
            return
        if guest not in self.server.available_players():
            self.notify("invite_error", "busy")
            return
        if not guest.is_compatible(self):
            self.notify("invite_error", "incompatible")
            return
        if self._invite_blocked(guest):
            return
        self.game.invite(guest)
        self.notify("invitation_sent", login)
        self.server.update_menus()

    def _invite_blocked(self, guest):
        """True (and the reason is sent) when a block forbids the invite."""
        social = getattr(self.server, "social_lists", None)
        if social is None:
            return False
        # One reason for both directions: which side blocked the other
        # is private, and the answer is the same either way ("no").
        if social.is_blocked(self.login, guest.login) or social.is_blocked(
            guest.login, self.login
        ):
            self.notify("invite_error", "blocked")
            return True
        return False

    def _create_game(
        self,
        map_,
        speed,
        treaty_minutes=0,
        is_coop_campaign=False,
        coop_campaign_name=None,
        coop_chapter=None,
        coop_difficulty=None,
        password="",
        is_public=None,
    ):
        from .room_password import sanitize_room_password

        if is_public is False and not password:
            # Older callers used is_public=False for invite-only; rooms are listed
            # now, so "private" without a password is just an open room.
            password = ""
        password = sanitize_room_password(password)
        self.state = OrganizingAGame()
        if is_coop_campaign:
            self.push("game_admin_menu 1\n")
        else:
            self.push("game_admin_menu\n")
        self.push("map %s\n" % pack_buffer(map_.buffer, map_.buffer_name).decode())
        game = Game(map_, speed, self.server, self, treaty_minutes=treaty_minutes, password=password)
        # 标记为合作战役（用于强制同盟等逻辑）
        try:
            game.is_coop_campaign = bool(is_coop_campaign)
        except Exception:
            game.is_coop_campaign = False
        # 记录合作战役元信息
        try:
            game.coop_campaign_name = coop_campaign_name
            game.coop_chapter = coop_chapter
        except Exception:
            pass
        # 记录合作战役难度等级（敌人强度由 Game._start 在开局时算定百分比并下发）
        try:
            from .coop_difficulty import normalize_level

            game.coop_difficulty = (
                normalize_level(coop_difficulty)
                if coop_difficulty is not None
                else None
            )
        except Exception:
            game.coop_difficulty = None
        self.server.games.append(game)
        self.server.update_menus()

    def cmd_register(self, args: str) -> None:
        from .room_password import sanitize_room_password

        if not args:
            self.notify("register_error")
            return
        offered = sanitize_room_password(args[1]) if len(args) >= 2 else ""
        game = self.server.get_game_by_id(args[0])
        if game is not None and getattr(game, "started", False):
            self.notify("game_already_started")
            return
        if game is None or not game.can_register() or not self.is_compatible(game.admin):
            self.notify("register_error")
            return
        if not game.password_accepted(self, offered):
            self.notify("wrong_password")
            return
        if getattr(game, "is_coop_campaign", False):
            for slot in game._coop_partner_slots():
                game.prepare_coop_slot_for_human(slot)
        self.state = WaitingForTheGameToStart()
        # Send guest menu and map before register(): register() broadcasts
        # "registered" to all players, and the client needs self.map set first.
        self.push("game_guest_menu\n")
        self.push("map %s\n" % pack_buffer(game.scenario.buffer, game.scenario.buffer_name).decode())
        if not game.register(self):
            self.notify("register_error")
            return
        self.server.update_menus()

    def cmd_create_campaign(self, args: str) -> None:
        """create_campaign <campaign_name> <chapter_number> <speed> [treaty] [password=] [difficulty=]

        说明：客户端直接指定战役名与章节号，服务器在本地资源中加载对应地图。
        """
        from .room_password import extract_password_token

        try:
            tokens = [t for t in args if t != ""]
            if len(tokens) < 3:
                raise ValueError("too_few_args")

            password, tokens = extract_password_token(tokens)

            # 先摘除带标记的难度 token（difficulty=<level>），避免与"战役名可含空格"
            # 的宽松解析冲突。缺省为标准难度。
            coop_difficulty = None
            for i, t in enumerate(tokens):
                if t.startswith("difficulty="):
                    coop_difficulty = t.split("=", 1)[1]
                    tokens.pop(i)
                    break

            # 尝试解析末尾的条约分钟数（可选）
            treaty_minutes = 0
            if len(tokens) >= 4:
                try:
                    treaty_minutes = int(tokens[-1])
                    tokens = tokens[:-1]
                except Exception:
                    pass

            # 旧客户端的 public 标记：房间一律进列表，忽略即可
            if tokens and tokens[-1] == "public":
                tokens = tokens[:-1]

            # 解析速度和章节号
            speed = float(tokens[-1])
            tokens = tokens[:-1]
            chapter_number = int(tokens[-1])
            tokens = tokens[:-1]

            # 余下为战役名称（可能包含空格）
            campaign_name = " ".join(tokens).strip()
            if not campaign_name:
                raise ValueError("empty_campaign_name")
        except Exception:
            warning("create_campaign: bad args")
            self.notify("invite_error")
            return

        if not self.server.can_create(self):
            warning("game not created (max number reached)")
            self.notify("too_many_games")
            return

        # 从服务器资源中查找战役并加载章节地图
        try:
            from .lib.resource import res
            from .campaign import Campaign
        except Exception:
            pass
        campaign = None
        for c in res.campaigns():
            if c.name == campaign_name:
                campaign = c
                break
        if campaign is None:
            warning(f"campaign not found: {campaign_name}")
            self.notify("invite_error")
            return
        chapter = campaign.chapter(chapter_number)
        if chapter is None:
            warning(f"campaign chapter not found: {campaign_name}/{chapter_number}")
            self.notify("invite_error")
            return

        # 跳过过场章节（没有 map 的章节），寻找下一个可玩的任务章节
        effective_chapter = chapter
        while effective_chapter is not None and not hasattr(effective_chapter, "map"):
            effective_chapter = campaign.next(effective_chapter)

        if effective_chapter is None:
            warning(f"no playable mission chapter after: {campaign_name}/{chapter_number}")
            self.notify("invite_error")
            return

        # 合作战役与单人共用 ``N.txt`` 任务地图（campaign.txt 声明 coop_missions）
        from .campaign import ensure_chapter_map

        map_ = ensure_chapter_map(effective_chapter)
        try:
            logical = f"{campaign.name}/{effective_chapter.number}"
            map_.name = logical
            # 网络打包名须含战役前缀，否则 Windows 客户端 basename 会丢掉战役名，
            # 无法从地图名推断战役并加载 ui/tts.txt 地名翻译。
            map_.buffer_name = f"{logical}.txt"
        except Exception:
            pass

        self._create_game(
            map_,
            speed,
            treaty_minutes,
            is_coop_campaign=True,
            coop_campaign_name=campaign.name,
            coop_chapter=effective_chapter.number,
            coop_difficulty=coop_difficulty,
            password=password,
        )

    def cmd_quit(self, unused_args):
        # When the client wants to quit, he first sends "quit" to the server.
        # Then the server knows he mustn't send commands anymore. He warns the
        # client: "ok, you can quit". Then the client closes the connection
        # and then, and only then, the server forgets the client.
        self.push("quit\n")
        # self.is_quitting = True

    def cmd_list_games(self, unused_args):
        self.cmd_list_rooms(unused_args)

    def cmd_list_rooms(self, unused_args):
        self.server._cleanup()
        self.send_rooms()

    def cmd_spectate(self, args):
        """开始旁观指定的游戏：spectate <id> [password]"""
        from .room_password import sanitize_room_password

        if not args:
            self.notify("spectate_error", "missing_game_id")
            return

        try:
            game_id = int(args[0])
            offered = sanitize_room_password(args[1]) if len(args) >= 2 else ""
            game = self.server.get_game_by_id(game_id)
            if game is None:
                self.notify("spectate_error", "game_not_found")
                return
            if not game.password_accepted(self, offered):
                self.notify("wrong_password")
                return
            if game.start_spectating(self):
                if game.started:
                    self.notify("spectate_success")
            else:
                self.notify("spectate_error", "cannot_spectate")
        except (ValueError, AssertionError):
            self.notify("spectate_error", "invalid_game_id")

    # "organizing a game" commands

    def cmd_cancel_game(self, unused_args):
        self.game.cancel()
        self.server.update_menus()

    def cmd_invite(self, args):
        from .player_text import escape_text

        guest = self.server.get_client_by_login(args[0]) if args else None
        if self.game is None:
            # In the lobby there is no room to invite anybody to.
            self.notify("invite_error", "room")
            return
        if guest is None:
            self.notify("invite_error", "offline")
            return
        if guest not in self.server.available_players():
            self.notify("invite_error", "busy")
            return
        if not guest.is_compatible(self):
            self.notify("invite_error", "incompatible")
            return
        if self._invite_blocked(guest):
            return
        if getattr(self.game, "is_coop_campaign", False):
            for slot in self.game._coop_partner_slots():
                self.game.prepare_coop_slot_for_human(slot)
        self.game.invite(guest)
        self.notify("invitation_sent", escape_text(guest.login))
        self.server.update_menus()

    def cmd_invite_ai(self, args):
        from .definitions import get_menu_ai_difficulties

        if getattr(self.game, "is_coop_campaign", False):
            self.notify("invite_computer_error")
            return
        if not args or args[0] not in get_menu_ai_difficulties():
            self.notify("invite_error")
            return
        self.game.invite_computer(args[0])
        self.send_menu()

    def cmd_set_coop_slot(self, args):
        """合作战役槽位：set_coop_slot <alliance> open|ai"""
        if not getattr(self.game, "is_coop_campaign", False):
            self.notify("invite_error")
            return
        try:
            alliance = int(args[0])
            mode = args[1]
        except (IndexError, ValueError):
            self.notify("invite_error")
            return
        if alliance < 2 or alliance > self.game.scenario.nb_players_max:
            self.notify("invite_error")
            return
        if mode == "ai":
            ok = self.game.set_coop_slot_ai(alliance)
        elif mode == "open":
            ok = self.game.clear_coop_slot(alliance)
        else:
            self.notify("invite_error")
            return
        if not ok:
            self.notify("invite_error")
            return
        self.server.update_menus()

    def cmd_invite_beginner(self, unused_args):
        self.game.invite_computer("beginner")
        self.send_menu()

    def cmd_invite_intermediate(self, unused_args):
        self.game.invite_computer("intermediate")
        self.send_menu()

    def cmd_invite_advanced(self, unused_args):
        self.game.invite_computer("advanced")
        self.send_menu()

    def cmd_invite_expert(self, unused_args):
        self.game.invite_computer("expert")
        self.send_menu()

    def cmd_invite_nightmare(self, unused_args):
        self.game.invite_computer("nightmare")
        self.send_menu()

    # legacy invite commands (kept for backward compatibility)
    def cmd_invite_easy(self, unused_args):
        self.game.invite_computer("beginner")
        self.send_menu()

    def cmd_invite_aggressive(self, unused_args):
        self.game.invite_computer("intermediate")
        self.send_menu()

    def cmd_invite_ai2(self, unused_args):
        self.game.invite_computer("ai2")
        self.send_menu()

    def cmd_move_to_alliance(self, args):
        self.game.move_to_alliance(args[0], args[1])
        self.send_menu()  # only the admin

    def cmd_start(self, unused_args):
        self.game.start()  # create chosen world
        self.server.update_menus()

    def cmd_faction(self, args):
        self.game.set_faction(args[0], args[1])
        self.server.update_menus()

    # "waiting for the game to start" commands

    def cmd_unregister(self, unused_args):
        self.game.unregister(self)
        self.server.update_menus()

    # "playing" commands

    def cmd_ping(self, unused_args):
        """Answer the client's heartbeat.

        The client sends "ping" every 20 seconds while it waits in the
        lobby, where it has nothing else to say.  The answer ("pong") proves
        two things at once:

        * the connection is still alive -- which keeps NAT gateways and
          stateful firewalls from dropping an idle TCP connection (they
          usually tear it down after a few minutes without traffic, and the
          client would then sit on a dead socket with no error at all);
        * the server sees traffic, so it can tell a live client from a
          ghost.  ``found_terminator`` refreshes the liveness timestamp on
          every line, and the watchdog disconnects a client that stops
          answering.

        The command is allowed in *every* state, so the heartbeat keeps
        working while the player is in the lobby, organizing a game,
        waiting for it to start, playing or spectating.
        """
        self.push("pong\n")

    def cmd_orders(self, args):
        self.push("pong\n")
        self.game.orders(self, *args)

    def cmd_quit_game(self, unused_args):
        # post_run and srv_start_game finally both send this; second is a no-op.
        if isinstance(self.state, InTheLobby) and self.game is None:
            return
        game = self.game
        if game is not None:
            # A client that leaves without reporting anything did not finish
            # the match normally: the room records it (see Game.note_leave)
            # instead of crediting anybody a win.  The client's own
            # "match_result" report arrives first when it did finish.
            try:
                game.orders(self, "quit")
            except Exception as e:
                warning("quit_game orders: %s", e)
            try:
                game.remove(self)
            except Exception as e:
                warning("quit_game remove: %s", e)
        self.game = None
        self.state = InTheLobby()
        self.server.update_menus()

    def cmd_timeout(self, unused_args):
        self.game.check_timeout()

    # "spectating" commands

    def cmd_quit_spectating(self, unused_args):
        """停止旁观游戏"""
        if self.game:
            self.game.remove_spectator(self)
        self.server.update_menus()

    # wrapper

    def send_menu(self):
        self.state.send_menu(self)

    # misc

    def send_msg(self, msg):
        self.push("msg %s\n" % encode_msg(msg))

    def cmd_debug_info(self, args):
        info(" ".join(args))

    def cmd_say(self, args):
        self._say(args, team=False)

    def cmd_team_say(self, args):
        """team_say <text>: chat only the players of my alliance hear."""
        self._say(args, team=True)

    def _say(self, args, team=False):
        from .worldplayerbase.base import alliance_ids_equal

        if self.game:
            clients = self.game.human_players
        else:
            clients = self.server.available_players()
        # In the lobby there are no alliances: a team message is just chat.
        if team and not self.game:
            team = False
        social = getattr(self.server, "social_lists", None)
        for client in clients:
            # A block keeps the two players apart in both directions, as
            # it already does for private messages: the blocked player
            # does not hear the lobby chat of the one who blocked them,
            # and neither hears the other's.
            if social is not None and (
                social.is_blocked(self.login, client.login)
                or social.is_blocked(client.login, self.login)
            ):
                continue
            if team and not alliance_ids_equal(
                getattr(self, "alliance", None), getattr(client, "alliance", None)
            ):
                # The alliance channel never reaches the other alliances.
                continue
            if team:
                client.notify("team_say", self.login, *args)
            else:
                client.notify("say", self.login, *args)
