$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '..')
function Assert-Exit([string]$step) { if ($LASTEXITCODE -ne 0) { throw "$step falhou ($LASTEXITCODE)" } }
python -m pip install -r app/requirements.txt -r packaging/requirements-build.txt
Assert-Exit 'Dependências'
python -m unittest discover -s app -v
Assert-Exit 'Testes'
python -m PyInstaller --noconfirm --clean --windowed --name MMC --paths app --icon assets/mmc.ico --add-data 'assets;assets' --collect-all soundfile --collect-all _soundfile_data --collect-all cv2 app/launcher.py
Assert-Exit 'PyInstaller'
New-Item -ItemType Directory -Force release | Out-Null
$report = Join-Path (Resolve-Path release) 'smoke-windows.json'
Remove-Item $report -ErrorAction SilentlyContinue
$p = Start-Process -FilePath (Resolve-Path 'dist/MMC/MMC.exe') -ArgumentList @('--self-test', ('"' + $report + '"')) -PassThru
if (-not $p.WaitForExit(120000)) { $p.Kill(); throw 'Tempo excedido no autoteste' }
if ($p.ExitCode -ne 0 -or -not (Test-Path $report) -or -not ((Get-Content $report -Raw | ConvertFrom-Json).ok)) { throw 'Autoteste do executável falhou' }
$iscc = Join-Path ${env:ProgramFiles(x86)} 'Inno Setup 6\ISCC.exe'
if (-not (Test-Path $iscc)) { $iscc = (Get-Command ISCC.exe -ErrorAction Stop).Source }
& $iscc packaging/installer.iss
Assert-Exit 'Inno Setup'
$setup = (Resolve-Path 'release/MMC-Setup-x64.exe').Path
$testDir = Join-Path $env:TEMP ('MMC-Install-Test-' + [guid]::NewGuid())
$p = Start-Process -FilePath $setup -ArgumentList @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART','/CURRENTUSER',('/DIR="' + $testDir + '"')) -PassThru
if (-not $p.WaitForExit(180000)) { $p.Kill(); throw 'Instalação excedeu o tempo' }
if ($p.ExitCode -ne 0) { throw 'Instalação silenciosa falhou' }
$installedReport = Join-Path (Resolve-Path release) 'smoke-installed.json'
Remove-Item $installedReport -ErrorAction SilentlyContinue
$p = Start-Process -FilePath (Join-Path $testDir 'MMC.exe') -ArgumentList @('--self-test', ('"' + $installedReport + '"')) -PassThru
if (-not $p.WaitForExit(120000)) { $p.Kill(); throw 'Autoteste instalado excedeu o tempo' }
if ($p.ExitCode -ne 0 -or -not (Test-Path $installedReport) -or -not ((Get-Content $installedReport -Raw | ConvertFrom-Json).ok)) { throw 'Autoteste instalado falhou' }
$p = Start-Process -FilePath (Join-Path $testDir 'unins000.exe') -ArgumentList @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART') -Wait -PassThru
if ($p.ExitCode -ne 0) { throw 'Desinstalação falhou' }
$hash = (Get-FileHash $setup -Algorithm SHA256).Hash.ToLower()
"$hash  MMC-Setup-x64.exe" | Set-Content -Encoding ascii release/SHA256SUMS.txt
