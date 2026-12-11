@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  py -3 -m venv .venv || goto erro
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto erro
)
".venv\Scripts\python.exe" launcher.py
if errorlevel 1 goto erro
exit /b 0
:erro
echo Falha ao iniciar. Verifique Python 3.11+ e dependencias.
pause
exit /b 1
