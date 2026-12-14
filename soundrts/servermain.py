import re
import socket
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from functools import lru_cache

from . import config, discovery, options, paths
from .batteries import asyncore
from .lib.log import exception, info, warning
from .lib.ticker import Ticker
from .liveness import HEARTBEAT_TIMEOUT
from .metaserver import MAIN_METASERVER_URL
from .serverclient import ConnectionToClient
from .serverroom import (
    Game,
    InTheLobby,
    OrganizingAGame,
    Playing,
    Spectating,
    WaitingForTheGameToStart,
)
from .version import SERVER_COMPATIBILITY

REGISTER_INTERVAL = 10 * 60  # register server every 10 minutes
#: How often the server sweeps for dead clients and stale rooms (seconds).
WATCHDOG_INTERVAL = 15
REGISTER_URL = MAIN_METASERVER_URL + "servers_register.php"
UNREGISTER_URL = MAIN_METASERVER_URL + "servers_unregister.php"
with open("cfg/whatismyip.txt") as _f:
    WHATISMYIP_URL = _f.read().strip()


@lru_cache()
def _public_ip():
    if options.ip:
        warning(f"using the public IP address specified in the options: {options.ip}")
        return options.ip
    try:
        ip = (
            urllib.request.urlopen(WHATISMYIP_URL, timeout=3)
            .read()
            .decode("ascii")
            .strip()
        )
        if not re.match("^[0-9.]{7,40}$", ip):
            ip = ""
    except:
        ip = ""
    if not ip:
        warning("could not get public IP address from %s", WHATISMYIP_URL)
    else:
        info(f"public IP address is {ip}")
    return ip


@lru_cache()
def _local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 1))
        return s.getsockname()[0]
    except:
        warning("couldn't get the local IP")


@lru_cache()
def _upnp_router():
    import upnpclient

    for device in upnpclient.discover():
        if hasattr(device, "WANIPConn1") and hasattr(
            device.WANIPConn1, "AddPortMapping"
        ):
            return device.WANIPConn1


_upnp_failed = False


def _forward_port():
    global _upnp_failed
    if _upnp_failed:
        return
    try:
        _upnp_router().AddPortMapping(
            NewRemoteHost="",
            NewExternalPort=options.port,
            NewProtocol="TCP",
            NewInternalPort=options.port,
            NewInternalClient=_local_ip(),
            NewEnabled="1",
            NewPortMappingDescription="SoundRTS",
            NewLeaseDuration=REGISTER_INTERVAL * 2,
        )
    except:
        _upnp_failed = True
        warning(
            f"couldn't forward port {options.port} (TCP) to local IP using UPnP IGD"
        )
        warning("you might have to configure your router manually")
    else:
        info(
            f"port {options.port} (TCP) forwarded to {_local_ip()}:{options.port} for {REGISTER_INTERVAL * 2} seconds"
        )


