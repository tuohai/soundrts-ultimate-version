# -*- coding: utf-8 -*-
"""审计：1.5.2.7 — 大厅挂机被 NAT 掐断后，服务器上还显示你在线。

1.5.2.7 在 1.5.2.6 的基础上修掉了**大厅挂机**时被 NAT 悄悄掐断连接的那个
场景（用户报告的「重连后服务器上仍显示我在线」）：
  * 客户端新增**心跳**（``ping`` / ``pong``），空闲的 TCP 连接不再被 NAT
    掐掉，服务器也能看见客户端还活着；
  * 服务器看门狗覆盖**所有**状态（**大厅也包括在内**），不再出声的大厅
    客户端会被断开，幽灵消失，重连的人能拿回**原来的名字**（而不是
    ``player2``）；
  * 退出时**关闭连接**（``_quit_and_disconnect``），``connect_and_play()``
    在 ``finally`` 里也关 —— **开着的 socket** 会让服务器一直显示你在线。

这些测试断言五种语言的发行说明都如实记录了上述内容，并且引擎侧确实如此。
"""

from __future__ import annotations

from pathlib import Path

from soundrts.version import VERSION

_LANGS = ("zh", "en", "es", "it", "pt-BR")

# 每个条目都必须在这五种语言的 1.5.2.7 段落里被点名。
# 只使用在五种语言里都原样出现的记号（代码名、文件名、数字）。
_TOPICS = (
    # 症状
    "jitian",
    "CONNECTION_INTERRUPTED",
    # 半开连接：NAT 悄悄掐断
    "NAT",
    "FIN",
    "RST",
    "sendall",
    # 服务器忘了客户端的时机
    "handle_close",
    "Server.remove_client",
    "asynchat",
    # 服务器看门狗（幽灵的兜底）
    "watchdog",
    "silent_client_timeout",
    "240",
    "last_activity",
    "found_terminator",
    # 心跳
    "heartbeat_interval",
    "_maybe_ping",
    "ping",
    "pong",
    "InTheLobby",
    "Spectating",
    "OrganizingAGame",
    "WaitingForTheGameToStart",
    "_get_choice_from_static_menu",
    # 幽灵：重连后被改名
    "player2",
    # 退出必须关闭连接
    "_quit_and_disconnect",
    "ConnectionToServer.quit()",
    # 看门狗必须跑在事件循环线程里
    "Server._run_event_loop",
    "_watchdog_tick",
    "asyncore.poll()",
    "asyncore.socket_map",
    "Ticker",
    "WinError 10038",
    # 引擎文件
    "soundrts/clientgame/game_resources.py",
    "soundrts/clientserver.py",
    "soundrts/clientservermenu.py",
    "soundrts/serverclient.py",
    "soundrts/serverroom.py",
    "soundrts/servermain.py",
    # 测试文件
    "soundrts/tests/test_lobby_idle_disconnect.py",
    "soundrts/tests/test_multiplayer_quit_disconnect.py",
    "soundrts/tests/test_net_leave_disconnect_end_to_end.py",
)

def _source(*path_parts):
    return (
        Path(__file__).resolve().parents[2].joinpath(*path_parts).read_text(encoding="utf-8")
    )


def _section(lang: str, version: str, next_version: str) -> str:
    text = _source("doc_src", "src", lang, "relnotes.rst")
    start = text.index("\n%s\n" % version)
    rest = text[start:]
    next_idx = rest.find("\n%s\n" % next_version)
    return rest if next_idx == -1 else rest[:next_idx]


def _section_1527(lang: str) -> str:
    return _section(lang, "1.5.2.7", "1.5.2.6")


# ---------------------------------------------------------------------------
# version
# ---------------------------------------------------------------------------
def test_version_is_at_least_1527():
    """当前 VERSION 必须 >= 1.5.2.7。"""
    assert tuple(int(x) for x in VERSION.split(".")) >= (1, 5, 2, 7)


def test_all_relnotes_have_1527_before_1526_in_all_five_languages():
    """五种语言都必须有 1.5.2.7 段落，而且排在 1.5.2.6 之前。"""
    for lang in _LANGS:
        src = _source("doc_src", "src", lang, "relnotes.rst")
        assert "\n1.5.2.7\n" in src, (lang, "missing 1.5.2.7 header")
        assert src.index("\n1.5.2.7\n") < src.index("\n1.5.2.6\n"), (
            lang,
            "1.5.2.7 must come before 1.5.2.6",
        )


def test_all_relnotes_mention_every_new_topic_in_all_five_languages():
    """五种语言的 1.5.2.7 段落都必须点名全部新特性。"""
    for lang in _LANGS:
        section = _section_1527(lang)
        for topic in _TOPICS:
            assert topic in section, (lang, topic)


