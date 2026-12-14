"""Unit tests for the chat panel and the shared chat log (F7)."""
from __future__ import annotations

import os
import sys
import types
import warnings as _warnings

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

_saved_argv = sys.argv
sys.argv = [sys.argv[0]]
with _warnings.catch_warnings():
    _warnings.simplefilter("ignore")
    try:
        import pygame
        from pygame.locals import (
            KEYDOWN,
            K_BACKSPACE,
            K_DOWN,
            K_ESCAPE,
            K_HOME,
            K_END,
            K_LEFT,
            K_RETURN,
            K_RIGHT,
            K_TAB,
            K_UP,
            TEXTINPUT,
        )
        from soundrts import clientmenu as _clientmenu
        from soundrts import chat_log
    finally:
        sys.argv = _saved_argv


def _make_event(event_type: int, **fields):
    e = types.SimpleNamespace()
    e.type = event_type
    for k, v in fields.items():
        setattr(e, k, v)
    return e


def _keydown(key: int, unicode: str = "", mod: int = 0) -> object:
    return _make_event(KEYDOWN, key=key, unicode=unicode, mod=mod)


@pytest.fixture
def panel_env(monkeypatch):
    """Feed events to chat_panel; stop it when the queue is empty."""
    queue: list = []
    spoken: list = []

    def feed(events):
        queue.clear()
        queue.extend(events)

    def poll():
        if queue:
            return queue.pop(0)
        return _keydown(K_ESCAPE)

    monkeypatch.setattr(pygame.event, "poll", poll)
    monkeypatch.setattr(pygame.event, "clear", lambda *a, **k: None)
    monkeypatch.setattr(pygame.key, "get_mods", lambda: 0)
    monkeypatch.setattr(pygame.key, "start_text_input", lambda: None, raising=False)
    monkeypatch.setattr(pygame.key, "stop_text_input", lambda: None, raising=False)
    monkeypatch.setattr(
        _clientmenu,
        "voice",
        types.SimpleNamespace(
            item=lambda *a, **k: spoken.append(a),
            update=lambda *a, **k: None,
        ),
    )
    chat_log.clear()
    return feed, spoken


def test_sent_message_is_recorded_and_clears_the_box(panel_env):
    feed, _spoken = panel_env
    sent = []
    feed(
        [
            _keydown(0x68, unicode="h"),
            _keydown(0x69, unicode="i"),
            _keydown(K_RETURN),
            _keydown(0x79, unicode="y"),
            _keydown(K_RETURN),
        ]
    )
    _clientmenu.chat_panel(send=sent.append)
    assert sent == ["hi", "y"]
    # With a caller-supplied send, the caller records the line (the
    # server echo), so the panel does not add it itself.
    assert chat_log.messages() == []


def test_chat_panel_without_send_records_what_was_typed(panel_env):
    feed, _spoken = panel_env
    feed([_keydown(0x68, unicode="h"), _keydown(0x69, unicode="i"), _keydown(K_RETURN)])
    _clientmenu.chat_panel(server=None)
    assert [m[2] for m in chat_log.messages()] == ["hi"]


def test_chat_panel_with_a_server_leaves_the_echo_to_the_server(panel_env):
    # The lobby server echoes a ``say`` back to its sender, so the panel
    # must not record it a second time (that showed every message twice).
    feed, _spoken = panel_env
    written = []
    server = types.SimpleNamespace(write_line=written.append)
    feed([_keydown(0x68, unicode="h"), _keydown(0x69, unicode="i"), _keydown(K_RETURN)])
    _clientmenu.chat_panel(server=server)
    assert written == ["say hi"]
    assert chat_log.messages() == []


def test_escape_closes_the_panel(panel_env):
    feed, _spoken = panel_env
    feed([_keydown(K_ESCAPE)])
    assert _clientmenu.chat_panel(send=lambda t: None) is None


