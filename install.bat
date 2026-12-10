@echo off
chcp 65001 >nul
rem Re-run in a fresh cmd that reads this file as UTF-8 from the start; switching the code page
rem mid-file makes cmd lose its place after printing non-ASCII text (stray "is not recognized" errors).
if not "%ZB_UTF8_RUN%"=="1" (
  set "ZB_UTF8_RUN=1"
  cmd /d /c call "%~f0" %*
  exit /b
)
set "ZDIR=%~1"
echo 选择插件语言 / Choose the plugin language / 言語を選択:
echo   1 = 中文    2 = English    3 = 日本語
choice /c 123 /n /t 20 /d 1 /m "1 / 2 / 3 : "
if errorlevel 3 (set "MTL=ja") else if errorlevel 2 (set "MTL=en") else (set "MTL=zh")
if defined ZDIR (
  powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1" %MTL% "%ZDIR%"
) else (
  powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1" %MTL%
)
echo.
pause
