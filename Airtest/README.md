# Airtest / Poco cases (Creality Scan PC)

GUI 控制台（连接 Dev 包 / 子进程跑用例 / 日志含 error 判失败）：

```bat
..\run_console.bat
```

## Mesh tools (process page)

Stay on the page where **网格简化 / 平滑 / 补洞** can be clicked. Run these three in order. Each one enters the tool, clicks Preview, waits until the progress dialog closes and the button reads Apply, then clicks Apply. Apply leaves the plane and returns to that page, so the next case can start.

| Order | Case | Script |
|-------|------|--------|
| 1 | 简化-预览并应用 | `mesh_simplify_preview_apply.air` |
| 2 | 平滑-预览并应用 | `mesh_smooth_preview_apply.air` |
| 3 | 补洞-预览并应用 | `fill_holes_preview_apply.air` |

Shared steps live in `mesh_tool_common.py`. The older fill-holes cases below still expect to **already be inside** Fill Holes → Auto.

## Prerequisites

- **Dev 包**（带 `USE_POCO_SDK`，Poco `127.0.0.1:5001`）——比 Unity Editor 稳
- Device：`Windows:///?title_re=CrealityScan.*`
- 跑前进入 **补洞 → 自动**（`PointDistInput` 可见）

> 不要用系统 Python 直接跑 `.py`（没有 `poco`）。用 AirtestIDE / bat / 控制台 / MCP。

## Cases

| Case | Path / bat | Covers |
|------|------------|--------|
| 默认洞周长恢复 | `fill_holes_default_restore.air` / `run_fill_holes_default_restore.bat` | 改滑杆 → 手动 → 自动，断言恢复默认 |
| 自动流程 | `fill_holes_auto_flow.air` / `run_fill_holes_auto_flow.bat` | 滑杆、点选剔除、框选、Undo、Preview、Revert |
| 手动流程 | `fill_holes_manual_flow.air` / `run_fill_holes_manual_flow.bat` | 切手动、点洞、Revert、Apply（可用 `FILL_HOLES_DO_APPLY=0` 跳过 Apply） |
| 全套 | `fill_holes_full_suite.air` / `run_fill_holes_full_suite.bat` | 自动流程 + 手动流程（含 Apply） |
| Editor 稳定性 | `fill_holes_editor_manual_to_auto_preview.air` / `run_fill_holes_editor_manual_to_auto_preview.bat` | Editor：手动→自动→滑杆→Preview（device=`Windows:///`） |

写法与 `fill_holes_default_restore` 一致：**单文件自包含**。Dev 包用例用 `CrealityScan.*`；带 `editor` 的用例专门测 Unity Editor。

## Run

```bat
Tools\Airtest\run_fill_holes_full_suite.bat
```

或 AirtestIDE 打开对应 `.air`，连接 CrealityScan 窗口后 Run。

```bat
"D:\Downloads\AirtestIDE-win-1.2.17\AirtestIDE\AirtestIDE.exe" runner ^
  Tools\Airtest\fill_holes_auto_flow.air ^
  --device Windows:///?title_re=CrealityScan.*
```

## UI nodes

| UI | Name |
|----|------|
| 根 | `FillHolesPlane` |
| 自动/手动 | `autoFill` / `manualFill` |
| 洞周长 | `PointDistSlider` / `PointDistInput` |
| 预览/应用 | `BtnApply` |
| 还原 | `BtnReset` |
| 框选 | `RectTog` |
| 撤销选择 | `UndoBtn` |

视口点选中心约 `(0.55, 0.48)`。
