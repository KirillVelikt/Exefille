@echo off
python -m pip install -r requirements.txt pyinstaller
pyinstaller --noconfirm --clean --onedir --name ExefilleAI --add-data "web;web" run.py
if errorlevel 1 exit /b 1
echo Build: dist\ExefilleAI\ExefilleAI.exe
