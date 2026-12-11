@echo off
cd /d "%~dp0"
where python >nul 2>&1 || (echo Instale Python 3.12 x64 e marque Add Python to PATH. & pause & exit /b 1)
echo O Inno Setup 6 deve estar instalado. Consulte docs\INSTALACAO.md.
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\build-windows.ps1
if errorlevel 1 (echo A compilacao ou os testes falharam. Nao distribua o instalador. & pause & exit /b 1)
echo Instalador criado e testado em release\MMC-Setup-x64.exe.
pause
