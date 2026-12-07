@echo off
setlocal
pushd "%~dp0" || goto failed
set "PY=.venv\Scripts\python.exe"
if exist "%PY%" goto packages
set "BASE=%LocalAppData%\Programs\Python\Python315\python.exe"
if not exist "%BASE%" set "BASE=python"
echo Preparing local Python environment...
"%BASE%" -m venv .venv || goto failed
:packages
"%PY%" -c "import openpyxl, pypdf, cryptography" >nul 2>&1
if not errorlevel 1 goto launch
"%PY%" -m pip install -r requirements.txt || goto failed
:launch
echo Opening PDF Protect from "%CD%"...
"%PY%" -u app.py
if errorlevel 1 goto failed
exit /b 0
:failed
echo Could not start PDF Protect. See the message above.
pause
exit /b 1
