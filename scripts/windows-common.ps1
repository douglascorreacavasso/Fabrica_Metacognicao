# Shared setup for source execution and build. Windows PowerShell 5.1 compatible.
$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8 = '1'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$OutputEncoding = [Console]::OutputEncoding
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
Set-Location -LiteralPath $Root
function Assert-Exit([string]$Step) { if ($LASTEXITCODE -ne 0) { throw "$Step failed (exit $LASTEXITCODE)." } }
function Get-MmcPython {
    $probe = Join-Path $Root 'app\runtime_check.py'
    $candidates = @()
    if ($env:MMC_PYTHON) {
        if (-not (Test-Path -LiteralPath $env:MMC_PYTHON -PathType Leaf)) { throw 'MMC_PYTHON does not point to an executable.' }
        & $env:MMC_PYTHON $probe base | Out-Host
        Assert-Exit 'Explicit Python preflight'
        return $env:MMC_PYTHON
    }
    foreach ($v in @('3.12','3.13','3.14','3.11')) {
        $folder='Python'+$v.Replace('.','')
        foreach ($baseDir in @((Join-Path $env:LOCALAPPDATA 'Programs\Python'), $env:ProgramFiles, 'C:\')) {
            if ($baseDir) { $candidate=Join-Path (Join-Path $baseDir $folder) 'python.exe'; if (Test-Path -LiteralPath $candidate -PathType Leaf) { $candidates += $candidate } }
        }
        foreach ($hive in @('HKCU','HKLM')) {
            $key="$($hive):\SOFTWARE\Python\PythonCore\$v\InstallPath"
            $entry=Get-ItemProperty -LiteralPath $key -ErrorAction SilentlyContinue
            if ($entry -and $entry.ExecutablePath) { $candidates += [string]$entry.ExecutablePath }
        }
    }
    Remove-Item Env:PYLAUNCHER_ALLOW_INSTALL,Env:PYLAUNCHER_ALWAYS_INSTALL -ErrorAction SilentlyContinue
    if (Get-Command py.exe -ErrorAction SilentlyContinue) {
        foreach ($v in @('3.12','3.14','3.13','3.11')) {
            try {
                $path = & py.exe "-$v" $probe executable 2>$null
                if ($LASTEXITCODE -eq 0 -and $path) { $candidates += [string]($path | Select-Object -Last 1) }
            } catch { continue }
        }
    }
    foreach ($name in @('python.exe','python3.exe')) {
        $cmd = Get-Command $name -ErrorAction SilentlyContinue
        if ($cmd -and $cmd.Source -notlike '*\WindowsApps\*') { $candidates += $cmd.Source }
    }
    foreach ($path in ($candidates | Select-Object -Unique)) {
        if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { continue }
        try {
            & $path $probe base 2>$null | Out-Null
            if ($LASTEXITCODE -eq 0) { return $path }
        } catch { continue }
    }
    throw 'CPython x64 3.11, 3.12, 3.13 or 3.14 with Tk is required. Install from https://www.python.org/downloads/windows/ (standard, not free-threaded).'
}
function New-MmcEnvironment([string]$Directory, [switch]$Build, [switch]$Smoke) {
    $target = Split-Path -Leaf $Directory
    $recovery = Join-Path $Root 'app\install_recovery.py'
    $arguments = @($recovery, '--target', $target)
    if ($Build) { $arguments += '--build' }
    if ($Smoke) { $arguments += '--smoke' }
    # Do not run the recovery controller from the environment it may need to replace.
    try { $base = Get-MmcPython } catch { if ($env:MMC_PYTHON) { throw }; $base = $null }
    if ($base) {
        $result = & $base @arguments
        if ($LASTEXITCODE -eq 0 -and $result) { return [string]($result | Select-Object -Last 1) }
    }
    if ($env:MMC_PYTHON) { throw 'Explicit Python recovery failed. See logs/recovery-*.json.' }
    if (-not (Get-Command winget.exe -ErrorAction SilentlyContinue)) { throw 'No compatible runtime route succeeded; WinGet unavailable. Use the native release or install CPython from python.org. See logs.' }
    foreach ($version in @('3.12','3.13','3.14','3.11')) {
        Write-Host "Trying official Python $version through WinGet (current user)..."
        try {
            & winget.exe install --id "Python.Python.$version" --exact --source winget --architecture x64 --scope user --silent --accept-package-agreements --accept-source-agreements --disable-interactivity | Out-Host
            Write-Host "WinGet exit: $LASTEXITCODE; checking installed interpreters regardless."
            $base = Get-MmcPython
            $result = & $base @arguments
            if ($LASTEXITCODE -eq 0 -and $result) { return [string]($result | Select-Object -Last 1) }
        } catch { Write-Warning "Python $version route failed: $_" }
    }
    throw 'All bounded runtime routes failed. See logs/recovery-*.json. Native packages remain preferred.'
}
function Find-Inno {
    $paths = @()
    if (${env:ProgramFiles(x86)}) { $paths += (Join-Path ${env:ProgramFiles(x86)} 'Inno Setup 6\ISCC.exe') }
    if ($env:ProgramFiles) { $paths += (Join-Path $env:ProgramFiles 'Inno Setup 6\ISCC.exe') }
    if ($env:LOCALAPPDATA) { $paths += (Join-Path $env:LOCALAPPDATA 'Programs\Inno Setup 6\ISCC.exe') }
    $cmd = Get-Command ISCC.exe -ErrorAction SilentlyContinue
    if ($cmd) { $paths += $cmd.Source }
    foreach ($reg in @('HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\Inno Setup 6_is1','HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\Inno Setup 6_is1','HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\Inno Setup 6_is1')) {
        $loc=(Get-ItemProperty -LiteralPath $reg -ErrorAction SilentlyContinue).InstallLocation
        if ($loc) { $paths += (Join-Path $loc 'ISCC.exe') }
    }
    foreach ($path in $paths) { if (Test-Path -LiteralPath $path -PathType Leaf) { return $path } }
    return $null
}
