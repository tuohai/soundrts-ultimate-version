import time
from typing import List

from . import msgparts as mp
from .clientmedia import play_sequence, voice
from .clientmenu import CLOSE_MENU, Menu, _is_valid_chat_char, input_string, input_text
from .definitions import ai_invite_label, ai_player_label, get_menu_ai_difficulties, rules, style
from .game import MultiplayerGame
from .treaty import TREATY_MINUTE_CHOICES, prompt_custom_treaty_minutes
from .lib.log import info, warning
from .lib.msgs import (
    LITERAL_TEXT_PREFIX,
    coerce_voice_msg_parts,
    eval_msg_and_volume,
    literal_text_msg,
    nb2msg,
    normalize_map_title_for_voice,
    player_name_msg,
)
from .player_text import escape_text, unescape_text
from .lib.resource import res


def insert_silences(msg):
    result = msg[:1]
    for sound in msg[1:]:
        result += mp.PERIOD + [sound]
    return result


def game_short_status(map_title, clients, minutes):
    clients = clients.split(",")
    players = insert_silences(sum([name(c) for c in clients], []))
    if isinstance(map_title, str):
        title_parts = [map_title]
    else:
        title_parts = list(map_title)
    msg = (
        mp.MULTIPLAYER
        + title_parts
        + mp.PERIOD
        + players
        + mp.PERIOD
        + nb2msg(minutes)
        + mp.MINUTES
    )
    return msg


def parse_room_pack(packed):
    from urllib.parse import unquote

    parts = unquote(packed).split(",")
    if len(parts) < 10:
        return None
    game_id, admin, cur, maxp, players, started, locked, minutes, joinable, spectatable = parts[:10]
    title = parts[10:]
    return {
        "id": game_id,
        "admin": admin,
        "cur": cur,
        "max": maxp,
        "players": [p for p in players.split("+") if p],
        "started": started == "1",
        "locked": locked == "1",
        "minutes": minutes,
        "joinable": joinable == "1",
        "spectatable": spectatable == "1",
        "title": title,
    }


def ask_room_password(on_password, on_cancel=None):
    def no_pw():
        on_password("")

    def with_pw():
        pw = input_string(
            mp.ENTER_ROOM_PASSWORD,
            pattern=r"^[A-Za-z0-9]$",
            max_length=20,
        )
        if pw is None:
            if on_cancel:
                on_cancel()
            return
        on_password(pw)

    Menu(
        mp.SET_ROOM_PASSWORD,
        [
            (mp.NO_ROOM_PASSWORD, no_pw),
            (mp.SET_ROOM_PASSWORD, with_pw),
            (mp.CANCEL, on_cancel),
        ],
        menu_type="submenu",
    ).run()


