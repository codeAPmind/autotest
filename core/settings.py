# -*- coding: utf-8 -*-
import json
import os
from copy import deepcopy

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DEFAULT_PATH = os.path.join(ROOT, "config", "default.json")
USER_PATH = os.path.join(ROOT, "config", "user.json")

DEFAULTS = {
    "airtest_ide": r"D:\Downloads\AirtestIDE-win-1.2.17\AirtestIDE\AirtestIDE.exe",
    "device_uri": "Windows:///?title_re=CrealityScan.*",
    "poco_host": "127.0.0.1",
    "poco_port": 5001,
    "log_dir": "",
    "app_log_name": "app.log",
    "scan_log_name": "scan_log",
    "error_keyword": "error",
    "case_timeout_sec": 600,
}


def _load_json(path):
    if not os.path.isfile(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_settings():
    data = deepcopy(DEFAULTS)
    data.update(_load_json(DEFAULT_PATH))
    data.update(_load_json(USER_PATH))
    return data


def save_settings(data):
    os.makedirs(os.path.dirname(USER_PATH), exist_ok=True)
    with open(USER_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
