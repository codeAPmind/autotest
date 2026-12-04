@echo off
cd /d "%~dp0"
REM Prefer Python with tkinter (veighna_studio python often lacks it)
where py >nul 2>&1 && (
  py -3.11 -c "import tkinter" >nul 2>&1 && (
    py -3.11 run_console.py
    if errorlevel 1 pause
    exit /b %ERRORLEVEL%
  )
)
python -c "import tkinter" >nul 2>&1 || (
  echo Need a Python with tkinter. Try: py -3.11 run_console.py
  pause
  exit /b 1
)
python run_console.py
if errorlevel 1 pause