class _ServerMenu(Menu):
    #: Friends / blocked / requests, as last sent by the server
    #: (``srv_social``).  Empty until the first "social" answer arrives.
    social = {}

    def __init__(self, server, auto=False, menu_type="main"):
        self.server = server
        self.auto = auto
        Menu.__init__(self, menu_type=menu_type)
        # 初始化返回主菜单的标志
        self.return_to_main_menu = False
        # F7 works from nested menus too: they have no server of their own,
        # but it is the same lobby connection all along.
        from .clientmenu import set_active_server

        set_active_server(server, self.poll_chat_lines)

    def _try_to_get_choice(self, e):
        # The heartbeat goes here, and not in ``loop()``, because the menu
        # blocks inside ``Menu.run()`` -> ``_get_choice_from_static_menu()``
        # -- which is where the player spends most of the time (waiting in
        # the lobby).  ``Menu.step()`` goes through this method too, so a
        # single override covers both the blocking and the non-blocking
        # menu loops.
        self._maybe_ping()
        return Menu._try_to_get_choice(self, e)

    # Lines that are safe to handle while a deeper menu (or the chat
    # window it opened) is on top: they only speak / record something and
    # never open or close a menu.
    _chat_line_commands = (
        "say",
        "whisper_from",
        "whisper_sent",
        "whisper_error",
        "msg",
        "logged_in",
        "logged_out",
        "friend_list_changed",
        "friend_request",
        "friend_request_accepted",
        "friend_request_rejected",
        "friend_request_cancelled",
        "friend_request_refused",
        "friend_request_pending",
        "pong",
    )

    def poll_chat_lines(self):
        """Handle chat lines that arrive while a nested menu is on top.

        The chat window (F7) can be opened from any menu, and a message
        sent from it is echoed by the server.  Only the menu that owns
        the connection reads it, and that menu is blocked inside a
        nested menu -- so the echo would only show up after going back
        to it.  Everything that is not a chat line is put back, in
        order, for the owning loop to handle.
        """
        read_line = getattr(self.server, "read_line", None)
        if not callable(read_line):
            return
        kept = []
        while True:
            try:
                line = read_line()
            except Exception:
                break
            if line is None:
                break
            if line.split(" ", 1)[0] in self._chat_line_commands:
                try:
                    self._process_server_event(line)
                except Exception:
                    from .lib.log import exception

                    exception("error handling chat line: %s", line)
            else:
                kept.append(line)
        if kept:
            pending = getattr(self.server, "_pending_lines", None)
            if pending is not None:
                pending[:0] = kept

    def _maybe_ping(self):
        """Send the heartbeat to the server if it is due.

        A client that waits in the lobby has nothing else to say, so
        without this the connection sits idle and a NAT gateway eventually
        drops it.  The connection then becomes half-open: writes still
        succeed locally, but the server receives nothing and never sees the
        client leave -- so the server keeps listing the player as online,
        and the reconnecting player is renamed to "player2".

        A broken connection raises ``ConnectionAbortedError``, which is left
        to propagate: the caller has to notice that the server is gone,
        exactly as it does for any other dead connection.
        """
        maybe_ping = getattr(self.server, "maybe_ping", None)
        if not callable(maybe_ping):
            return
        # Imported here, not at module level: clientserver imports this
        # module, so a module-level import would be circular.
        from .clientserver import ConnectionAbortedError

        try:
            maybe_ping()
        except ConnectionAbortedError:
            # The connection is broken.  Let the caller notice it the same
            # way it notices any other dead connection.
            raise
        except Exception:
            pass

    def _check_pong(self):
        """Notice that the server stopped answering the heartbeat.

        Writing to a dead socket *succeeds*, so the client cannot tell
        that the server is gone by writing to it.  It can only tell by
        waiting for an answer.  This is what turns the frozen menu into a
        proper "connection interrupted".
        """
        check_pong = getattr(self.server, "check_pong", None)
        if not callable(check_pong):
            return
        check_pong()

    def _poll_official_result(self):
        """Handle the lines that arrive after the match menu closed.

        The server decides the result of a match after the last player
        left (see ``Game.settle_match``), and sends "official_result"
        then.  The line can arrive a moment after the match menu closed,
        so lines are read here, in the lobby menus, too.

        Every line goes through ``_process_server_event``: a line read
        here must never be dropped.  An earlier version kept only the
        "official_result" line and discarded the others, which lost the
        refreshed "invitations" (a stale accept-invitation entry stayed in
        the lobby menu) and the "players" answer (the online players menu
        stayed empty, with no way back).
        """
        read_line = getattr(self.server, "read_line", None)
        if not callable(read_line):
            return
        while True:
            try:
                line = read_line()
            except Exception:
                return
            if line is None:
                return
            self._process_server_event(line)
            if self.end_loop:
                return

    def srv_official_result(self, args):
        """The official result of the last match: outcome, whether counted."""
        outcome = args[0] if args else "draw"
        counted = len(args) > 1 and args[1] == "1"
        if outcome == "win":
            msg = mp.RANKED_WIN_COUNTED if counted else mp.WIN_NOT_COUNTED
        elif outcome == "loss":
            msg = mp.RANKED_LOSS_RECORDED
        else:
            msg = mp.RANKED_DRAW_RECORDED
        voice.info(msg)

    def _process_server_event(self, s):
        e = s.strip().split(" ")
        if e[0] == "official_result":
            # The result of the last match, decided by the server.
            self._official_result_spoken = True
            self.srv_official_result(e[1:])
            return
        try:
            cmd = getattr(self, "srv_" + e[0])
        except AttributeError:
            if e[0] in ("all_orders", "pong"):
                info("ignored by ServerMenu: %s", s)
            elif e[0]:
                warning("not recognized by ServerMenu: %s", s)
        else:
            cmd(e[1:])

    def _process_available_server_lines(self):
        while True:
            s = self.server.read_line()
            if s is None:
                return
            self._process_server_event(s)
            if self.end_loop:  # received "quit"
                # stop reading
                return

    def loop(self):
        self.end_loop = False
        while not self.end_loop:
            self._process_available_server_lines()  # to avoid empty menus
            # Notice that the server stopped answering the heartbeat.  It
            # has to happen here, in the loop, and not only in
            # ``_try_to_get_choice``: the menu blocks inside
            # ``Menu.run()``, and that is where the player waits.
            self._check_pong()
            self._poll_official_result()
            self.step()
            if self.auto:
                if self.auto[0].run(self):
                    del self.auto[0]
            voice.update()  # for voice.info()
            time.sleep(0.01)

    def push(self, line):
        self.server.write_line(line)

    login = None

    def srv_update_menu(self, unused_args):
        self.update_menu(self.make_menu())

    def srv_maps(self, unused_args):
        # Lobby-only payload (InTheLobby.send_menu). Nested menus just ignore it.
        pass

    def srv_invitations(self, unused_args):
        pass

    def srv_quit(self, unused_args):
        voice.flush()
        # 重置战斗状态，停止服务器大厅音乐并播放主菜单音乐
        from soundrts.lib import sound
        sound.in_battle = False
        sound.play_menu_music()
        self.end_loop = True
        # 设置一个标志，表明我们应该直接返回主菜单而不是继续循环
        self.return_to_main_menu = True

    def srv_say(self, args):
        login, msg = args[0], args[1:]
        # 确保消息内容被处理为文本，而不是被解释为声音ID
        # 将每个单词包装为字符串，避免被解释为声音文件名
        text_msg = []
        for word in msg:
            # 如果是纯数字或可能与声音文件名匹配的字符串，确保它被处理为文本
            # 通过添加前缀"文本: "来确保它不会被解释为声音ID
            text_msg.append(
                word if word.startswith(LITERAL_TEXT_PREFIX)
                else LITERAL_TEXT_PREFIX + word
            )

        voice.info(literal_login(login) + mp.SAYS + text_msg)
        from . import chat_log

        chat_log.add(login + ": " + " ".join(msg), "say")

    def _player_status_msg(self, token):
        """The status sent in a player list line, back to a message."""
        try:
            parts = coerce_voice_msg_parts(eval_msg_and_volume(token)[0])
        except Exception:
            return []
        return parts

    def _read_players_line(self, args):
        """Parse a ``players`` answer into ``self.online_players``."""
        self.online_players = []
        for packed in args:
            fields = packed.split(",")
            login = fields[0]
            status = self._player_status_msg(fields[1]) if len(fields) > 1 else []
            room = self._player_status_msg(fields[2]) if len(fields) > 2 else []
            idle = len(fields) > 3 and fields[3] == "1"
            relation = fields[4] if len(fields) > 4 else ""
            is_self = len(fields) > 5 and fields[5] == "1"
            self.online_players.append(
                {
                    "login": login,
                    "status": status,
                    "room": room,
                    "idle": idle,
                    "relation": relation,
                    "self": is_self,
                }
            )

    def srv_players(self, args):
        """The online player list (one entry per player): open the list."""
        self._read_players_line(args)
        menu = OnlinePlayersMenu(
            self.server, auto=self.auto, menu_type="submenu"
        )
        menu.online_players = self.online_players
        menu.loop()

    def srv_no_players(self, unused_args):
        # Still open the list: it holds refresh / invisible / cancel, so
        # the player never gets stuck without a menu to go back from.
        voice.info(mp.NO_PLAYER_ONLINE)
        menu = OnlinePlayersMenu(self.server, auto=self.auto, menu_type="submenu")
        menu.online_players = []
        menu.loop()

    def srv_player_detail(self, args):
        """Details about one player: key=value fields, all text escaped.

        The details open as a menu instead of being queued as speech, so
        each line can be browsed with the up/down arrows and re-heard.
        """
        fields = {}
        for raw in args:
            if "=" in raw:
                key, value = raw.split("=", 1)
                fields[key] = unescape_text(value)
        self.last_player_detail = fields
        detail_menu(fields, self.server)

    def srv_player_info_error(self, args):
        reason = args[0] if args else ""
        if reason == "offline":
            voice.info(mp.WHISPER_TARGET_OFFLINE)
        else:
            voice.info(mp.BEEP)

    def srv_whisper_from(self, args):
        login = unescape_text(args[0]) if args else ""
        text = unescape_text(" ".join(args[1:]))
        self.last_whisper_from = login
        voice.info(
            mp.WHISPER_FROM + literal_login(login) + mp.PERIOD + literal_text_msg(text)
        )
        from . import chat_log

        chat_log.add(text, "whisper", login)

    def srv_whisper_sent(self, args):
        login = unescape_text(args[0]) if args else ""
        text = unescape_text(" ".join(args[1:]))
        voice.info(
            mp.WHISPER_TO + literal_login(login) + mp.PERIOD + literal_text_msg(text) + mp.PERIOD + mp.WHISPER_SENT
        )
        from . import chat_log

        chat_log.add(login + ": " + text, "whisper")

    def srv_whisper_error(self, args):
        reason = args[0] if args else ""
        msg = {
            "offline": mp.WHISPER_TARGET_OFFLINE,
            "blocked_target": mp.WHISPER_BLOCKED_YOU,
            "blocked_by_target": mp.WHISPER_BLOCKED_BY_TARGET,
            "too_fast": mp.WHISPER_TOO_FAST,
        }.get(reason, mp.BEEP)
        voice.info(msg)

    def srv_social(self, args):
        self.social = {}
        for raw in args:
            key, _, value = raw.partition("=")
            self.social[key] = [v for v in value.split(",") if v]
        # A menu that is showing the friends list redraws itself, so a
        # change made in another window (or on another machine) appears.
        refresh = getattr(self, "_refresh_social_menu", None)
        if callable(refresh):
            refresh()

    def srv_social_updated(self, args):
        kind, entry, present = (args + ["", "", ""])[:3]
        if kind == "block":
            # "added"/"removed" is the wrong word for a block: say
            # "blocked"/"unblocked" instead.
            label = mp.SOCIAL_BLOCKED if present == "1" else mp.SOCIAL_UNBLOCKED
        else:
            label = mp.SOCIAL_ADDED if present == "1" else mp.SOCIAL_REMOVED
        voice.info(label + literal_login(entry))

    def srv_friend_request(self, args):
        """Somebody added you as a friend: say who.

        Kept for an older server, which still sends this line for a friend
        request.  There is nothing to answer: a request is no longer
        accepted or refused, and the friend list shows the entry anyway.
        """
        login = unescape_text(args[0]) if args else ""
        voice.info(mp.FRIEND_REQUEST_RECEIVED + literal_login(login))

    def srv_friend_request_sent(self, args):
        voice.info(mp.FRIEND_REQUEST_SENT + literal_login(unescape_text(args[0])))

    def srv_friend_request_accepted(self, args):
        voice.info(mp.FRIEND_REQUEST_ACCEPTED + literal_login(unescape_text(args[0])))

    def srv_friend_request_rejected(self, args):
        voice.info(mp.FRIEND_REQUEST_REJECTED + literal_login(unescape_text(args[0])))

    def srv_friend_request_cancelled(self, args):
        voice.info(mp.FRIEND_REQUEST_CANCELLED + literal_login(unescape_text(args[0])))

    def srv_friend_request_refused(self, args):
        voice.info(mp.FRIEND_REQUEST_REFUSED + literal_login(unescape_text(args[0])))

    def srv_friend_request_pending(self, args):
        voice.info(mp.FRIEND_REQUEST_PENDING + literal_login(unescape_text(args[0])))

    def srv_friend_list_changed(self, args):
        voice.info(mp.FRIEND_LIST_CHANGED + literal_login(unescape_text(args[0])))

    def srv_sequence(self, args):
        play_sequence(args)

    def srv_logged_in(self, args):
        (login,) = args
        if login != self.server.login:
            voice.info(literal_login(login) + mp.HAS_JUST_LOGGED_IN)

    def srv_logged_out(self, args):
        (login,) = args
        voice.info(literal_login(login) + mp.HAS_JUST_LOGGED_OUT)

    def srv_msg(self, args):
        voice.info(*eval_msg_and_volume(" ".join(args)))

    def srv_invite_error(self, args):
        """邀请失败（按原因提示）"""
        reason = args[0] if args else ""
        msg = {
            "room": mp.INVITE_NEEDS_A_ROOM,
            "offline": mp.WHISPER_TARGET_OFFLINE,
            "busy": mp.INVITE_PLAYER_BUSY,
            "incompatible": mp.PLAYER_NOT_COMPATIBLE,
            # Same wording as a refused private message: a block is
            # never explained further, whichever side set it.
            "blocked": mp.WHISPER_BLOCKED_BY_TARGET,
        }.get(reason, mp.BEEP)
        voice.info(msg)

    def srv_invitation_sent(self, args):
        voice.info(mp.INVITE_SENT + literal_login(unescape_text(args[0]) if args else ""))

    def srv_invite_computer_error(self, unused_args):
        voice.info(mp.BEEP)

    def srv_wrong_password(self, unused_args):
        voice.info(mp.WRONG_ROOM_PASSWORD)

    def srv_register_error(self, unused_args):
        voice.info(mp.BEEP)

    def srv_game_already_started(self, unused_args):
        voice.info(mp.GAME_ALREADY_STARTED)

    def srv_too_many_games(self, unused_args):
        voice.info(mp.TOO_MANY_GAMES)

    def srv_clients(self, args):
        msg = insert_silences(sum([name(c) for c in args], []))
        voice.info(msg)

    def srv_game(self, args):
        minutes = args[-1]
        clients = args[-2]
        map_title = coerce_voice_msg_parts(args[:-2])
        voice.info(game_short_status(map_title, clients, minutes))

    def srv_invitation(self, args):
        admin_login = args[0]
        map_title = coerce_voice_msg_parts(args[1:])
        voice.info(literal_login(admin_login) + mp.INVITES_YOU + map_title)

    def _players_names(self, players):
        return insert_silences(sum([name(p) for p in players], []))

    def srv_registered(self, args):
        player_login, players = args
        players = players.split(",")
        voice.info(name(player_login) + mp.HAS_JUST_JOINED + self._players_names(players))

    def srv_alliance(self, args):
        player_login, alliance = args
        voice.info(mp.MOVE + name(player_login) + mp.TO_ALLIANCE + nb2msg(alliance))

    def srv_faction(self, args):
        player_login, faction = args
        faction_name = style.get(faction, "title")
        voice.info(name(player_login) + faction_name)

    def srv_spectate_success(self, unused_args):
        """成功开始旁观游戏。

        实际顺序是 start_spectating 先到并阻塞进对局，这条往往到不了菜单。
        旁观提示改由对局追上进度后播一次，这里不再开口。
        """
        pass

    def srv_spectate_error(self, args):
        """旁观游戏失败"""
        voice.info(mp.BEEP)

    def srv_spectator_joined(self, args):
        """旁观者加入通知（房主等待菜单也要能听到）"""
        login = args[0]
        voice.info(literal_login(login) + mp.SPECTATOR_JOINED)

    def srv_spectator_left(self, args):
        """旁观者离开通知"""
        login = args[0]
        voice.info(literal_login(login) + mp.SPECTATOR_LEFT)


