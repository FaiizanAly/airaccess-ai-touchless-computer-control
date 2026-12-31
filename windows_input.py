"""Windows focus checks and paired keyboard events for AirType."""
import ctypes as ct
import os
from ctypes import wintypes as win

user = ct.windll.user32
user.GetForegroundWindow.restype = win.HWND
user.FindWindowW.restype = win.HWND
VIRTUAL_KEYS = {'Backspace': 8, 'Tab': 9, 'Enter': 13, 'Left': 37,
                'Right': 39, 'Delete': 46, 'Space': 32}


class GuiInfo(ct.Structure):
    _fields_ = [('size', win.DWORD), ('flags', win.DWORD),
                ('active', win.HWND), ('focus', win.HWND),
                ('other_windows', win.HWND * 4), ('caret', win.RECT)]


class KeyInput(ct.Structure):
    _fields_ = [('vk', win.WORD), ('scan', win.WORD), ('flags', win.DWORD),
                ('time', win.DWORD), ('extra', ct.c_size_t)]


class Payload(ct.Union):
    # INPUT must also have room for Windows' larger MOUSEINPUT structure.
    _fields_ = [('key', KeyInput), ('mouse_space', ct.c_byte * (32 if ct.sizeof(win.HWND) == 8 else 24))]


class Input(ct.Structure):
    _fields_ = [('kind', win.DWORD), ('data', Payload)]


def process_id(hwnd):
    pid = win.DWORD()
    user.GetWindowThreadProcessId(win.HWND(hwnd), ct.byref(pid))
    return pid.value


def pin_preview(title, pinned):
    """Change stacking order without activating or moving the OpenCV window."""
    hwnd = user.FindWindowW(None, title)
    if hwnd and process_id(hwnd) == os.getpid():
        # SWP_NOSIZE | SWP_NOMOVE | SWP_NOACTIVATE
        return user.SetWindowPos(win.HWND(hwnd), win.HWND(-1 if pinned else -2), 0, 0, 0, 0, 0x13)
    return False


def focus():
    info = GuiInfo()
    info.size = ct.sizeof(info)
    if not user.GetGUIThreadInfo(0, ct.byref(info)) or not info.focus or info.flags & 0x1e:
        return None
    pid = process_id(info.active)
    if not pid or pid == os.getpid() or info.active != user.GetForegroundWindow():
        return None
    return info.active, info.focus, pid


def target_name(target):
    name = ct.create_unicode_buffer(128)
    user.GetWindowTextW(win.HWND(target[0]), name, len(name))
    return name.value[:40] or f'Window {target[0]}'


def send_key(target, value):
    # Printable characters use Unicode so Shift and Caps never change OS state.
    vk = VIRTUAL_KEYS.get(value, 0)
    scan = 0 if vk else ord(value)
    flags = 4 if not vk else int(value in ('Left', 'Right', 'Delete'))
    events = (Input * 2)()
    for i, event in enumerate(events):
        event.kind = 1  # INPUT_KEYBOARD
        event.data.key = KeyInput(vk, scan, flags | (2 * i), 0, 0)  # KEYUP = 2
    if any(user.GetAsyncKeyState(k) & 0x8000 for k in (16, 17, 18, 91, 92, 27, 80, 0x78)):
        return False
    if not target or focus() != target:
        return False
    sent = user.SendInput(2, events, ct.sizeof(Input))
    if sent == 1:
        user.SendInput(1, ct.byref(events[1]), ct.sizeof(Input))
    return sent == 2

