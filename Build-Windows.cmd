@echo off
setlocal
cd /d "%~dp0"
set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" set "PY=python"
"%PY%" -m pip install -r requirements.txt pyinstaller || goto failed
"%PY%" -m PyInstaller --clean --noconfirm --onedir --windowed --icon penguin.ico --add-data "penguin.ico:." --collect-all cryptography --name PDFProtect app.py || goto failed
echo Ready: dist\PDFProtect\PDFProtect.exe
pause
exit /b 0
:failed
echo Build failed. See the error above.
pause
exit /b 1
