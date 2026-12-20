@echo off
cd /d "%~dp0"
py --version >nul 2>nul
if not errorlevel 1 goto usepy
python --version >nul 2>nul
if not errorlevel 1 goto usepython
echo Install Python 3 from python.org and reopen this script.
pause
exit /b 1
:usepy
set "NAVACHAKRA_PYTHON=py"
goto run
:usepython
set "NAVACHAKRA_PYTHON=python"
:run
%NAVACHAKRA_PYTHON% build.py
if errorlevel 1 goto failed
echo Open http://127.0.0.1:8000 in your browser.
echo Keep this window open. Press Ctrl+C to stop.
%NAVACHAKRA_PYTHON% -m http.server 8000 --bind 127.0.0.1 --directory public
:failed
pause