class ServerMenu(_ServerMenu):

    invitations = ()
    rooms = ()

    def loop(self):
        # 调用父类的loop方法
        super().loop()
        # 不再直接调用main_menu，而是设置返回标志
        # 递归调用main_menu会导致栈溢出问题

    def _get_speed_submenu(self, args):
        n, title = args[:2]
        guest = args[2] if len(args) > 2 else None
        def go_treaty_menu(speed):
            return (self._get_treaty_submenu, (n, title, speed, guest))

        def go_random_map_menu(speed):
            return (self._open_random_map_server_menu, speed)

        # 定义取消时的操作
        def cancel_and_play_lobby_music():
            # 重置战斗状态，并播放服务器大厅音乐
            from soundrts.lib import sound
            sound.in_battle = False
            sound.play_server_lobby_music()
            return None

        if n == "random":
            Menu(
                title,
                [
                    (mp.SET_SPEED_TO_SLOW, go_random_map_menu("0.5")),
                    (mp.SET_SPEED_TO_NORMAL, go_random_map_menu("1.0")),
                    (mp.SET_SPEED_TO_FAST + nb2msg(2), go_random_map_menu("2.0")),
                    (mp.SET_SPEED_TO_FAST + nb2msg(4), go_random_map_menu("4.0")),
                    (mp.CANCEL, cancel_and_play_lobby_music),
                ],
                default_choice_index=1,
                menu_type="submenu",
            ).run()
            return

        Menu(
            title,
            [
                (mp.SET_SPEED_TO_SLOW, go_treaty_menu("0.5")),
                (mp.SET_SPEED_TO_NORMAL, go_treaty_menu("1.0")),
                (mp.SET_SPEED_TO_FAST + nb2msg(2), go_treaty_menu("2.0")),
                (mp.SET_SPEED_TO_FAST + nb2msg(4), go_treaty_menu("4.0")),
                (mp.CANCEL, cancel_and_play_lobby_music),
            ],
            default_choice_index=1,
            menu_type="submenu",
        ).run()

    def _get_treaty_submenu(self, args):
        n, title, speed, guest = args

        def create_with_treaty(treaty_min):
            def send(password):
                s = f"create {n} {speed} {treaty_min}"
                if password:
                    s += f" password={password}"
                if guest:
                    # The server invites the guest as soon as the room exists,
                    # so one menu does "choose a map, create the room, invite".
                    s += f" invite={guest}"
                self.server.write_line(s)

            return (lambda: ask_room_password(send, lambda: self._get_treaty_submenu((n, title, speed, guest))))

        def back_to_speed_menu():
            return self._get_speed_submenu((n, title, guest))

        def on_custom():
            minutes = prompt_custom_treaty_minutes()
            if minutes is None:
                self._get_treaty_submenu((n, title, speed, guest))
                return
            create_with_treaty(str(minutes))()

        entries = [
            (mp.TREATY + [":"] + mp.NO_TREATY, create_with_treaty("0")),
        ]
        for minutes in TREATY_MINUTE_CHOICES:
            entries.append(
                (mp.TREATY + nb2msg(minutes) + mp.MINUTES, create_with_treaty(str(minutes)))
            )
        entries.append((mp.TREATY + mp.CUSTOM_GAME_SPEED, on_custom))
        entries.append((mp.CANCEL, back_to_speed_menu))

        Menu(title, entries, default_choice_index=0, menu_type="submenu").run()

    def _open_random_map_server_menu(self, speed, guest=None):
        from .randommap_menu import RandomMapMenu

        server_mode = {
            "write_line": self.server.write_line,
            "speed": speed,
        }
        if guest:
            server_mode["invite"] = guest
        RandomMapMenu(
            on_ready=None,
            server_mode=server_mode,
        ).run()

    def _get_creation_submenu(self, guest=None):
        title = mp.START_A_GAME_ON

        # 定义取消时的操作
        def cancel_and_play_lobby_music():
            # 重置战斗状态，并播放服务器大厅音乐
            from soundrts.lib import sound
            sound.in_battle = False
            sound.play_server_lobby_music()
            return None

        menu = Menu(title, remember="mapmenu", menu_type="submenu")
        menu.append(mp.RMG_RANDOM_MAP, (self._get_speed_submenu, ("random", title + mp.RMG_RANDOM_MAP, guest)))
        for n, m in enumerate(self.maps):
            menu.append(m, (self._get_speed_submenu, (n, title + m, guest)))
        menu.append(mp.CANCEL, cancel_and_play_lobby_music)
        return menu

    # 添加新方法，在用户选择菜单项后才播放音乐
    def _on_creation_menu_selected(self, guest=None):
        # 重置战斗状态，并播放创建游戏菜单音乐
        from soundrts.lib import sound
        sound.in_battle = False
        sound.play_game_creation_music()

        # 获取并运行菜单
        menu = self._get_creation_submenu(guest)
        return menu.run()

    def _invite_player(self, login):
        """Choose a map, create the room, and invite the player in one flow."""
        from soundrts.lib import sound
        sound.in_battle = False
        sound.play_game_creation_music()
        self._get_creation_submenu(login).run()

    def make_menu(self):
        menu = Menu(menu_type="main")
        for g in self.invitations:
            login = g[1]
            title = normalize_map_title_for_voice(g[2:])
            menu.append(
                mp.ACCEPT_INVITATION_FROM + literal_login(login) + title,
                (self.server.write_line, "register %s" % g[0]),
            )
        menu.append(mp.ROOM_LIST, self._room_list_menu)
        menu.append(mp.START_A_GAME_ON, self._on_creation_menu_selected)
        menu.append(mp.ONLINE_PLAYERS, self._online_players_menu)
        menu.append(mp.FRIEND_LIST, self._friends_menu)
        # 新增：合作战役菜单（使用消息常量以支持多语言）
        menu.append(mp.COOP_CAMPAIGN, self._coop_campaign_menu)
        menu.append(mp.QUIT2, (self.server.write_line, "quit"))
        return menu

    def _online_players_menu(self):
        """Ask the server for the online players, then open the list."""
        self.server.write_line("players")
        OnlinePlayersMenu(
            self.server,
            auto=self.auto,
            menu_type="submenu",
            invite_player=self._invite_player,
        ).loop()

    def _friends_menu(self):
        """Open the friends / requests / blocked list (asks the server)."""
        FriendsMenu(self.server, auto=self.auto).loop()
        # Do NOT ask for "players" here: the lobby's srv_players opens the
        # online players menu, so the answer would trap the player in a
        # second menu right after leaving this one.  The lobby asks for the
        # player list itself whenever it needs a refresh.

    def srv_welcome(self, args):
        self.server.login, server_login = args
        voice.important(
            mp.WELCOME + literal_login(self.server.login) + mp.ON_THE_SERVER_OF + literal_login(server_login)
        )

    def srv_invitations(self, args):
        self.invitations = [x.split(",") for x in args]

    def srv_open_rooms(self, args):
        self.srv_rooms(args)

    def srv_rooms(self, args):
        rooms = []
        for packed in args:
            room = parse_room_pack(packed)
            if room:
                rooms.append(room)
        self.rooms = rooms

    def srv_no_rooms(self, unused_args):
        self.rooms = []

    def srv_maps(self, args):
        self.maps = [x.split(",") for x in args]

    def srv_game_admin_menu(self, args):
        menu = GameAdminMenu(self.server, auto=self.auto, menu_type="submenu")
        try:
            menu._is_coop_campaign = bool(int(args[0])) if args else False
        except (IndexError, ValueError):
            menu._is_coop_campaign = False
        menu.loop()

    def srv_game_guest_menu(self, unused_args):
        GameGuestMenu(self.server, auto=self.auto, menu_type="submenu").loop()

    def _coop_campaign_menu(self):
        """合作战役：选择战役、章节、速度、公开性、条约分钟数，然后发送 create_campaign 命令"""
        # 播放创建游戏菜单音乐
        from soundrts.lib import sound
        sound.in_battle = False
        sound.play_game_creation_music()

        # 只列出 campaign.txt 声明 ``coop_campaign 1`` 的战役。
        campaigns = res.coop_campaigns()
        if not campaigns:
            voice.info(["没有可用合作战役"])
            return None

        # 选择战役
        def _select_campaign():
            m = Menu(mp.SELECT_COOP_CAMPAIGN, menu_type="submenu")
            for c in campaigns:
                m.append(c.title, (lambda _c=c: _select_chapter(_c)))
            m.append(mp.CANCEL, None)
            m.run()

        # 选择章节（按合作战役独立进度：coop_chapter，与单人 chapter 无关）
        def _select_chapter(campaign):
            bookmark = campaign._get_coop_bookmark()
            m = Menu(mp.SELECT_COOP_CHAPTER, menu_type="submenu")
            for ch in campaign.coop_menu_chapters():
                prefix = nb2msg(ch.number) if ch.number > 0 else []
                if ch.number < bookmark:
                    action = (lambda _c=campaign, _ch=ch: _on_coop_chapter_selected(_c, _ch))
                    m.append(prefix + ch.title + mp.MISSION_COMPLETED, action)
                elif ch.number == bookmark:
                    m.append(
                        prefix + ch.title,
                        (lambda _c=campaign, _ch=ch: _on_coop_chapter_selected(_c, _ch)),
                    )
                else:
                    m.append(prefix + mp.MISSION_LOCKED, None)
            m.append(mp.CANCEL, _select_campaign)
            m.run()

        def _on_coop_chapter_selected(campaign, chapter):
            from .campaign import CutSceneChapter

            if isinstance(chapter, CutSceneChapter):
                _run_coop_cutscene(campaign, chapter)
                return
            _select_difficulty(campaign, chapter)

        def _run_coop_cutscene(campaign, chapter):
            prev_mods = res.mods
            coop_campaign_obj = res.apply_campaign_resources(campaign.name)
            try:
                chapter.run_for_coop()
            finally:
                if coop_campaign_obj is not None:
                    res.set_campaign()
                    if coop_campaign_obj.mods is not None and res.mods != prev_mods:
                        res.set_mods(prev_mods)
            _select_chapter(campaign)

        # 选择难度（帝国时代决定版风格：越难敌人越强，且随玩家人数提升）
        def _select_difficulty(campaign, chapter):
            from .coop_difficulty import LEVELS, label

            current = campaign.get_coop_difficulty()
            default_idx = 1
            entries = []
            for i, lvl in enumerate(LEVELS):
                if lvl == current:
                    default_idx = i
                entries.append(
                    (label(lvl), (lambda _l=lvl: _choose_coop_difficulty(campaign, chapter, _l)))
                )
            entries.append((mp.CANCEL, lambda: _select_chapter(campaign)))
            Menu(
                mp.DIFFICULTY,
                entries,
                default_choice_index=default_idx,
                menu_type="submenu",
            ).run()

        def _choose_coop_difficulty(campaign, chapter, difficulty):
            campaign.set_coop_difficulty(difficulty)
            _select_speed(campaign, chapter, difficulty)

        # 选择速度，然后可选设置房间密码
        def _select_speed(campaign, chapter, difficulty):
            title = mp.SPEED

            def _go_password(speed):
                return (lambda: _select_password(campaign, chapter, speed, difficulty))

            Menu(
                title,
                [
                    (mp.SET_SPEED_TO_SLOW, _go_password("0.5")),
                    (mp.SET_SPEED_TO_NORMAL, _go_password("1.0")),
                    (mp.SET_SPEED_TO_FAST + nb2msg(2), _go_password("2.0")),
                    (mp.SET_SPEED_TO_FAST + nb2msg(4), _go_password("4.0")),
                    (mp.CANCEL, lambda: _select_difficulty(campaign, chapter)),
                ],
                default_choice_index=1,
                menu_type="submenu",
            ).run()

        def _select_password(campaign, chapter, speed, difficulty):
            def send(password):
                _send_create_campaign(
                    (campaign, chapter, speed, "0", difficulty, password)
                )

            ask_room_password(
                send,
                lambda: _select_speed(campaign, chapter, difficulty),
            )

        def _send_create_campaign(args):
            from .coop_difficulty import normalize_level

            difficulty = None
            password = ""
            if len(args) == 4:
                campaign, chapter, speed, treaty = args
            elif len(args) == 5:
                campaign, chapter, speed, treaty, difficulty = args
            elif len(args) == 6:
                campaign, chapter, speed, treaty, difficulty, password = args
            else:
                return None
            name = campaign.name
            n = chapter.number
            cmd = f"create_campaign {name} {n} {speed} {treaty}"
            if password:
                cmd += f" password={password}"
            if difficulty:
                cmd += f" difficulty={normalize_level(difficulty)}"
            self.server.write_line(cmd)

        _select_campaign()
        return None

    def _room_list_menu(self):
        from soundrts.lib import sound
        sound.in_battle = False
        sound.play_server_lobby_music()
        self.server.write_line("list_rooms")
        RoomListMenu(self.server, auto=self.auto, menu_type="submenu").loop()

    def _spectate_games_menu(self):
        self._room_list_menu()

    running_games = []

    def srv_running_games(self, args):
        """接收服务器发送的正在进行的游戏列表"""
        self.running_games = []
        for game_info in args:
            # 解析游戏信息：游戏ID,地图名称,玩家列表,进行时间(分钟)
            parts = game_info.split(",")
            if len(parts) >= 4:
                game_id = parts[0]
                map_name = parts[1]
                players = parts[2] if parts[2] else "无玩家"
                minutes = parts[3]
                self.running_games.append((game_id, map_name, players, minutes))

    def srv_no_running_games(self, unused_args):
        """接收服务器通知：没有正在进行的游戏"""
        self.running_games = []
        voice.info(mp.NO_GAMES_AVAILABLE)