def test_panel_polls_chat_lines_while_open(panel_env, monkeypatch):
    # Regression: the pygame panel blocks the menu loop, so the server
    # echo (and other players' chat) must be read from inside it, or a
    # sent message is only spoken after the panel closes.
    feed, _spoken = panel_env
    polled = []
    monkeypatch.setattr(_clientmenu, "_active_poller", lambda: polled.append(1))
    # A normal key completes one loop iteration (Esc returns immediately).
    feed([_keydown(0x61, unicode="a"), _keydown(K_ESCAPE)])
    _clientmenu.chat_panel(send=lambda t: None)
    assert polled
    assert _clientmenu._pygame_chat_open is False


def test_poll_chat_lines_if_open_works_without_the_native_window(panel_env, monkeypatch):
    from soundrts import native_input

    monkeypatch.setattr(native_input, "chat_is_open", lambda: False)
    polled = []
    monkeypatch.setattr(_clientmenu, "_active_poller", lambda: polled.append(1))
    monkeypatch.setattr(_clientmenu, "_pygame_chat_open", False)
    _clientmenu.poll_chat_lines_if_open()
    assert polled == []
    monkeypatch.setattr(_clientmenu, "_pygame_chat_open", True)
    _clientmenu.poll_chat_lines_if_open()
    assert polled == [1]
    monkeypatch.setattr(_clientmenu, "_pygame_chat_open", False)


def test_kinds_limit_the_list_to_the_private_conversation(panel_env):
    # The private chat window (reply) shows the whispers, not the public
    # chat mixed in with them.
    feed, spoken = panel_env
    chat_log.add("public line", "say", "tom")
    chat_log.add("secret line", "whisper", "tom")
    chat_log.add("my answer", "whisper_me", "me")
    feed([_keydown(K_TAB), _keydown(K_UP), _keydown(K_UP), _keydown(K_ESCAPE), _keydown(K_ESCAPE)])
    _clientmenu.chat_panel(
        send=lambda t: None, kinds=("whisper", "whisper_me")
    )
    said = [" ".join(str(p) for p in a[0]) for a in spoken if a]
    assert any("secret line" in s for s in said)
    assert any("my answer" in s for s in said)
    assert not any("public line" in s for s in said)


def test_modeless_panel_is_stepwise_and_does_not_block(panel_env):
    # In a match the panel must not run its own loop: chat_panel returns
    # immediately and the game loop feeds it the events.
    feed, _spoken = panel_env
    sent = []
    feed([])
    assert _clientmenu.chat_panel(send=sent.append, modeless=True) is None
    try:
        assert _clientmenu.pygame_chat_is_open()
        # A second F7 must not stack a second panel.
        assert _clientmenu.chat_panel(send=sent.append, modeless=True) is None
        _clientmenu.step_active_pygame_chat(_keydown(0x61, unicode="a"))
        _clientmenu.step_active_pygame_chat(_keydown(K_RETURN))
        assert sent == ["a"]
        assert _clientmenu.pygame_chat_is_open()
        _clientmenu.step_active_pygame_chat(_keydown(K_ESCAPE))
        assert not _clientmenu.pygame_chat_is_open()
    finally:
        _clientmenu.close_pygame_chat()


def test_modeless_panel_keeps_the_list_and_channel_features(panel_env):
    feed, spoken = panel_env
    feed([])
    chat_log.add("previous line")
    switched = []
    sent = []
    _clientmenu.chat_panel(
        send=sent.append,
        on_switch=lambda: switched.append(1) or "caption",
        modeless=True,
    )
    try:
        _clientmenu.step_active_pygame_chat(_keydown(K_TAB))  # to the list
        _clientmenu.step_active_pygame_chat(_keydown(K_RETURN))  # reuse it
        _clientmenu.step_active_pygame_chat(_keydown(K_RETURN))  # send it
        assert sent == ["previous line"]
        _clientmenu.step_active_pygame_chat(_keydown(K_TAB, mod=0x40))  # Ctrl+Tab
        assert switched == [1]
    finally:
        _clientmenu.close_pygame_chat()
    said = [" ".join(str(p) for p in a[0]) for a in spoken if a]
    assert any("previous line" in s for s in said)


