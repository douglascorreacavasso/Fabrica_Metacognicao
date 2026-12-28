param([switch]$OfferInno, [switch]$CI)
. (Join-Path $PSScriptRoot 'windows-common.ps1')
New-Item -ItemType Directory -Force logs | Out-Null
Start-Transcript -Path (Join-Path $Root 'logs\build-windows.log') -Force | Out-Null
$stage = Join-Path $Root 'release-staging'
$release = Join-Path $Root 'release'
$testDir = $null
$testSetup = $null
$failed = $false
function Invoke-Checked([string]$Exe, [string[]]$Arguments, [int]$Timeout, [string]$Step) {
    # Obtain exit status directly from .NET; avoid null ExitCode after Refresh().
    $info = New-Object System.Diagnostics.ProcessStartInfo
    $info.FileName = $Exe
    $info.Arguments = ($Arguments -join ' ')
    $info.UseShellExecute = $false
    $p = [System.Diagnostics.Process]::Start($info)
    if (-not $p) { throw "$Step did not start" }
    try {
        if (-not $p.WaitForExit($Timeout)) { try { $p.Kill() } catch {}; throw "$Step timed out" }
        $p.WaitForExit()
        $code = $p.ExitCode
        if ($null -eq $code -or $code -ne 0) { throw "$Step failed ($code)" }
    } finally { $p.Dispose() }
}
function Test-MmcExe([string]$Exe,[string]$Report) {
    Remove-Item -LiteralPath $Report -ErrorAction SilentlyContinue
    Invoke-Checked $Exe @('--self-test', ('"' + $Report + '"')) 180000 'Executable self-test'
    & $python (Join-Path $Root 'app\runtime_policy.py') --smoke $Report
    Assert-Exit 'Validate self-test report'
    $methodReport=$Report+'.cain-r24.json'
    if(Test-Path -LiteralPath $methodReport){Remove-Item -LiteralPath $methodReport}
    Invoke-Checked $Exe @('--cain-r24-method-self-test',('"' + $methodReport + '"')) 60000 'Frozen CAIN R24 synthetic method test'
    $method=Get-Content -LiteralPath $methodReport -Raw | ConvertFrom-Json
    if($method.positive.status -ne 'structural_candidate' -or $method.negative.status -ne 'abstention' -or -not $method.negative.profile.restored){throw 'CAIN R24 frozen proof failed'}
    $data = Get-Content -LiteralPath $Report -Raw | ConvertFrom-Json
    if ($data.version -ne (Get-Content -LiteralPath (Join-Path $Root 'VERSION') -Raw).Trim()) { throw 'Wrong application version' }
}
try {
    # Failed attempts never publish old or partial binaries as new releases.
    if (Test-Path -LiteralPath $stage) { Remove-Item -LiteralPath $stage -Recurse -Force }
    New-Item -ItemType Directory -Force $stage | Out-Null
    $iscc = Find-Inno
    if (-not $iscc -and $OfferInno) {
        if (Get-Command winget.exe -ErrorAction SilentlyContinue) {
        & winget.exe install --id JRSoftware.InnoSetup --exact --source winget --silent --accept-package-agreements --accept-source-agreements
        Write-Host "Inno Setup WinGet exit: $LASTEXITCODE; checking installation."
        $iscc = Find-Inno
        }
        if (-not $iscc -and (Get-Command choco.exe -ErrorAction SilentlyContinue)) {
            & choco.exe install innosetup -y --no-progress | Out-Host
            $iscc = Find-Inno
        }
    }
    if (-not $iscc) { throw 'Inno Setup 6 not found. Install https://jrsoftware.org/isdl.php then rerun. To use source instead, run ABRIR_PROGRAMA_WINDOWS.bat.' }
    $python = New-MmcEnvironment (Join-Path $Root '.venv-build') -Build
    & $python -m unittest discover -s app -v
    Assert-Exit 'Unit tests'
    if (!(Get-Command node.exe -ErrorAction SilentlyContinue)) { throw 'Node.js local necessário ao modo criativo CAIN' }
    & $python -m PyInstaller --noconfirm --clean --windowed --add-data 'app/bridge.cjs;.' --add-data 'app/vendor;vendor' --add-data 'app/cain24;cain24' --add-data 'app/receiver-neural.cjs;.' --add-data 'app/cain_method_profile.cjs;.' --name MMC --paths app --icon assets/mmc.ico --add-data 'assets;assets' --version-file packaging/windows-version.txt --collect-all soundfile --collect-all _soundfile_data --collect-all cv2 --hidden-import PIL._tkinter_finder --hidden-import PIL._imagingtk app/launcher.py
    Assert-Exit 'PyInstaller'
    Test-MmcExe (Join-Path $Root 'dist\MMC\MMC.exe') (Join-Path $stage 'smoke-windows.json')
    # Local build: isolated identity and shortcuts, never touch real MMC installation.
    # Clean CI: test the actual release installer with production identity.
    $iss = Join-Path $Root 'packaging\installer.iss'
    $compile = @("/O$stage")
    if (-not $CI) { $compile += '/DMMCTestInstall=1'; $compile += '/FMMC-Test-Setup' }
    & $iscc @compile $iss
    Assert-Exit 'Inno Setup compilation'
    $testSetup = Join-Path $stage $(if ($CI) {'MMC-Setup-x64.exe'} else {'MMC-Test-Setup.exe'})
    $testDir = Join-Path $env:TEMP ('MMC-Install-Test-' + [guid]::NewGuid())
    Invoke-Checked $testSetup @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART','/SP-','/TASKS=""',('/DIR="' + $testDir + '"'),('/LOG="' + (Join-Path $stage 'install-test.log') + '"')) 180000 'Silent installation'
    Test-MmcExe (Join-Path $testDir 'MMC.exe') (Join-Path $stage 'smoke-installed.json')
    $uninstaller = Get-ChildItem -LiteralPath $testDir -Filter 'unins*.exe' | Select-Object -First 1
    if (-not $uninstaller) { throw 'Uninstaller missing' }
    Invoke-Checked $uninstaller.FullName @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART') 180000 'Uninstall'
    if (Test-Path -LiteralPath (Join-Path $testDir 'MMC.exe')) { throw 'Uninstall did not remove the application' }
    if (-not $CI) {
        Remove-Item -LiteralPath $testSetup -Force
        & $iscc "/O$stage" $iss
        Assert-Exit 'Production installer compilation'
    }
    $setup = Join-Path $stage 'MMC-Setup-x64.exe'
    if (-not (Test-Path -LiteralPath $setup -PathType Leaf)) { throw 'Installer missing' }
    # Portable archive contains the entire onedir bundle, not only MMC.exe.
    Compress-Archive -Path (Join-Path $Root 'dist\MMC\*') -DestinationPath (Join-Path $stage 'MMC-Portable-x64.zip') -Force
    $version=(Get-Content -LiteralPath (Join-Path $Root 'VERSION') -Raw).Trim()
    if ($CI) {
        & $python (Join-Path $Root 'scripts\package-receipt.py') $setup (Join-Path $stage 'smoke-installed.json') win32 ($setup+'.receipt.json') $version
        Assert-Exit 'Installer receipt'
    }
    $portable=Join-Path $stage 'MMC-Portable-x64.zip'
    $portableDir=Join-Path $env:TEMP ('MMC portable '+[guid]::NewGuid())
    try {
        Expand-Archive -LiteralPath $portable -DestinationPath $portableDir
        Test-MmcExe (Join-Path $portableDir 'MMC.exe') (Join-Path $stage 'smoke-portable.json')
    } finally { if (Test-Path -LiteralPath $portableDir) { Remove-Item -LiteralPath $portableDir -Recurse -Force } }
    if (Test-Path -LiteralPath $portableDir) { throw 'Portable cleanup failed' }
    & $python (Join-Path $Root 'scripts\package-receipt.py') $portable (Join-Path $stage 'smoke-portable.json') win32 ($portable+'.receipt.json') $version
    Assert-Exit 'Portable receipt'
    & $python -m pip freeze | Set-Content -Encoding ascii (Join-Path $stage 'dependencies.txt')
    Assert-Exit 'Dependency report'
    @('MMC-Setup-x64.exe','MMC-Portable-x64.zip') | ForEach-Object { "$((Get-FileHash (Join-Path $stage $_) -Algorithm SHA256).Hash.ToLower())  $_" } | Set-Content -Encoding ascii (Join-Path $stage 'SHA256SUMS.txt')
    @{ok=$true; platform='win32'; exact_production_installer_tested=[bool]$CI; isolated_local_installer_tested=(-not $CI)} | ConvertTo-Json | Set-Content -Encoding ascii (Join-Path $stage 'build-status.json')
    if (Test-Path -LiteralPath $release) { $backup=Join-Path $Root ('release-backup-'+[guid]::NewGuid()); Move-Item -LiteralPath $release -Destination $backup }
    Move-Item -LiteralPath $stage -Destination $release
    Write-Host 'Build succeeded. See release/build-status.json.'
} catch {
    $failed=$true; Write-Host $_ -ForegroundColor Red
    if ($testDir -and (Test-Path -LiteralPath $testDir)) {
        $u=Get-ChildItem -LiteralPath $testDir -Filter 'unins*.exe' -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($u) { try { Invoke-Checked $u.FullName @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART') 180000 'Cleanup test install' } catch { Write-Warning 'Temporary uninstall failed; see log.' } }
    }
} finally { Stop-Transcript | Out-Null }
if ($failed) { exit 1 }
