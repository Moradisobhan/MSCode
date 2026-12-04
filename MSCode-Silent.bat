@echo off
cd /d "%~dp0"
if not exist "python\pythonw.exe" (
  echo [ERROR] Folder "python" not found! Extract the ZIP completely.
  pause
  exit /b 1
)
start "" "python\pythonw.exe" "app\main.py"
