# -*- coding: utf-8 -*-
import json
import os
import time

from core.settings import ROOT


def write_report(results, settings):
    """Write reports/<timestamp>/summary.json and summary.txt. Return dir path."""
    stamp = time.strftime("%Y%m%d_%H%M%S")
    out_dir = os.path.join(ROOT, "reports", stamp)
    os.makedirs(out_dir, exist_ok=True)

    passed = sum(1 for r in results if r.get("status") == "成功")
    failed = sum(1 for r in results if r.get("status") == "失败")
    payload = {
        "time": stamp,
        "settings": {
            "device_uri": settings.get("device_uri"),
            "log_dir": settings.get("log_dir"),
            "poco": "%s:%s" % (settings.get("poco_host"), settings.get("poco_port")),
        },
        "summary": {"total": len(results), "pass": passed, "fail": failed},
        "cases": results,
    }
    json_path = os.path.join(out_dir, "summary.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    lines = [
        "Autotest Report %s" % stamp,
        "total=%s pass=%s fail=%s" % (len(results), passed, failed),
        "-" * 60,
    ]
    for r in results:
        lines.append(
            "[%s] %s  %.1fs  %s"
            % (r.get("status"), r.get("name"), r.get("elapsed", 0), r.get("summary", ""))
        )
    txt_path = os.path.join(out_dir, "summary.txt")
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    return out_dir
