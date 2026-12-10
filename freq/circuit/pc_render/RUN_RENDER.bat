@echo off
title REALMS 001 photoreal render
cd /d "%~dp0"
echo REALMS 001 photoreal render. Leave this window open. You can close it and run again later: it picks up where it stopped.
where node >nul 2>nul || (echo Installing Node.js... & winget install -e --id OpenJS.NodeJS.LTS --accept-source-agreements --accept-package-agreements & echo Node.js installed. Close this window and double-click RUN_RENDER.bat again. & pause & exit /b)
where ffmpeg >nul 2>nul || (echo Installing ffmpeg... & winget install -e --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements & echo ffmpeg installed. Close this window and double-click RUN_RENDER.bat again. & pause & exit /b)
if not exist node_modules\playwright (call npm install --no-audit --no-fund || goto fail)
call npx playwright install chromium || goto fail
node render_pc.mjs || goto fail
echo.
echo Finished. The video is in Downloads\REALMS_RELEASES\001_ABUNDANCE.
pause
exit /b
:fail
echo.
echo Something went wrong. Take a photo or copy the last lines above and send them to Claude.
pause
