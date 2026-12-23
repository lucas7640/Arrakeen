# Everything in one go for a new city file: survey the flight, score sizes, optimise, save a new checkpoint.
# powershell -ExecutionPolicy Bypass -File run_focus.ps1 -City CITY.blend -Out NEW_NAME.blend [-Preset FINAL]     (full paths)
param([Parameter(Mandatory)][string]$City,[Parameter(Mandatory)][string]$Out,[string]$Preset='FINAL')
$ErrorActionPreference='Stop'
$b='C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
$py='C:\Program Files\Blender Foundation\Blender 5.3\5.3\python\bin\python.exe'
$h=$PSScriptRoot;$d="$h\data"
if(Test-Path $Out){"STOP: $Out exists. Give a new name, nothing is overwritten.";exit 2}
New-Item -ItemType Directory -Force $d | Out-Null;New-Item -ItemType Directory -Force "$h\logs" | Out-Null
$x=@(foreach($k in 0,1){
  $q=Start-Process $b -PassThru -WindowStyle Hidden -RedirectStandardOutput "$h\logs\run_trace$k.log" -RedirectStandardError "$h\logs\run_trace$k.err" -ArgumentList "-b --factory-startup `"$City`" --python-exit-code 1 -P `"$h\trace.py`" -- `"$d`" 1 12 $k 2"
  $null=$q.Handle;$q })
$x | Wait-Process
if(@($x | Where-Object {$_.ExitCode -ne 0}).Count){"STOP: the survey failed, see the run_trace .err files in logs";exit 1}
& $py -I "$h\score.py" $d "$h\focus_config.json";if($LASTEXITCODE){"STOP: scoring failed";exit 1}
$q=Start-Process $b -PassThru -WindowStyle Hidden -RedirectStandardOutput "$h\logs\run_focus.log" -RedirectStandardError "$h\logs\run_focus.err" -ArgumentList "-b --factory-startup `"$City`" --python-exit-code 1 -P `"$h\focus.py`" -- `"$h\focus_config.json`" `"$Out`" $Preset"
$null=$q.Handle;$q | Wait-Process
Select-String "$h\logs\run_focus.log" -Pattern 'FOCUS.*' | ForEach-Object {$_.Matches[0].Value}
if($q.ExitCode -ne 0){Get-Content "$h\logs\run_focus.err" -Tail 5;"STOP: optimising failed";exit 1}
