# -*- encoding=utf8 -*-
"""Shared clicks for simplify / smooth / fill-holes on a Dev package.

Start on the process page where MeshSimplifyBtn, MeshSmoothBtn and FillHolesBtn
are visible. Preview is the first confirm click; Apply is the second click after
the progress dialog closes. Apply exits the plane and returns to that page.
"""
import ctypes
import time
from ctypes import wintypes

from airtest.core.api import sleep

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32
user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
user32.SetForegroundWindow.argtypes = [wintypes.HWND]
user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
user32.IsWindowVisible.argtypes = [wintypes.HWND]
user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
user32.GetWindowThreadProcessId.restype = wintypes.DWORD
user32.AttachThreadInput.argtypes = [wintypes.DWORD, wintypes.DWORD, wintypes.BOOL]
user32.SetWindowPos.argtypes = [
    wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int,
    ctypes.c_int, ctypes.c_int, wintypes.UINT,
]
user32.SetCursorPos.argtypes = [ctypes.c_int, ctypes.c_int]
user32.ClipCursor.argtypes = [ctypes.c_void_p]
user32.ClipCursor.restype = wintypes.BOOL
user32.mouse_event.argtypes = [
    wintypes.DWORD, wintypes.DWORD, wintypes.DWORD, wintypes.DWORD, ctypes.c_ulong,
]
user32.GetCursorPos.argtypes = [ctypes.POINTER(wintypes.POINT)]
user32.ScreenToClient.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.POINT)]
user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
user32.PostMessageW.restype = wintypes.BOOL
HWND_TOPMOST = wintypes.HWND(-1)
HWND_NOTOPMOST = wintypes.HWND(-2)


class _MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong)),
    ]


class _INPUT(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD), ("mi", _MOUSEINPUT)]


user32.SendInput.argtypes = [wintypes.UINT, ctypes.POINTER(_INPUT), ctypes.c_int]
user32.SendInput.restype = wintypes.UINT

POCO_ADDR = ("127.0.0.1", 5001)
BUSY_DIALOGS = ("ProgressDialog", "LoadingDialog")


def exists(poco, name):
    return poco(name).exists()


def node_text(node):
    parts = []
    try:
        own = node.get_text()
        if own:
            parts.append(own)
    except Exception:
        pass
    try:
        for child in node.offspring():
            try:
                text = child.get_text()
            except Exception:
                continue
            if text:
                parts.append(text)
    except Exception:
        pass
    return "".join(parts).replace("\u200b", "").strip()


def is_preview(label):
    lowered = (label or "").lower()
    return "预览" in (label or "") or "preview" in lowered


def is_apply(label):
    lowered = (label or "").lower()
    return (
        "应用" in (label or "")
        or "apply" in lowered
        or "确认" in (label or "")
        or "confirm" in lowered
    )


def busy(poco):
    return any(exists(poco, name) for name in BUSY_DIALOGS)


def creality_hwnd():
    found = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def visit(hwnd, _lparam):
        if not user32.IsWindowVisible(hwnd):
            return True
        length = user32.GetWindowTextLengthW(hwnd)
        if length <= 0:
            return True
        buf = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buf, length + 1)
        title = buf.value or ""
        if title.startswith("CrealityScan"):
            rect = wintypes.RECT()
            user32.GetWindowRect(hwnd, ctypes.byref(rect))
            area = max(0, rect.right - rect.left) * max(0, rect.bottom - rect.top)
            found.append((area, hwnd))
        return True

    user32.EnumWindows(visit, 0)
    if not found:
        return None
    found.sort(reverse=True)
    return found[0][1]


def raise_creality(hwnd):
    """Put CrealityScan above the console. A covered button receives the click in the wrong window."""
    foreground = user32.GetForegroundWindow()
    foreign = user32.GetWindowThreadProcessId(foreground, None)
    mine = kernel32.GetCurrentThreadId()
    user32.AttachThreadInput(mine, foreign, True)
    user32.SetWindowPos(hwnd, HWND_TOPMOST, 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0040)
    user32.SetForegroundWindow(hwnd)
    user32.AttachThreadInput(mine, foreign, False)


