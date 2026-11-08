@echo off
setlocal
cd /d "%~dp0"

python -m venv .build-venv
call .build-venv\Scripts\activate.bat
pip install --upgrade pip
pip install -r requirements.txt pyinstaller

if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

pyinstaller --noconfirm --clean --windowed --onefile ^
    --name SubKit ^
    --icon assets\icons\256x256.png ^
    --add-data "assets;assets" ^
    --distpath dist --workpath build ^
    run.py

echo Build complete. See dist\SubKit.exe
pause