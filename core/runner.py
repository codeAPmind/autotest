# -*- coding: utf-8 -*-
"""Run Airtest .air cases via AirtestIDE subprocess."""
import os
import subprocess
import time

from core.log_judge import judge_logs, snapshot_offsets


STATUS_PENDING = "待执行"
STATUS_RUNNING = "执行中"
STATUS_PASS = "成功"
STATUS_FAIL = "失败"


def run_airtest_script(airtest_ide, script_path, device_uri, timeout_sec=600):
    """
    Return (exit_code, stdout_tail, elapsed_sec, error_msg).
    """
    if not os.path.isfile(airtest_ide):
        return 1, "", 0.0, "AirtestIDE not found: %s" % airtest_ide
    if not os.path.isdir(script_path):
        return 1, "", 0.0, "script missing: %s" % script_path

    cmd = [airtest_ide, "runner", script_path, "--device", device_uri]
    t0 = time.time()
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            timeout=timeout_sec,
            cwd=os.path.dirname(script_path) or None,
        )
        elapsed = time.time() - t0
        out = (proc.stdout or b"") + b"\n" + (proc.stderr or b"")
        text = out.decode("utf-8", errors="replace")
        tail = text[-4000:] if len(text) > 4000 else text
        return proc.returncode, tail, elapsed, ""
    except subprocess.TimeoutExpired:
        return 1, "", time.time() - t0, "timeout after %ss" % timeout_sec
    except OSError as e:
        return 1, "", time.time() - t0, str(e)


def run_one_case(case, settings):
    """
    Execute one case: log watermark -> subprocess -> log judge.
    Return result dict.
    """
    log_dir = settings.get("log_dir", "")
    offsets = snapshot_offsets(
        log_dir,
        settings.get("app_log_name", "app.log"),
        settings.get("scan_log_name", "scan_log"),
    )
    keyword = settings.get("error_keyword", "error") or "error"

    code, tail, elapsed, err = run_airtest_script(
        settings.get("airtest_ide", ""),
        case["script"],
        settings.get("device_uri", "Windows:///?title_re=CrealityScan.*"),
        int(settings.get("case_timeout_sec", 600) or 600),
    )

    log_result = judge_logs(offsets, keyword)

    if err:
        status = STATUS_FAIL
        summary = err
    elif code != 0:
        status = STATUS_FAIL
        summary = "Airtest exit=%s" % code
        if tail.strip():
            summary += " | " + tail.strip().splitlines()[-1][:200]
    elif not log_result["ok"]:
        status = STATUS_FAIL
        summary = "日志含 %s: %s" % (keyword, log_result["summary"][:300])
    else:
        status = STATUS_PASS
        summary = "OK"

    return {
        "id": case["id"],
        "name": case["name"],
        "status": status,
        "elapsed": round(elapsed, 1),
        "summary": summary,
        "exit_code": code,
        "log_hits": log_result["hits"],
    }
