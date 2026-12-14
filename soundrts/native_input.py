"""Native Windows text boxes: a real Win32 EDIT control.

SoundRTS draws its own text boxes with pygame.  On Windows, blind
players are used to the standard edit control -- the one Notepad uses --
where the screen reader follows the caret, reads characters, announces
line start/end on Home/End, supports selections, the clipboard and the
IME.  Tk widgets are *not* native controls (Tk draws them itself and
screen readers cannot follow them), so this module creates a genuine
Win32 ``EDIT`` control through ctypes and runs a small modal message
loop around it.

If the native window cannot be created, the callers fall back to the
pygame boxes.

Set ``SOUNDRTS_NATIVE_INPUT=0`` to force the pygame boxes, or ``=1``
to force the native ones (useful for trying them from a source
checkout).
"""

from __future__ import annotations

import ctypes
import os
import sys

_available = None
_api_cache = None

# Window messages
WM_DESTROY = 0x0002
WM_SIZE = 0x0005
WM_ACTIVATE = 0x0006
WM_SETFOCUS = 0x0007
WM_SETFONT = 0x0030
WM_CLOSE = 0x0010
WM_COMMAND = 0x0111
WM_KEYDOWN = 0x0100
WM_CHAR = 0x0102
WM_TIMER = 0x0113

# PeekMessage flags
PM_REMOVE = 0x0001

# Window long indices
GWLP_WNDPROC = -4

# Window styles
WS_OVERLAPPEDWINDOW = 0x00CF0000
WS_VISIBLE = 0x10000000
WS_CHILD = 0x40000000
WS_TABSTOP = 0x00010000
SS_LEFT = 0x00000000
WS_VSCROLL = 0x00200000
WS_BORDER = 0x00800000
WS_EX_CLIENTEDGE = 0x00000200
WS_EX_TOPMOST = 0x00000008
ES_AUTOHSCROLL = 0x0080
ES_MULTILINE = 0x0004
ES_READONLY = 0x0800
LBS_NOTIFY = 0x0001

# Edit control messages
EM_GETSEL = 0x00B0
EM_SETSEL = 0x00B1
EM_SETLIMITTEXT = 0x00C5

# List box messages
LB_ADDSTRING = 0x0180
LB_SETCURSEL = 0x0186
LB_GETCURSEL = 0x0188

# Virtual keys
VK_TAB = 0x09
VK_RETURN = 0x0D
VK_ESCAPE = 0x1B
VK_CONTROL = 0x11
VK_LEFT = 0x25
VK_UP = 0x26
VK_RIGHT = 0x27
VK_DOWN = 0x28
VK_HOME = 0x24
VK_END = 0x23

_NAV_KEYS = (VK_LEFT, VK_RIGHT, VK_UP, VK_DOWN, VK_HOME, VK_END)


def _is_repeat(msg):
    """True for an auto-repeat KEYDOWN (the key is being held down).

    Tab moves the focus between the input box and the message list, so a
    repeat would be delivered to the control that just got the focus and
    send it straight back: one Tab press looked like two.
    """
    return bool(msg.lParam & 0x40000000)  # bit 30: previous key state

SW_SHOW = 5
HWND_TOPMOST = -1

DEFAULT_GUI_FONT = 17


def available() -> bool:
    """True when a native text box can be used in this session."""
    global _available
    if _available is not None:
        return _available
    forced = os.environ.get("SOUNDRTS_NATIVE_INPUT")
    if forced == "0":
        _available = False
        return _available
    if os.environ.get("SDL_VIDEODRIVER") in ("dummy", "offscreen"):
        # Test suite / headless: never open real windows.
        _available = False
        return _available
    if sys.platform != "win32" and forced != "1":
        _available = False
        return _available
    try:
        _api()
    except Exception:
        _available = False
    else:
        _available = True
    return _available


