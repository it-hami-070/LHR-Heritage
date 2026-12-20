@echo off
cd /d "%~dp0"
echo Setting up LHR Heritage...
py -3.12 -m venv .venv || goto :error
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\python -m pip install -r requirements-desktop.txt || goto :error
echo.
echo Setup finished. Now run download_photos.bat, then run.bat
pause
exit /b 0
:error
echo.
echo Setup failed. Check that Python 3.12 is installed and the internet is on.
pause
exit /b 1
