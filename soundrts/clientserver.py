import sys
import threading
import time

from . import config
from . import msgparts as mp
from . import options, servermain
from .batteries import telnetlib
from .clientmedia import voice
from .clientservermenu import ServerMenu
from .clientversion import revision_checker
from .lib.log import exception, info
from .liveness import HEARTBEAT_INTERVAL
from .version import compatibility_version
from soundrts.lib import sound


class _Error(Exception):
    pass


class UnreachableServerError(_Error):
    pass


class WrongServerError(_Error):
    pass


class CompatibilityOrLoginError(_Error):
    pass


class ConnectionAbortedError(_Error):
    pass


def server_delay(host, port):
    t = time.time()
    try:
        with telnetlib.Telnet(host, port, 0.5) as tn:
            try:
                if tn.read_until(b":", 0.5) != b":":
                    return
                else:
                    return time.time() - t
            except EOFError:
                return
    except OSError:
        return


class ServerInAThread(threading.Thread):

    daemon = True

    def __init__(self, parameters):
        threading.Thread.__init__(self)
        self.parameters = parameters

    def run(self):
        servermain.start_server(self.parameters, is_standalone=False)


def start_server_and_connect(parameters):
    info("active threads: %s", threading.enumerate())
    ServerInAThread(parameters).start()
    time.sleep(0.01)  # Linux needs a small delay (at least on the Eee PC 4G)
    revision_checker.start_if_needed()
    connect_and_play()
    info("active threads: %s", threading.enumerate())
    sys.exit()


def connect_and_play(host="127.0.0.1", port=options.port, auto=False):
    server = None
    try:
        # 播放服务器大厅音乐
        sound.play_server_lobby_music()

        server = ConnectionToServer(host, port)
        ServerMenu(server, auto=auto).loop()

        # 恢复主菜单音乐
        sound.play_menu_music()

        # 不需要特殊处理，正常返回到调用它的函数即可
    except UnreachableServerError:
        voice.alert(mp.SERVER_UNREACHABLE)
    except WrongServerError:
        voice.alert(mp.UNEXPECTED_REPLY)
    except CompatibilityOrLoginError:
        voice.alert(mp.CONNECTION_REJECTED + mp.OR_LOGIN_REJECTED)
    except ConnectionAbortedError:
        voice.alert(mp.CONNECTION_INTERRUPTED)
    except SystemExit:
        raise
    except:
        voice.alert(mp.ERROR_DURING_CONNECTION)
        exception("error during connection to server")
    finally:
        # The socket must be closed in *every* case.  It used to be closed
        # only on the happy path, so a connection that ended with
        # "connection interrupted" (the network died) stayed open until the
        # garbage collector happened to run -- and a socket that is still
        # open keeps the server listing the player as online, and keeps
        # their name taken, so that reconnecting gives them "player2".
        if server is not None:
            try:
                server.close()
            except Exception:
                pass


def login_line(version, login):
    """The "login" command, with the optional profile fields.

    The server reads ``<version> <login>|<friend code>|<rank>|<medals>|<honors>``
    (see ``serverclient.parse_login_fields``).  The extra fields are only
    for the player list and the details screen: an older server treats the
    whole thing as one login and refuses it, so they are only sent when
    they can help.  The rank is the local one (tts ids), the medals and
    honors are counts.
    """
    from .lib.resource import res
    from .player_social import friend_code_for

    code = friend_code_for(res, login)
    rank_ids = []
    medals = 0
    honors = 0
    try:
        from .achievements import achievements_enabled, load_unlock_state
        from .titles import get_current_rank

        if achievements_enabled():
            state = load_unlock_state()
            medals = int(state.get("medals", 0) or 0)
            honors = len(state.get("honors") or [])
            rank = get_current_rank(medals)
            if rank is not None and rank.title:
                rank_ids = list(rank.title)
    except Exception:
        pass
    profile = "|".join(
        [code, ",".join(str(x) for x in rank_ids), str(medals), str(honors)]
    )
    return f"login {version} {login}|{profile}\n"


