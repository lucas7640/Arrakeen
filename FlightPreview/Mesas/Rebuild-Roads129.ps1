param([switch]$CheckOnly)
$ErrorActionPreference = "Stop"
Push-Location -LiteralPath $PSScriptRoot
try {
    $blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
    $python = 'C:\Program Files\Blender Foundation\Blender 5.3\5.3\python\bin\python.exe'
    if ($CheckOnly) {
        & $python -X utf8 roads129.py --check
        if ($LASTEXITCODE -ne 0) { throw 'Graph validation failed' }
        return
    }
    & $python -X utf8 roads129.py
    if ($LASTEXITCODE -ne 0) { throw 'Road validation or compilation failed' }
    $target = 'Arrakis_Crossroads_' + (Get-Date -Format 'yyyyMMdd_HHmmss') + '.blend'
    if (Test-Path -LiteralPath $target) { throw 'Output already exists' }
    & $blender -b -Y Arrakis_1_28_1_West_Market.blend --python-exit-code 1 -P install129.py -- --output $target
    if ($LASTEXITCODE -ne 0) { throw 'Blender build failed' }
    & $blender -b -Y $target --python-exit-code 1 -P qa129.py -P clear129.py
    if ($LASTEXITCODE -ne 0) { throw 'Check the output in Roads129 before using this revision' }
    Write-Output $target
} finally {
    Pop-Location
}
