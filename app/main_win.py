# -*- coding: utf-8 -*-
"""Autotest console — tkinter UI (restReminder style)."""
import os
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox

# allow `python app/main_win.py` and `python run_console.py`
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from core.cases import list_cases
from core.connector import initialize
from core.log_paths import find_latest_log_dir
from core.report import write_report
from core.runner import (
    STATUS_FAIL,
    STATUS_PASS,
    STATUS_PENDING,
    STATUS_RUNNING,
    run_one_case,
)
from core.settings import load_settings, save_settings

STATUS_COLORS = {
    STATUS_PENDING: "#666666",
    STATUS_RUNNING: "#1565c0",
    STATUS_PASS: "#2e7d32",
    STATUS_FAIL: "#c62828",
}


class AutotestWin(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Creality Scan Autotest")
        self.geometry("1040x560")
        self.settings = load_settings()
        self.connected = False
        self.running = False
        self.stop_flag = False
        self.case_rows = {}  # id -> widgets
        self.results = []
        self._build_ui()
        self._load_cases()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_ui(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        # --- init / settings ---
        frm = tk.LabelFrame(self, text="初始化（连接 Dev 包）", padx=8, pady=6)
        frm.grid(row=0, column=0, sticky="nsew", padx=8, pady=6)
        for c in range(4):
            frm.columnconfigure(c, weight=1 if c in (1, 3) else 0)

        self.var_airtest = tk.StringVar(value=self.settings.get("airtest_ide", ""))
        self.var_device = tk.StringVar(value=self.settings.get("device_uri", ""))
        self.var_poco = tk.StringVar(
            value="%s:%s"
            % (self.settings.get("poco_host", "127.0.0.1"), self.settings.get("poco_port", 5001))
        )
        self.var_log_dir = tk.StringVar(value=self.settings.get("log_dir", ""))

        tk.Label(frm, text="AirtestIDE").grid(row=0, column=0, sticky="w")
        tk.Entry(frm, textvariable=self.var_airtest).grid(
            row=0, column=1, columnspan=2, sticky="ew", padx=4
        )
        tk.Button(frm, text="浏览", command=self._browse_airtest, width=8).grid(
            row=0, column=3, sticky="e"
        )

        tk.Label(frm, text="Device").grid(row=1, column=0, sticky="w")
        tk.Entry(frm, textvariable=self.var_device).grid(
            row=1, column=1, columnspan=3, sticky="ew", padx=4, pady=2
        )

        tk.Label(frm, text="Poco").grid(row=2, column=0, sticky="w")
        tk.Entry(frm, textvariable=self.var_poco, width=18).grid(
            row=2, column=1, sticky="w", padx=4
        )
        tk.Label(frm, text="日志目录").grid(row=2, column=2, sticky="e")
        tk.Entry(frm, textvariable=self.var_log_dir).grid(
            row=2, column=3, sticky="ew", padx=4
        )

        btn_row = tk.Frame(frm)
        btn_row.grid(row=3, column=0, columnspan=4, sticky="ew", pady=(6, 0))
        tk.Button(btn_row, text="浏览日志目录", command=self._browse_log_dir).pack(
            side="left", padx=(0, 6)
        )
        tk.Button(btn_row, text="自动填充日志", command=self._autofill_log_dir).pack(
            side="left", padx=(0, 6)
        )
        tk.Button(btn_row, text="保存设置", command=self._save_settings).pack(
            side="left", padx=(0, 6)
        )
        self.btn_connect = tk.Button(
            btn_row, text="连接 / 初始化", command=self._do_connect, width=14
        )
        self.btn_connect.pack(side="left", padx=(0, 6))
        self.lbl_conn = tk.Label(btn_row, text="未连接", fg="#666666")
        self.lbl_conn.pack(side="left", padx=8)

        # --- actions ---
        act = tk.Frame(self)
        act.grid(row=1, column=0, sticky="ew", padx=8)
        self.btn_run = tk.Button(
            act, text="全部执行", command=self._run_all, state="disabled", width=12
        )
        self.btn_run.pack(side="left")
        self.btn_run_selected = tk.Button(
            act, text="执行选中", command=self._run_selected, state="disabled", width=12
        )
        self.btn_run_selected.pack(side="left", padx=(6, 0))
        self.btn_stop = tk.Button(
            act, text="停止", command=self._stop, state="disabled", width=8
        )
        self.btn_stop.pack(side="left", padx=6)
        self.lbl_summary = tk.Label(act, text="总计 0 | 成功 0 | 失败 0")
        self.lbl_summary.pack(side="left", padx=12)
        tk.Button(act, text="打开报告目录", command=self._open_reports).pack(side="right")

        # --- case table ---
        table = tk.LabelFrame(self, text="用例", padx=4, pady=4)
        table.grid(row=2, column=0, sticky="nsew", padx=8, pady=6)
        table.columnconfigure(0, weight=1)
        table.rowconfigure(1, weight=1)

        header = tk.Frame(table)
        header.grid(row=0, column=0, sticky="ew")
        for i, (text, w) in enumerate(
            [("选择", 6), ("用例", 28), ("状态", 10), ("耗时", 8), ("摘要", 42), ("", 8)]
        ):
            tk.Label(header, text=text, width=w, anchor="w", font=("", 9, "bold")).grid(
                row=0, column=i, sticky="w", padx=2
            )

        self.case_frame = tk.Frame(table)
        self.case_frame.grid(row=1, column=0, sticky="nsew")
        self.case_frame.columnconfigure(4, weight=1)

        # --- log line ---
        self.var_log = tk.StringVar(value="")
        tk.Label(self, textvariable=self.var_log, anchor="w", fg="#444").grid(
            row=3, column=0, sticky="ew", padx=10, pady=(0, 6)
        )

    def _load_cases(self):
        for child in self.case_frame.winfo_children():
            child.destroy()
        self.case_rows.clear()
        for i, case in enumerate(list_cases()):
            picked = tk.BooleanVar(value=case["id"] == "mesh_simplify_preview_apply")
            tk.Checkbutton(self.case_frame, variable=picked).grid(
                row=i, column=0, sticky="w", padx=8
            )
            name_l = tk.Label(self.case_frame, text=case["name"], width=28, anchor="w")
            name_l.grid(row=i, column=1, sticky="w", padx=2, pady=2)
            st_l = tk.Label(
                self.case_frame,
                text=STATUS_PENDING,
                width=10,
                anchor="w",
                fg=STATUS_COLORS[STATUS_PENDING],
            )
            st_l.grid(row=i, column=2, sticky="w", padx=2)
            time_l = tk.Label(self.case_frame, text="-", width=8, anchor="w")
            time_l.grid(row=i, column=3, sticky="w", padx=2)
            sum_l = tk.Label(self.case_frame, text="", anchor="w")
            sum_l.grid(row=i, column=4, sticky="ew", padx=2)
            run_btn = tk.Button(
                self.case_frame,
                text="执行",
                width=8,
                state="disabled",
                command=lambda cid=case["id"]: self._run_one(cid),
            )
            run_btn.grid(row=i, column=5, sticky="w", padx=2)
            self.case_rows[case["id"]] = {
                "case": case,
                "picked": picked,
                "status": st_l,
                "time": time_l,
                "summary": sum_l,
                "run": run_btn,
            }

    def _collect_settings(self):
        host, _, port = self.var_poco.get().strip().partition(":")
        self.settings["airtest_ide"] = self.var_airtest.get().strip()
        self.settings["device_uri"] = self.var_device.get().strip()
        self.settings["poco_host"] = host.strip() or "127.0.0.1"
        try:
            self.settings["poco_port"] = int(port.strip() or "5001")
        except ValueError:
            self.settings["poco_port"] = 5001
        self.settings["log_dir"] = self.var_log_dir.get().strip()
        return self.settings

    def _browse_airtest(self):
        path = filedialog.askopenfilename(
            title="选择 AirtestIDE.exe",
            filetypes=[("Executable", "*.exe"), ("All", "*.*")],
        )
        if path:
            self.var_airtest.set(path)

    def _browse_log_dir(self):
        path = filedialog.askdirectory(title="选择日志目录（含 app.log / scan_log*）")
        if path:
            self.var_log_dir.set(path)

    def _autofill_log_dir(self):
        path = find_latest_log_dir()
        if not path:
            messagebox.showwarning("未找到", "未在常见路径发现含 app.log 的会话目录")
            return
        self.var_log_dir.set(path)
        self.var_log.set("已填充日志目录: %s" % path)

    def _save_settings(self):
        save_settings(self._collect_settings())
        self.var_log.set("设置已保存 config/user.json")

    def _do_connect(self):
        s = self._collect_settings()
        ok, msgs = initialize(s)
        self.connected = ok
        text = "\n".join(msgs)
        self.lbl_conn.config(
            text=("已连接" if ok else "连接失败"),
            fg=("#2e7d32" if ok else "#c62828"),
        )
        self.var_log.set(" | ".join(msgs))
        self._set_run_enabled(ok)
        if ok:
            save_settings(s)
        else:
            messagebox.showwarning("初始化失败", text)

    def _set_row(self, case_id, status, elapsed=None, summary=None):
        row = self.case_rows.get(case_id)
        if not row:
            return
        row["status"].config(text=status, fg=STATUS_COLORS.get(status, "#000"))
        if elapsed is not None:
            row["time"].config(text="%.1fs" % elapsed)
        if summary is not None:
            row["summary"].config(text=summary[:120])

    def _update_summary(self):
        total = len(self.results)
        passed = sum(1 for r in self.results if r["status"] == STATUS_PASS)
        failed = sum(1 for r in self.results if r["status"] == STATUS_FAIL)
        self.lbl_summary.config(
            text="总计 %s | 成功 %s | 失败 %s" % (total, passed, failed)
        )

    def _set_run_enabled(self, enabled):
        state = "normal" if enabled and not self.running else "disabled"
        self.btn_run.config(state=state)
        self.btn_run_selected.config(state=state)
        for row in self.case_rows.values():
            row["run"].config(state=state)

    def _selected_cases(self):
        return [row["case"] for row in self.case_rows.values() if row["picked"].get()]

    def _run_all(self):
        self._start([row["case"] for row in self.case_rows.values()])

    def _run_selected(self):
        cases = self._selected_cases()
        if not cases:
            messagebox.showinfo("未选择", "请先勾要执行的用例")
            return
        self._start(cases)

    def _run_one(self, case_id):
        row = self.case_rows.get(case_id)
        if row:
            self._start([row["case"]])

    def _start(self, cases):
        if self.running or not self.connected or not cases:
            return
        self.running = True
        self.stop_flag = False
        self.results = []
        self._set_run_enabled(False)
        self.btn_stop.config(state="normal")
        self.btn_connect.config(state="disabled")
        for case in cases:
            row = self.case_rows[case["id"]]
            self._set_row(case["id"], STATUS_PENDING, elapsed=0, summary="")
            row["time"].config(text="-")
        self._update_summary()
        threading.Thread(target=self._worker, args=(cases,), daemon=True).start()

    def _stop(self):
        self.stop_flag = True
        self.var_log.set("正在停止（当前用例结束后生效）…")

    def _worker(self, cases):
        settings = self._collect_settings()
        for case in cases:
            if self.stop_flag:
                break
            self.after(0, lambda c=case: self._set_row(c["id"], STATUS_RUNNING, summary="…"))
            self.after(0, lambda n=case["name"]: self.var_log.set("执行中: %s" % n))
            result = run_one_case(case, settings)
            self.results.append(result)
            self.after(
                0,
                lambda r=result: self._set_row(
                    r["id"], r["status"], r["elapsed"], r["summary"]
                ),
            )
            self.after(0, self._update_summary)

        report_dir = ""
        if self.results:
            try:
                report_dir = write_report(self.results, settings)
            except OSError as e:
                report_dir = "报告写入失败: %s" % e

        def _done():
            self.running = False
            self.btn_stop.config(state="disabled")
            self.btn_connect.config(state="normal")
            self._set_run_enabled(self.connected)
            if report_dir and os.path.isdir(report_dir):
                self.var_log.set("完成。报告: %s" % report_dir)
            else:
                self.var_log.set("已停止/完成。%s" % report_dir)

        self.after(0, _done)

    def _open_reports(self):
        path = os.path.join(ROOT, "reports")
        os.makedirs(path, exist_ok=True)
        try:
            os.startfile(path)
        except OSError as e:
            messagebox.showerror("打开失败", str(e))

    def _on_close(self):
        if self.running:
            if not messagebox.askokcancel("退出", "用例仍在执行，确定退出？"):
                return
            self.stop_flag = True
        try:
            save_settings(self._collect_settings())
        except OSError:
            pass
        self.destroy()


def main():
    app = AutotestWin()
    app.mainloop()


if __name__ == "__main__":
    main()
