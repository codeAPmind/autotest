# -*- coding: utf-8 -*-
"""Fixed case registry. Paths relative to project Airtest/ folder."""
import os

from core.settings import ROOT

AIRTEST_DIR = os.path.join(ROOT, "Airtest")


CASES = [
    {
        "id": "mesh_simplify_preview_apply",
        "name": "简化-预览并应用",
        "script": os.path.join(AIRTEST_DIR, "mesh_simplify_preview_apply.air"),
    },
    {
        "id": "mesh_smooth_preview_apply",
        "name": "平滑-预览并应用",
        "script": os.path.join(AIRTEST_DIR, "mesh_smooth_preview_apply.air"),
    },
    {
        "id": "fill_holes_preview_apply",
        "name": "补洞-预览并应用",
        "script": os.path.join(AIRTEST_DIR, "fill_holes_preview_apply.air"),
    },
    {
        "id": "fill_holes_auto_flow",
        "name": "补洞-自动流程",
        "script": os.path.join(AIRTEST_DIR, "fill_holes_auto_flow.air"),
    },
    {
        "id": "fill_holes_manual_flow",
        "name": "补洞-手动流程",
        "script": os.path.join(AIRTEST_DIR, "fill_holes_manual_flow.air"),
    },
]


def list_cases():
    return [dict(c) for c in CASES]
