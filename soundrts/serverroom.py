import random
import time
from typing import TYPE_CHECKING, List, Union

from . import config
from .treaty import clamp_treaty_minutes
from .definitions import VIRTUAL_TIME_INTERVAL
from .lib.log import info, warning
from .mapfile import Map

if TYPE_CHECKING:
    from .serverclient import ConnectionToClient

from .version import IS_DEV_VERSION


def same(strings):
    return len(set(strings)) == 1


def time_string(check_string):
    if check_string is not None:
        return check_string.split("-", 1)[0]


def pack(p):
    return ",".join((p.login, str(p.alliance), p.faction))


class _State:
    allowed_commands: tuple

    def send_menu(self, client):
        pass


class Anonymous(_State):

    # "ping" is the heartbeat.  It is allowed here too, so that a client
    # can prove it is alive *before* it logs in: a client that is stuck
    # on the login screen would otherwise be a ghost that nobody can
    # reap.
    allowed_commands = ("login", "ping")


class InTheLobby(_State):

    # "ping" is the heartbeat: a client that waits in the lobby has nothing
    # else to say, so it pings every 20 seconds to keep the connection
    # alive and to let the server tell a live client from a ghost.
    allowed_commands = (
        "create",
        "create_random",
        "create_campaign",
        "register",
        "quit",
        "say",
        "team_say",
        "list_games",
        "list_rooms",
        "spectate",
        "quit_game",
        "ping",
        # online player list, details, private chat, social lists
        "players",
        "player_info",
        "ladder",
        "whisper",
        "invite",
        "friend",
        "accept_friend",
        "reject_friend",
        "block",
        "social",
        "invisible",
    )

    def send_menu(self, client):
        client.send_maps()
        client.send_invitations()
        client.notify("update_menu")


class OrganizingAGame(_State):

    allowed_commands = (
        "invite",
        "invite_ai",
        "invite_beginner",
        "invite_intermediate",
        "invite_advanced",
        "invite_expert",
        "invite_nightmare",
        "invite_easy",
        "invite_aggressive",
        "invite_ai2",
        "move_to_alliance",
        "set_coop_slot",
        "start",
        "cancel_game",
        "say",
        "faction",
        "create_campaign",
        "ping",
    )

    def send_menu(self, client):
        client.notify(
            "available_players",
            *[
                p.login
                for p in client.server.available_players(client)
                if p not in client.game.guests
            ],
        )
        client.notify("registered_players", *[pack(p) for p in client.game.players])
        client.notify("update_menu")


class WaitingForTheGameToStart(_State):

    allowed_commands = (
        "unregister",
        "say",
        "team_say",
        "faction",
        "ping",
        "whisper",
    )

    def send_menu(self, client):
        client.notify("registered_players", *[pack(p) for p in client.game.players])
        client.notify("update_menu")


class Playing(_State):

    # "ping" is the heartbeat; it is allowed in every state.
    allowed_commands = (
        "orders",
        "quit_game",
        "timeout",
        "debug_info",
        "say",
        "team_say",
        "ping",
        "whisper",
        "match_result",
        "social",
    )


class Spectating(_State):

    allowed_commands = ("quit_spectating", "say", "team_say", "ping", "whisper")


class _Computer:
    def __init__(self, level, coop_partner=False):
        self.level = level
        self.coop_partner = coop_partner
        self.alliance = 0
        self.faction = "random_faction"

    @property
    def login(self):
        if self.coop_partner:
            return "ai_coop"
        return "ai_" + self.level


class Orders:
    def __init__(self, game):
        self.all_orders = {}
        for client in game.human_players:
            self.all_orders[client] = []

    def __repr__(self):
        return "<Orders '%s'>" % repr(self.all_orders)

    def add(self, client, args):
        self.all_orders[client].append(args)

    def pop_and_pack(self):
        _all_orders = []
        for player, queue in list(self.all_orders.items()):
            orders = queue.pop(0)[0]
            _all_orders.append(f"{player.login}/{orders}")
        return " ".join(_all_orders)

    def are_ready(self):
        return [] not in list(self.all_orders.values())

    def remove(self, client):
        del self.all_orders[client]

    def players_without_orders(self):
        return [player for player, queue in list(self.all_orders.items()) if not queue]

    def get_next_check_strings(self):
        return [queue[0][1] for queue in list(self.all_orders.values())]


