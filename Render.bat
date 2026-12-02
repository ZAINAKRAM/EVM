@echo off
setlocal EnableDelayedExpansion
title Render Short - Google's 10-Year Side Project
cd /d "%~dp0Claude\video"

rem ---- 1. Node.js (installs LTS with winget if missing) ----
where node >nul 2>nul
if errorlevel 1 (
  echo Node.js not found. Installing Node.js LTS...
  winget install -e --id OpenJS.NodeJS.LTS --accept-package-agreements --accept-source-agreements
  set "PATH=%PATH%;%ProgramFiles%\nodejs"
  where node >nul 2>nul || (echo Node install failed. Install it from nodejs.org and run again. & pause & exit /b 1)
)

rem ---- 2. Project packages (Remotion downloads its own Chrome + FFmpeg) ----
if not exist node_modules (
  echo Installing project packages...
  call npm install --no-audit --no-fund || (echo npm install failed & pause & exit /b 1)
)

rem ---- 3. Mode: full (motion blur) or quick preview ----
set "MODE=%~1"
set "PROPS={\"blur\":true}"
set "SCALE=1"
set "TAG=final"
if /i "%MODE%"=="preview" (
  set "PROPS={\"blur\":false}"
  set "SCALE=0.5"
  set "TAG=preview"
)

rem ---- 4. Render ----
for /f %%i in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd_HHmmss"') do set STAMP=%%i
if not exist out mkdir out
echo Rendering (%TAG%)... this takes a few minutes.
call npx remotion render src/index.ts Short out\render_raw.mp4 --props="%PROPS%" --scale=%SCALE% || (echo Render failed & pause & exit /b 1)

rem ---- 5. Loudness to -14 LUFS and save without overwriting ----
set "DEST=%~dp0Rendered"
if not exist "%DEST%" mkdir "%DEST%"
set "OUT=%DEST%\Googles_10_Year_Side_Project_%TAG%_%STAMP%.mp4"
set n=1
:check
if exist "%OUT%" (
  set "OUT=%DEST%\Googles_10_Year_Side_Project_%TAG%_%STAMP%_!n!.mp4"
  set /a n+=1
  goto check
)
call node finish.mjs out\render_raw.mp4 "%OUT%" || (echo Audio finish failed & pause & exit /b 1)

rem ---- 6. Cover still (payoff, no text) ----
if /i not "%MODE%"=="preview" call npx remotion still src/index.ts Cover "%DEST%\cover_%STAMP%.png" --frame=1530

echo.
echo Done: %OUT%
explorer "%DEST%"
pause
