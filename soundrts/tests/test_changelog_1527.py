# -*- coding: utf-8 -*-
"""审计：1.5.2.7 — 长时间挂在别人的服务器上会卡住、退不出去，服务器上还显示在线。

1.5.2.7 发布的内容是：
  * 修复：对局中的「取消游戏」只把 ``quit`` 缓冲进 ``Coordinator.orders``，
    要等下一个 lockstep 回合才发出去 —— 对局收尾或连接卡住时这一回合永远
    不来，于是退出指令从未真正写进 socket，客户端表现为卡住 / 退不出去；
  * 修复：客户端只写了一行 ``quit`` 却从不关闭连接，服务器只有连接关闭后
    才会忘记客户端，于是房间名单和服务器列表一直显示玩家在线；
  * 修复：``Playing`` 的 ``allowed_commands`` 里没有 ``quit``，服务器静默
    丢弃该命令 —— 这是「退不出去」的直接原因；
  * 新增：``Game.relay_quit`` 把退出作为独立的一回合立即广播给留下的
    玩家（常规回合要等所有剩余玩家都交指令，退出指令会卡到超时）；
  * 新增：服务器看门狗，``silent_client_timeout``（240 秒）无动静的对局中
    客户端会被断开 —— 「我已经离线、服务器还显示我在线」的兜底；
  * 修复：看门狗清扫在事件循环线程里跑（不是独立的 ``Ticker`` 线程），
    避免 Windows 上的 ``OSError: [WinError 10038]``；
  * 修复：``ConnectionToServer.quit()`` 先写 ``quit`` 再关闭 telnet。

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
    # 退出的指令被缓冲
    "Coordinator.orders",
    "interface.server.write_line",
    # 服务器不接受的命令
    "allowed_commands",
    "Playing",
    "quit",
    # 服务器忘了客户端的时机
    "handle_close",
    "Server.remove_client",
    "asynchat",
    # 退出必须同时是世界指令和裸协议行
    "cmd_quit_game",
    "game.players",
    # 退出转发给留下的玩家
    "Game.relay_quit",
    "neutral_quit",
    "ReplayClient.write_line",
    "defeat(force_quit=True)",
    "quit_game()",
    "cmd_quit",
    # 服务器看门狗
    "silent_client_timeout",
    "240",
    "last_activity",
    "found_terminator",
    # 看门狗必须跑在事件循环线程里
    "Server._run_event_loop",
    "_watchdog_tick",
    "asyncore.poll()",
    "asyncore.socket_map",
    "Ticker",
    "WinError 10038",
    # 客户端侧的关闭
    "ConnectionToServer.quit()",
    # 引擎文件
    "soundrts/clientgame/game_resources.py",
    "soundrts/clientserver.py",
    "soundrts/serverclient.py",
    "soundrts/serverroom.py",
    "soundrts/servermain.py",
    # 测试文件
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
        for topic in ("test_multiplayer_quit_disconnect.py", "relay_quit"):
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


def test_the_client_closes_the_connection():
    """客户端必须真正关闭与服务器的连接。"""
    import inspect

    from soundrts.clientgame.game_resources import _quit_and_disconnect

    src = inspect.getsource(_quit_and_disconnect)
    assert "main_server" in src
    assert 'getattr(main_server, "quit"' in src
    assert 'getattr(obj, "close"' in src


def test_the_client_quit_writes_before_closing():
    """``ConnectionToServer.quit()`` 必须先写 ``quit`` 再关闭。"""
    import inspect

    from soundrts.clientserver import ConnectionToServer

    src = inspect.getsource(ConnectionToServer.quit)
    assert 'self.write_line("quit")' in src
    assert "self.tn.close()" in src
    assert src.index('self.write_line("quit")') < src.index("self.tn.close()")


# ---------------------------------------------------------------------------
# engine -- 服务器侧
# ---------------------------------------------------------------------------
def test_the_server_accepts_quit_during_a_match():
    """``Playing`` 必须接受 ``quit`` 命令。"""
    from soundrts.serverroom import Playing

    assert "quit" in Playing.allowed_commands


def test_the_server_has_a_relay_quit():
    """服务器必须提供 ``Game.relay_quit``，把退出立即转给留下的玩家。"""
    import inspect

    from soundrts.serverroom import Game

    src = inspect.getsource(Game.relay_quit)
    assert "all_orders" in src
    assert "/quit" in src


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