def _api():
    """Load user32/kernel32/gdi32 with the prototypes we use."""
    global _api_cache
    if _api_cache is not None:
        return _api_cache
    from ctypes import wintypes

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    gdi32 = ctypes.WinDLL("gdi32", use_last_error=True)

    LRESULT = ctypes.c_ssize_t
    WNDPROC = ctypes.WINFUNCTYPE(
        LRESULT, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM
    )

    class WNDCLASSEXW(ctypes.Structure):
        _fields_ = [
            ("cbSize", wintypes.UINT),
            ("style", wintypes.UINT),
            ("lpfnWndProc", WNDPROC),
            ("cbClsExtra", ctypes.c_int),
            ("cbWndExtra", ctypes.c_int),
            ("hInstance", wintypes.HINSTANCE),
            ("hIcon", wintypes.HANDLE),
            ("hCursor", wintypes.HANDLE),
            ("hbrBackground", wintypes.HBRUSH),
            ("lpszMenuName", wintypes.LPCWSTR),
            ("lpszClassName", wintypes.LPCWSTR),
            ("hIconSm", wintypes.HANDLE),
        ]

    user32.RegisterClassExW.argtypes = [ctypes.POINTER(WNDCLASSEXW)]
    user32.RegisterClassExW.restype = ctypes.c_ushort
    user32.CreateWindowExW.argtypes = [
        wintypes.DWORD,
        wintypes.LPCWSTR,
        wintypes.LPCWSTR,
        wintypes.DWORD,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        wintypes.HWND,
        wintypes.HMENU,
        wintypes.HINSTANCE,
        wintypes.LPVOID,
    ]
    user32.CreateWindowExW.restype = wintypes.HWND
    user32.DefWindowProcW.argtypes = [
        wintypes.HWND,
        wintypes.UINT,
        wintypes.WPARAM,
        wintypes.LPARAM,
    ]
    user32.DefWindowProcW.restype = LRESULT
    user32.GetMessageW.argtypes = [
        ctypes.POINTER(wintypes.MSG),
        wintypes.HWND,
        wintypes.UINT,
        wintypes.UINT,
    ]
    user32.GetMessageW.restype = wintypes.BOOL
    user32.PeekMessageW.argtypes = [
        ctypes.POINTER(wintypes.MSG),
        wintypes.HWND,
        wintypes.UINT,
        wintypes.UINT,
        wintypes.UINT,
    ]
    user32.PeekMessageW.restype = wintypes.BOOL
    user32.SetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_void_p]
    user32.SetWindowLongPtrW.restype = ctypes.c_void_p
    user32.CallWindowProcW.argtypes = [
        ctypes.c_void_p,
        wintypes.HWND,
        wintypes.UINT,
        wintypes.WPARAM,
        wintypes.LPARAM,
    ]
    user32.CallWindowProcW.restype = LRESULT
    user32.TranslateMessage.argtypes = [ctypes.POINTER(wintypes.MSG)]
    user32.DispatchMessageW.argtypes = [ctypes.POINTER(wintypes.MSG)]
    user32.DispatchMessageW.restype = LRESULT
    user32.SendMessageW.argtypes = [
        wintypes.HWND,
        wintypes.UINT,
        wintypes.WPARAM,
        wintypes.LPARAM,
    ]
    user32.SendMessageW.restype = LRESULT
    user32.SetWindowPos.argtypes = [
        wintypes.HWND,
        wintypes.HWND,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        ctypes.c_int,
        wintypes.UINT,
    ]
    user32.SetWindowPos.restype = wintypes.BOOL
    user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
    user32.GetWindowTextLengthW.restype = ctypes.c_int
    user32.GetWindowTextW.restype = ctypes.c_int
    user32.SetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPCWSTR]
    user32.SetFocus.argtypes = [wintypes.HWND]
    user32.SetFocus.restype = wintypes.HWND
    user32.GetFocus.restype = wintypes.HWND
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.GetWindowThreadProcessId.argtypes = [
        wintypes.HWND,
        ctypes.POINTER(wintypes.DWORD),
    ]
    user32.GetWindowThreadProcessId.restype = wintypes.DWORD
    kernel32.GetCurrentProcessId.restype = wintypes.DWORD
    user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.DestroyWindow.argtypes = [wintypes.HWND]
    user32.IsWindow.argtypes = [wintypes.HWND]
    user32.SetTimer.argtypes = [wintypes.HWND, ctypes.c_size_t, wintypes.UINT, wintypes.LPVOID]
    user32.GetClientRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
    user32.GetSystemMetrics.argtypes = [ctypes.c_int]
    user32.GetSystemMetrics.restype = ctypes.c_int
    user32.SetForegroundWindow.argtypes = [wintypes.HWND]
    user32.LoadCursorW.argtypes = [wintypes.HINSTANCE, wintypes.LPCWSTR]
    user32.LoadCursorW.restype = wintypes.HANDLE
    kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
    kernel32.GetModuleHandleW.restype = wintypes.HINSTANCE
    gdi32.GetStockObject.argtypes = [ctypes.c_int]
    gdi32.GetStockObject.restype = wintypes.HANDLE

    _api_cache = {
        "user32": user32,
        "kernel32": kernel32,
        "gdi32": gdi32,
        "wintypes": wintypes,
        "WNDPROC": WNDPROC,
        "WNDCLASSEXW": WNDCLASSEXW,
        "LRESULT": LRESULT,
    }
    return _api_cache