_AI_LOGIN_LABELS = {
    "ai_beginner": mp.BEGINNER_COMPUTER,
    "ai_intermediate": mp.INTERMEDIATE_COMPUTER,
    "ai_advanced": mp.ADVANCED_COMPUTER,
    "ai_expert": mp.EXPERT_COMPUTER,
    "ai_nightmare": mp.NIGHTMARE_COMPUTER,
}


def name(login):
    """Return a speakable name without letting numeric logins hit tts IDs."""
    if login == "ai_coop":
        return mp.COOP_AI_PARTNER
    if login.startswith("ai_"):
        return ai_player_label(login[3:])
    return player_name_msg(login)


def literal_login(login):
    """Alias for :func:`name`, for call sites that have a raw server login."""
    return player_name_msg(login)


class _BeforeGameMenu(_ServerMenu):

    registered_players = ()
    _is_coop_campaign = False
    # 合作战役难度：服务器在 start_game 之前用 coop_difficulty 行下发已算定的
    # 敌人强度百分比（含玩家人数缩放）。默认 100 = 标准强度。
    _coop_enemy_hp = 100
    _coop_enemy_damage = 100
    _coop_difficulty = ""

    def srv_coop_difficulty(self, args):
        """接收服务器下发的合作战役难度（敌人 hp% / 伤害% / 等级名）。

        该行总在 start_game 之前到达，由 srv_start_game 读取并配置世界。
        """
        try:
            self._coop_enemy_hp = int(args[0])
            self._coop_enemy_damage = int(args[1])
        except (IndexError, ValueError):
            self._coop_enemy_hp = 100
            self._coop_enemy_damage = 100
        self._coop_difficulty = args[2] if len(args) >= 3 else ""

    def srv_map(self, args: List[str]) -> None:
        # warning: args is split from a stripped string
        self.map = res.unpack_map(" ".join(args).encode(), save=True)
        res.set_map(self.map)
        # 合作战役：地图名形如「战役/章节」时尽早加载战役 tts，避免只播 loc_ch02_* 原文
        res.apply_campaign_from_map_name(getattr(self.map, "name", ""))
        # 强制重新加载规则以确保地图特定规则被应用
        res.load_rules_and_ai()
        # 规范化地图标题：章节号用数值读法，避免命中 tts.txt 的 "1" 等条目
        try:
            self.map.title = normalize_map_title_for_voice(
                getattr(self.map, "title", []),
                getattr(self.map, "name", ""),
            )
        except Exception:
            pass

    def srv_registered_players(self, args):
        self.registered_players = [p.split(",") for p in args]

    def _game_status(self, players):
        msg = nb2msg(len(players)) + mp.PLAYERS_ON + nb2msg(self.map.nb_players_max)
        if len(players) >= self.map.nb_players_min:
            msg += mp.THE_GAME_WILL_START_WHEN_ORGANIZER_IS_READY
        else:
            msg += mp.NOT_ENOUGH_PLAYERS + nb2msg(self.map.nb_players_min)
        msg += mp.PERIOD + self._players_names(players)
        return msg

    def srv_registered(self, args):
        player_login, players = args
        players = players.split(",")
        voice.info(name(player_login) + mp.HAS_JUST_JOINED + self._game_status(players))

    def _add_faction_menu(self, menu, pn, p, pr):
        from .faction_progress import faction_intro_msgs, show_faction_intro_menu

        if len(rules.factions) > 1:
            for r in ["random_faction"] + rules.factions:
                if r != pr:
                    on_info = None
                    if faction_intro_msgs(r):
                        on_info = lambda _r=r: show_faction_intro_menu(_r)
                    menu.append(
                        name(p) + style.get(r, "title"),
                        (self.server.write_line, f"faction {pn} {r}"),
                        on_info=on_info,
                    )

    def srv_start_game(self, args):
        # 兼容老参数顺序: players, local_login, seed, speed
        # 新增可选第5-8个参数: 条约分钟数、是否合作、战役名、章节号
        # 注意：servereroom.py 的 notify 一共发 8 个位置参数（不含命令名），
        # 所以判断阈值用 8 而不是 9——历史上写 ``>= 9`` 会让 8 参数的合作战役
        # 走到 ``>= 5`` 分支，导致 ``is_coop`` / ``coop_campaign_name`` /
        # ``coop_chapter`` 在客户端被默默丢弃，再也无法走"通关后解锁下一章"。
        treaty_minutes = 0
        is_coop = 0
        coop_campaign_name = ""
        coop_chapter = ""
        if len(args) >= 8:
            players, local_login, seed, speed, treaty_minutes, is_coop, coop_campaign_name, coop_chapter = args[:8]
        elif len(args) >= 5:
            players, local_login, seed, speed, treaty_minutes = args[:5]
        else:
            players, local_login, seed, speed = args[:4]
        players = [p.split(",") for p in players.split(";")]
        seed = int(seed)
        speed = float(speed)
        game = MultiplayerGame(self.map, players, local_login, self.server, seed, speed)
        # 将条约分钟数传递给游戏会话（由游戏会话配置世界）
        try:
            game.treaty_minutes = int(treaty_minutes)
        except Exception:
            game.treaty_minutes = 0
        # 传递合作战役上下文
        try:
            game.is_coop_campaign = bool(int(is_coop)) if is_coop != "" else False
            game.coop_campaign_name = coop_campaign_name
            game.coop_chapter = int(coop_chapter) if str(coop_chapter).isdigit() else None
        except Exception:
            pass
        # 传递合作战役难度（敌人强度），由 game.run 写入世界，确定性应用到敌方单位
        game.enemy_hp_factor = int(getattr(self, "_coop_enemy_hp", 100) or 100)
        game.enemy_damage_factor = int(getattr(self, "_coop_enemy_damage", 100) or 100)
        game.coop_difficulty = getattr(self, "_coop_difficulty", "") or ""
        # 关卡内容按难度分支：难度等级名也必须进世界，否则各端的
        # ``(difficulty standard)`` 之类条件会给出不同结果。
        game.scenario_difficulty = game.coop_difficulty
        game.auto = self.auto

        # 合作战役：像单人战役 Campaign.run 那样加载该战役的资源层
        # （mods + 战役 rules.txt + 战役 ui/tts.txt）。否则：
        #  1) 战役专属单位无法创建 -> "couldn't create an initial unit"；
        #  2) square_name 地名别名（如 loc_ch01_south）不会被翻译（语音读出原始 key）。
        # 确定性：所有客户端加载同一战役的同一份 rules，世界构建一致；
        # tts 仅影响本地语音，不参与模拟，不会引起不同步。
        coop_campaign_obj = None
        prev_mods = res.mods
        if getattr(game, "is_coop_campaign", False) and coop_campaign_name:
            coop_campaign_obj = res.apply_campaign_resources(coop_campaign_name)
        if coop_campaign_obj is None:
            coop_campaign_obj = res.apply_campaign_from_map_name(
                getattr(self.map, "name", "")
            )
        # A chat window opened in the lobby is wired to the lobby's "say":
        # left open, it keeps sending lobby commands during the match, and
        # the player only sees them once back in the lobby.  Close it; F7
        # in the match opens a panel wired to the game instead.
        try:
            from . import native_input

            native_input.close_chat()
        except Exception:
            pass
        try:
            game.run()
        finally:
            # Always leave the server room, even if run() never reached post_run
            # (map error, exception). Otherwise the room stays "in progress".
            try:
                if not getattr(game, "_quit_game_sent", False):
                    self.server.write_line("quit_game")
            except Exception:
                pass
            # 游戏结束后还原资源层，避免污染服务器大厅与后续对局
            if coop_campaign_obj is not None:
                res.set_campaign()
                if coop_campaign_obj.mods is not None and res.mods != prev_mods:
                    res.set_mods(prev_mods)
        self.end_loop = True