def fit_window_on_screen(hwnd):
    """Shift CrealityScan back onto the desktop.

    A window dragged off the left edge still reports button positions, but the
    click lands outside the screen and the tool never opens.
    """
    vx = user32.GetSystemMetrics(76)
    vy = user32.GetSystemMetrics(77)
    vw = user32.GetSystemMetrics(78)
    vh = user32.GetSystemMetrics(79)
    rect = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    width = rect.right - rect.left
    height = rect.bottom - rect.top
    x, y = rect.left, rect.top
    if width >= vw:
        x = vx
    elif x < vx:
        x = vx
    elif x + width > vx + vw:
        x = vx + vw - width
    if height >= vh:
        y = vy
    elif y < vy:
        y = vy
    elif y + height > vy + vh:
        y = vy + vh - height
    if x != rect.left or y != rect.top:
        print("move window on screen", rect.left, rect.top, "->", x, y, "size", width, height)
        user32.SetWindowPos(hwnd, HWND_TOPMOST, x, y, 0, 0, 0x0001 | 0x0040)
        time.sleep(0.2)


def _cursor():
    point = wintypes.POINT()
    user32.GetCursorPos(ctypes.byref(point))
    return point.x, point.y


def _send_mouse(flags, dx=0, dy=0):
    inp = _INPUT()
    inp.type = 0
    inp.mi.dx = dx
    inp.mi.dy = dy
    inp.mi.dwFlags = flags
    return user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(_INPUT))


def place_cursor(x, y):
    """Move the cursor and check it actually arrived. A failed move still clicks the old spot."""
    user32.ClipCursor(None)
    user32.SetCursorPos(int(x), int(y))
    time.sleep(0.05)
    cx, cy = _cursor()
    if abs(cx - x) <= 8 and abs(cy - y) <= 8:
        return True
    vx = user32.GetSystemMetrics(76)
    vy = user32.GetSystemMetrics(77)
    vw = user32.GetSystemMetrics(78)
    vh = user32.GetSystemMetrics(79)
    ax = int((x - vx) * 65535 / max(1, vw - 1))
    ay = int((y - vy) * 65535 / max(1, vh - 1))
    _send_mouse(0x8001, ax, ay)
    time.sleep(0.05)
    cx, cy = _cursor()
    arrived = abs(cx - x) <= 8 and abs(cy - y) <= 8
    if not arrived:
        print("cursor missed", x, y, "still", cx, cy)
    return arrived


def click_norm(pos, hold=0.15):
    """Click a Poco normalized point on the CrealityScan window."""
    hwnd = creality_hwnd()
    if not hwnd:
        raise AssertionError("CrealityScan window not found")
    fit_window_on_screen(hwnd)
    raise_creality(hwnd)
    time.sleep(0.25)
    rect = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    width = rect.right - rect.left
    height = rect.bottom - rect.top
    x = int(rect.left + float(pos[0]) * width)
    y = int(rect.top + float(pos[1]) * height)
    print("screen click", x, y, "window", width, height, "hold", hold)
    place_cursor(x, y)
    # Simulated mouse events never reach this Unity window. A posted click
    # at the client point does, the same as a real press on the button.
    client = wintypes.POINT(x, y)
    user32.ScreenToClient(hwnd, ctypes.byref(client))
    packed = (client.y & 0xFFFF) << 16 | (client.x & 0xFFFF)
    print("client click", client.x, client.y)
    user32.PostMessageW(hwnd, 0x0201, 1, packed)
    time.sleep(hold)
    user32.PostMessageW(hwnd, 0x0202, 0, packed)
    user32.SetWindowPos(hwnd, HWND_NOTOPMOST, 0, 0, 0, 0, 0x0001 | 0x0002)


def window_point(pos):
    hwnd = creality_hwnd()
    if not hwnd:
        raise AssertionError("CrealityScan window not found")
    rect = wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    width = rect.right - rect.left
    height = rect.bottom - rect.top
    x = int(rect.left + float(pos[0]) * width)
    y = int(rect.top + float(pos[1]) * height)
    return hwnd, x, y


def move_norm(pos):
    """Move the cursor without clicking, so a toolbar hover card can close."""
    _hwnd, x, y = window_point(pos)
    user32.ClipCursor(None)
    user32.SetCursorPos(x, y)
    print("move cursor", x, y)


