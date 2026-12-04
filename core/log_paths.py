# -*- coding: utf-8 -*-
"""Locate CrealityScan session log folders and log files."""
import glob
import os

CANDIDATE_LOG_ROOTS = [
    os.path.join(os.path.expanduser("~"), "AppData", "Local", "Creality", "CrealityScan", "Logs"),
    os.path.join(os.path.expanduser("~"), "AppData", "Local", "Creality", "CrealityScan 4", "Logs"),
    os.path.join(os.path.expanduser("~"), "Documents", "CrealityScan 4", "Logs"),
]


def find_latest_log_dir(roots=None):
    """Return newest session dir that contains app.log, or ''."""
    latest = None
    latest_mtime = -1.0
    for root in roots or CANDIDATE_LOG_ROOTS:
        if not os.path.isdir(root):
            continue
        try:
            for name in os.listdir(root):
                path = os.path.join(root, name)
                if not os.path.isdir(path):
                    continue
                app = os.path.join(path, "app.log")
                if not os.path.isfile(app):
                    continue
                mtime = os.path.getmtime(path)
                if mtime > latest_mtime:
                    latest_mtime = mtime
                    latest = path
        except OSError:
            continue
    return latest or ""


def resolve_log_files(log_dir, app_name="app.log", scan_name="scan_log"):
    """
    Return list of absolute paths to judge.
    scan_name may be exact file, or prefix (scan_log -> scan_log*.txt).
    """
    paths = []
    if not log_dir or not os.path.isdir(log_dir):
        return paths

    app_path = os.path.join(log_dir, app_name)
    if os.path.isfile(app_path):
        paths.append(app_path)

    exact = os.path.join(log_dir, scan_name)
    if os.path.isfile(exact):
        paths.append(exact)
    else:
        # dated files: scan_log_20261112-145111.txt
        matches = sorted(glob.glob(os.path.join(log_dir, scan_name + "*")))
        matches += sorted(glob.glob(os.path.join(log_dir, scan_name + "*.txt")))
        # unique preserve order
        seen = set(paths)
        for m in matches:
            if os.path.isfile(m) and m not in seen:
                paths.append(m)
                seen.add(m)
    return paths
