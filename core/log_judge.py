# -*- coding: utf-8 -*-
"""Mark fail when new log content contains the error keyword."""
import os
import re

from core.log_paths import resolve_log_files


def file_size(path):
    try:
        return os.path.getsize(path)
    except OSError:
        return 0


def snapshot_offsets(log_dir, app_name="app.log", scan_name="scan_log"):
    """{path: offset} for each resolved log file."""
    out = {}
    for path in resolve_log_files(log_dir, app_name, scan_name):
        out[path] = file_size(path)
    return out


def read_since(path, offset):
    if not path or not os.path.isfile(path):
        return ""
    try:
        size = os.path.getsize(path)
        if size <= offset:
            return ""
        with open(path, "rb") as f:
            f.seek(offset)
            data = f.read()
        for enc in ("utf-8", "gbk", "latin-1"):
            try:
                return data.decode(enc)
            except UnicodeDecodeError:
                continue
        return data.decode("utf-8", errors="replace")
    except OSError:
        return ""


def find_error(text, keyword="error"):
    """Return (hit: bool, snippet: str). Case-insensitive keyword search."""
    if not text or not keyword:
        return False, ""
    pat = re.compile(re.escape(keyword), re.IGNORECASE)
    m = pat.search(text)
    if not m:
        return False, ""
    start = max(0, m.start() - 80)
    end = min(len(text), m.end() + 160)
    snippet = text[start:end].replace("\r", " ").replace("\n", " | ")
    return True, snippet.strip()


def judge_logs(offsets, keyword="error"):
    """
    offsets: {path: offset}
    Return dict: ok, hits[{file, snippet}], summary.
    """
    hits = []
    for path, offset in offsets.items():
        chunk = read_since(path, offset)
        hit, snippet = find_error(chunk, keyword)
        if hit:
            hits.append({"file": os.path.basename(path), "snippet": snippet})
    return {
        "ok": len(hits) == 0,
        "hits": hits,
        "summary": "; ".join("%s: %s" % (h["file"], h["snippet"][:120]) for h in hits),
    }
