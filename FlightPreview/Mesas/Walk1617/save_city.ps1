param([string]$City,[string]$New)
# puts the walk and clasp into a copy of a city file; gives up by itself when the PC gets short of memory
$w=$PSScriptRoot;$bl='C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
if(-not(Test-Path $City)){"no such city file $City";exit 1};if(Test-Path $New){"already there, nothing done: $New";exit 1}
$p=Start-Process $bl -ArgumentList '-b','--factory-startup','-t','6',$City,'--python-exit-code','1','-P',"$w\walk_apply.py",'--',$New -RedirectStandardOutput "$w\test\save.log" -RedirectStandardError "$w\test\save.err" -WindowStyle Hidden -PassThru
$low=99;while(-not $p.WaitForExit(1500)){$f=(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1MB;if($f -lt $low){$low=$f};if($f -lt 2){$p.Kill();"stopped: only $([math]::Round($f,1)) GB free";exit 2}}
"done, lowest free memory $([math]::Round($low,1)) GB";Get-Content "$w\test\save.log" -Tail 12;Get-Content "$w\test\save.err" -Tail 5
if(Test-Path $New){Get-Item $New|ForEach-Object{"$($_.Name) $([math]::Round($_.Length/1MB)) MB"}}