def test_game_loop_runs_while_the_modeless_panel_is_open(panel_env, monkeypatch):
    # Regression: F7 in a match blocked the game loop inside chat_panel's
    # while loop, so nothing advanced.  The panel is now stepped from
    # _process_events, and the game keeps handling its own events.
    from soundrts.clientgame import game_input_handler as gih

    feed, _spoken = panel_env
    feed([])
    sent = []
    _clientmenu.chat_panel(send=sent.append, modeless=True)
    try:
        binding_calls = []

        class _Bindings:
            def process_keydown_event(self, e):
                binding_calls.append(e.key)
                return True

        interface = types.SimpleNamespace(
            _falling_callbacks={},
            _zoom_input_mode=False,
            shortcut_mode=False,
            display_is_active=False,
            _bindings=_Bindings(),
            _process_keyboard_event=lambda e: False,
        )
        queue = [
            _keydown(0x61, unicode="a"),
            _keydown(0x61, unicode="a"),  # held-key repeat: both reach the chat
            _keydown(K_RETURN),
            _make_event(pygame.USEREVENT),
        ]
        monkeypatch.setattr(pygame.event, "get", lambda: list(queue))
        monkeypatch.setattr(pygame.event, "clear", lambda *a, **k: None)
        updates = []
        monkeypatch.setattr(
            gih, "voice", types.SimpleNamespace(update=lambda: updates.append(1))
        )

        gih._process_events(interface)

        # Typing went to the chat, not to the game bindings...
        assert sent == ["aa"]
        assert binding_calls == []
        # ...but the game's own timer event was still handled.
        assert updates
        assert _clientmenu.pygame_chat_is_open()
    finally:
        _clientmenu.close_pygame_chat()
    assert not _clientmenu.pygame_chat_is_open()


def test_chat_log_messages_can_be_filtered_by_kind():
    chat_log.clear()
    chat_log.add("a", "say")
    chat_log.add("b", "whisper")
    assert [m[2] for m in chat_log.messages(("whisper",))] == ["b"]
    assert len(chat_log.messages()) == 2


def test_tab_browses_the_message_list(panel_env):
    feed, spoken = panel_env
    chat_log.add("first")
    chat_log.add("second")
    feed([_keydown(K_TAB), _keydown(K_UP), _keydown(K_ESCAPE), _keydown(K_ESCAPE)])
    _clientmenu.chat_panel(send=lambda t: None)
    # Tab selects the newest message, Up goes one back.
    said = [" ".join(str(p) for p in a[0]) for a in spoken if a]
    assert any("second" in s for s in said)
    assert any("first" in s for s in said)


def test_ctrl_tab_switches_channel_and_plain_tab_still_browses(panel_env):
    # Regression: the in-game panel's Ctrl+Tab handler must not break
    # plain Tab (it used to raise on an undefined VK_CONTROL constant in
    # the native window and swallow Tab).
    feed, spoken = panel_env
    chat_log.add("a line")
    switched = []
    feed([_keydown(K_TAB), _keydown(K_ESCAPE), _keydown(K_ESCAPE)])
    _clientmenu.chat_panel(send=lambda t: None, on_switch=lambda: switched.append(1))
    assert switched == []
    assert any("a line" in " ".join(str(p) for p in a[0]) for a in spoken if a)


def test_ctrl_tab_calls_on_switch(panel_env):
    feed, spoken = panel_env
    switched = []
    feed([_keydown(K_TAB, mod=0x40), _keydown(K_ESCAPE)])  # KMOD_LCTRL
    _clientmenu.chat_panel(
        send=lambda t: None, on_switch=lambda: switched.append(1) or "new caption"
    )
    assert switched == [1]


def test_list_enter_puts_the_message_back_in_the_box(panel_env):
    feed, _spoken = panel_env
    chat_log.add("previous line")
    sent = []
    feed(
        [
            _keydown(K_TAB),
            _keydown(K_RETURN),
            _keydown(K_RETURN),  # send the copied line
        ]
    )
    _clientmenu.chat_panel(send=sent.append)
    assert sent == ["previous line"]


