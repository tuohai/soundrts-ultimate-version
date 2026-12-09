# -*- coding: utf-8 -*-
"""The liveness of a connected client, as the server sees it.

The problem this solves
-----------------------

A client that sits in a server lobby and waits for people sends no
game data at all: there is no map, no order, nothing to say.  If its
network dies -- the cable is unplugged, the Wi-Fi drops, the NAT gateway
reboots -- the TCP connection does not necessarily close.  It becomes
*half-open*: no FIN and no RST ever arrive, so the server keeps the
socket, keeps the client in ``server.clients``, and keeps listing the
player as online.  The player reconnects, finds their name taken, and is
renamed to "player2".

There are two very different reasons for a client to be quiet, and they
must not be confused:

* **the client is alive and just waiting** -- it has nothing to say, but
  its connection is perfectly healthy;
* **the client is gone** -- its packets no longer reach the server.

Telling them apart with an *idle timeout* (kick everybody who has not
said anything for N seconds) is wrong: it punishes exactly the normal
case we want to support, a player waiting in the lobby for an hour.

The way to tell them apart is to make the client say something, and to
watch for it:

* the client sends a **heartbeat** ("ping") every
  ``heartbeat_interval`` seconds, in every state, including the lobby;
* the server records the moment it last heard *anything* from the
  client;
* a client that stops answering for longer than
  ``client_heartbeat_timeout`` is disconnected.

The heartbeat also keeps NAT gateways and stateful firewalls from
dropping the idle connection in the first place -- their probes are
traffic too.  That matters because a NAT idle timeout is one of the
commonest causes of the half-open connection described above.

Note that a client which is *playing* is covered by a different
mechanism: it sends a "timeout" command every 5 seconds
(``soundrts/worldclient.py::Coordinator.update``), so it talks several
times per second and the heartbeat is not needed.
"""

from __future__ import annotations

import time

#: How often the client sends a heartbeat to the server (seconds).
#:
#: It has to be well below the usual NAT idle timeout (a few minutes) and
#: well above the latency of any real link.
HEARTBEAT_INTERVAL = 20.0

#: How long the server waits for a heartbeat before it concludes that the
#: connection is dead (seconds).
#:
#: It is deliberately a multiple of ``HEARTBEAT_INTERVAL``: a client that
#: is alive misses the odd heartbeat now and then (a busy machine, a
#: stalled disk, a moment of lag), and the server must not throw away a
#: player because of that.  Three missed heartbeats means the connection
#: has been silent for a full minute, which no healthy client does.
HEARTBEAT_TIMEOUT = 3 * HEARTBEAT_INTERVAL


class Liveness:
    """Tracks when a client was last heard from.

    The server creates one of these per client and asks it whether the
    client is still there.

    The timeout is **not** stored here: the server owns it, because the
    server is what decides how long it tolerates a silent client.  It is
    passed to ``is_dead()`` instead, so that changing the server's setting
    takes effect at once, for every client.

    A client is only judged by the heartbeat **after it has shown that it
    sends one** (``speaks_heartbeat``).  A client that never sends a
    "ping" -- an older build, or a third-party client -- is never
    reaped, because for such a client "silent" is the normal state and
    judging it would be the very "idle timeout" that gets a player
    kicked while he is waiting in the lobby.
    """

    __slots__ = ("last_seen", "now", "speaks_heartbeat")

    def __init__(self, now=None):
        self.last_seen = now if now is not None else time.time()
        #: A hook so the tests can supply a clock.
        self.now = now
        #: Set once the client has sent a "ping": from then on it is
        #: judged by the heartbeat.
        self.speaks_heartbeat = False

    def _clock(self):
        if self.now is not None:
            return self.now
        return time.time()

    def heard(self, now=None, heartbeat=False):
        """Record that something arrived from the client.

        ``heartbeat`` marks the arrival as a heartbeat, which is what
        proves that this client takes part in the heartbeat protocol.
        """
        self.last_seen = now if now is not None else self._clock()
        if heartbeat:
            self.speaks_heartbeat = True

    def silence_for(self, now=None):
        """How many seconds since the client was last heard from."""
        return (now if now is not None else self._clock()) - self.last_seen

    def is_dead(self, timeout, now=None):
        """Is the connection gone?

        ``timeout`` of 0 (or less) disables the check, which is what a
        user who wants to keep everybody forever gets.
        """
        if not timeout or timeout <= 0:
            return False
        # A client that never sends a heartbeat is never judged: for it,
        # silence is the normal state.
        if not self.speaks_heartbeat:
            return False
        return self.silence_for(now) > timeout
