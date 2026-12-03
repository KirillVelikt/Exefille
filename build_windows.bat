@echo off
setlocal
cd /d %~dp0
py -3.12 -m venv .venv
call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt pyinstaller
pyinstaller --noconfirm --clean --windowed --onedir --name TRAUMA_PRO --add-data "content;content" --add-data "assets;assets" app\main.py
where ISCC >nul 2>nul
if %ERRORLEVEL%==0 (
  ISCC installer\TRAUMA_PRO.iss
) else (
  echo Portable build: dist\TRAUMA_PRO\
  echo Install Inno Setup 6 and run ISCC installer\TRAUMA_PRO.iss for Setup.exe
)
pause