def test_the_shipped_entries_are_no_longer_in_the_1526_section():
    """1.5.2.6 段落不该再提到 1.5.2.7 的内容。"""
    for lang in _LANGS:
        section = _section(lang, "1.5.2.6", "1.5.2.5")
        for topic in (
            "test_lobby_idle_disconnect.py",
            "heartbeat_interval",
            "silent_client_timeout",
        ):
            assert topic not in section, (lang, topic)


# ---------------------------------------------------------------------------
# engine -- 客户端侧
# ---------------------------------------------------------------------------
def test_the_client_queues_the_quit_as_a_world_order():
    """客户端必须把 ``quit`` 排入本地指令队列（世界指令）。"""
    import inspect

    from soundrts.clientgame.game_resources import _quit_and_disconnect

    src = inspect.getsource(_quit_and_disconnect)
    assert 'write_line("quit")' in src
    # 指令必须走 coordinator（``interface.server``）的订单缓冲，而不是裸 socket。
    assert 'getattr(interface, "server"' in src
    assert 'getattr(server, "write_line"' in src
def test_the_server_watches_for_silent_clients():
    """服务器必须有看门狗，超时静默的客户端会被断开。"""
    import inspect

    from soundrts.servermain import Server

    assert Server.silent_client_timeout == 240.0
    src = inspect.getsource(Server._reap_silent_clients)
    assert "last_activity" in src
    assert "silent_client_timeout" in src


def test_the_watchdog_runs_in_the_event_loop_thread():
    """看门狗必须在事件循环线程里跑，不能另开 ``Ticker`` 线程。"""
    import inspect

    from soundrts.servermain import Server

    src = inspect.getsource(Server._run_event_loop)
    assert "_watchdog_tick" in src
    assert "Ticker" not in src


def test_the_client_connection_tracks_its_last_activity():
    """服务器端必须记录每个客户端最后一次收到数据的时间。"""
    import inspect

    from soundrts.serverclient import ConnectionToClient

    init = inspect.getsource(ConnectionToClient.__init__)
    assert "last_activity" in init
    term = inspect.getsource(ConnectionToClient.found_terminator)
    assert "last_activity" in term


# ---------------------------------------------------------------------------
# engine -- 大厅挂机（幽灵）修复
# ---------------------------------------------------------------------------
def test_the_watchdog_covers_the_lobby():
    """看门狗必须覆盖大厅。

    1.5.2.7 的看门狗**只**清理 ``Playing`` 状态的客户端，于是大厅挂机的
    幽灵永远留在服务器列表里 —— 这正是用户报告的那个场景。 现在大厅里
    不再出声的客户端也会被断开。
    """
    import inspect

    from soundrts.servermain import Server

    src = inspect.getsource(Server._reap_silent_clients)
    assert "last_activity" in src
    assert "silent_client_timeout" in src
    # 看门狗不得跳过大厅客户端。
    assert "Playing" not in src, (
        "the watchdog still skips the lobby, so the ghost survives"
    )


def test_the_server_answers_the_heartbeat():
    """服务器必须回应心跳。"""
    import inspect

    from soundrts.serverclient import ConnectionToClient

    src = inspect.getsource(ConnectionToClient.cmd_ping)
    assert "pong" in src


def test_the_heartbeat_is_allowed_in_every_state():
    """心跳在所有状态下都必须被接受。"""
    from soundrts.serverroom import (
        InTheLobby,
        OrganizingAGame,
        Playing,
        Spectating,
        WaitingForTheGameToStart,
    )

    for state in (
        InTheLobby(),
        OrganizingAGame(),
        WaitingForTheGameToStart(),
        Playing(),
        Spectating(),
    ):
        assert "ping" in state.allowed_commands, (
            "the heartbeat is not allowed in %s" % state.__class__.__name__
        )


def test_the_client_has_a_heartbeat():
    """客户端必须自己会发心跳。"""
    import inspect

    from soundrts.clientserver import ConnectionToServer

    assert ConnectionToServer.heartbeat_interval > 0
    src = inspect.getsource(ConnectionToServer.maybe_ping)
    assert "heartbeat_interval" in src
    assert 'self.write_line("ping")' in src


def test_the_heartbeat_is_sent_from_the_menu_loop():
    """心跳必须从菜单循环发出。

    菜单会阻塞在 ``Menu.run()`` 里面（玩家就停在那儿），所以只从
    ``_ServerMenu.loop`` 发出心跳的话，菜单一打开心跳就停了。
    """
    import inspect

    from soundrts.clientservermenu import _ServerMenu

    src = inspect.getsource(_ServerMenu)
    assert "_maybe_ping" in src
    assert "_try_to_get_choice" in src


def test_the_connection_is_always_closed():
    """``connect_and_play()`` 必须在 ``finally`` 里关闭连接。

    以前只有顺利走完才关；中途因「连接中断」退出时 socket 一直开着，
    而**开着的 socket** 会让服务器一直显示你在线。
    """
    import inspect

    from soundrts.clientserver import connect_and_play

    src = inspect.getsource(connect_and_play)
    assert "finally" in src
    assert "server.close()" in src