def move_hover_to_gaussian(poco):
    """Leave the tool button. Its hover card covers the preview button."""
    button = poco("GaussianBtn")
    if not button.exists():
        print("GaussianBtn missing, hover card stays")
        return
    icon = button.offspring("Icon")
    target = icon if icon.exists() else button
    print("move hover to GaussianBtn")
    move_norm(target.get_position())


def wait_label_change(read_label, previous, timeout=12):
    """Give a preview click time to flip the button before clicking it again."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        sleep(0.5)
        try:
            label = read_label()
        except Exception:
            return None
        if label != previous:
            return label
    return previous


def click_node(node, wait=1.0):
    pos = node.get_position()
    print("click", node.get_name(), "pos", pos, "text", repr(node_text(node)[:40]))
    click_norm(pos)
    sleep(wait)


def click_visible_label(node):
    """Click the visible center of an action button.

    BtnApply's pivot is the top-right, and the point Poco returns is the
    bottom-left corner. Preview clicks on that corner land beside the button.
    """
    pos = node.get_position()
    size = node.get_size()
    center = [float(pos[0]) + float(size[0]) / 2.0, float(pos[1]) - float(size[1]) / 2.0]
    # Cancel sits on the right of Apply. A point on that edge exits the page.
    center[0] -= float(size[0]) * 0.2
    print(
        "click", node.get_name(), "corner", pos, "size", size,
        "center", center, "text", repr(node_text(node)[:40]),
    )
    click_norm(center)
    sleep(1.0)


def click_tool_button(button):
    """Toolbar text rect is wider than the glyphs, so its center misses the button. Click the icon.

    Use the same short click as the preview button. Release on the icon, then
    leave. A long hold lets the cursor jump away before the button is released.
    """
    icon = button.offspring("Icon")
    node = icon if icon.exists() else button
    pos = node.get_position()
    print("click", node.get_name(), "pos", pos, "text", repr(node_text(node)[:40]))
    click_norm(pos)
    sleep(0.2)


def wait_until_soft(predicate, timeout):
    deadline = time.time() + timeout
    while time.time() < deadline:
        if predicate():
            return True
        sleep(0.5)
    return False


def dismiss_leave_dialog(poco):
    dialog = poco("ModalDialog")
    if not dialog.exists():
        return False
    print("leave dialog visible")
    for child in dialog.offspring():
        try:
            text = (child.get_text() or "").replace("\u200b", "").strip()
        except Exception:
            continue
        if text in ("确认", "Confirm", "CONFIRM"):
            print("confirm leave dialog", repr(text))
            child.click()
            sleep(1.0)
            return True
    return False


def wait_until(predicate, timeout, message):
    deadline = time.time() + timeout
    while time.time() < deadline:
        if predicate():
            return
        sleep(1.0)
    raise AssertionError(message)


def open_tool(poco, button_name, plane_name, timeout=120):
    button = poco(button_name)
    assert button.exists(), "%s missing — stay on the mesh tool page" % button_name
    if exists(poco, plane_name) and not busy(poco):
        print(plane_name, "already open")
        move_hover_to_gaussian(poco)
        dismiss_leave_dialog(poco)
        return
    opened = False
    for attempt in range(2):
        print("open", button_name, "attempt", attempt + 1)
        click_tool_button(button)
        # The page takes a few seconds to appear. Another press in that
        # window lands on the new page and cancels it.
        if wait_until_soft(lambda: exists(poco, plane_name), 8):
            move_hover_to_gaussian(poco)
        else:
            print(button_name, "first click did not switch, press again")
            click_tool_button(button)
            move_hover_to_gaussian(poco)
        dismiss_leave_dialog(poco)
        if wait_until_soft(lambda: exists(poco, plane_name), 8):
            opened = True
            break
        print(button_name, "did not open")
    if not opened:
        raise AssertionError("timeout waiting for %s" % plane_name)
    # CreateEditMesh / find-holes keep a progress dialog up. Do not click through it.
    wait_until(
        lambda: not busy(poco),
        timeout,
        "timeout waiting for %s to finish loading" % plane_name,
    )
    dismiss_leave_dialog(poco)


def wait_back_to_tools(poco, plane_name, button_name, timeout=60):
    wait_until(
        lambda: (not exists(poco, plane_name)) and exists(poco, button_name) and not busy(poco),
        timeout,
        "apply did not leave %s" % plane_name,
    )
    print("back on tool page after", plane_name)


def plane_confirm(poco, plane_name):
    """Simplify / smooth use BtnApply (label flips 预览 -> 应用). confirmBtn is not on these planes."""
    button = poco(plane_name).offspring("BtnApply")
    if button.exists():
        return button
    return poco("BtnApply")


def preview_then_apply(poco, plane_name, button_name, timeout=240):
    """Click Preview, wait until the button reads Apply and the dialog is gone, then Apply."""
    deadline = time.time() + timeout
    preview_clicks = 0
    apply_clicks = 0
    last_apply_click = 0.0

    while time.time() < deadline:
        if not exists(poco, plane_name):
            if preview_clicks == 0:
                raise AssertionError("%s closed before preview was clicked" % plane_name)
            wait_back_to_tools(poco, plane_name, button_name, timeout=30)
            return
        confirm = plane_confirm(poco, plane_name)
        if busy(poco) or not confirm.exists():
            sleep(1.0)
            continue

        label = node_text(confirm)
        print(plane_name, "BtnApply", repr(label))
        now = time.time()
        if is_preview(label) and preview_clicks < 3:
            click_visible_label(confirm)
            preview_clicks += 1
            changed = wait_label_change(lambda: node_text(plane_confirm(poco, plane_name)), label)
            if changed is None or not exists(poco, plane_name):
                raise AssertionError("%s closed on the preview click" % plane_name)
            continue
        if is_apply(label) and now - last_apply_click > 3.0:
            click_visible_label(confirm)
            apply_clicks += 1
            last_apply_click = now
            sleep(2.0)
            continue
        sleep(1.0)

    raise AssertionError("%s preview/apply did not finish (preview=%s apply=%s)" % (
        plane_name, preview_clicks, apply_clicks))


def run_plane_tool(poco, button_name, plane_name):
    assert exists(poco, button_name), "%s not visible" % button_name
    print("=== %s ===" % button_name)
    open_tool(poco, button_name, plane_name)
    preview_then_apply(poco, plane_name, button_name)
    print("%s PREVIEW_APPLY_OK" % button_name)


def run_fill_holes(poco, timeout=300):
    button_name = "FillHolesBtn"
    plane_name = "FillHolesPlane"
    assert exists(poco, button_name), "FillHolesBtn not visible"
    print("=== FillHolesBtn ===")
    open_tool(poco, button_name, plane_name, timeout=180)
    wait_until(
        lambda: exists(poco, "PointDistInput") and not busy(poco),
        180,
        "timeout waiting for fill-holes auto page (PointDistInput)",
    )

    deadline = time.time() + timeout
    preview_clicks = 0
    apply_clicks = 0
    last_apply_click = 0.0
    while time.time() < deadline:
        if not exists(poco, plane_name):
            if preview_clicks == 0:
                raise AssertionError("fill-holes closed before preview was clicked")
            wait_back_to_tools(poco, plane_name, button_name, timeout=30)
            print("FillHolesBtn PREVIEW_APPLY_OK")
            return
        if busy(poco):
            sleep(1.0)
            continue
        apply = poco("BtnApply")
        if not apply.exists():
            sleep(1.0)
            continue
        label = node_text(apply)
        print("BtnApply", repr(label))
        now = time.time()
        if is_preview(label) and preview_clicks < 3:
            click_visible_label(apply)
            preview_clicks += 1
            wait_label_change(lambda: node_text(poco("BtnApply")) if poco("BtnApply").exists() else "", label)
            continue
        if is_apply(label) and now - last_apply_click > 3.0:
            click_visible_label(apply)
            apply_clicks += 1
            last_apply_click = now
            sleep(2.0)
            continue
        sleep(1.0)

    raise AssertionError("fill-holes preview/apply did not finish (preview=%s apply=%s)" % (
        preview_clicks, apply_clicks))