class Game:

    started = False
    speed = 1

    def __init__(self, scenario: Map, speed, server, admin, is_public=False, treaty_minutes: int = 0, password: str = "") -> None:
        from .room_password import sanitize_room_password

        self.id = server.get_next_id()
        self.scenario = scenario
        self.speed = speed
        self.real_speed = speed
        self.server = server
        self.admin = admin
        self.password = sanitize_room_password(password)
        self.is_public = not bool(self.password)
        self.treaty_minutes = clamp_treaty_minutes(treaty_minutes)
        self.players: List[Union["ConnectionToClient", _Computer]] = []
        self.guests: List[Union["ConnectionToClient", _Computer]] = []
        self.spectators: List["ConnectionToClient"] = []  # 旁观者列表
        # 旁观同步所需：开局随机种子 + 已下发的全部 all_orders 历史。
        # 服务器本身不模拟世界，旁观者要靠"相同 seed + 重放历史 orders"
        # 才能确定性地重建当前对局状态，因此必须把这两样记录下来。
        self.seed = 0
        self._order_history: List[tuple] = []  # [(fpct, all_orders_string), ...]
        self._initial_players_pack = ""  # 开局原始玩家名册，旁观重建用
        # End-of-match reports and the official result (see settle_match).
        self._results = {}
        self._unreported_leavers = set()
        self._settled = False
        self._results_notified = False
        self.register(admin)
        # All rooms appear in the lobby room list. A password, not public/private,
        # controls who may join or spectate. Invited guests skip the password.

    def notify_connection_of(self, unused_client):
        # Login still calls this; the room list is refreshed via update_menus.
        pass

    def _open_room_title_parts(self):
        from .lib.msgs import normalize_map_title_for_voice
        from .randommap import map_voice_title

        voice_title = map_voice_title(self.scenario)
        if voice_title:
            return list(voice_title)
        title = getattr(self.scenario, "title", None)
        if title:
            if isinstance(title, str):
                title = [title]
            return list(normalize_map_title_for_voice(title, self.scenario.name))
        return [self.scenario.name]

    def open_room_pack(self):
        return self.room_pack()

    def room_pack(self):
        """One notify token listing a room (password never included)."""
        from urllib.parse import quote

        players = "+".join(
            p.login.replace("+", "_").replace(",", "_") for p in self.human_players
        ) or self.admin.login.replace("+", "_").replace(",", "_")
        started = 1 if self.started else 0
        locked = 1 if getattr(self, "password", "") else 0
        try:
            minutes = self.nb_minutes if self.started else 0
        except Exception:
            minutes = 0
        joinable = 1 if (not self.started and self.can_register()) else 0
        spectatable = 1
        parts = [
            self.id,
            self.admin.login.replace(",", "_"),
            len(self.human_players),
            self.scenario.nb_players_max,
            players,
            started,
            locked,
            minutes,
            joinable,
            spectatable,
            *self._open_room_title_parts(),
        ]
        return quote(",".join(str(x) for x in parts), safe=",+")

    def is_listed_room(self, client):
        if not client.is_compatible(self.admin):
            return False
        if client in self.human_players or client in self.spectators:
            return False
        return True

    def is_listed_open_room(self, client):
        return self.is_listed_room(client) and (not self.started) and self.can_register()

    def password_accepted(self, client, offered=""):
        from .room_password import sanitize_room_password

        secret = getattr(self, "password", "") or ""
        if not secret:
            return True
        if client in self.guests:
            return True
        return sanitize_room_password(offered) == secret

    def can_join_from_lobby(self, client, offered=""):
        if not self.can_register():
            return False
        if not client.is_compatible(self.admin):
            return False
        return self.password_accepted(client, offered)

    def can_spectate_from_lobby(self, client, offered=""):
        if not client.is_compatible(self.admin):
            return False
        if client in self.human_players:
            return False
        return self.password_accepted(client, offered)

    @property
    def human_players(self) -> List["ConnectionToClient"]:
        return [p for p in self.players if not isinstance(p, _Computer)]

    def _start(self):
        info(
            "start game %s on map %s with players %s",
            self.id,
            self.scenario.name,
            " ".join(p.login for p in self.players),
        )
        self.guests = []
        self.started = True
        self.time = 0
        random.seed()
        seed = getattr(self, "rmg_seed", None)
        if seed is None:
            seed = random.randint(0, 10000)
        # 记录种子，供旁观者用相同种子确定性重建世界。
        self.seed = seed
        self._order_history = []
        self._orders = Orders(self)
        ##        # guess first ping from the connection delays
        ##        self.ping = max([p.delay for p in self.human_players])
        # 帝国时代式合作战役：人类玩家与 AI 队友同属 1 队。
        # 敌人来自地图的 computer_only（在 populate_map 里以 "ai" 同盟自成一队），
        # 不在 game.players 里，因此这里把 game.players 全部归为 1 队即可；
        # 并先用同盟 AI 队友补满地图声明但无人占用的玩家位（空位由 AI 接管，
        # 这样单人也能开合作关，符合帝国时代"线上单人"的做法）。
        try:
            is_coop = bool(getattr(self, "is_coop_campaign", False))
        except Exception:
            is_coop = False
        if is_coop:
            self._fill_coop_ai_partners()
            for p in self.players:
                p.alliance = 1
            self._apply_coop_map_faction()

        # 固化开局玩家名册（含此刻的 alliance/faction）。旁观者必须用这份原始名册
        # 重建世界，而不是 self.players（玩家中途退出会从中移除），否则重放的历史
        # orders 会引用世界里不存在的玩家而分叉。退出动作本身已在 orders 历史里。
        self._initial_players_pack = ";".join(pack(p) for p in self.players)

        # 合作战役难度：在开局时一次性算定敌人强度百分比（含玩家人数缩放），
        # 作为唯一数据源下发给所有客户端，并缓存供旁观者使用。确定性要求各端一致，
        # 故必须由服务器算定后分发，而不是各端自行根据等级名重算。
        self._coop_enemy_hp = 100
        self._coop_enemy_damage = 100
        # 难度等级名也缓存下来：关卡内容按难度分支（``(difficulty standard)``），
        # 旁观者必须拿到与对局相同的等级名，否则看到的关卡内容会与对局不同。
        self._coop_difficulty = ""
        coop_difficulty = getattr(self, "coop_difficulty", None)
        if is_coop and coop_difficulty:
            try:
                from .coop_difficulty import factors

                self._coop_enemy_hp, self._coop_enemy_damage = factors(
                    coop_difficulty, len(self.human_players)
                )
                self._coop_difficulty = coop_difficulty
            except Exception:
                self._coop_enemy_hp = 100
                self._coop_enemy_damage = 100

        for client in self.human_players:
            # 难度行必须在 start_game 之前发送：客户端 menu 顺序处理事件，
            # srv_coop_difficulty 先把百分比存好，srv_start_game 再读取并配置世界。
            if is_coop and coop_difficulty:
                client.notify(
                    "coop_difficulty",
                    self._coop_enemy_hp,
                    self._coop_enemy_damage,
                    coop_difficulty,
                )
            client.notify(
                "start_game",
                self._initial_players_pack,
                client.login,
                seed,
                self.speed,
                self.treaty_minutes,
                # 附加合作战役元信息：标记、战役名、章节号
                int(is_coop),
                getattr(self, "coop_campaign_name", ""),
                getattr(self, "coop_chapter", ""),
            )
            client.state = Playing()
        for spec in list(self.spectators):
            self._send_start_spectating(spec)
        self.server.log_status()
        self._start_time = time.time()

    def start(self):
        if (
            self.scenario.nb_players_min
            <= len(self.players)
            <= self.scenario.nb_players_max
        ):
            self._start()
        else:
            warning("couldn't start game: bad number of players")

    def remove(self, client):
        info("%s has quit game %s after %s turns", client.login, self.id, self.time)
        if self.started:
            self.note_leave(client)
        if client in self.players:
            self.players.remove(client)
        if getattr(client, "game", None) is self:
            client.game = None
        if self.human_players:
            try:
                self._orders.remove(client)
            except KeyError:
                pass
            self._dispatch_orders_if_needed()
        else:
            self._maybe_finish_match()
            self.close()

    @property
    def nb_minutes(self):
        return int((time.time() - self._start_time) / 60)

    # -- official match result -------------------------------------------
    #
    # The server does not simulate the match, so it decides the result from
    # what it *can* observe: the end-of-match reports.  Each client sends
    # ``match_result win|loss|draw <score>`` (from its own scoring player)
    # right before ``quit_game``.  The result is official when the reports
    # agree: exactly one winner, the others admitting a defeat or a draw,
    # and nobody leaving without a report.  A disagreement (two winners, a
    # player who vanished) is recorded as a draw and credits no win.

    def _participants_at_start(self):
        """The humans who were in the room when the match started."""
        pack = getattr(self, "_initial_players_pack", "")
        logins = []
        for entry in str(pack).split(";"):
            login = entry.split(",")[0] if entry else ""
            if login and not login.startswith("ai_"):
                logins.append(login)
        return logins

    def _is_ranked(self):
        """A match between humans that can count (see player_records)."""
        if not self.started:
            return False
        if getattr(self, "is_campaign", False) or getattr(self, "is_coop_campaign", False):
            return False
        return len(self._participants_at_start()) >= 2

    def note_leave(self, client):
        """A human left the started match without reporting (disconnect...).

        A match that loses a player like this has no trustworthy result: the
        remaining reports would decide it, which is exactly what a player
        who quits to avoid a loss would want.  Remember it; the match is
        settled as a draw once the last player leaves.
        """
        if not self._is_ranked():
            return
        login = getattr(client, "login", "")
        if login not in self._participants_at_start():
            return
        if getattr(client, "_result_reported", False):
            return
        self._unreported_leavers.add(login)

    def record_result(self, client, outcome, score=0):
        """One client's end-of-match report (validated by the caller)."""
        login = getattr(client, "login", "")
        if login in self._results:
            return
        self._results[login] = (outcome, int(score or 0))

    def _maybe_finish_match(self):
        """The last human left: settle the official result and tell them."""
        if not self.started or self.human_players:
            return
        self.settle_match()
        self.notify_result()

    def record_result(self, client, outcome, score=0):
        """One client's end-of-match report (validated by the caller)."""
        login = getattr(client, "login", "")
        if login in self._results:
            return
        self._results[login] = (outcome, int(score or 0))

    def _official_outcome(self):
        """The result the server credits, per login.

        Only a match whose end reports agree has a winner: exactly one
        client claims the win, all the others admit a defeat or a draw, and
        nobody left without a report.  Everything else -- two winners, a
        player who vanished, everybody claiming a loss -- is a draw, so
        quitting to avoid a loss never turns into a win for the others.
        """
        participants = self._participants_at_start()
        reported = {
            login: self._results.get(login, (None, 0))[0] for login in participants
        }
        abandoned = bool(self._unreported_leavers) or any(
            outcome is None for outcome in reported.values()
        )
        winners = [login for login, outcome in reported.items() if outcome == "win"]
        if abandoned or len(winners) != 1:
            return {login: "draw" for login in participants}
        return {
            login: (outcome if outcome in ("win", "loss") else "draw")
            for login, outcome in reported.items()
        }

    def settle_match(self):
        """Write the official result to the player records (once per game)."""
        if getattr(self, "_settled", False):
            return
        self._settled = True
        try:
            if not self._is_ranked():
                return
            records = getattr(self.server, "player_records", None)
            if records is None:
                return
            outcomes = self._official_outcome()
            for login, outcome in outcomes.items():
                score = self._results.get(login, (outcome, 0))[1]
                records.record_match(login, outcome, score)
            info("match %s settled: %s", self.id, outcomes)
        except Exception:
            exception("couldn't settle match %s", getattr(self, "id", "?"))

    def notify_result(self):
        """Tell every player the official result (and whether a win counts)."""
        if not self.started or self._results_notified:
            return
        self._results_notified = True
        if not self._is_ranked():
            return
        outcomes = self._official_outcome()
        ranked_win = any(x == "win" for x in outcomes.values())
        for login, outcome in outcomes.items():
            client = self.server.get_client_by_login(login)
            if client is not None:
                try:
                    client.notify("official_result", outcome, "1" if ranked_win else "0")
                except Exception:
                    pass

    def close(self):
        info(
            "closed game %s after %s turns (played for %s minutes)",
            self.id,
            self.time,
            self.nb_minutes,
        )
        self.cancel()
        self.server.log_status()

    _nb_allowed_alerts = 1

    def _check_synchronization(self, check_strings):
        if not same(check_strings) and self._nb_allowed_alerts > 0:
            if not same(time_string(cs) for cs in check_strings):
                if IS_DEV_VERSION and None not in check_strings:
                    info(
                        "time mismatch in game %s at turn %s: %s",
                        self.id,
                        self.time,
                        check_strings,
                    )
                return
            warning(
                "mismatch in game %s at turn %s: %s", self.id, self.time, check_strings
            )
            self._nb_allowed_alerts -= 1
            self.notify("synchronization_error")

    ping = 0
    delay = 0

    def orders(
        self, client, orders, check=None, ping=0, update=0, delay=0, real_speed=0
    ):
        self.ping = max(self.ping, float(ping))
        self.delay = max(self.delay, float(delay))
        self.real_speed = min(self.real_speed, float(real_speed))
        self._orders.add(client, [orders, check])
        self._dispatch_orders_if_needed()

    max_ping = 0.5  # seconds

    def fpct(self):
        """number of simulation frames per communication turn"""
        # 1 is probably the best number in most cases because the game is often CPU-bound.
        # the following number could be chosen instead someday
        tps = self.real_speed * 1000 / VIRTUAL_TIME_INTERVAL
        # Avoid unrealistic ping values.
        ping = min(self.max_ping, self.ping)
        result = int(tps * ping * config.fpct_coef) + 1
        return min(config.fpct_max, result)

    def _dispatch_orders_if_needed(self):
        while self._orders.are_ready():
            self._check_synchronization(self._orders.get_next_check_strings())
            all_orders = self._orders.pop_and_pack()
            fpct = self.fpct()
            # 记录这一通信回合下发的 orders，供后来加入的旁观者重放追帧。
            self._order_history.append((fpct, all_orders))
            self.notify("all_orders", fpct, all_orders)
            self.time += 1
            self._timeout_reference = None
            self.ping = 0
            self.delay = 0
            self.real_speed = self.speed

    def invite(self, client):
        self.guests.append(client)
        from .randommap import map_voice_title

        voice_title = map_voice_title(self.scenario)
        if voice_title:
            client.notify("invitation", self.admin.login, *voice_title)
        else:
            client.notify("invitation", self.admin.login, self.scenario.name)

    # 合作战役 AI 队友默认等级（积极型 AI：会主动用该位的起始部队作战）
    coop_partner_level = "aggressive"

    def _apply_coop_map_faction(self):
        """合作战役：用地图 ``player_faction`` 固定每个玩家位的文明。

        单人战役在 ``MissionGame._faction_for_chapter`` 里读 ``player_faction``，
        但合作战役走多人服务器路径，英雄和 AI 队友的 ``faction`` 会停在
        ``random_faction``（``_Computer`` 的默认值 / 新加入客户端的默认值），
        每个人于是被随机成不同文明，还可能和关卡里的 NPC 阵营撞车。
        帝国时代决定版的合作战役里同一阵营的所有玩家使用同一文明，
        所以这里把地图声明的文明统一写进所有人类与合作 AI 队友。
        """
        try:
            faction = getattr(self.scenario, "player_faction", None)
        except Exception:
            faction = None
        if not faction:
            return
        for p in self.players:
            try:
                p.faction = faction
            except Exception:
                pass

    def _player_at_alliance(self, alliance):
        for p in self.players:
            if p.alliance == alliance:
                return p
        return None

    def _add_coop_ai_at_alliance(self, alliance):
        partner = _Computer(self.coop_partner_level, coop_partner=True)
        partner.alliance = alliance
        self.players.append(partner)

    def _notify_registered_players(self):
        self.notify("registered_players", *[pack(p) for p in self.players])

    def set_coop_slot_ai(self, alliance):
        """将指定合作槽位设为 AI 队友（帝国时代决定版式，非遭遇战难度 AI）。"""
        occupant = self._player_at_alliance(alliance)
        if occupant is not None and not isinstance(occupant, _Computer):
            return False
        self.players = [
            p
            for p in self.players
            if not (isinstance(p, _Computer) and p.alliance == alliance)
        ]
        self._add_coop_ai_at_alliance(alliance)
        self._notify_registered_players()
        return True

    def clear_coop_slot(self, alliance):
        """将指定合作槽位设为空缺（移除该位的合作 AI 队友）。"""
        before = len(self.players)
        self.players = [
            p
            for p in self.players
            if not (
                isinstance(p, _Computer)
                and getattr(p, "coop_partner", False)
                and p.alliance == alliance
            )
        ]
        if len(self.players) != before:
            self._notify_registered_players()
        return True

    def _fill_coop_ai_partners(self):
        """合作战役：用同盟 AI 队友补满地图声明但无人占用的玩家位。

        帝国时代决定版的合作战役允许空的玩家位由 AI 队友接管（"线上单人"也能
        开战役）。仅当地图的 ``nb_players_max`` 大于当前已注册玩家数时才补；
        补出的 AI 与人类同队（其 alliance 由调用方在合作分支里统一设为 1）。

        敌人来自地图的 ``computer_only``（不在 ``self.players`` 内），不受影响。
        每个补出的 AI 会在 ``populate_map`` 里分到一个独立的玩家出生点，
        从而像帝国时代那样各自拥有一份起始部队/基地。
        """
        try:
            max_slots = int(self.scenario.nb_players_max)
        except Exception:
            return
        used = {p.alliance for p in self.players}
        for alliance in range(1, max_slots + 1):
            if alliance not in used:
                self._add_coop_ai_at_alliance(alliance)

    def invite_computer(self, level):
        if getattr(self, "is_coop_campaign", False):
            self.admin.notify("invite_computer_error")
            return
        if (
            not config.require_humans
            or "admin_only" in self.server.parameters
            or len(self.players) > 1
        ):
            self.register(_Computer(level))
        else:
            self.admin.notify("invite_computer_error")

    def uninvite(self, client):
        self.guests.remove(client)

    def add_spectator(self, client):
        """添加旁观者"""
        if client not in self.spectators:
            self.spectators.append(client)
            client.game = self
            client.state = Spectating()
            # 通知所有玩家和旁观者有新的旁观者加入
            for player in self.human_players:
                player.notify("spectator_joined", client.login)
            for spectator in self.spectators:
                if spectator != client:
                    spectator.notify("spectator_joined", client.login)
            info(f"旁观者 {client.login} 加入游戏 {self.id}")

    def remove_spectator(self, client):
        """移除旁观者"""
        waiting = not self.started
        if client in self.spectators:
            self.spectators.remove(client)
            client.game = None
            client.state = InTheLobby()
            # 通知所有玩家和旁观者有旁观者离开
            for player in self.human_players:
                player.notify("spectator_left", client.login)
            for spectator in self.spectators:
                spectator.notify("spectator_left", client.login)
            if waiting:
                client.notify("quit")
            info(f"旁观者 {client.login} 离开游戏 {self.id}")

    def _send_start_spectating(self, client):
        initial_players = getattr(self, "_initial_players_pack", None)
        if not initial_players:
            initial_players = ";".join(pack(p) for p in self.players)
        client.notify(
            "start_spectating",
            initial_players,
            self.scenario.name,
            self.speed,
            self.seed,
            self.treaty_minutes,
            getattr(self, "_coop_enemy_hp", 100),
            getattr(self, "_coop_enemy_damage", 100),
            getattr(self, "_coop_difficulty", "") or "",
        )
        for fpct, all_orders in getattr(self, "_order_history", []) or []:
            client.notify("all_orders", fpct, all_orders)

    def start_spectating(self, client):
        """旁观：已开打则立刻重放追帧；未开打则先进入等待，开局后再下发 start_spectating。"""
        if client in self.human_players:
            return False
        if self.started:
            if client not in self.spectators:
                self.add_spectator(client)
            self._send_start_spectating(client)
            return True
        if client not in self.spectators:
            self.add_spectator(client)
        client.notify("waiting_to_spectate")
        return True

    def move_to_alliance(self, player_index, alliance):
        player = self.players[int(player_index)]
        player.alliance = int(alliance)
        self.notify("alliance", player.login, player.alliance)

    def set_faction(self, player_index, faction):
        player = self.players[int(player_index)]
        player.faction = faction
        self.notify("faction", player.login, faction)

    def notify(self, *args):
        for client in self.human_players:
            client.notify(*args)
        # 旁观者也接收游戏消息
        for spectator in self.spectators:
            spectator.notify(*args)

    def can_register(self):
        if self.started:
            return False
        if getattr(self, "is_coop_campaign", False):
            return self._coop_has_joinable_slot()
        return len(self.players) < self.scenario.nb_players_max

    def _coop_partner_slots(self):
        try:
            max_slots = int(self.scenario.nb_players_max)
        except Exception:
            return []
        return list(range(2, max_slots + 1))

    def _coop_has_joinable_slot(self):
        for alliance in self._coop_partner_slots():
            occupant = self._player_at_alliance(alliance)
            if occupant is None:
                return True
            if isinstance(occupant, _Computer) and getattr(occupant, "coop_partner", False):
                return True
        return False

    def prepare_coop_slot_for_human(self, alliance=None):
        """Remove coop AI from partner slot(s) before a human is invited or joins."""
        slots = [alliance] if alliance is not None else self._coop_partner_slots()
        changed = False
        for slot in slots:
            occupant = self._player_at_alliance(slot)
            if isinstance(occupant, _Computer) and getattr(occupant, "coop_partner", False):
                if self.clear_coop_slot(slot):
                    changed = True
        return changed

    def register(self, client):
        if getattr(self, "is_coop_campaign", False):
            return self._register_coop(client)
        if not self.can_register():
            return False
        for n in range(len(self.players) + 1):
            n += 1
            if n not in [p.alliance for p in self.players]:
                break
        self._add_registered_client(client, n)
        return True

    def _register_coop(self, client):
        if not self._coop_has_joinable_slot():
            return False
        for alliance in self._coop_partner_slots():
            occupant = self._player_at_alliance(alliance)
            if occupant is None:
                self._add_registered_client(client, alliance)
                return True
            if isinstance(occupant, _Computer) and getattr(occupant, "coop_partner", False):
                self.clear_coop_slot(alliance)
                self._add_registered_client(client, alliance)
                return True
        return False

    def _add_registered_client(self, client, alliance):
        self.players.append(client)
        client.game = self
        client.alliance = alliance
        client.faction = "random_faction"
        self.notify(
            "registered", client.login, ",".join([c.login for c in self.players])
        )
        self._notify_registered_players()

    @property
    def short_status(self):
        from .randommap import map_voice_title

        voice_title = map_voice_title(self.scenario)
        if voice_title is None:
            voice_title = [self.scenario.name]
        return (
            *voice_title,
            ",".join([c.login for c in self.players]),
            self.nb_minutes,
        )

    def unregister(self, client):
        if client in self.players:
            self.players.remove(client)
        prev = getattr(client, "state", None)
        if getattr(client, "game", None) is self:
            client.game = None
        client.state = InTheLobby()
        # Only kick pre-start room menus. A Playing/InTheLobby client is already
        # in (or returning to) the server lobby; "quit" would drop them to the
        # main menu and can arrive after the match UI has already exited.
        if isinstance(prev, (WaitingForTheGameToStart, OrganizingAGame)):
            client.notify("quit")

    def cancel(self):
        for c in list(self.human_players):
            self.unregister(c)
        for c in self.guests[:]:
            self.uninvite(c)
        # 清理旁观者
        for c in self.spectators[:]:
            self.remove_spectator(c)
        if self in self.server.games:
            self.server.games.remove(self)

    _timeout_reference = None

    def check_timeout(self):
        if self._timeout_reference is None:
            self._timeout_reference = time.time()
        elif time.time() > self._timeout_reference + config.timeout:
            for player in self._orders.players_without_orders():
                warning("timeout %s", player.login)
                player.handle_close()  # disconnect player
                break  # don't continue! (might disconnect more players)


