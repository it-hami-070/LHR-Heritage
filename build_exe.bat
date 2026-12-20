@echo off
cd /d "%~dp0"
if not exist .venv (echo Please run setup.bat first. & pause & exit /b 1)
.venv\Scripts\python -m PyInstaller --noconfirm --clean --windowed --name LHRHeritage ^
  --icon assets\icons\app.ico --collect-all webview ^
  --add-data "templates;templates" --add-data "static;static" ^
  --add-data "data;data" --add-data "database\schema.sql;database" main.py || goto :error
if not exist release mkdir release
powershell -NoProfile -Command "Compress-Archive -Force -Path dist\LHRHeritage -DestinationPath release\LHRHeritage-Windows.zip"
echo.
echo DONE. Program: dist\LHRHeritage\LHRHeritage.exe
echo Share:   release\LHRHeritage-Windows.zip
pause
exit /b 0
:error
echo Build failed. Read the messages above.
pause
exit /b 1
