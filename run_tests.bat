@echo off
cd /d "%~dp0"
if not exist .venv (echo Please run setup.bat first. & pause & exit /b 1)
.venv\Scripts\python -m unittest discover -s tests -t . -v
pause
