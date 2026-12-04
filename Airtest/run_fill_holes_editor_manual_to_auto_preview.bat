@echo off
REM Editor Play stability probe (device = whole Unity window).
setlocal
set "AIRTEST_ROOT=D:\Downloads\AirtestIDE-win-1.2.17\AirtestIDE"
set "SCRIPT=%~dp0fill_holes_editor_manual_to_auto_preview.air"
set "DEVICE=Windows:///"

if not exist "%AIRTEST_ROOT%\AirtestIDE.exe" (
  echo AirtestIDE not found: %AIRTEST_ROOT%\AirtestIDE.exe
  exit /b 1
)

echo Running: %SCRIPT%
echo Device:  %DEVICE%
echo Prep: Unity Editor Play, Fill Holes -^> Manual
"%AIRTEST_ROOT%\AirtestIDE.exe" runner "%SCRIPT%" --device "%DEVICE%"
exit /b %ERRORLEVEL%
