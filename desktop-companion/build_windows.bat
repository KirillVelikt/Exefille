@echo off
setlocal
cd /d "%~dp0"
python -m pip install -r requirements.txt pyinstaller
if errorlevel 1 exit /b 1
pyinstaller --noconfirm --clean --windowed --onedir --name ExefilleCompanion main.py
if errorlevel 1 exit /b 1
echo Build complete: dist\ExefilleCompanion\ExefilleCompanion.exe
endlocal
