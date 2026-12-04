# -*- encoding=utf8 -*-
"""Fill-holes Manual flow: Manual tab, click hole, Revert, Apply.

Prerequisites:
  1. Creality Scan Dev 包 (USE_POCO_SDK / PocoManager :5001) 已运行
  2. Already on Fill Holes -> Auto (PointDistInput visible); script switches to Manual

Run:
  device: Windows:///?title_re=CrealityScan.*
  script: Tools/Airtest/fill_holes_manual_flow.air

Set FILL_HOLES_DO_APPLY=0 to skip final Apply (stay in fill-holes). Default applies.
"""
from airtest.core.api import *
from poco.drivers.unity3d import UnityPoco
import os

auto_setup(__file__)

POCO_ADDR = ("127.0.0.1", 5001)
DEVICE_URI = "Windows:///?title_re=CrealityScan.*"
VIEW_CX, VIEW_CY = 0.55, 0.48


def exists(poco, name):
    return poco(name).exists()


def click_name(poco, name, wait=1.5):
    n = poco(name)
    assert n.exists(), "%s missing" % name
    print("click", name, "pos", n.get_position())
    n.click()
    sleep(wait)


def switch_to_manual(poco):
    click_name(poco, "manualFill")
    if exists(poco, "PointDistInput"):
        labs = list(poco("manualFill").offspring("Label"))
        if labs:
            labs[0].click()
            sleep(1.5)
    for dn in ("BtnConfirm", "BtnOK", "Confirm", "OK", "BtnYes"):
        if exists(poco, dn):
            click_name(poco, dn)
    assert exists(poco, "manualfillPanel") or not exists(poco, "PointDistInput"), (
        "switch to manual failed — click 手动 then retry"
    )


def click_reset(poco):
    for cand in ("BtnReset", "fillHoleReset", "Reset", "btnReset"):
        if exists(poco, cand):
            click_name(poco, cand)
            return True
    return False


def click_hole_candidates(poco, times=6):
    offsets = [
        (0.0, 0.0),
        (-0.05, 0.02),
        (0.05, -0.02),
        (-0.08, -0.04),
        (0.08, 0.04),
        (0.0, -0.08),
        (0.03, 0.06),
    ]
    for i in range(min(times, len(offsets))):
        ox, oy = offsets[i]
        pos = [VIEW_CX + ox, VIEW_CY + oy]
        print("hole click", i, pos)
        poco.click(pos)
        sleep(0.8)


def do_apply_enabled():
    v = os.environ.get("FILL_HOLES_DO_APPLY", "1").strip().lower()
    return v not in ("0", "false", "no", "n")


def main():
    poco = UnityPoco(POCO_ADDR, device=device())
    assert exists(poco, "FillHolesPlane"), "not on Fill Holes"

    print("=== 1) switch to Manual ===")
    # allow start from Auto (like default_restore) or already Manual
    if exists(poco, "PointDistInput"):
        switch_to_manual(poco)
    assert exists(poco, "manualfillPanel") or not exists(poco, "PointDistInput"), (
        "need Manual page"
    )
    if exists(poco, "neibuTog"):
        click_name(poco, "neibuTog", wait=0.5)

    print("=== 2) click hole to fill ===")
    click_hole_candidates(poco, times=6)
    sleep(2.0)

    print("=== 3) revert (BtnReset) ===")
    assert click_reset(poco), "BtnReset missing"
    sleep(1.5)

    if do_apply_enabled():
        print("=== 4) click hole again then Apply ===")
        click_hole_candidates(poco, times=5)
        sleep(2.0)
        assert exists(poco, "BtnApply"), "BtnApply missing"
        click_name(poco, "BtnApply", wait=3.0)
        print("MANUAL_APPLY_CLICKED")
        sleep(2.0)
        print("FillHolesPlane still?", exists(poco, "FillHolesPlane"))
    else:
        print("skip Apply (FILL_HOLES_DO_APPLY=0)")

    print("MANUAL_FLOW_OK")


if __name__ == "__main__":
    main()
