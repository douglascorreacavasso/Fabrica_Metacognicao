@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\verify-windows.ps1"
if errorlevel 1 (echo Verificacao falhou. & pause & exit /b 1)
echo Verificacao concluida.
pause
