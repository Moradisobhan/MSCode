@echo off
rem ------------------------------------------------------------
rem  اجرای تست‌های خودکار MS Code (با پایتون همراه برنامه)
rem  استفاده:  tests\run_tests.bat
rem ------------------------------------------------------------
setlocal
chcp 65001 >nul
cd /d "%~dp0.."

echo ============================================================
echo   تست‌های MS Code  (python\python.exe -m unittest)
echo ============================================================
echo.

python\python.exe -m unittest discover -s tests -v
set RC=%ERRORLEVEL%

echo.
if "%RC%"=="0" (
    echo  [PASS] همهٔ تست‌ها سبز شدند.
) else (
    echo  [FAIL] حداقل یک تست قرمز شد — کد=%RC%
)
echo.
pause
exit /b %RC%
