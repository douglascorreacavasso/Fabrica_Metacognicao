@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\build-windows.ps1" -OfferInno
if errorlevel 1 (echo Falha. Veja logs\build-windows.log. Nao distribua resultados parciais. & pause & exit /b 1)
echo Instalador compilado e testado em release\MMC-Setup-x64.exe.
pause
