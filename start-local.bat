@echo off
REM Double-click to run the Face Search portal on this Windows computer.
cd /d "%~dp0"
where py >nul 2>nul && (set PY=py -3) || (set PY=python)
if not exist .venv (
  echo Setting up for the first time, this takes a few minutes...
  %PY% -m venv .venv || goto nopython
)
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip >nul
python -m pip install -e . || goto fail
python scripts\run_local.py
pause
exit /b
:nopython
echo Python 3.11 or newer is needed. Install it from https://www.python.org/downloads/ (tick "Add python.exe to PATH"), then double-click this file again.
pause
exit /b
:fail
echo Installing failed. Scroll up to see the error.
pause
