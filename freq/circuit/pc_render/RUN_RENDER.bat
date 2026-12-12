@echo off
title REALMS photoreal renders (001, then 003)
cd /d "%~dp0"
echo REALMS photoreal renders: 001 Abundance first, then 003 Infinite Mind. Leave this window open. You can close it and run again later: it picks up where it stopped.
where node >nul 2>nul || (echo Installing Node.js... & winget install -e --id OpenJS.NodeJS.LTS --accept-source-agreements --accept-package-agreements & echo Node.js installed. Close this window and double-click RUN_RENDER.bat again. & pause & exit /b)
where ffmpeg >nul 2>nul || (echo Installing ffmpeg... & winget install -e --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements & echo ffmpeg installed. Close this window and double-click RUN_RENDER.bat again. & pause & exit /b)
if not exist node_modules\playwright (call npm install --no-audit --no-fund || goto fail)
if not exist "%ProgramFiles%\Google\Chrome\Application\chrome.exe" if not exist "%LocalAppData%\Google\Chrome\Application\chrome.exe" (call npx playwright install chromium || goto fail)
node render_pc.mjs 001 || goto fail
node render_pc.mjs 003 || goto fail
echo.
echo Finished. The videos are in Downloads\REALMS_RELEASES\001_ABUNDANCE and Downloads\REALMS_RELEASES\003_INFINITE_MIND.
pause
exit /b
:fail
echo.
echo Something went wrong. Take a photo or copy the last lines above and send them to Claude.
pause