def _msg_text(msg) -> str:
    """Prompt (msgparts list) as plain text."""
    if not msg:
        return ""
    try:
        from .chat_log import msg_text

        return msg_text(msg)
    except Exception:
        return " ".join(str(p) for p in msg if not isinstance(p, int))


def _speak(parts):
    """Say something with the game voice."""
    try:
        from .clientmedia import voice
        from .lib.msgs import literal_text_msg

        if isinstance(parts, str):
            parts = literal_text_msg(parts)
        voice.item(parts)
        voice.update()
    except Exception:
        pass



def _filtered(char_filter, text):
    if char_filter is None:
        return text
    return "".join(c for c in text if char_filter(c))


def _restore_game_focus():
    """Give the keyboard back to the game window when the dialog closes."""
    try:
        import pygame

        hwnd = pygame.display.get_wm_info().get("window")
        if hwnd:
            _api()["user32"].SetForegroundWindow(hwnd)
    except Exception:
        pass


def _center(user32, wintypes, hwnd, width, height):
    screen_w = user32.GetSystemMetrics(0)
    screen_h = user32.GetSystemMetrics(1)
    x = max(0, (screen_w - width) // 2)
    y = max(0, (screen_h - height) // 3)
    user32.SetWindowPos(
        hwnd, HWND_TOPMOST, x, y, width, height, 0x0040 | 0x0004  # SHOWWINDOW | NOSIZE
    )


# hwnd -> the window procedure of the current window of that class.  A
# window class is registered once, so its lpfnWndProc can never change;
# this table lets a re-opened window use its own (fresh) procedure
# instead of the first one, whose controls are long destroyed.
_class_procs = {}
_class_dispatcher = None


def _dispatch_class_proc(hwnd, message, wparam, lparam):
    proc = _class_procs.get(hwnd)
    if proc is not None:
        return proc(hwnd, message, wparam, lparam)
    return _api()["user32"].DefWindowProcW(hwnd, message, wparam, lparam)


def _window_class(api, name, wndproc):
    """Register the window class once, dispatching to the live window proc."""
    global _class_dispatcher
    wintypes = api["wintypes"]
    user32 = api["user32"]
    hinstance = api["kernel32"].GetModuleHandleW(None)
    if _class_dispatcher is None:
        _class_dispatcher = api["WNDPROC"](_dispatch_class_proc)
    wc = api["WNDCLASSEXW"]()
    wc.cbSize = ctypes.sizeof(api["WNDCLASSEXW"])
    wc.style = 0
    wc.lpfnWndProc = _class_dispatcher
    wc.hInstance = hinstance
    wc.hCursor = user32.LoadCursorW(None, ctypes.cast(32512, wintypes.LPCWSTR))
    wc.hbrBackground = 16  # COLOR_BTNFACE + 1
    wc.lpszClassName = name
    user32.RegisterClassExW(ctypes.byref(wc))
    return hinstance


def _create_window(api, class_name, title, width, height):
    wintypes = api["wintypes"]
    user32 = api["user32"]
    hinstance = api["kernel32"].GetModuleHandleW(None)
    hwnd = user32.CreateWindowExW(
        WS_EX_TOPMOST,
        class_name,
        title,
        WS_OVERLAPPEDWINDOW | WS_VISIBLE,
        100,
        100,
        width,
        height,
        None,
        None,
        hinstance,
        None,
    )
    return hwnd


def _set_font(api, hwnd):
    user32 = api["user32"]
    font = api["gdi32"].GetStockObject(DEFAULT_GUI_FONT)
    user32.SendMessageW(hwnd, WM_SETFONT, font, 1)


def _get_text(api, hwnd):
    wintypes = api["wintypes"]
    user32 = api["user32"]
    length = user32.GetWindowTextLengthW(hwnd)
    buf = ctypes.create_unicode_buffer(length + 1)
    user32.GetWindowTextW(hwnd, buf, length + 1)
    return buf.value


def _test_close_ms():
    """Auto-close delay for smoke tests (never set in normal use)."""
    try:
        return int(os.environ.get("SOUNDRTS_NATIVE_INPUT_TEST_MS", "") or 0)
    except ValueError:
        return 0


def input_text(msg=None, default="", max_length=80, char_filter=None):
    """Ask for one line of text in a native EDIT control.

    Returns the text, "" when confirmed empty, or None on cancel.
    """
    from . import msgparts as mp
    from .clientmenu import _is_valid_filename_char

    if char_filter is None:
        char_filter = _is_valid_filename_char
    prompt = _msg_text(msg)
    _speak(list(msg or []) + ([default] if default else []))

    api = _api()
    wintypes = api["wintypes"]
    user32 = api["user32"]
    result = {"value": None}
    state = {}

    def wndproc(hwnd, message, wparam, lparam):
        if message == WM_SIZE:
            rect = wintypes.RECT()
            user32.GetClientRect(hwnd, ctypes.byref(rect))
            edit = state.get("edit")
            if edit:
                user32.SetWindowPos(
                    edit, None, 8, 8, max(10, rect.right - 16), 26, 0x0004 | 0x0010
                )
            return 0
        if message == WM_TIMER:
            # Smoke test: close as if Enter had been pressed.
            accept()
            return 0
        if message == WM_CLOSE:
            user32.DestroyWindow(hwnd)
            return 0
        if message == WM_DESTROY:
            _class_procs.pop(hwnd, None)
        return user32.DefWindowProcW(hwnd, message, wparam, lparam)

    callback = api["WNDPROC"](wndproc)
    class_name = "SoundRTSNativeInput"
    _window_class(api, class_name, callback)
    hwnd = _create_window(api, class_name, prompt or "SoundRTS", 520, 150)
    if not hwnd:
        raise OSError("could not create the native input window")
    _class_procs[hwnd] = wndproc
    edit = user32.CreateWindowExW(
        WS_EX_CLIENTEDGE,
        "EDIT",
        default or "",
        WS_CHILD | WS_VISIBLE | WS_TABSTOP | ES_AUTOHSCROLL,
        8,
        8,
        500,
        26,
        hwnd,
        None,
        None,
        None,
    )
    state["edit"] = edit
    _set_font(api, edit)
    if max_length:
        user32.SendMessageW(edit, EM_SETLIMITTEXT, max_length, 0)
    user32.SendMessageW(edit, EM_SETSEL, 0, -1)

    _center(user32, wintypes, hwnd, 520, 150)
    user32.ShowWindow(hwnd, SW_SHOW)
    user32.SetFocus(edit)
    test_ms = _test_close_ms()
    if test_ms:
        user32.SetTimer(hwnd, 1, test_ms, None)

    def accept():
        text = _get_text(api, edit)
        if max_length:
            text = text[:max_length]
        result["value"] = _filtered(char_filter, text)
        user32.DestroyWindow(hwnd)

    def cancel():
        _speak(mp.BEEP)
        user32.DestroyWindow(hwnd)

    msg = wintypes.MSG()
    try:
        while True:
            ret = user32.GetMessageW(ctypes.byref(msg), hwnd, 0, 0)
            if ret == 0 or ret == -1:
                break
            if msg.message == WM_KEYDOWN and msg.hWnd == edit:
                if msg.wParam == VK_RETURN:
                    accept()
                    continue
                if msg.wParam == VK_ESCAPE:
                    cancel()
                    continue
            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))
            if not user32.IsWindow(hwnd):
                break
    finally:
        # Never leave the native window open if something raised.
        if user32.IsWindow(hwnd):
            user32.DestroyWindow(hwnd)
    _restore_game_focus()
    return result["value"]


