param([string]$SelfTestReport)
. (Join-Path $PSScriptRoot 'windows-common.ps1')
try {
    # Opening the extracted project must never silently start an older installed release.
    $exe = New-MmcEnvironment (Join-Path $Root '.venv-runtime')
    if ($SelfTestReport) {
        & $exe (Join-Path $Root 'app\launcher.py') --self-test $SelfTestReport
        Assert-Exit 'Application self-test'
        & $exe (Join-Path $Root 'app\runtime_policy.py') --smoke $SelfTestReport --platform win32
        Assert-Exit 'Application report'
    } else {
        & $exe (Join-Path $Root 'app\launcher.py')
        Assert-Exit 'Application'
    }
} catch { Write-Host $_ -ForegroundColor Red; exit 1 }
