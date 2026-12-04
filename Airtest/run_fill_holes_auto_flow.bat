@echo off
setlocal
set "AIRTEST_ROOT=D:\Downloads\AirtestIDE-win-1.2.17\AirtestIDE"
set "SCRIPT=%~dp0fill_holes_auto_flow.air"
set "DEVICE=Windows:///?title_re=CrealityScan.*"

if not exist "%AIRTEST_ROOT%\AirtestIDE.exe" (
  echo AirtestIDE not found: %AIRTEST_ROOT%\AirtestIDE.exe
  exit /b 1
)

echo Running: %SCRIPT%
echo Device:  %DEVICE%
echo Prep: Dev/package CrealityScan + Fill Holes -^> Auto recommended
echo Note: do NOT use Unity Editor window for this bat
"%AIRTEST_ROOT%\AirtestIDE.exe" runner "%SCRIPT%" --device "%DEVICE%"
exit /b %ERRORLEVEL%
pause