def test_backspace_still_edits_the_box(panel_env):
    feed, _spoken = panel_env
    sent = []
    feed(
        [
            _keydown(0x61, unicode="a"),
            _keydown(0x62, unicode="b"),
            _keydown(K_BACKSPACE),
            _keydown(K_RETURN),
        ]
    )
    _clientmenu.chat_panel(send=sent.append)
    assert sent == ["a"]


def test_chat_log_is_bounded_and_ignores_blank_lines():
    chat_log.clear()
    for i in range(chat_log.MAX_MESSAGES + 5):
        chat_log.add("m%d" % i)
    msgs = chat_log.messages()
    assert len(msgs) == chat_log.MAX_MESSAGES
    assert msgs[-1][2] == "m%d" % (chat_log.MAX_MESSAGES + 4)
    chat_log.add("   ")
    assert len(chat_log.messages()) == chat_log.MAX_MESSAGES


@pytest.fixture
def quiet_voice(monkeypatch):
    monkeypatch.setattr(
        _clientmenu,
        "voice",
        types.SimpleNamespace(item=lambda *a, **k: None, update=lambda *a, **k: None),
    )


def test_cursor_keys_move_inside_the_text(quiet_voice):
    buf = _clientmenu._EditableTextBuffer("abcd")
    stop = lambda *a: None
    no_filter = lambda t: t
    buf.handle_ctrl_key(K_LEFT, 0, no_filter, stop)
    buf.handle_ctrl_key(K_LEFT, 0, no_filter, stop)
    assert buf.cursor == 2
    buf.insert_filtered("X", no_filter)
    assert buf.s == "abXcd"
    buf.handle_ctrl_key(K_HOME, 0, no_filter, stop)
    assert buf.cursor == 0
    buf.handle_ctrl_key(K_END, 0, no_filter, stop)
    assert buf.cursor == len(buf.s)


def test_shift_cursor_extends_the_selection(quiet_voice):
    from pygame.locals import KMOD_SHIFT

    buf = _clientmenu._EditableTextBuffer("abcd")
    stop = lambda *a: None
    no_filter = lambda t: t
    for _ in range(3):
        buf.handle_ctrl_key(K_LEFT, KMOD_SHIFT, no_filter, stop)
    assert buf.selection_range() == [1, 4]
    assert buf.selected_text() == "bcd"


def test_ctrl_left_right_jump_over_words(quiet_voice):
    from pygame.locals import KMOD_CTRL

    buf = _clientmenu._EditableTextBuffer("one two three")
    stop = lambda *a: None
    no_filter = lambda t: t
    buf.handle_ctrl_key(K_LEFT, KMOD_CTRL, no_filter, stop)
    assert buf.cursor == len("one two ")
    buf.handle_ctrl_key(K_LEFT, KMOD_CTRL, no_filter, stop)
    assert buf.cursor == len("one ")
    buf.handle_ctrl_key(K_RIGHT, KMOD_CTRL, no_filter, stop)
    assert buf.cursor == len("one two ")


def test_caret_announces_the_character_or_beeps_at_the_edge(quiet_voice, monkeypatch):
    spoken = []
    monkeypatch.setattr(
        _clientmenu,
        "voice",
        types.SimpleNamespace(
            item=lambda *a, **k: spoken.append(a[0] if a else None),
            update=lambda *a, **k: None,
        ),
    )
    buf = _clientmenu._EditableTextBuffer("ab")
    stop = lambda *a: None
    no_filter = lambda t: t
    buf.handle_ctrl_key(K_LEFT, 0, no_filter, stop)
    assert "b" in str(spoken[-1])
    buf.handle_ctrl_key(K_LEFT, 0, no_filter, stop)
    assert "a" in str(spoken[-1])
    buf.handle_ctrl_key(K_LEFT, 0, no_filter, stop)  # already at the start
    assert spoken[-1] == _clientmenu.mp.BEEP