class GameAdminMenu(_BeforeGameMenu):

    available_players = ()

    def _player_at_alliance(self, alliance):
        for login, pa, pr in self.registered_players:
            if int(pa) == alliance:
                return login, pa, pr
        return None

    def _coop_slot_status_label(self, slot):
        prefix = mp.COOP_PLAYER + nb2msg(slot)
        occupant = self._player_at_alliance(slot)
        if occupant is None:
            return prefix + mp.COOP_SLOT_OPEN
        return prefix + name(occupant[0])

    def _open_coop_slot_menu(self, slot):
        occupant = self._player_at_alliance(slot)

        def _set_ai():
            self.server.write_line(f"set_coop_slot {slot} ai")

        def _set_open():
            self.server.write_line(f"set_coop_slot {slot} open")

        entries = []
        if occupant is None:
            entries.append((mp.COOP_SET_AI_PARTNER, _set_ai))
        elif occupant[0] == "ai_coop":
            entries.append((mp.COOP_SET_OPEN, _set_open))
        entries.append((mp.BACK, None))
        Menu(
            self._coop_slot_status_label(slot),
            entries,
            menu_type="submenu",
        ).run()

    def _add_coop_slot_entries(self, menu):
        """帝国时代决定版式合作槽位：逐位显示空缺/人类/合作 AI 队友。"""
        try:
            max_slots = int(self.map.nb_players_max)
        except Exception:
            max_slots = 1
        for slot in range(2, max_slots + 1):
            menu.append(
                self._coop_slot_status_label(slot),
                (lambda _s=slot: self._open_coop_slot_menu(_s)),
            )

    def _coop_slot_has_ai_partner(self, slot):
        occupant = self._player_at_alliance(slot)
        return occupant is not None and occupant[0] == "ai_coop"

    def _can_invite_coop_partner(self):
        try:
            max_slots = int(self.map.nb_players_max)
        except Exception:
            return False
        for slot in range(2, max_slots + 1):
            occupant = self._player_at_alliance(slot)
            if occupant is None:
                return True
            if self._coop_slot_has_ai_partner(slot):
                return True
        return False

    def _has_open_coop_slot(self):
        try:
            max_slots = int(self.map.nb_players_max)
        except Exception:
            return False
        for slot in range(2, max_slots + 1):
            if self._player_at_alliance(slot) is None:
                return True
        return False

    def make_menu(self):
        menu = Menu(self.map.title, menu_type="submenu")
        if getattr(self, "_is_coop_campaign", False):
            self._add_coop_slot_entries(menu)
            if self._can_invite_coop_partner():
                for p in self.available_players:
                    menu.append(
                        mp.INVITE + [p], (self.server.write_line, "invite %s" % p)
                    )
        elif len(self.registered_players) < self.map.nb_players_max:
            for p in self.available_players:
                menu.append(mp.INVITE + [p], (self.server.write_line, "invite %s" % p))
            for ai_type in get_menu_ai_difficulties():
                menu.append(
                    ai_invite_label(ai_type),
                    (self.server.write_line, "invite_ai %s" % ai_type),
                )
        if len(self.registered_players) >= self.map.nb_players_min:
            menu.append(mp.START, (self.server.write_line, "start"))
        if not getattr(self, "_is_coop_campaign", False):
            for pn, (login, pa, pr) in enumerate(self.registered_players):
                pa = int(pa)
                for a in range(1, len(self.registered_players) + 1):
                    if a != pa:
                        menu.append(
                            mp.MOVE + name(login) + mp.TO_ALLIANCE + nb2msg(a),
                            (self.server.write_line, f"move_to_alliance {pn} {a}"),
                        )
                if login == self.server.login or login.startswith("ai_"):
                    self._add_faction_menu(menu, pn, login, pr)
        else:
            for pn, (login, pa, pr) in enumerate(self.registered_players):
                if login == self.server.login:
                    self._add_faction_menu(menu, pn, login, pr)
        menu.append(
            mp.CANCEL + mp.CANCEL_THIS_GAME, (self.server.write_line, "cancel_game")
        )
        return menu

    def srv_available_players(self, args):
        self.available_players = args


