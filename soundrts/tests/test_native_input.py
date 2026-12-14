"""The native Windows text boxes (real Win32 EDIT controls)."""
from __future__ import annotations

import pytest

from soundrts import native_input


def test_native_input_is_off_in_the_tests(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setattr(native_input, "_available", None)
    assert native_input.available() is False


def test_native_input_can_be_forced_off(monkeypatch):
    monkeypatch.setenv("SOUNDRTS_NATIVE_INPUT", "0")
    monkeypatch.setattr(native_input, "_available", None)
    assert native_input.available() is False


def test_every_vk_constant_used_by_the_key_handlers_is_defined():
    # Regression: VK_CONTROL was used by the Ctrl+Tab branch before it
    # was defined, which raised NameError inside the window procedure and
    # made Tab stop working in the in-game chat panel.
    import inspect

    source = inspect.getsource(native_input)
    import re

    used = set(re.findall(r"\bVK_[A-Z_]+\b", source))
    missing = sorted(name for name in used if not hasattr(native_input, name))
    assert missing == []


def test_msg_text_reads_a_prompt():
    from soundrts import msgparts as mp

    assert "聊天" in native_input._msg_text(mp.CHAT_INPUT) or native_input._msg_text(
        mp.CHAT_INPUT
    )


def test_pump_active_is_a_noop_without_a_chat_window():
    # The game loop calls this every frame; with no chat window open it
    # must do nothing (and never open a window).
    native_input._active_chat = None
    assert native_input.pump_active() is None


def test_close_chat_closes_the_open_panel():
    # A match ending must close the modeless chat window: otherwise it
    # survives the match and messages sent after the end still go out.
    class Panel:
        closed = False

        def close(self):
            self.closed = True

    panel = Panel()
    native_input._active_chat = panel
    try:
        native_input.close_chat()
        assert panel.closed is True
    finally:
        native_input._active_chat = None


def test_close_chat_is_a_noop_without_a_chat_window():
    native_input._active_chat = None
    assert native_input.close_chat() is None


def test_filtered_applies_the_char_filter():
    assert native_input._filtered(lambda c: c != "x", "axbx") == "ab"
    assert native_input._filtered(None, "axbx") == "axbx"


def test_is_repeat_detects_a_held_key():
    # Regression: a held Tab bounced the focus list -> edit -> list, which
    # looked like "one Tab jumps back to the input box".
    class Msg:
        lParam = 0

    fresh = Msg()
    assert native_input._is_repeat(fresh) is False
    repeat = Msg()
    repeat.lParam = 0x40000000  # bit 30: the key was already down
    assert native_input._is_repeat(repeat) is True


@pytest.mark.skipif(
    __import__("sys").platform != "win32", reason="Win32 widgets only"
)
def test_native_edit_control_roundtrip(monkeypatch):
    """Open the real EDIT control, type nothing, and close it by timer."""
    monkeypatch.setenv("SOUNDRTS_NATIVE_INPUT", "1")
    monkeypatch.setenv("SOUNDRTS_NATIVE_INPUT_TEST_MS", "300")
    monkeypatch.delenv("SDL_VIDEODRIVER", raising=False)
    monkeypatch.setattr(native_input, "_available", None)
    if not native_input.available():
        pytest.skip("no Win32 API here")
    assert native_input.input_text(default="hi", max_length=10) == "hi"


@pytest.mark.skipif(
    __import__("sys").platform != "win32", reason="Win32 widgets only"
)
def test_send_does_not_pull_focus_back_after_tab(monkeypatch):
    """Regression: Tab pressed while the sent line is spoken stayed on the list.

    Sending speaks the line in a match, and SAPI's message loop dispatches
    keys meanwhile.  Tab moved the focus to the list, then send_current()
    ended by forcing the focus back to the edit box: one Tab press looked
    like two.
    """
    import ctypes
    import time

    monkeypatch.setenv("SOUNDRTS_NATIVE_INPUT", "1")
    monkeypatch.delenv("SDL_VIDEODRIVER", raising=False)
    monkeypatch.setattr(native_input, "_available", None)
    if not native_input.available():
        pytest.skip("no Win32 API here")
    api = native_input._api()
    user32 = api["user32"]
    wintypes = api["wintypes"]
    msg = wintypes.MSG()

    def pump(seconds):
        # What SAPI's WaitUntilDone loop does while speaking.
        end = time.time() + seconds
        while time.time() < end:
            while user32.PeekMessageW(ctypes.byref(msg), None, 0, 0, 1):
                user32.TranslateMessage(ctypes.byref(msg))
                user32.DispatchMessageW(ctypes.byref(msg))
            time.sleep(0.005)

    def send(text):
        pump(0.4)

    try:
        native_input.chat_panel(send=send, window_title="test", login="me")
        hwnd = user32.FindWindowW("SoundRTSNativeChat", None)
        edit = user32.FindWindowExW(hwnd, None, "Edit", None)
        listbox = user32.FindWindowExW(hwnd, None, "ListBox", None)
        user32.SetForegroundWindow(hwnd)
        pump(0.1)
        user32.SetWindowTextW(edit, "hello")
        user32.PostMessageW(edit, native_input.WM_KEYDOWN, native_input.VK_RETURN, 0x001C0001)
        time.sleep(0.05)
        user32.PostMessageW(edit, native_input.WM_KEYDOWN, native_input.VK_TAB, 0x000F0001)
        pump(0.6)
        assert user32.GetFocus() == listbox
    finally:
        if native_input._active_chat is not None:
            native_input._active_chat.close()