# The chat window is modeless: it is a second window next to the game,
# so the game must keep running while it is open.  The game loop and the
# menu loop call ``pump_active()`` once per frame.
_active_chat = None


def pump_active():
    """Pump the open chat window, if any (the game keeps running).

    Called once per frame by the game loop and by the menu loop, so
    typing in the chat window never blocks the game window.
    """
    panel = _active_chat
    if panel is not None:
        panel.pump()


def chat_is_open():
    """True while the modeless chat window is open."""
    return _active_chat is not None


def close_chat():
    """Close the open chat window, if any.

    Called when a match ends: the window is modeless, so without this it
    outlives the game and its send callback still writes (and speaks)
    messages on the closed connection.
    """
    panel = _active_chat
    if panel is not None:
        panel.close()


def chat_panel(
    title=None,
    send=None,
    msg=None,
    max_length=200,
    char_filter=None,
    server=None,
    login="",
    kinds=None,
    window_title=None,
    on_switch=None,
):
    """Open the chat window: an EDIT box plus a message list box.

    Tab moves between the edit box and the list, the list is browsed
    with the arrow keys, Enter in the list puts the selected message
    back in the edit box, Enter in the edit box sends, Escape closes.

    The window is modeless and returns immediately: the game window
    stays operable, and ``pump_active()`` drives the chat window from
    the game/menu loop.

    ``kinds`` keeps only those chat_log message kinds in the list (the
    private chat window passes ``("whisper",)``), ``window_title`` is
    the caption shown in the title bar.
    """
    from . import chat_log, msgparts as mp
    from .clientmenu import _is_valid_chat_char

    if char_filter is None:
        char_filter = _is_valid_chat_char
    if send is None:

        def send(text):
            if server is not None:
                server.write_line("say " + text)
        # The lobby server echoes a ``say`` back to its sender (as
        # "<login>: <text>"), so recording it here too would show every
        # message twice.  Only record locally when nothing echoes.
        record = server is None
    else:
        record = False

    global _active_chat
    if _active_chat is not None:
        # Already open: bring it to the front instead of stacking windows.
        _active_chat.activate()
        return None

    # The caption is the panel's name ("public chat", "private chat"), not
    # the hint about the input box: the input box announces itself when it
    # takes the keyboard (WM_SETFOCUS), and naming it here first made the
    # window sound like a bare "SoundRTS / edit box".
    if window_title:
        prompt = window_title
    elif title:
        prompt = _msg_text(title)
    else:
        prompt = ""
    # Nothing is announced when the panel opens: the reader reads the
    # window caption and the control labels itself, and without one the
    # chat window is meant to stay quiet (the sent text is still read
    # back when it is sent).

    api = _api()
    wintypes = api["wintypes"]
    user32 = api["user32"]
    state = {}
    shown = []

    def refresh(select_newest=False):
        # Rebuilding the list must not make the screen reader announce a
        # list item while the player is typing: only move the selection
        # when asked (opening the panel), otherwise keep it where it was.
        listbox = state.get("listbox")
        if not listbox:
            return
        old = user32.SendMessageW(listbox, LB_GETCURSEL, 0, 0)
        texts = [text for _t, _kind, text in chat_log.messages(kinds)]
        # Append only what is new instead of rebuilding the list: the
        # first LB_ADDSTRING into an empty list box auto-selects line 1,
        # and the screen reader announces it ("item 1 of 3") right after
        # a message is sent.  Appending leaves the selection untouched.
        if texts[: len(shown)] != shown:
            # The log was cleared or replaced: rebuild from scratch.
            user32.SendMessageW(listbox, 0x0184, 0, 0)  # LB_RESETCONTENT
            shown.clear()
            old = -1
        for text in texts[len(shown):]:
            buf = ctypes.create_unicode_buffer(text)
            user32.SendMessageW(listbox, LB_ADDSTRING, 0, ctypes.addressof(buf))
            shown.append(text)
        # Only move the selection when the panel opens: a line selected
        # while the player types would be announced out of nowhere --
        # Tab is there to read the list on purpose.
        if shown and select_newest:
            user32.SendMessageW(listbox, LB_SETCURSEL, len(shown) - 1, 0)
        elif not shown:
            user32.SendMessageW(listbox, LB_SETCURSEL, -1, 0)
        state["revision"] = chat_log.revision()
        # Rebuilding the list must not steal the keyboard from the box
        # the player is typing in (the server echo refreshes while typing).
        keep_focus()

    def _foreign_app_has_focus():
        """True when another application's window took the keyboard."""
        current = user32.GetFocus()
        if not current:
            return False
        pid = wintypes.DWORD()
        user32.GetWindowThreadProcessId(current, ctypes.byref(pid))
        kernel32 = api["kernel32"]
        return pid.value not in (0, kernel32.GetCurrentProcessId())

    def _game_has_focus():
        """True when the keyboard is on the game window (or its children).

        The player switching back to the game to play, then to the chat
        window to type, must work: stealing the keyboard back from the
        game made the game unusable while the chat window was open.
        """
        current = user32.GetFocus()
        if not current:
            return False
        try:
            import pygame

            game = pygame.display.get_wm_info().get("window")
        except Exception:
            game = None
        if not game:
            return False
        return current == game or bool(user32.IsChild(game, current))

    def keep_focus():
        """Re-assert the chat focus only when it escaped to another window.

        ``state['focus']`` follows the control that really has it (see
        WM_SETFOCUS below), so Tab to the list and clicks on either
        control stay authoritative: this never fights them.  Focus held
        by the game window is left alone too: the chat window is
        modeless, and the player may switch to the game to play and back
        to the chat to type.  Only focus that left to a window which is
        neither (another application) is not touched either -- the
        keyboard is simply restored when nothing holds it.
        """
        target = state.get("focus") or state.get("edit")
        if not target or not user32.IsWindow(target):
            return
        if user32.GetFocus() in (edit, listbox):
            return
        if _game_has_focus():
            return
        if _foreign_app_has_focus():
            return
        user32.SetFocus(target)

    def refocus():
        """Give the keyboard back to the control last used in this window."""
        target = state.get("focus") or state.get("edit")
        if target and user32.IsWindow(target):
            user32.SetFocus(target)

    def wndproc(hwnd, message, wparam, lparam):
        if message == WM_ACTIVATE:
            # Switching away and back must not leave the window without a
            # focused control (otherwise no key does anything, and the
            # only way out is Alt+F4).
            if (wparam & 0xFFFF) != 0:  # WA_ACTIVE / WA_CLICKACTIVE
                refocus()
            return 0
        if message == WM_SETFOCUS:
            refocus()
            return 0
        if message == WM_SIZE:
            rect = wintypes.RECT()
            user32.GetClientRect(hwnd, ctypes.byref(rect))
            listbox = state.get("listbox")
            edit = state.get("edit")
            margin = 8
            edit_h = 26
            label_h = 18
            edit_y = max(10, rect.bottom - edit_h - margin)
            if listbox:
                user32.SetWindowPos(
                    listbox,
                    None,
                    margin,
                    margin + label_h,
                    max(10, rect.right - 2 * margin),
                    max(10, edit_y - label_h - 2 * margin),
                    0x0004 | 0x0010,
                )
            if state.get("list_label"):
                user32.SetWindowPos(
                    state["list_label"], None, margin, margin,
                    max(10, rect.right - 2 * margin), label_h, 0x0004 | 0x0010,
                )
            if state.get("edit_label"):
                user32.SetWindowPos(
                    state["edit_label"], None, margin, edit_y - label_h,
                    max(10, rect.right - 2 * margin), label_h, 0x0004 | 0x0010,
                )
            if edit:
                user32.SetWindowPos(
                    edit,
                    None,
                    margin,
                    edit_y,
                    max(10, rect.right - 2 * margin),
                    edit_h,
                    0x0004 | 0x0010,
                )
            return 0
        if message == WM_TIMER:
            if wparam == 2:
                # Periodic sync: lines recorded elsewhere (the lobby
                # echo, other players) show up in the list whichever
                # loop is running the game.
                from . import chat_log as _chat_log

                if _chat_log.revision() != state.get("revision"):
                    refresh()
                return 0
            user32.DestroyWindow(hwnd)
            return 0
        if message == WM_CLOSE:
            user32.DestroyWindow(hwnd)
            return 0
        if message == WM_DESTROY:
            _class_procs.pop(hwnd, None)
        return user32.DefWindowProcW(hwnd, message, wparam, lparam)

    callback = api["WNDPROC"](wndproc)
    class_name = "SoundRTSNativeChat"
    _window_class(api, class_name, callback)
    caption = window_title or prompt or "SoundRTS"
    hwnd = _create_window(api, class_name, caption, 640, 460)
    if not hwnd:
        raise OSError("could not create the native chat window")
    # The class keeps its first procedure forever; route this window's
    # messages to this (fresh) one instead.
    _class_procs[hwnd] = wndproc
    listbox = user32.CreateWindowExW(
        WS_EX_CLIENTEDGE,
        "LISTBOX",
        "",
        WS_CHILD | WS_VISIBLE | WS_TABSTOP | WS_VSCROLL | WS_BORDER | LBS_NOTIFY,
        8,
        8,
        620,
        380,
        hwnd,
        None,
        None,
        None,
    )
    edit = user32.CreateWindowExW(
        WS_EX_CLIENTEDGE,
        "EDIT",
        "",
        WS_CHILD | WS_VISIBLE | WS_TABSTOP | ES_AUTOHSCROLL,
        8,
        400,
        620,
        26,
        hwnd,
        None,
        None,
        None,
    )
    state["listbox"] = listbox
    state["edit"] = edit
    state["focus"] = edit
    _set_font(api, listbox)
    _set_font(api, edit)
    # The screen reader names a control when it takes the keyboard
    # ("edit box", "list box").  A label above each one makes it say what
    # they are for ("chat input", "chat messages") instead of interrupting
    # the panel's own announcement with a bare "edit box".
    label_h = 18
    for key, text, y in (
        ("list_label", _msg_text(mp.CHAT_MESSAGES), 8),
        ("edit_label", _msg_text(mp.CHAT_INPUT), 400 - label_h),
    ):
        try:
            label = user32.CreateWindowExW(
                0,
                "STATIC",
                text,
                WS_CHILD | WS_VISIBLE | SS_LEFT,
                8,
                y,
                620,
                label_h,
                hwnd,
                None,
                None,
                None,
            )
            _set_font(api, label)
            state[key] = label
        except Exception:
            pass
    if max_length:
        user32.SendMessageW(edit, EM_SETLIMITTEXT, max_length, 0)
    refresh(select_newest=True)
    _center(user32, wintypes, hwnd, 640, 460)
    user32.ShowWindow(hwnd, SW_SHOW)
    user32.SetFocus(edit)
    test_ms = _test_close_ms()
    if test_ms:
        user32.SetTimer(hwnd, 1, test_ms, None)
    # Keep the message list in sync with chat_log even when nothing pumps
    # the window (some menu loops only poll pygame events).
    user32.SetTimer(hwnd, 2, 250, None)

    def send_current():
        text = _get_text(api, edit)
        if max_length:
            text = text[:max_length]
        text = _filtered(char_filter, text).strip()
        if not text:
            return
        send(text)
        if record:
            chat_log.add(text, "me", login)
            refresh()
            # Speak it back, as the old inline chat did, and keep it in
            # the list above.  With a caller-supplied send, the caller
            # already speaks it (and the server echo fills the list).
            from .lib.msgs import literal_text_msg

            _speak(literal_text_msg(text))
        user32.SetWindowTextW(edit, "")
        # Keep the caret in the input box: sending must not move focus to
        # the message list.  But sending may speak the line, and SAPI's
        # message loop dispatches keys meanwhile: if the player already
        # pressed Tab (focus is on the list now), do not pull it back --
        # that made one Tab press look like two.
        if user32.GetFocus() not in (edit, listbox):
            state["focus"] = edit
            user32.SetFocus(edit)

    def select_in_list():
        index = user32.SendMessageW(listbox, LB_GETCURSEL, 0, 0)
        if 0 <= index < len(shown):
            user32.SetWindowTextW(edit, shown[index])
            user32.SendMessageW(edit, EM_SETSEL, -1, -1)
            state["focus"] = edit
            user32.SetFocus(edit)

    class _ChatPanel:
        """Modeless chat window: ``pump()`` handles one batch of messages."""

        def close(self):
            global _active_chat
            if _active_chat is self:
                _active_chat = None
            if user32.IsWindow(hwnd):
                user32.DestroyWindow(hwnd)
            _restore_game_focus()

        def activate(self):
            if user32.IsWindow(hwnd):
                user32.SetForegroundWindow(hwnd)
                refocus()

        def pump(self):
            # The controls are subclassed (see below), so every key is
            # handled wherever the message pump runs -- SDL pumps the
            # thread queue and would swallow messages sent to us.
            global _active_chat
            if not user32.IsWindow(hwnd):
                self.close()
                return
            # Lines recorded elsewhere (the lobby echo, other players)
            # must show up in the list while the panel is open.
            from . import chat_log as _chat_log

            if _chat_log.revision() != state.get("revision"):
                refresh()
            keep_focus()

        def on_edit_key(self, msg):
            if msg.wParam == VK_RETURN:
                send_current()
                return 0
            if msg.wParam == VK_ESCAPE:
                self.close()
                return 0
            if msg.wParam == VK_TAB and _is_repeat(msg):
                return 0
            if msg.wParam == VK_TAB and on_switch is not None and (
                user32.GetAsyncKeyState(VK_CONTROL) & 0x8000
            ):
                # Ctrl+Tab: the channel of the message to send (the team
                # channel in a match).  Plain Tab keeps moving between
                # the input box and the message list.  The callback may
                # return the new window caption.
                new_caption = on_switch()
                if new_caption:
                    user32.SetWindowTextW(hwnd, new_caption)
                return 0
            if msg.wParam == VK_TAB:
                state["focus"] = listbox
                user32.SetFocus(listbox)
                # Start browsing from the newest line (selecting it now is
                # fine: the player asked for the list).
                if shown and user32.SendMessageW(listbox, LB_GETCURSEL, 0, 0) < 0:
                    user32.SendMessageW(listbox, LB_SETCURSEL, len(shown) - 1, 0)
                return 0
            # Navigation, deletion and typing are the EDIT control's own
            # behaviour: nothing is spoken here.
            return self._default(self.edit_proc_old, edit, msg)

        def on_list_key(self, msg):
            if msg.wParam == VK_TAB:
                if _is_repeat(msg):
                    return 0
                state["focus"] = edit
                user32.SetFocus(edit)
                return 0
            if msg.wParam == VK_ESCAPE:
                self.close()
                return 0
            if msg.wParam == VK_RETURN:
                select_in_list()
                return 0
            return self._default(self.list_proc_old, listbox, msg)

        def on_edit_char(self, msg):
            # Swallow the character a handled key would otherwise turn
            # into: the EDIT control beeps on Tab, Enter and Escape.
            if msg.wParam in (VK_TAB, VK_RETURN, VK_ESCAPE):
                return 0
            # Typing is not echoed: with a reader it reads the box, and
            # without one the text is read back when it is sent.
            return self._default(self.edit_proc_old, edit, msg)

        def on_list_char(self, msg):
            if msg.wParam in (VK_RETURN, VK_ESCAPE):
                return 0
            return self._default(self.list_proc_old, listbox, msg)

        @staticmethod
        def _default(old_proc, control, msg):
            return user32.CallWindowProcW(
                old_proc, control, msg.message, msg.wParam, msg.lParam
            )

    panel = _ChatPanel()

    def edit_proc(hwnd_, message, wparam, lparam):
        msg = wintypes.MSG()
        msg.hWnd = hwnd_
        msg.message = message
        msg.wParam = wparam
        msg.lParam = lparam
        if message == WM_SETFOCUS:
            # Remember where the keyboard really is: keep_focus() only
            # steps in when focus left both controls (never fights Tab
            # or a click on the list).
            state["focus"] = edit
            # The "chat input" label above the box is what the screen
            # reader reads here; speaking it ourselves as well raced with
            # the reader and got cut off after a word.
        if message == WM_KEYDOWN:
            return panel.on_edit_key(msg)
        if message == WM_CHAR:
            return panel.on_edit_char(msg)
        return user32.CallWindowProcW(
            panel.edit_proc_old, hwnd_, message, wparam, lparam
        )

    def list_proc(hwnd_, message, wparam, lparam):
        msg = wintypes.MSG()
        msg.hWnd = hwnd_
        msg.message = message
        msg.wParam = wparam
        msg.lParam = lparam
        if message == WM_SETFOCUS:
            state["focus"] = listbox
        if message == WM_KEYDOWN:
            return panel.on_list_key(msg)
        if message == WM_CHAR:
            return panel.on_list_char(msg)
        return user32.CallWindowProcW(
            panel.list_proc_old, hwnd_, message, wparam, lparam
        )

    panel.edit_proc = api["WNDPROC"](edit_proc)
    panel.list_proc = api["WNDPROC"](list_proc)
    panel.edit_proc_old = user32.SetWindowLongPtrW(
        edit, GWLP_WNDPROC, ctypes.cast(panel.edit_proc, ctypes.c_void_p)
    )
    panel.list_proc_old = user32.SetWindowLongPtrW(
        listbox, GWLP_WNDPROC, ctypes.cast(panel.list_proc, ctypes.c_void_p)
    )
    # Windows keeps calling this WNDPROC for as long as the window lives:
    # it must be kept alive by the panel (held in ``_active_chat``), or it
    # is collected and the next message crashes the process
    # (STATUS_FATAL_USER_CALLBACK_EXCEPTION, 0xC000041D).  Same for the
    # two subclassed control procedures above.
    panel.callback = callback
    _active_chat = panel
    return None