class GameGuestMenu(_BeforeGameMenu):
    def _get_player(self):
        for pn, (login, pa, pr) in enumerate(self.registered_players):
            if login == self.server.login:
                return pn, login, pr

    def make_menu(self):
        menu = Menu(self.map.title, menu_type="submenu")
        self._add_faction_menu(menu, *self._get_player())
        menu.append(
            mp.QUIT2 + mp.LEAVE_THIS_GAME, (self.server.write_line, "unregister")
        )
        return menu


class RoomListMenu(_ServerMenu):
    """Unified lobby room list: join or spectate waiting rooms, spectate started matches."""

    def __init__(self, server, auto=False, menu_type="main"):
        super().__init__(server, auto, menu_type)
        self.rooms = []

    def srv_update_menu(self, unused_args):
        # Host start / lobby refresh still sends maps + invitations + update_menu.
        # Rebuilding from self.rooms would keep a stale Join button.
        self.server.write_line("list_rooms")

    def _room_voice(self, room):
        title = normalize_map_title_for_voice(room["title"])
        msg = (
            title
            + mp.PERIOD
            + literal_login(room["admin"])
            + mp.PERIOD
            + self._players_names(room["players"])
        )
        if room["locked"]:
            msg = msg + mp.PERIOD + mp.PASSWORD_PROTECTED
        if room["started"]:
            try:
                minutes = int(room["minutes"])
            except (TypeError, ValueError):
                minutes = 0
            msg = msg + mp.PERIOD + mp.GAME_IN_PROGRESS + mp.PERIOD + nb2msg(minutes) + mp.MINUTES
        else:
            msg = msg + mp.PERIOD + mp.ROOM_WAITING
        return msg

    def _prompt_password(self, locked):
        if not locked:
            return ""
        pw = input_string(
            mp.ENTER_ROOM_PASSWORD,
            pattern=r"^[A-Za-z0-9]$",
            max_length=20,
        )
        return pw

    def _join_room(self, room):
        pw = self._prompt_password(room["locked"])
        if pw is None:
            return
        if pw:
            self.server.write_line(f"register {room['id']} {pw}")
        else:
            self.server.write_line(f"register {room['id']}")

    def _spectate_room(self, room):
        pw = self._prompt_password(room["locked"])
        if pw is None:
            return
        if pw:
            self.server.write_line(f"spectate {room['id']} {pw}")
        else:
            self.server.write_line(f"spectate {room['id']}")

    def _open_room_actions(self, room):
        entries = []
        if room["joinable"]:
            entries.append((mp.JOIN_OPEN_GAME, lambda: self._join_room(room)))
        if room["spectatable"]:
            entries.append((mp.SPECTATE_GAME, lambda: self._spectate_room(room)))
        if not entries:
            voice.info(mp.ROOM_FULL)
            return
        entries.append((mp.CANCEL, None))
        Menu(mp.SELECT_ROOM_ACTION, entries, menu_type="submenu").run()

    def make_menu(self):
        menu = Menu(mp.ROOM_LIST, menu_type="submenu")
        if self.rooms:
            for room in self.rooms:
                menu.append(self._room_voice(room), (lambda r=room: self._open_room_actions(r)))
        else:
            menu.append(mp.NO_ROOMS, None)
        menu.append(mp.REFRESH_ROOM_LIST, (self.server.write_line, "list_rooms"))

        def cancel_room_list():
            self.end_loop = True
            return None

        menu.append(mp.CANCEL, cancel_room_list)
        return menu

    def srv_rooms(self, args):
        rooms = []
        for packed in args:
            room = parse_room_pack(packed)
            if room:
                rooms.append(room)
        self.rooms = rooms
        self.update_menu(self.make_menu())

    def srv_no_rooms(self, unused_args):
        self.rooms = []
        voice.info(mp.NO_ROOMS)
        self.update_menu(self.make_menu())

    def srv_game_guest_menu(self, unused_args):
        GameGuestMenu(self.server, auto=self.auto, menu_type="submenu").loop()
        self.end_loop = True

    def srv_running_games(self, args):
        self.srv_rooms(args)

    def srv_no_running_games(self, unused_args):
        self.srv_no_rooms(unused_args)

    def srv_waiting_to_spectate(self, unused_args):
        menu = WaitingToSpectateMenu(self.server, auto=self.auto, menu_type="submenu")
        menu.loop()
        if getattr(menu, "_did_enter_game", False):
            self.end_loop = True
        else:
            self.server.write_line("list_rooms")

    def srv_start_spectating(self, args):
        """开始旁观游戏

        服务器格式（新）: <packed_players> <scenario...> <speed> <seed> <treaty_minutes> <enemy_hp%> <enemy_damage%> <difficulty>
        旧格式: <packed_players> <scenario...> <speed> <seed> <treaty_minutes> <enemy_hp%> <enemy_damage%>
        更旧: <packed_players> <scenario...> <speed> <seed> <treaty_minutes>
        最旧: <packed_players> <scenario...> <speed>
        从两端定位字段，使中间的地图名即使含空格也能正确解析。
        """
        players_str = args[0]
        enemy_hp = 100
        enemy_damage = 100
        difficulty = ""
        if len(args) >= 8:
            # 最新的格式：末尾多一个难度等级名（关卡内容按难度分支）。
            speed = float(args[-6])
            seed = int(args[-5])
            treaty = int(args[-4])
            enemy_hp = int(args[-3])
            enemy_damage = int(args[-2])
            difficulty = args[-1]
            map_name = " ".join(args[1:-6])
        elif len(args) >= 7:
            speed = float(args[-5])
            seed = int(args[-4])
            treaty = int(args[-3])
            enemy_hp = int(args[-2])
            enemy_damage = int(args[-1])
            map_name = " ".join(args[1:-5])
        elif len(args) >= 5:
            speed = float(args[-3])
            seed = int(args[-2])
            treaty = int(args[-1])
            map_name = " ".join(args[1:-3])
        else:
            speed = float(args[-1])
            seed = 0
            treaty = 0
            map_name = " ".join(args[1:-1])
        players = [p.split(",") for p in players_str.split(";")]

        from .game import SpectatorGame
        game = SpectatorGame(map_name, players, self.server, speed, seed, treaty)
        game.enemy_hp_factor = enemy_hp
        game.enemy_damage_factor = enemy_damage
        game.scenario_difficulty = difficulty
        game.coop_difficulty = difficulty
        game.auto = self.auto
        # Same as srv_start_game: a lobby chat window must not outlive the
        # lobby (its "say" is a lobby command, not the match's chat).
        try:
            from . import native_input

            native_input.close_chat()
        except Exception:
            pass
        game.run()
        self.end_loop = True


