import platform
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from hashlib import md5
from typing import Optional

from .lib import chronometer as chrono
from .lib.log import exception, info, warning
from .lib.msgs import encode_msg
from .metaserver import METASERVER_URL
from .player_text import unescape_text
from .version import IS_DEV_VERSION, VERSION
from .worldplayerbase import Player
from .worldplayercomputer import Computer
from .worldplayercomputer2 import Computer2
from .worldplayerhuman import Human

FIRST_FPCT = 1

# used for packing the orders
NEWLINE_REPLACEMENT = ";"
SPACE_REPLACEMENT = ","

# The orders a replay line may start with.  A line that starts with one of
# these but has no time is a *continuation*: it is the second (or third,
# ...) order of a multi-line order, written by an older recorder (which put
# a raw newline in the replay file).
REPLAY_ORDER_KEYWORDS = (
    "control",
    "order",
    "quit",
    "say",
    "flare",
    "speed",
    "set_formation",
    "stop",
)


def _pack(player_orders):
    return player_orders.replace("\n", NEWLINE_REPLACEMENT).replace(
        " ", SPACE_REPLACEMENT
    )


def _unpack(player_orders):
    return player_orders.replace(NEWLINE_REPLACEMENT, "\n").replace(
        SPACE_REPLACEMENT, " "
    )


def send_error_to_metaserver(error_msg):
    try:
        params = urllib.parse.urlencode({"method": "add", "msg": error_msg})
        urllib.request.urlopen(METASERVER_URL + "errors.php?%s" % params).read()
    except:
        exception("could not send error message to web server")


def send_platform_version_to_metaserver(game, nb):
    error_msg = "not_an_error time={} soundrts={} map={} players={} platform={} python={}".format(
        time.time(),
        VERSION,
        game,
        nb,
        platform.platform(),
        sys.version.replace("\n", " "),
    )
    send_error_to_metaserver(error_msg)


class _Controller:
    @property
    def name(self):
        from .clientservermenu import name

        return name(self.login)

    def __repr__(self):
        return f"{self.__class__.__name__}({self.login!r})"

    player_class = Human
    player: Player
    alliance: Optional[str] = None
    faction = "random_faction"
    neutral = False

    def create_player(self, world):
        player = self.player_class(world, self)
        self.player = player
        world.players.append(player)

    def __getstate__(self):
        state = self.__dict__.copy()
        player = state.pop("player", None)
        if player is not None and getattr(player, "id", None):
            state["_pickle_player_id"] = player.id
        # UI is rebuilt by Game._ensure_interface_for_restore; pickling it
        # pulls pygame Fonts / locks and breaks mid-game resume on big maps.
        state.pop("interface", None)
        return state

    def __setstate__(self, state):
        self.__dict__.update(state)
        self.player = None
        self.interface = None



class _Client(_Controller):
    @property
    def allow_cheatmode(self):
        return self.game_session.allow_cheatmode

    def push(self, *args):
        self.interface.queue_srv_event(*args)

    def get_orders(self):
        if not hasattr(self, "_orders"):
            self._orders = []
        self._dispatch_orders()
        result = self._orders
        self._orders = []
        return result

    def queue_command(self, player, s):
        if player not in self.player.world.players:
            info("didn't send the order for player %s: %s", player, s)
            return
        if self.game_session.record_replay:
            player_index = self.player.world.players.index(player)
            self.game_session.replay_write(
                " ".join(map(str, (self.player.world.time, player_index, s)))
            )
        if not hasattr(self, "_orders"):
            self._orders = []
        self._orders.append((player, s))

    def _dispatch_orders(self):
        pass


class DummyClient(_Controller):  # AI

    alliance = "ai"  # computer players are allied by default

    def __init__(self, AI_type="timers", neutral=False, alliance="ai"):
        self.AI_type = AI_type
        self.neutral = neutral
        self.alliance = alliance
        self.login = "ai_" + self.AI_type

    def push(self, *args):
        pass

    @property
    def player_class(self):
        # Computer2 is the legacy random-cheat AI; only "ai2" uses it.
        # Every other AI string (incl. all difficulty levels and legacy
        # "easy"/"aggressive") uses the script-driven Computer class.
        if self.login == "ai_ai2":
            return Computer2
        else:
            return Computer


class RemoteClient(_Controller):
    def __init__(self, login):
        self.login = login

    def push(self, *args):
        pass


class DirectClient(_Client):  # client for single player games

    data = ""

    def __init__(self, login, game_session):
        self.login = login
        self.game_session = game_session

    def update(self):
        pass

    def orders_are_ready(self):
        return True

    def write_line(self, s):
        if self.player:
            self.queue_command(self.player, s)
        else:
            warning("couldn't send client command (no player): %s", s)

    def has_victory(self):
        return self.player.has_victory

    def save_game(self):
        self.game_session.save()

    def save_resume(self):
        """玩家中途退出时自动保留进度。"""
        self.game_session.save_resume()


