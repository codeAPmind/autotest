# -*- coding: utf-8 -*-
"""Dev package Poco connectivity check (TCP to Poco RPC port)."""
import os
import socket
import subprocess

from core.log_paths import find_latest_log_dir, resolve_log_files


def check_poco(host="127.0.0.1", port=5001, timeout=2.0):
    """Return (ok: bool, message: str)."""
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True, "Poco RPC 可达 %s:%s" % (host, port)
    except OSError as e:
        return False, (
            "无法连接 Poco %s:%s — %s。"
            "当前进程若已开但无 5001，多半是打包未带 USE_POCO_SDK（PocoSDK 不会编译进包）。"
            % (host, port, e)
        )


def check_airtest_ide(path):
    if not path or not os.path.isfile(path):
        return False, "AirtestIDE 不存在: %s" % path
    return True, "AirtestIDE OK"


def check_creality_process():
    """Best-effort: CrealityScan.exe running?"""
    try:
        out = subprocess.check_output(
            ["tasklist", "/FI", "IMAGENAME eq CrealityScan.exe", "/FO", "CSV", "/NH"],
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if "CrealityScan.exe" in out:
            return True, "已检测到 CrealityScan.exe 进程"
        return False, "未检测到 CrealityScan.exe（请先启动 Dev 包）"
    except (OSError, subprocess.CalledProcessError) as e:
        return False, "无法检测进程: %s" % e


def check_log_dir(log_dir, app_name="app.log", scan_name="scan_log"):
    if not log_dir:
        latest = find_latest_log_dir()
        if latest:
            return False, "请填写日志目录（可用「自动填充」→ %s）" % latest
        return False, "请填写日志目录（含 app.log / scan_log*）"
    if not os.path.isdir(log_dir):
        return False, "日志目录不存在: %s" % log_dir
    files = resolve_log_files(log_dir, app_name, scan_name)
    if not files:
        return False, "目录内未找到 %s / %s*" % (app_name, scan_name)
    names = ", ".join(os.path.basename(p) for p in files)
    return True, "日志目录 OK（%s）" % names


def initialize(settings):
    """Run init checks. Return (ok, messages_list)."""
    msgs = []
    ok_ide, m = check_airtest_ide(settings.get("airtest_ide", ""))
    msgs.append(m)
    ok_proc, m = check_creality_process()
    msgs.append(m)
    ok_poco, m = check_poco(
        settings.get("poco_host", "127.0.0.1"),
        settings.get("poco_port", 5001),
    )
    msgs.append(m)
    ok_log, m = check_log_dir(
        settings.get("log_dir", ""),
        settings.get("app_log_name", "app.log"),
        settings.get("scan_log_name", "scan_log"),
    )
    msgs.append(m)
    # process presence is advisory; required: ide + poco + log
    ok = ok_ide and ok_poco and ok_log
    if ok_proc and not ok_poco:
        msgs.append(
            "提示: 程序在跑但 Poco 未开 — 用 AlphaTest/Dev 配置重打，"
            "Standalone 需包含宏 USE_POCO_SDK"
        )
    return ok, msgs