class WaitingToSpectateMenu(_ServerMenu):
    """Unstarted room: wait until the host starts, then enter SpectatorGame."""

    _did_enter_game = False

    def loop(self):
        # Spectating.send_menu is a no-op, so nobody sends update_menu.
        # Apply the quit row now or the screen is empty and Esc does nothing.
        self.update_menu(self.make_menu())
        super().loop()

    def make_menu(self):
        menu = Menu(mp.THE_GAME_WILL_START_WHEN_ORGANIZER_IS_READY, menu_type="submenu")
        menu.append(
            mp.QUIT2 + mp.LEAVE_THIS_GAME,
            (self.server.write_line, "quit_spectating"),
        )
        return menu

    def srv_quit(self, unused_args):
        # Host cancelled or this client left: return to the room list, not the main menu.
        voice.flush()
        self.end_loop = True

    def srv_start_spectating(self, args):
        self._did_enter_game = True
        RoomListMenu.srv_start_spectating(self, args)


class SpectateMenu(RoomListMenu):
    """Kept so older tests/callers still find the spectate submenu class."""


PLAYER_STATUS_LABELS = {
    "lobby": "PLAYER_STATUS_WAITING",
    "room": "PLAYER_STATUS_IN_ROOM",
    "playing": "PLAYER_STATUS_PLAYING",
    "spectating": "PLAYER_STATUS_SPECTATING",
}


def detail_menu(fields, server=None):
    """The details of one player, browsable line by line.

    A menu, not queued speech: the up/down arrows move from one line to
    the next, so a line can be re-heard without waiting for the rest.
    When a server is given, a "refresh" entry asks for the details again.
    """
    from . import msgparts as mp

    login = fields.get("name", "")
    entries = [(msg, None) for msg in player_detail_msgs(fields)]
    if server is not None and login:
        entries.append((mp.PLAYER_ACTION_REFRESH, (server.write_line, f"player_info {login}")))
    entries.append((mp.CANCEL, None))
    Menu(mp.PLAYER_DETAILS + literal_login(login), entries, menu_type="submenu").run()


def player_detail_msgs(fields):
    """Voice messages for the details of one player (see srv_player_detail)."""
    from . import msgparts as mp
    from .lib.msgs import nb2msg

    msgs = []
    login = fields.get("name", "")
    if login:
        msgs.append(literal_login(login))
    status = fields.get("status", "lobby")
    status_const = PLAYER_STATUS_LABELS.get(status)
    if status_const:
        msgs.append(getattr(mp, status_const))
    elif status == "offline":
        msgs.append(mp.WHISPER_TARGET_OFFLINE)
    if fields.get("room"):
        msgs.append(mp.PLAYER_CURRENT_ROOM + [fields["room"]])
    if fields.get("match_minutes"):
        msgs.append(
            mp.PLAYER_MATCH_TIME
            + nb2msg(int(fields["match_minutes"]))
            + mp.MINUTES
        )
    if fields.get("connected_minutes"):
        msgs.append(
            mp.PLAYER_CONNECTED_FOR
            + nb2msg(int(fields["connected_minutes"]))
            + mp.MINUTES
        )
    identity = fields.get("identity", "name")
    if status != "offline":
        msgs.append(
            {
                "code": mp.PLAYER_VERIFIED_FRIEND_CODE,
                "friend": mp.PLAYER_VERIFIED_FRIEND,
            }.get(identity, mp.PLAYER_NAME_ONLY)
        )
    if fields.get("rank"):
        try:
            rank = coerce_voice_msg_parts(fields["rank"].split(","))
        except Exception:
            rank = []
        if rank:
            msgs.append(mp.PLAYER_RANK + rank)
    msgs.append(mp.PLAYER_MEDALS + nb2msg(int(fields.get("medals", 0) or 0)))
    honors = int(fields.get("honors", 0) or 0)
    if honors:
        msgs.append(mp.PLAYER_HONORS + nb2msg(honors))
    games = int(fields.get("games", 0) or 0)
    if games:
        msgs.append(
            mp.PLAYER_MATCHES
            + nb2msg(games)
            + mp.COMMA
            + mp.PLAYER_WINS
            + nb2msg(int(fields.get("wins", 0) or 0))
            + mp.COMMA
            + mp.PLAYER_LOSSES
            + nb2msg(int(fields.get("losses", 0) or 0))
            + mp.COMMA
            + mp.PLAYER_DRAWS
            + nb2msg(int(fields.get("draws", 0) or 0))
        )
        if fields.get("win_rate"):
            msgs.append(
                mp.PLAYER_WIN_RATE
                + nb2msg(int(fields["win_rate"]))
                + mp.PERCENT
            )
        if fields.get("best_score"):
            msgs.append(mp.PLAYER_BEST_SCORE + nb2msg(int(fields["best_score"])))
        if fields.get("average_score"):
            msgs.append(
                mp.PLAYER_AVERAGE_SCORE + nb2msg(int(fields["average_score"]))
            )
        msgs.append(mp.PLAYER_PROFILE_SOURCE)
    else:
        msgs.append(mp.PLAYER_NO_HISTORY)
    if fields.get("compatible") == "0":
        msgs.append(mp.PLAYER_NOT_COMPATIBLE)
    if fields.get("idle") == "1":
        msgs.append(mp.PLAYER_IDLE)
    if fields.get("invisible") == "1":
        msgs.append(mp.PLAYER_INVISIBLE)
    return msgs


# Section headings inside FriendsMenu.  They must be looked up lazily
# because mp is imported at module level but may be reloaded per locale.
def _friend_section_titles():
    return {
        "requests": mp.FRIEND_REQUESTS,
        "friends": mp.SOCIAL_FRIENDS,
        "blocked": mp.SOCIAL_BLOCKED,
    }