class ConnectionToServer:

    data = b""
    tn = None

    #: How often the client sends a heartbeat to the server (seconds).
    #:
    #: The client has to send something regularly even when it is only
    #: waiting in a lobby, because:
    #:
    #: * NAT gateways and stateful firewalls drop an idle TCP connection
    #:   after a few minutes without traffic.  The connection then becomes
    #:   *half-open*: the local ``sendall`` still succeeds (the data goes
    #:   into the OS send buffer and is lost on the way), but the server
    #:   never receives anything and never sees a FIN or a RST.  The client
    #:   sits on a dead socket: every menu entry does nothing, and the
    #:   "connection interrupted" alert only arrives minutes later, when
    #:   the OS finally gives up on the retransmissions;
    #: * the server can only tell a live client from a ghost by watching
    #:   the traffic, so a client that stops answering is eventually
    #:   disconnected and stops being listed as online.
    #:
    #: 20 seconds is well below the usual NAT idle timeout (a few minutes)
    #: and well above the latency of any real link.
    heartbeat_interval = HEARTBEAT_INTERVAL

    #: How long the client waits for the answer to a heartbeat before it
    #: concludes that the connection is broken (seconds).
    #:
    #: It is generous: a "pong" has to make the round trip, and the
    #: machine may be busy.  A server that never answers is not judged at
    #: all (see ``check_pong``), so this only concerns a server that
    #: answered once and then went silent.
    pong_timeout = 2 * HEARTBEAT_INTERVAL

    def __init__(self, host, port):
        self.host = host
        self.port = port
        self._last_ping = time.time()
        #: Lines read early (while waiting for a specific answer) and kept
        #: for the menu that reads this connection later, in order.
        self._pending_lines = []
        #: When the last heartbeat was sent.
        self._ping_sent_at = None
        #: Whether the answer to the last heartbeat has arrived.
        self._pong_received = False
        #: Whether the server ever answered a heartbeat.  A server that
        #: never answers does not speak the heartbeat protocol.
        self._server_answers_pings = False
        if host is not None:
            self.open()

    def open(self):
        try:
            self.tn = telnetlib.Telnet(self.host, self.port, 1)
        except OSError:
            raise UnreachableServerError
        try:
            if self.tn.read_until(b":", 1) != b":":
                raise WrongServerError
            self.tn.write(login_line(compatibility_version(), config.login).encode("utf-8"))
        except (EOFError, OSError):
            raise WrongServerError
        try:
            if not self.tn.read_until(b"ok!", 1).endswith(b"ok!"):
                raise EOFError
        except EOFError:
            raise CompatibilityOrLoginError
        self._last_ping = time.time()
        # The connection is new: nothing read early belongs to it any more.
        self._pending_lines = []
        self._ladder_cache = None

    def ladder_rank_title(self, medals):
        """The server's rank ladder for *medals*, as tts ids (see server)."""
        if self._ladder_cache is None:
            self.write_line("ladder")
            line = self.read_line_until("ladder ")
            self._ladder_cache = []
            for entry in (line or "").split(" ")[1:]:
                try:
                    threshold, ids = entry.split(":", 1)
                    self._ladder_cache.append(
                        (int(threshold), [int(x) for x in ids.split(",") if x.isdigit()])
                    )
                except ValueError:
                    continue
        current = []
        for threshold, ids in sorted(self._ladder_cache):
            if medals >= threshold:
                current = ids
            else:
                break
        return current

    def close(self):
        self.tn.close()

    def maybe_ping(self, force=False):
        """Send the heartbeat if it is due.

        Returns True when a "ping" was written.  A broken connection raises
        ``ConnectionAbortedError``, exactly like any other write, so the
        caller notices that the server is gone instead of waiting for the
        OS to give up on the retransmissions.
        """
        now = time.time()
        if not force and now - self._last_ping < self.heartbeat_interval:
            return False
        self._last_ping = now
        self._ping_sent_at = now
        self.write_line("ping")
        return True

    def check_pong(self):
        """Has the server answered the last heartbeat?

        This is the client's half of the half-open detection.  Writing to
        a dead socket *succeeds* -- the data goes into the OS send buffer
        and is lost on the way -- so the client cannot tell that the server
        is gone by writing.  It can only tell by waiting for an answer.

        The server answers every heartbeat with a "pong".  If several
        heartbeats go by with no answer at all, the connection is broken
        and the client raises ``ConnectionAbortedError``, so that the
        player is not left sitting in a frozen menu with a dead socket.

        A server that does not know the heartbeat (an older build, or a
        third-party one) never answers, so the client must not give up on
        it: the check only fires after the server has answered at least
        once.
        """
        if not self._server_answers_pings:
            # The server never answered a heartbeat, so it does not speak
            # the heartbeat protocol.  Judging it would break the
            # connection to a server we do not understand.
            return
        if self._pong_received:
            self._pong_received = False
            return
        sent_at = self._ping_sent_at
        if sent_at is None:
            return
        if time.time() - sent_at <= self.pong_timeout:
            return
        raise ConnectionAbortedError

    def read_line(self):
        if self._pending_lines:
            return self._pending_lines.pop(0)
        try:
            self.data += self.tn.read_very_eager()
        except:  # EOFError or (10054, 'Connection reset by peer')
            raise ConnectionAbortedError
        if b"\n" in self.data:
            line, self.data = self.data.split(b"\n", 1)
            line = line.decode("utf-8")
            if line.strip() == "pong":
                self._pong_received = True
                self._server_answers_pings = True
            return line

    def read_line_until(self, prefix, timeout=3.0):
        """Wait for a line starting with *prefix*; keep the other lines.

        The lines read on the way are put back in the queue (in order), so
        the menu that reads this connection afterwards still gets all of
        them.  Returns the matching line, or None after *timeout* seconds.
        """
        deadline = time.time() + timeout
        kept = []
        try:
            while True:
                line = self.read_line()
                if line is None:
                    if time.time() >= deadline:
                        return None
                    time.sleep(0.01)
                    continue
                if line.startswith(prefix):
                    return line
                kept.append(line)
        finally:
            self._pending_lines[0:0] = kept

    def write_line(self, s):
        try:
            self.tn.write(s.encode("utf-8") + b"\n")
        except OSError:  # connection aborted
            raise ConnectionAbortedError
