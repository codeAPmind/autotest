# -*- encoding=utf8 -*-
"""Fill-holes Auto flow: slider, exclude click, rect select, Undo, Preview, Revert.

Prerequisites:
  1. Creality Scan Dev 包 (USE_POCO_SDK / PocoManager :5001) 已运行
  2. Already on Fill Holes -> Auto (PointDistInput visible)

Run:
  device: Windows:///?title_re=CrealityScan.*
  script: Tools/Airtest/fill_holes_auto_flow.air
"""
from airtest.core.api import *
from poco.drivers.unity3d import UnityPoco
import re
import time

auto_setup(__file__)

POCO_ADDR = ("127.0.0.1", 5001)
DEVICE_URI = "Windows:///?title_re=CrealityScan.*"
VIEW_CX, VIEW_CY = 0.55, 0.48


def exists(poco, name):
    return poco(name).exists()


def get_hole_text(poco):
    root = poco("PointDistInput")
    assert root.exists(), "PointDistInput missing — open Fill Holes Auto first"
    for c in root.offspring("Text"):
        t = c.get_text()
        if t is None:
            continue
        t = t.replace("\u200b", "").strip()
        if re.search(r"\d", t):
            return t
    raise AssertionError("no numeric Text under PointDistInput")


def parse_num(s):
    m = re.search(r"[-+]?\d*\.?\d+", s or "")
    assert m, "no number in %r" % (s,)
    return float(m.group(0))


def click_name(poco, name, wait=1.5):
    n = poco(name)
    assert n.exists(), "%s missing" % name
    print("click", name, "pos", n.get_position())
    n.click()
    sleep(wait)


def btn_label(poco, name):
    if not exists(poco, name):
        return None
    for c in poco(name).offspring():
        try:
            t = c.get_text()
            if t:
                return t.replace("\u200b", "").strip()
        except Exception:
            pass
    return None


def click_reset(poco):
    for cand in ("BtnReset", "fillHoleReset", "Reset", "btnReset"):
        if exists(poco, cand):
            click_name(poco, cand)
            return True
    return False


def switch_to_auto(poco):
    """Same style as fill_holes_default_restore (Dev package)."""
    if exists(poco, "PointDistInput"):
        return
    click_name(poco, "autoFill")
    sleep(1.5)
    if not exists(poco, "PointDistInput"):
        labs = list(poco("autoFill").offspring("Label"))
        if labs:
            labs[0].click()
            sleep(1.5)
    for dn in ("BtnConfirm", "BtnOK", "Confirm", "OK", "BtnYes"):
        if exists(poco, dn):
            click_name(poco, dn)
    assert exists(poco, "PointDistInput"), (
        "need Auto page (PointDistInput). Dev package: click 自动 then re-run. "
        "Editor Toggle often fails — use run_fill_holes_editor_* or Dev build."
    )


def main():
    poco = UnityPoco(POCO_ADDR, device=device())
    assert exists(poco, "FillHolesPlane"), "not on Fill Holes"
    print("start PointDistInput", exists(poco, "PointDistInput"),
          "manualfillPanel", exists(poco, "manualfillPanel"))
    switch_to_auto(poco)

    print("=== 1) adjust slider ===")
    before = parse_num(get_hole_text(poco))
    sl = poco("PointDistSlider")
    assert sl.exists(), "PointDistSlider missing"
    sl.swipe([-0.28, 0])
    sleep(1.0)
    after = parse_num(get_hole_text(poco))
    print("slider", before, "->", after)
    if abs(after - before) < 0.01:
        sl.swipe([0.28, 0])
        sleep(1.0)
        after = parse_num(get_hole_text(poco))
        print("slider retry", after)
    assert abs(after - before) > 0.01, "slider did not change"

    print("=== 2) exclude holes (viewport click) ===")
    for i in range(3):
        ox = (i - 1) * 0.04
        pos = [VIEW_CX + ox, VIEW_CY + ox * 0.5]
        print("exclude click", i, pos)
        poco.click(pos)
        sleep(0.5)

    print("=== 3) rect select ===")
    assert exists(poco, "RectTog"), "RectTog missing"
    click_name(poco, "RectTog", wait=0.6)
    size = 0.14
    x0, y0 = VIEW_CX - size * 0.5, VIEW_CY - size * 0.5
    x1, y1 = VIEW_CX + size * 0.5, VIEW_CY + size * 0.5
    print("rect", (x0, y0), "->", (x1, y1))
    poco.swipe([x0, y0], [x1, y1], duration=0.6)
    sleep(1.0)

    print("=== 4) revert selection (Undo) ===")
    if exists(poco, "UndoBtn"):
        click_name(poco, "UndoBtn", wait=1.2)
    else:
        print("WARN UndoBtn missing, skip")

    print("=== 5) preview ===")
    assert exists(poco, "BtnApply"), "BtnApply missing"
    print("BtnApply label before", repr(btn_label(poco, "BtnApply")))
    click_name(poco, "BtnApply", wait=1.0)
    # wait until label becomes Apply / 应用, or timeout
    deadline = time.time() + 180
    while time.time() < deadline:
        label = (btn_label(poco, "BtnApply") or "").lower()
        print("BtnApply label", repr(label))
        if "apply" in label or "\u5e94\u7528" in label:
            break
        sleep(1.0)
    print("BtnApply label after wait", repr(btn_label(poco, "BtnApply")))

    print("=== 6) revert preview (BtnReset) ===")
    assert click_reset(poco), "BtnReset missing"
    sleep(1.0)
    assert exists(poco, "PointDistInput"), "left Auto page after revert"
    print("hole after revert", get_hole_text(poco))
    print("AUTO_FLOW_OK")


if __name__ == "__main__":
    main()
