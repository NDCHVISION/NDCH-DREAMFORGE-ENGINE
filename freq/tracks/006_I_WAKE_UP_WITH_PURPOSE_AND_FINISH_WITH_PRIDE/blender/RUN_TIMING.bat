@echo off
setlocal
title FREQ 006 scene timing
cd /d "%~dp0"
set "B="
for /d %%D in ("%ProgramFiles%\Blender Foundation\Blender*") do if exist "%%D\blender.exe" set "B=%%D\blender.exe"
if not defined B (
  echo Blender was not found in Program Files.
  pause
  exit /b 1
)
echo Timing the real FREQ 006 scenes. Leave the PC plugged in. This window says DONE at the end.
"%B%" --background --factory-startup --python "%~dp0time_test.py"
echo.
type "%~dp0time_result.txt"
pause
