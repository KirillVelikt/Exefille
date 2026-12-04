@echo off
setlocal
cd /d "%~dp0"
python -m pip install -r requirements.txt pyinstaller
if errorlevel 1 exit /b 1
pyinstaller --noconfirm --clean --onedir --name ExefilleAI --add-data "web;web" --add-data "..\exefille-ai-model;exefille-ai-model" run.py
if errorlevel 1 exit /b 1
echo Build: dist\ExefilleAI\ExefilleAI.exe
endlocal
