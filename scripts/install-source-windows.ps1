. (Join-Path $PSScriptRoot 'windows-common.ps1')
try {
    $exe=New-MmcEnvironment (Join-Path $Root '.venv-runtime') -Smoke
    $report=Join-Path $env:TEMP ('MMC-source-'+[guid]::NewGuid()+'.json')
    & $exe (Join-Path $Root 'app\launcher.py') --self-test $report
    Assert-Exit 'Source application self-test'
    & $exe (Join-Path $Root 'app\runtime_policy.py') --smoke $report --platform win32
    Assert-Exit 'Verify report'
    Write-Host "Source installation verified. Report: $report"
    exit 0
} catch { Write-Host $_ -ForegroundColor Red; exit 1 }
