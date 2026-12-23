# Runs bench.py once with memory metering. Waits for a gap if another Blender is using the GPU. Never stops other processes.
# powershell -File bench.ps1 -File X.blend -Out DIR -Tag NAME -Items "2701 1660 c.samples=64"
param([string]$File,[string]$Out,[string]$Tag,[string]$Items,[int]$WaitMinutes=20)
$ErrorActionPreference='Stop';$env:PYTHONDONTWRITEBYTECODE='1'
New-Item -ItemType Directory -Force $Out | Out-Null
function Read-Others($mine){ @(Get-CimInstance Win32_Process -Filter "Name='blender.exe'" | Where-Object { $_.ProcessId -ne $mine }) }
function Read-Gpu { (nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader,nounits | Select-Object -First 1) -split ', ' }
$limit=(Get-Date).AddMinutes($WaitMinutes);$calm=0
while($calm -lt 4){ $o=@(Read-Others 0); $g=Read-Gpu; if($o.Count -eq 0 -or [int]$g[1] -lt 15){$calm++}else{$calm=0}; if((Get-Date) -gt $limit){"BUSY gave up waiting"; exit 3}; Start-Sleep 1 }
$idle=[int](Read-Gpu)[0]
$csv=Join-Path $Out "$Tag.csv";'epoch,board_MiB,gpu_pct,rss_MiB,peak_MiB,other_blenders' | Set-Content $csv -Encoding ascii
$p=Start-Process 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -PassThru -WindowStyle Hidden -RedirectStandardOutput (Join-Path $Out "$Tag.log") -RedirectStandardError (Join-Path $Out "$Tag.err") -ArgumentList "-b --factory-startup `"$File`" --python-exit-code 1 -P `"$PSScriptRoot\bench.py`" -- --cycles-print-stats `"$Out`" $Tag $Items"
$null=$p.Handle;$max=0;$others=0;$n=0;$peak=0
while(-not $p.HasExited){ $p.Refresh(); $g=Read-Gpu; if($n%4 -eq 0){$oc=@(Read-Others $p.Id).Count}; $n++; $others=[math]::Max($others,$oc); $max=[math]::Max($max,[int]$g[0]); try{$peak=[math]::Max($peak,$p.PeakWorkingSet64/1MB)}catch{}
 "$([DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds()/1000),$($g[0]),$($g[1]),$([int]($p.WorkingSet64/1MB)),$([int]$peak),$oc" | Add-Content $csv -Encoding ascii; Start-Sleep -Milliseconds 700 }
"METER $Tag exit $($p.ExitCode) idle board $idle MiB, peak board $max MiB, peak RAM $([int]$peak) MiB, most other Blenders at once $others" | Tee-Object (Join-Path $Out "$Tag.meter.txt")
