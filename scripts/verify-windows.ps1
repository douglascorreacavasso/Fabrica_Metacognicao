. (Join-Path $PSScriptRoot 'windows-common.ps1')
try {
    $path=Join-Path $env:LOCALAPPDATA 'Programs\MMC\MMC.exe'
    $report=Join-Path $env:TEMP ('MMC-verify-'+[guid]::NewGuid()+'.json')
    $exe=Join-Path $Root '.venv-runtime\Scripts\python.exe'
    if (Test-Path -LiteralPath (Join-Path $Root '.venv-runtime')) { $exe=New-MmcEnvironment (Join-Path $Root '.venv-runtime') -Smoke }
    if (Test-Path -LiteralPath $exe -PathType Leaf) {
        & $exe (Join-Path $Root 'app\runtime_check.py') runtime
        Assert-Exit 'Runtime imports'
        & $exe (Join-Path $Root 'app\launcher.py') --self-test $report
        Assert-Exit 'Source test'
    } elseif (Test-Path -LiteralPath $path -PathType Leaf) {
        $p=Start-Process -FilePath $path -ArgumentList @('--self-test',('"'+$report+'"')) -PassThru
        $null = $p.Handle
        if (-not $p.WaitForExit(180000)) { $p.Kill(); throw 'Self-test timeout' }
        if ($null -eq $p.ExitCode -or $p.ExitCode -ne 0) { throw "Self-test failed: $($p.ExitCode)" }
    } else {
        throw 'Application not installed. Run INSTALAR_WINDOWS.bat or use the native installer first.'
    }
    $expectedVersion=(Get-Content -LiteralPath (Join-Path $Root 'VERSION') -Raw).Trim()
    $r=Get-Content -LiteralPath $report -Raw | ConvertFrom-Json
    if (-not ($r.ok -eq $true -and $r.interface -eq $true -and $r.navegacao_e_preservacao -eq $true -and $r.platform -eq 'win32' -and $r.version -eq $expectedVersion -and $r.cenarios -ge 9 -and $r.verificacoes -ge 47)) { throw 'Invalid report' }
    Write-Host "Verified: $report"
} catch { Write-Host $_ -ForegroundColor Red; exit 1 }
