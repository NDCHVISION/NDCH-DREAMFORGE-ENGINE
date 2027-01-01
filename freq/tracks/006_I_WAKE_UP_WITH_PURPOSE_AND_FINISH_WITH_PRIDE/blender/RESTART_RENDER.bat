@echo off
setlocal
title FREQ 006 final render - leave this window open
cd /d "%~dp0"
set "B="
for /d %%D in ("%ProgramFiles%\Blender Foundation\Blender*") do if exist "%%D\blender.exe" set "B=%%D\blender.exe"
if not defined B (
  echo Blender was not found in Program Files.
  pause
  exit /b 1
)
echo FREQ 006 final render. Leave the PC plugged in with the lid open.
echo Closing this window stops it. Double-click again and it carries on where it stopped.
for %%R in (1 2 3 4 5 6) do for /L %%J in (0,1,95) do "%B%" --background --factory-startup --python "%~dp0render_final.py" -- %%J 2>nul | findstr /C:"job " /C:"frames" /C:"finished" /C:"PROBLEM" /C:"PAUSED" /C:"restarting"
echo ALL DONE >> "%~dp0render_log.txt"
echo ALL DONE. Tell Claude: render done
pause
