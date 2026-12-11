@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\install-source-windows.ps1"
if errorlevel 1 (echo Falha na instalacao de desenvolvimento. & pause & exit /b 1)
echo Instalacao de desenvolvimento concluida. Abra ABRIR_PROGRAMA_WINDOWS.bat.
pause