class ReplayClient(DirectClient):

    def write_line(self, s):
        if s == "quit":
            self.queue_command(self.player, "neutral_quit")
        elif not s.startswith(("control", "order")):
            self.queue_command(self.player, s)

    # -- reading the replay ----------------------------------------------

    def _parse_replay_record(self, line):
        """Parse one replay line into ``(time, player index, command)``.

        Returns ``None`` when the line is not a record (a malformed line, or
        a continuation of a multi-line order written by an old version of
        the rollback recorder).

        The old reader did ``self._cmd.split(" ", 2)`` and then
        ``int(time)``, and both could raise:
        * a continuation line (``order 0 0 default 7``) has no time, so
          ``int("order")`` raises ``ValueError`` and the replay dies;
        * a line with fewer than three fields raises ``ValueError`` on the
          unpacking.

        Both are handled here, so a damaged (or old) replay line is skipped
        instead of taking the whole playback down.
        """
        if not line:
            return None
        parts = line.split(" ", 2)
        if len(parts) < 3:
            return None
        time_part, player_part, command = parts
        try:
            record_time = int(time_part)
            player_index = int(player_part)
        except ValueError:
            # Not a record: a continuation line, or a corrupted line.
            return None
        if not command:
            return None
        return record_time, player_index, command

    def _parse_continuation(self, line, previous):
        """Parse a continuation line of a multi-line order.

        An older recorder wrote a multi-line order string as one
        physical line, which put a raw newline in the replay file.  The
        lines after the first therefore have no time and no player index:
        they are the remaining orders of the *same* player's order string,
        applied at the *same* time.

        So a continuation line is turned back into a record that belongs to
        the previous record: same time, same player, and the continuation
        as the command.

        Returns ``None`` when the line is not a continuation (a corrupted
        line, or a line that does not start with an order keyword).
        """
        if not line or previous is None:
            return None
        stripped = line.strip()
        if not stripped.startswith(REPLAY_ORDER_KEYWORDS):
            return None
        previous_time, previous_player, _previous_command = previous
        return previous_time, previous_player, stripped

    def _dispatch_orders(self):
        """Apply the replay records whose time the world has reached.

        The replay is a list of ``<time> <player> <order>`` records, and
        the world advances 300 ms per frame.  A record is applied when the
        world's time has reached the record's time.

        The old reader waited for an *exact* match
        (``int(time) == self.player.world.time``) and stopped at the first
        record that did not match.  That is fragile in three ways:

        * a record whose time is not a multiple of 300 ms can never match
          exactly, so the reader stalls on it forever and the rest of the
          replay is never played;
        * an older recorder could write a record whose timestamp went
          backwards, and such a record would never be matched either;
        * the reader stopped at the first record it could not apply, so a
          single unmatchable record blocked *every* record behind it.

        So the reader now:

        * applies every record whose time is **at or before** the world's
          time, instead of waiting for an exact match;
        * keeps the records it cannot apply yet in a buffer, so they are
          applied as soon as the world catches up with them;
        * reads the *whole* file up front and applies the records in
          chronological order, so a record that went backwards is not lost.

        The last point matters: a record that goes backwards was written
        *after* the records that came after it.  Applying the records in
        file order would apply them at the wrong moment; sorting by time
        puts them back in the order the match actually happened in.
        """
        world = self.player.world
        pending = self._pending_replay_records()
        # Fill the buffer with every record of the file (if it is not
        # already in it).
        if not getattr(self, "_replay_loaded", False):
            self._replay_loaded = True
            previous = None
            while True:
                line = self._read_replay_line()
                if line is None:
                    break
                record = self._parse_replay_record(line)
                if record is None:
                    # Not a record.  It may be the continuation of a
                    # multi-line order written by the old recorder, which
                    # put a raw newline in the file.
                    record = self._parse_continuation(line, previous)
                    if record is None:
                        # A corrupted line: skip it rather than dying on it.
                        continue
                    pending.append(record)
                    # A continuation belongs to the same order string, so
                    # the *previous* record stays the same one.
                    continue
                pending.append(record)
                previous = record
            # Sort by time, keeping the file order for the records that
            # share a time (they must be applied in that order).
            pending.sort(key=lambda r: r[0])
        # Apply the records that are due.
        applied = 0
        while pending and pending[0][0] <= world.time:
            record_time, player_index, command = pending.pop(0)
            try:
                player = world.players[player_index]
            except IndexError:
                continue
            self.queue_command(player, command)
            applied += 1
        self._pending_records = pending

    def _read_replay_line(self):
        """Read one line of the replay, or ``None`` at the end of the file.

        The session may provide :meth:`replay_read_line`, which tells an
        empty line from the end of the file.  When it does not (an older
        session, or a test double), :meth:`replay_read` is used, and an
        empty string is then the end of the file.
        """
        session = self.game_session
        read_line = getattr(session, "replay_read_line", None)
        if read_line is not None:
            return read_line()
        line = session.replay_read()
        if not line:
            return None
        return line

    def _pending_replay_records(self):
        """The records that were read but not applied yet."""
        pending = getattr(self, "_pending_records", None)
        if pending is None:
            pending = []
            self._pending_records = pending
        return pending