class Server(asyncore.dispatcher):
    def __init__(self, parameters, is_standalone, host=None, port=None):
        """Create the server and start listening.

        ``host`` and ``port`` default to the wildcard address and the port
        from the command line.  They can be overridden to bind somewhere
        else — the headless test harness binds to ``127.0.0.1`` on an
        ephemeral port (0), so that the tests never collide with a real
        server and never trigger a Windows firewall prompt.
        """
        self.parameters = parameters
        self.is_standalone = is_standalone
        asyncore.dispatcher.__init__(self)
        self.create_socket(socket.AF_INET, socket.SOCK_STREAM)
        self.set_reuse_addr()
        self.bind((host if host is not None else "", options.port if port is None else port))
        self.listen(5)
        self.login = config.login
        self.clients = []
        self.games = []
        # Per-server player records (matches, wins, best score) and the
        # friends / blocked lists. Both live in the user folder.
        from .player_records import PlayerRecords
        from .player_social import SocialLists

        self.player_records = PlayerRecords()
        self.social_lists = SocialLists()
        if "admin_only" in parameters:
            self.nb_games_max = 1
            self.nb_clients_max = 20
        else:
            self.nb_games_max = 10
            self.nb_clients_max = 40

    next_id = 0

    def get_next_id(self, increment=True):
        if increment:
            self.next_id += 1
            return self.next_id
        else:
            return self.next_id + 1

    def handle_connect(self):
        pass

    def handle_read(self):
        pass

    def handle_accept(self):
        ConnectionToClient(self, self.accept())

    def _cleanup(self):
        for c in self.clients[:]:
            if c not in list(asyncore.socket_map.values()):
                self.clients.remove(c)
        self._reap_dead_clients()
        self._cleanup_stale_games()
        if self.games and not self.clients:
            self.games = []
    #: A client that has not been heard from for this many seconds is
    #: considered dead and gets disconnected.
    #:
    #: The client sends a heartbeat ("ping") every ``HEARTBEAT_INTERVAL``
    #: seconds in every state, the lobby included, so a client that is
    #: alive -- even one that is merely waiting in the lobby for an hour --
    #: refreshes its timestamp all the time and is never touched.
    #:
    #: A client that does *not* answer is one whose packets no longer reach
    #: the server: its network died without a FIN or a RST, so the
    #: connection became half-open.  Keeping such a client leaves a ghost
    #: that the server list shows as online forever, and that also takes
    #: the name away from the player when he reconnects.
    #:
    #: The limit is generous (several heartbeat intervals) so that a client
    #: that is merely busy -- a huge map, a slow disk, a moment of lag --
    #: is never dropped.
    heartbeat_timeout = HEARTBEAT_TIMEOUT

    def _reap_dead_clients(self):
        """Disconnect the clients whose connection is gone.

        This is the safety net behind the "I am offline but the server
        still shows me online" symptom.  A client whose network died
        without closing its socket never sends the "quit"/"quit_game"
        command, and a half-open TCP connection gives the server nothing
        to detect -- until the heartbeat stops coming.

        Only clients that stopped answering are reaped.  A client that is
        alive but idle keeps its heartbeat running, so waiting in a lobby
        for as long as you like is fine.
        """
        timeout = self.heartbeat_timeout
        if not timeout or timeout <= 0:
            return
        # ``client.handle_close()`` ends up in ``remove_client()``, which
        # calls ``update_menus()``, which calls ``_cleanup()``, which comes
        # back here.  The guard keeps that from recursing.
        if getattr(self, "_reaping_dead_clients", False):
            return
        self._reaping_dead_clients = True
        try:
            for client in self.clients[:]:
                liveness = getattr(client, "liveness", None)
                if liveness is None:
                    continue
                if not liveness.is_dead(timeout):
                    continue
                warning("dead client %s: disconnecting", client.login)
                try:
                    client.handle_close()
                except Exception as e:
                    # One broken client must not stop the sweep.  The
                    # exception is logged with ``warning`` and not with
                    # ``exception``, because the latter re-raises under
                    # pytest (which is what the test suite wants) and
                    # would abort the whole loop.
                    warning("error while reaping a dead client: %s", e)
        finally:
            self._reaping_dead_clients = False

    def _cleanup_stale_games(self):
        """Close started rooms that no connected client is still playing.

        Happens when every human returned to the lobby or disconnected without
        a successful ``quit_game``; otherwise the room stays in list_games.
        """
        if getattr(self, "_cleaning_stale_games", False):
            return
        self._cleaning_stale_games = True
        try:
            self._cleanup_stale_games_body()
        finally:
            self._cleaning_stale_games = False

    def _cleanup_stale_games_body(self):
        for game in self.games[:]:
            if not getattr(game, "started", False):
                continue
            live = [
                p
                for p in game.human_players
                if p in self.clients
                and isinstance(getattr(p, "state", None), Playing)
            ]
            if live:
                continue
            try:
                game.close()
            except Exception:
                exception("stale game close")
                if game in self.games:
                    self.games.remove(game)

    def log_status(self):
        self._cleanup()
        info(
            "%s players (%s not playing), %s games",
            len(self.clients),
            len(self.players_not_playing()),
            len([g for g in self.games if g.started]),
        )

    def _is_admin(self, client):
        return client.address[0] == "127.0.0.1" and client.login == self.login

    def remove_client(self, client):
        client.is_disconnected = True
        must_log = False
        if client in self.clients:  # not anonymous
            must_log = True
            info("disconnect: %s" % client.login)
            self.clients.remove(client)
            for c in self.players_not_playing():
                if client.is_compatible(c):
                    c.notify("logged_out", client.login)
            self.update_menus()
        if isinstance(client.state, Playing):
            client.cmd_quit_game([])
        elif isinstance(client.state, WaitingForTheGameToStart):
            client.cmd_unregister([])
        elif isinstance(client.state, OrganizingAGame):
            client.cmd_cancel_game([])
        elif isinstance(client.state, Spectating):
            # 旁观者断线：从对局的 spectators 列表移除，避免泄漏与无效推送。
            if client.game:
                client.game.remove_spectator(client)
        if self._is_admin(client) and not self.is_standalone:
            info("the admin has disconnected => close the server")
            sys.exit()
        if must_log:
            self.log_status()

    def handle_write(self):
        pass

    def handle_close(self):
        sys.exit()

    def handle_error(self):
        if sys.exc_info()[0] in [SystemExit, KeyboardInterrupt]:
            sys.exit()
        else:
            try:
                exception("Server.handle_error")
            except:
                pass

    def can_create(self, client):
        if "admin_only" in self.parameters:
            return self._is_admin(client)
        else:
            return len([g for g in self.games if g.started]) < self.nb_games_max

    def unregister(self):
        try:
            info("unregistering server...")
            s = urllib.request.urlopen(UNREGISTER_URL + "?ip=" + _public_ip()).read()
        except:
            s = "couldn't access to the metaserver"
        if s:
            warning("couldn't unregister from the metaserver (%s)", s[:80])

    def _register(self):
        try:
            s = urllib.request.urlopen(
                REGISTER_URL
                + "?version=%s&login=%s&ip=%s&port=%s"
                % (SERVER_COMPATIBILITY, self.login, _public_ip(), options.port)
            ).read()
        except:
            s = "couldn't access to the metaserver"
        if s:
            warning("couldn't register to the metaserver (%s)", s[:80])
        else:
            info("server registered")

    def register(self):
        _forward_port()
        self._register()

    def _start_registering(self):
        self.ticker = Ticker(REGISTER_INTERVAL, self.register)
        self.ticker.start()

    def _watchdog_tick(self):
        """Sweep for dead clients and stale rooms, at most every WATCHDOG_INTERVAL."""
        now = time.time()
        last = getattr(self, "_last_watchdog_run", 0.0)
        if now - last < WATCHDOG_INTERVAL:
            return
        self._last_watchdog_run = now
        try:
            self._cleanup()
        except Exception:
            exception("watchdog tick failed")

    def _run_event_loop(self):
        """Run the asyncore event loop, sweeping the watchdog between polls.

        ``_cleanup`` used to run only when something happened (a client
        connected, a command was executed, a menu was refreshed).  A server
        whose lobby is full of idling players sees very little activity, so
        nothing triggered it and a client whose network had died stayed in
        the lists for good.  The watchdog runs it on a timer instead.

        The sweep happens here, between two ``poll()`` calls, and not in a
        separate thread: reaping a client closes its socket and removes it
        from asyncore's global socket map, which the event loop iterates
        over -- doing that from another thread would race with the loop.
        """
        self._last_watchdog_run = time.time()
        while asyncore.socket_map:
            # poll() returns as soon as a socket is ready, or after the
            # timeout when nothing happens.
            asyncore.poll(WATCHDOG_INTERVAL, asyncore.socket_map)
            self._watchdog_tick()

    def startup(self):
        if "no_metaserver" not in self.parameters:
            self._start_registering()
        threading.Thread(
            target=discovery.server_loop,
            args=(f"{SERVER_COMPATIBILITY} {options.port} {self.login}",),
            daemon=True,
        ).start()
        info("server started")
        info('user folder is "%s"', paths.CONFIG_DIR_PATH)
        info('configuration file is "%s"', paths.CONFIG_FILE_PATH)
        info('from SoundRTS.ini: login is "%s" (server name)', config.login)
        self._run_event_loop()

    def update_menus(self):
        self._cleanup()
        for c in self.clients:
            c.send_menu()

    def available_players(self, client=None):
        lst = []
        for x in self.clients:
            if isinstance(x.state, InTheLobby):
                if client:
                    if x.is_compatible(client):
                        lst.append(x)
                else:
                    lst.append(x)
        return lst

    def game_admins(self):
        return [x for x in self.clients if isinstance(x.state, OrganizingAGame)]

    def players_not_playing(self):
        return [x for x in self.clients if not isinstance(x.state, Playing)]

    def get_client_by_login(self, login):
        for c in self.clients:
            if c.login == login:
                return c

    def get_game_by_id(self, ident) -> Game:
        ident = int(ident)
        for o in self.games:
            if o.id == ident:
                return o
        assert False


def start_server(parameters=sys.argv, is_standalone=True):
    try:
        server = Server(parameters, is_standalone)
        server.startup()
    finally:
        try:
            info("closing server...")
            if hasattr(server, "ticker"):
                server.ticker.cancel()
            server.unregister()
            # make sure channels are closed (useful?)
            for c in server.clients:
                c.close()
            server.close()
        except:
            exception("couldn't close the server")


def main():
    while config.login == config.DEFAULT_LOGIN:
        login = input("Please enter the name of the server: ")
        if config.login_is_valid(login):
            config.login = login
            config.save()
        else:
            print("Please use only ASCII letters and digits (no space).")
    print("Starting the server in standalone mode...")
    print("To stop the server, press Ctrl+C on Linux, Ctrl+Break on Windows.")
    start_server()
