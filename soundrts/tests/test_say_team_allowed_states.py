"""The alliance chat ("team_say") is accepted wherever "say" is.

A chat command that is accepted in one state but not in another is a
silent trap: the client sends the line, the server logs "action not
allowed", and the message simply disappears.  Every state that accepts
the public chat must accept the alliance one too.
"""

from __future__ import annotations

from soundrts.serverroom import (
    InTheLobby,
    Playing,
    Spectating,
    WaitingForTheGameToStart,
)


def test_team_say_is_allowed_wherever_say_is():
    for state in (
        InTheLobby,
        WaitingForTheGameToStart,
        Playing,
        Spectating,
    ):
        assert "say" in state.allowed_commands, state.__name__
        assert "team_say" in state.allowed_commands, state.__name__


def test_the_server_dispatches_team_say():
    # The command line is dispatched as "cmd_" + name: the method must
    # exist, or the server would only warn "action unknown".
    from soundrts.serverclient import ConnectionToClient

    assert hasattr(ConnectionToClient, "cmd_team_say")
    assert hasattr(ConnectionToClient, "cmd_say")