class Coordinator(_Client):  # client coordinator for multiplayer games

    data = ""
    world = None

    def __init__(self, login, main_server, game_session):
        self.login = login
        self.main_server = main_server
        self.orders = ""
        self._all_orders = ""
        self._previous_update = time.time()
        self.game_session = game_session
        self.all_orders = [[FIRST_FPCT]]
        self.turn = 0  # com turn
        self.sub_turn = 0  # simulation frame
        # The number of simulation frames per communication turn.  It is set
        # by the server, in every "all_orders" message.
        self.fpct = FIRST_FPCT

    @property
    def clients(self):
        return self.game_session.humans

    def get_client_by_login(self, login):
        for c in self.clients:
            if c.login == login:
                return c

    # communications with the client game interface

    def com_turn(self):
        return self.sub_turn == 0

    delay = 0

    def orders_are_ready(self):
        return not self.com_turn() or self.all_orders

    def write_line(self, s):
        self.orders += s + "\n"

    @property
    def _is_spectator(self):
        return bool(getattr(self.game_session, "is_spectator_session", False))

    # 追帧快进阈值：旁观者积压的待处理回合数超过此值时，界面会跳过实时节流、
    # 尽快消化积压把世界追到最新；降到阈值内则恢复正常游戏速度播放。
    catch_up_buffer = 3

    def has_catch_up_backlog(self):
        """旁观者是否还有大量未处理的历史回合需要快进追帧。"""
        if not self._is_spectator:
            return False
        return len(self.all_orders) > self.catch_up_buffer

    def _dispatch_orders(self):
        if self.world is None:
            # 尝试从第一个有 player 的客户端获取世界对象
            for client in self.clients:
                if hasattr(client, 'player') and client.player:
                    self.world = client.player.world
                    break
            # 如果仍然没有找到世界对象，可能是观战游戏，尝试从游戏会话获取
            if self.world is None and hasattr(self.game_session, 'world'):
                self.world = self.game_session.world
        if self.com_turn():
            # 旁观者只接收、不上报：服务器把旁观者状态设为 Spectating，
            # 不接受 orders/timeout，硬发只会被拒绝并刷服务器日志。
            if not self._is_spectator:
                self.main_server.write_line(
                    " ".join(
                        map(
                            str,
                            (
                                "orders",
                                _pack(self.orders),
                                self.get_digest(),
                                chrono.value("ping"),
                                chrono.value("update"),
                                self.delay,
                                self.interface.real_speed,
                            ),
                        )
                    )
                )
                chrono.start("ping")
            self.orders = ""
            # The server sends back the whole turn ("all_orders"), which is
            # then applied to the players.
            self._give_all_orders()
            self.turn += 1
        self.sub_turn += 1
        self.sub_turn %= self.fpct

    # communications with the world

    def get_digest(self):
        return "{}-{}.{}-{}".format(
            self.world.time,
            self.turn,
            self.sub_turn,
            md5(self.world.previous_state[1]).hexdigest(),
        )

    def get_sync_debug_msg_1(self):
        return "out_of_sync_error: map={} version={} platform={} python={} md5={} time={} players={} active_objects={}".format(
            self.game_session.map.name,
            VERSION,
            platform.platform(),
            sys.version.replace("\n", " "),
            self.get_digest(),
            self.world.previous_state[0],
            len(self.world.players),
            len(self.world.active_objects),
        )

    def get_sync_debug_msg_2(self):
        # 收集更详细的状态信息
        players_info = []
        for p in sorted(self.world.players, key=lambda x: x.id):
            players_info.append(f"player_{p.id}:units_{len(p.units)}:res_{':'.join(map(str, p.resources))}")
        
        return "out_of_sync_error:debug_info orders={} objects={} players_detail={}".format(
            self._all_orders, 
            self.world.previous_state[1][-150:],
            ";".join(players_info)
        )

    def get_sync_debug_msg_3(self):
        """新增第三个调试消息，包含随机数状态"""
        return "out_of_sync_error:random_state={}".format(
            str(self.world.random.getstate())[:200]  # 截断防止过长
        )

    def _give_all_orders(self):
        self._previous_update = time.time()
        all_orders = self.all_orders.pop(0)
        self.fpct = int(all_orders[0])
        players_orders = all_orders[1:]
        for player_orders in players_orders:
            player, orders = player_orders.split("/")
            client = self.get_client_by_login(player)
            if client:
                direct_player = client.player
                if direct_player:
                    orders = _unpack(orders)
                    for order in orders.split("\n"):
                        if order:
                            self.queue_command(direct_player, order)
                    if not order.startswith("control"):
                        self._all_orders += order.replace("order 0 0 ", "") + ";"
                        self._all_orders = self._all_orders[-100:]

    def update(self):
        s = self.main_server.read_line()
        if s is not None:
            args = s.split()
            if args[0] == "pong":
                chrono.stop("ping")
            elif args[0] == "all_orders":
                self.all_orders.append(args[1:])
                self.delay = time.time() - self.interface.next_update
            elif args[0] == "spectate_success":
                # 大厅在 start_spectating 之后才发这条；旁观主循环已经接管套接字，
                # 菜单回调到不了。不是错误，静默丢掉即可。
                pass
            elif args[0] in ("spectator_joined", "spectator_left"):
                if len(args) >= 2:
                    self.push(args[0], args[1])
            elif args[0] == "whisper_from":
                # Private chat is not a game order: show it, never replay it.
                login = unescape_text(args[1]) if len(args) > 1 else ""
                text = unescape_text(" ".join(args[2:]))
                from . import msgparts as mp
                from .lib.msgs import literal_text_msg, player_name_msg

                self.push(
                    "msg",
                    encode_msg(
                        mp.WHISPER_FROM + player_name_msg(login) + mp.PERIOD + literal_text_msg(text)
                    ),
                )
                from . import chat_log

                chat_log.add(text, "whisper", login)
            elif args[0] == "synchronization_error":
                if IS_DEV_VERSION:
                    # 在开发版本中，保存更详细的调试信息
                    debug_filename_1 = "user/tmp/{}-{}.txt".format(
                        self.world.previous_state[0],
                        md5(self.world.previous_state[1]).hexdigest(),
                    )
                    debug_filename_2 = "user/tmp/{}-{}.txt".format(
                        self.world.previous_previous_state[0],
                        md5(self.world.previous_previous_state[1]).hexdigest(),
                    )
                    
                    open(debug_filename_1, "bw").write(self.world.previous_state[1])
                    open(debug_filename_2, "bw").write(self.world.previous_previous_state[1])
                    
                    # 保存详细调试信息到文本文件
                    debug_info_file = f"user/tmp/sync_debug_{self.world.previous_state[0]}.txt"
                    with open(debug_info_file, "w", encoding="utf-8") as f:
                        f.write(self.get_sync_debug_msg_1() + "\n")
                        f.write(self.get_sync_debug_msg_2() + "\n")
                        f.write(self.get_sync_debug_msg_3() + "\n")
                else:
                    try:
                        send_error_to_metaserver(self.get_sync_debug_msg_1())
                        send_error_to_metaserver(self.get_sync_debug_msg_2())
                        send_error_to_metaserver(self.get_sync_debug_msg_3())
                    except:
                        exception("error sending sync debug data")
            else:
                warning("ignored data from server: %s", s)
        # check for timeout and alert server
        # 旁观者不参与回合同步，也不应触发服务器的超时检查（且 Spectating 状态
        # 根本不接受 timeout 命令），因此跳过。
        if time.time() > self._previous_update + 5.0:
            if not self._is_spectator:
                self.main_server.write_line("timeout")
            self._previous_update += 5.0
        # The heartbeat, so that the server can tell a live client from a
        # ghost.  It matters most for a spectator, who sends no orders and
        # no "timeout" at all: without the heartbeat the server would take
        # a spectator for a dead client and disconnect it in the middle of
        # the match.
        maybe_ping = getattr(self.main_server, "maybe_ping", None)
        if callable(maybe_ping):
            try:
                maybe_ping()
            except Exception:
                # A broken connection is reported by ``read_line`` above,
                # which raises ``ConnectionAbortedError``; the heartbeat
                # must not swallow it.
                raise
        # Notice that the server stopped answering the heartbeat: writing
        # to a dead socket succeeds, so the only way to know that the
        # server is gone is to wait for an answer that never comes.
        check_pong = getattr(self.main_server, "check_pong", None)
        if callable(check_pong):
            check_pong()
