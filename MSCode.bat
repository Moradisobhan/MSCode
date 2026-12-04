@echo off
chcp 65001 >nul
title MS Code - Console
cd /d "%~dp0"
set "PYTHONIOENCODING=utf-8"
if not exist "python\python.exe" (
  echo [ERROR] Folder "python" not found!
  echo Please extract the ZIP file completely before running.
  pause
  exit /b 1
)
"python\python.exe" "app\main.py"
echo.
echo MS Code closed.
pause
