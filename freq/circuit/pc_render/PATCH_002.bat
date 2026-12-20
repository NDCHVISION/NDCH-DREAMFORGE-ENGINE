@echo off
title REALMS 002: redraw two fixed moments (about 20 minutes)
cd /d "%~dp0"
echo REALMS 002: redrawing 1:13.5-1:16.5 (the hatch) and 4:05.5-4:19 (the final-chorus crane). Leave this window open.
set PATCH=73.5-76.5,245.5-259
node render_pc.mjs 002 || goto fail
echo.
echo Finished. Tell Claude "patch done".
pause
exit /b
:fail
echo.
echo Something went wrong. Take a photo or copy the last lines above and send them to Claude.
pause