class FriendsMenu(_ServerMenu):
    """Friends, blocked players, and requests left by an older server.

    Adding a friend is immediate (see ``player_social``), so the list is
    the only place a friend is managed: details, remove, block.  A
    "requests" section can still appear when the JSON file was written by
    an older server; it is shown read only, since such a request can no
    longer be accepted or refused.

    Everything is re-read from the server when a "social" line arrives,
    so a change made in another menu shows up without reopening the menu.
    """

    def __init__(self, server, auto=False, menu_type="submenu"):
        super().__init__(server, auto, menu_type)

    def ask_for_lists(self):
        """Ask the server for a fresh copy of the three lists."""
        self.server.write_line("social")

    def _refresh_social_menu(self):
        """A "social" line arrived: redraw, keeping the player's place."""
        self.update_menu(self.make_menu())

    def _open(self, login, entries, title):
        entries = list(entries) + [(mp.CANCEL, None)]
        Menu(title, entries, menu_type="submenu").run()

    def _request_actions(self, login):
        """A request saved by an older server: shown, not answerable."""
        self._open(
            login,
            [],
            mp.FRIEND_REQUEST_RECEIVED + literal_login(login),
        )

    def _friend_actions(self, login):
        self._open(
            login,
            [
                (mp.PLAYER_ACTION_DETAILS, (self.server.write_line, f"player_info {login}")),
                (mp.SOCIAL_REMOVE_FRIEND, (self.server.write_line, f"friend {login}")),
                (mp.SOCIAL_BLOCK, (self.server.write_line, f"block {login}")),
            ],
            literal_login(login) + mp.PERIOD + mp.SOCIAL_FRIENDS,
        )

    def _blocked_actions(self, login):
        self._open(
            login,
            [(mp.SOCIAL_UNBLOCK, (self.server.write_line, f"block {login}"))],
            literal_login(login) + mp.PERIOD + mp.SOCIAL_BLOCKED,
        )

    def make_menu(self):
        """Pending requests first, then friends, then blocked.

        Section headings are only shown when more than one section has
        entries: with a single section they were just a dead entry before
        the names ("friends" right under a menu already called "friend
        list"), and the player had to arrow past them.
        """
        social = getattr(self, "social", None)
        if not isinstance(social, dict):
            social = {}
        titles = _friend_section_titles()
        sections = []
        for section, action in (
            ("requests", self._request_actions),
            ("friends", self._friend_actions),
            ("blocked", self._blocked_actions),
        ):
            names = [n for n in (social.get(section) or []) if n]
            if names:
                sections.append((titles[section], names, action))
        entries = []
        for title, names, action in sections:
            if len(sections) > 1:
                entries.append((title, None))
            entries.extend(([name], (action, name)) for name in names)
        if not entries:
            entries.append((mp.SOCIAL_EMPTY, None))
        entries.append((mp.PLAYER_ACTION_REFRESH, (self.server.write_line, "social")))
        entries.append((mp.CANCEL, self._leave))
        return Menu(mp.FRIEND_LIST, entries, menu_type="submenu")

    def _leave(self):
        """Cancel/Esc really leaves this menu.

        A bare ``None`` action does nothing, and this menu runs in a loop
        (it redraws itself whenever the server answers), so Esc -- which
        confirms the last entry -- would have re-opened the menu forever.
        """
        self.end_loop = True
        return CLOSE_MENU

    def loop(self):
        self.ask_for_lists()
        # _ServerMenu.loop draws the (still empty) menu immediately; the
        # "social" answer arrives on the next poll and
        # _refresh_social_menu redraws it.  Poll once here so the menu
        # opens with the real lists instead of a flicker of "empty".
        self._process_available_server_lines()
        super().loop()


class OnlinePlayersMenu(_ServerMenu):
    """The online players of this server, with details and private chat.

    A plain ``Menu``: the up/down arrows move, Enter opens the actions of
    the selected player, Esc goes back.  The list is refreshed by the
    server ("players" line) or with the refresh entry.
    """

    online_players = ()

    def __init__(self, server, auto=False, menu_type="main", invite_player=None):
        super().__init__(server, auto, menu_type)
        self.whisper_target = None
        self.last_player_detail = {}
        # Asked by the lobby menu to start the "choose a map and invite"
        # flow; None when this list is opened from anywhere else.
        self._invite_player = invite_player

    def _player_voice(self, player):
        msg = literal_login(player["login"]) + mp.PERIOD + player["status"]
        if player.get("self"):
            msg += mp.PERIOD + mp.PLAYER_IS_YOU
        if player["room"]:
            msg += mp.PERIOD + player["room"]
        if player.get("idle"):
            msg += mp.PERIOD + mp.PLAYER_IDLE
        return msg

    def _open_player_actions(self, player):
        login = player["login"]
        entries = []
        if player.get("self"):
            # Yourself: details only -- no private chat, friend, block or
            # invite entry, since they all act on somebody else.
            entries.append(
                (mp.PLAYER_ACTION_DETAILS, lambda: self.server.write_line(f"player_info {login}"))
            )
            entries.append((mp.CANCEL, None))
            Menu(mp.PLAYER_ACTIONS + literal_login(login), entries, menu_type="submenu").run()
            return

        def whisper():
            msg = input_text(
                mp.PRIVATE_MESSAGE + mp.ENTER_MESSAGE,
                max_length=200,
                char_filter=_is_valid_chat_char,
            )
            if not msg:
                return
            self.server.write_line(f"whisper {login} {escape_text(msg)}")

        def details():
            self.server.write_line(f"player_info {login}")

        def invite():
            # One flow: choose the map, create the room, and the server
            # invites the player as soon as the room exists.  This list is
            # then closed, so the map menu is not buried under it.
            if self._invite_player:
                self.end_loop = True
                self._invite_player(login)
            else:
                self.server.write_line(f"invite {login}")

        def spectate():
            self.server.write_line(f"list_rooms")

        entries.append((mp.PLAYER_ACTION_DETAILS, details))
        entries.append((mp.PLAYER_ACTION_WHISPER, whisper))
        if player["status"] == mp.PLAYER_STATUS_WAITING:
            entries.append((mp.PLAYER_ACTION_INVITE, invite))
        if player["status"] in (mp.PLAYER_STATUS_PLAYING, mp.PLAYER_STATUS_SPECTATING):
            entries.append((mp.PLAYER_ACTION_SPECTATE, spectate))
        # The friend entry follows the relation, so it never says "add" for
        # somebody who is already a friend.  relation is "+"-joined tokens
        # (a friend can also be blocked), so test membership, not equality.
        relation = set(filter(None, player.get("relation", "").split("+")))
        if "friend" in relation:
            entries.append(
                (mp.SOCIAL_REMOVE_FRIEND, lambda: self.server.write_line(f"friend {login}"))
            )
        else:
            entries.append(
                (mp.SOCIAL_ADD_FRIEND, lambda: self.server.write_line(f"friend {login}"))
            )
        if "blocked" in relation:
            entries.append(
                (mp.SOCIAL_UNBLOCK, lambda: self.server.write_line(f"block {login}"))
            )
        else:
            entries.append(
                (mp.SOCIAL_BLOCK, lambda: self.server.write_line(f"block {login}"))
            )
        entries.append((mp.CANCEL, None))
        Menu(mp.PLAYER_ACTIONS + literal_login(login), entries, menu_type="submenu").run()

    def make_menu(self):
        menu = Menu(mp.ONLINE_PLAYERS, menu_type="submenu")
        for player in self.online_players:
            menu.append(
                self._player_voice(player),
                (lambda p=player: self._open_player_actions(p)),
            )
        if not self.online_players:
            menu.append(mp.NO_PLAYER_ONLINE, None)
        menu.append(mp.PLAYER_ACTION_REFRESH, (self.server.write_line, "players"))
        menu.append(mp.TOGGLE_INVISIBLE, (self.server.write_line, "invisible"))
        menu.append(mp.WHISPER_REPLY, self._reply_to_last_whisper)
        menu.append(mp.CANCEL, self._close)
        return menu

    def _reply_to_last_whisper(self):
        login = getattr(self, "last_whisper_from", None)
        if not login:
            voice.info(mp.WHISPER_NOBODY_TO_REPLY)
            return
        from . import chat_log
        from .clientmenu import chat_panel

        def send(text):
            self.server.write_line(f"whisper {login} {escape_text(text)}")
            # The server confirms a whisper to its sender with a separate
            # "whisper_sent" line, so record our own line under its own
            # kind instead of showing the same text twice.
            chat_log.add(text, "whisper_me", login)

        chat_panel(
            send=send,
            title=mp.CHAT_PRIVATE + literal_login(login),
            window_title=chat_log.msg_text(mp.CHAT_PRIVATE) + ": " + login,
            kinds=("whisper", "whisper_me"),
        )

    def _close(self):
        self.end_loop = True
        return None

    def srv_players(self, args):
        # Refresh this list in place.  Never open another list from here:
        # this menu keeps its own loop running, so a nested list meant Esc
        # closed one menu and landed in the next, which felt like a menu
        # that could not be left.
        self._read_players_line(args)
        self.update_menu(self.make_menu())

    def srv_no_players(self, unused_args):
        self.online_players = []
        voice.info(mp.NO_PLAYER_ONLINE)
        self.update_menu(self.make_menu())

    def srv_update_menu(self, unused_args):
        # The server's lobby refresh must not replace the player list.
        pass

