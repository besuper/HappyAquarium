@echo off
title Happy Aquarium
cd /d "%~dp0"

if not exist happyaquarium\ (
    echo Extract the whole zip first, then start this file from the extracted folder.
    goto end
)

.venv\Scripts\python.exe -c "import flask" >nul 2>nul
if not errorlevel 1 goto start

set "PYTHON="
call :try python
call :try py -3
if not defined PYTHON (
    echo Python 3.9 or newer is needed. Install it from https://www.python.org/downloads/
    echo then start this file again.
    goto end
)

echo First start: installing what the game needs...
%PYTHON% -m venv --clear .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 (
    echo The installation failed. Check your internet connection, then start this file again.
    goto end
)

:start
echo Close this window to stop the game.
.venv\Scripts\python.exe -m happyaquarium --host 127.0.0.1 --open

:end
pause
exit /b

:try
if defined PYTHON exit /b
%* -c "import sys; sys.exit(sys.version_info < (3, 9))" >nul 2>nul
if not errorlevel 1 set "PYTHON=%*"
exit /b
