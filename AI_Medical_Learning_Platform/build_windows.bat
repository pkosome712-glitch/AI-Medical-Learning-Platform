@echo off
setlocal
cd /d "%~dp0"
py -m pip install -r requirements.txt
py -m PyInstaller --noconfirm --clean --onefile --windowed --name MedLearn --add-data "templates;templates" --add-data "static;static" app.py
echo.
echo Build finished. Executable: dist\MedLearn.exe
echo Run it on Windows to open MedLearn in your default browser.
pause
