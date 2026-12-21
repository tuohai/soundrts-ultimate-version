"""Direct simulation of the 'one player disconnects => other auto-wins' report.

This does not need UI or sockets: it drives the exact multiplayer default
triggers used by a normal AoE2 skirmish.
"""
from __future__ import annotations

import logging

from soundrts import config

config.mods = "aoe2"
from soundrts.lib.resource import res

res.set_mods("aoe2")
res.load_rules_and_ai()

from soundrts.game import _MultiplayerGame
from soundrts.lib.nofloat import PRECISION as P
from soundrts.serverroom import pack
from soundrts.world import World
from soundrts.worldclient import DummyClient, RemoteClient


class Client(DummyClient):
    def __init__(self, login, alliance, faction="britons"):
        super().__init__("intermediate")
        self.login = login
        self.alliance = alliance
        self.faction = faction


def make_world():
    text = open("mods/aoe2/multi/jl1.txt", encoding="utf-8").read()
    world = World(list(_MultiplayerGame.default_triggers), 42)
    world._parse_map(text)
    world.square_width = int(world.square_width * P)
    world._build_map()
    host = Client("host", "1")
    guest = Client("guest", "2")
    world.populate_map([host, guest], random_starts=False, equivalents=True)
    return world, host, guest


def show(world, label):
    print(label)
    for p in world.players:
        print(
            "  player=%s playing=%s victory=%s defeated=%s in_players=%s"
            % (
                getattr(p.client, "login", "?"),
                p.is_playing,
                p.has_victory,
                p.has_been_defeated,
                p in world.players,
            )
        )
    print("  match_participating_players:", len(world.match_participating_players))
    print("  remaining true players:", len(world.true_players()))


def main():
    logging.disable(logging.WARNING)
    world, host, guest = make_world()
    show(world, "initial:")

    # This is exactly what the world does when the server broadcasts the
    # queued "quit" order after a client disappears.
    guest_player = guest.player
    guest_player.execute_command("quit")
    show(world, "after guest player executes 'quit':")

    host_player = host.player
    print(
        "host victory flag after disconnect-trigger check: %s"
        % host_player.has_victory
    )


if __name__ == "__main__":
    main()
