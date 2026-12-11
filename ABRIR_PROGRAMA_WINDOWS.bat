@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\run-windows.ps1" %*
if errorlevel 1 (echo Falha ao abrir. Consulte docs\INSTALACAO.md. & pause & exit /b 1)
exit /b 0
