# -*- coding: utf-8 -*-
"""Probe: does an *unrecoverable* desync really leave the two worlds forked?

The earlier probes used a "go" order, which is semantically null (the unit
ends up in the same place anyway), so the two worlds still matched.

Here the guest issues a **production** order (train a unit).  The order
changes the *number of objects* in the world, so it cannot be a no-op:

* the guest applies it locally when it resumes;
* the host predicted "the guest did nothing" for that frame;
* the host's rollback to that frame is refused (the frame is older than the
  64-frame history window), so the host never applies the order either.

The two worlds must then stay different for the rest of the match, and
nothing tells the player.
"""
from __future__ import annotations

import logging
import os
import sys
import warnings

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

_saved = sys.argv
sys.argv = [_saved[0] if _saved else "pytest"]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from soundrts.net.headless import HeadlessMatch
sys.argv = _saved

logging.disable(logging.WARNING)

JL1 = os.path.join("res", "multi", "jl1.txt")


def train_order(client):
    """An order that makes the host train a unit: it changes the object count."""
    player = client.coordinator.player
    from soundrts.world_build_rules import effective_can_train

    for unit in player.units:
        trainables = effective_can_train(unit)
        names = list(trainables.keys()) if isinstance(trainables, dict) else list(trainables)
        if not names:
            continue
        name = names[0]
        return "control %s\norder 0 0 train %s" % (unit.id, name)
    return ""


def summarise(world):
    return {
        "objects": len(world.objects),
        "units": sum(len(p.units) for p in world.players),
        "time": world.time,
    }


def run(pause_frames):
    instance = HeadlessMatch(map_name="jl1", logins=("host", "guest"))
    try:
        instance.connect("host")
        instance.connect("guest")
        instance.setup_room()
        instance.build_worlds()
        host = instance.clients["host"]
        guest = instance.clients["guest"]

        def idle_tick():
            host.submit("")
            guest.submit("")
            host.dispatch()
            guest.dispatch()
            instance.pump()
            host.drain_network()
            guest.drain_network()
            host.simulate()
            guest.simulate()
            instance.clock.frame += 1

        for _ in range(10):
            idle_tick()

        # The guest pauses: it does not simulate, does not send, does not
        # read its socket.  The host keeps going.
        for _ in range(pause_frames):
            host.submit("")
            host.dispatch()
            instance.pump()
            host.drain_network()
            host.simulate()
            instance.clock.frame += 1

        host_frame = host.frame

        # The guest resumes and issues the production order.
        order = train_order(guest)
        guest.submit(order)
        guest.dispatch()
        instance.pump()
        host.drain_network()
        guest.drain_network()
        host.simulate()
        guest.simulate()
        instance.clock.frame += 1

        # The guest catches up, then both sides keep playing for a while.
        while guest.frame < host_frame + 1:
            instance.pump()
            host.drain_network()
            guest.drain_network()
            guest.simulate()
            instance.clock.frame += 1

        for _ in range(120):
            idle_tick()

        instance.drain()
        for _ in range(4):
            for c in (host, guest):
                c.repair()
        instance.drain()

        digests = instance.digests()
        return {
            "order": order.replace("\n", " | "),
            "depth": pause_frames,
            "host": host.stats.as_dict(),
            "guest": guest.stats.as_dict(),
            "host_state": summarise(host.world),
            "guest_state": summarise(guest.world),
            "converged": digests["host"] == digests["guest"],
        }
    finally:
        instance.close()


def main():
    if not os.path.isfile(JL1):
        print("jl1 map not present")
        return
    for pause in (10, 63, 65, 90):
        r = run(pause)
        h = r["host"]
        g = r["guest"]
        print("=" * 72)
        print("pause=%d  order=%r" % (pause, r["order"]))
        print("  host : rb=%d resim=%d maxdepth=%d desync=%d UNREC=%d"
              % (h["rollbacks"], h["frames_resimulated"], h["max_rollback_depth"],
                 h["desync_detected"], h["unrecoverable_desyncs"]))
        print("  guest: rb=%d resim=%d maxdepth=%d desync=%d UNREC=%d"
              % (g["rollbacks"], g["frames_resimulated"], g["max_rollback_depth"],
                 g["desync_detected"], g["unrecoverable_desyncs"]))
        print("  host state : %s" % r["host_state"])
        print("  guest state: %s" % r["guest_state"])
        print("  CONVERGED: %s" % r["converged"])
        print("  the client told the player anything? %s"
              % ("NO - the desync is only a counter" if h["unrecoverable_desyncs"]
                 else "n/a"))


if __name__ == "__main__":
    main()
