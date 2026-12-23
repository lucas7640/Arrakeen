# Runs the read-only checks on a checkpoint side by side: .\check.ps1 -Folder <folder> -File <blend>
param([string]$Folder,[string]$File,[string]$Extra='')
$x='C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'; $py='C:\Program Files\Blender Foundation\Blender 5.3\5.3\python\bin\python.exe'
$jobs=@(@('state',"state.py -- $Folder\state_after.json"),@('trace0',"trace.py -- $Folder\trace_after0.npz 0 2"),@('trace1',"trace.py -- $Folder\trace_after1.npz 1 2"))
if($Extra){$jobs+=,@('check',$Extra)}
$ps=foreach($j in $jobs){ $p=Start-Process $x -ArgumentList "-b -Y --factory-startup `"$File`" --python-exit-code 1 -P $Folder\$($j[1])" -NoNewWindow -PassThru -RedirectStandardOutput "$Folder\$($j[0]).log" -RedirectStandardError "$Folder\$($j[0]).err"; $null=$p.Handle; $p }
$ps | Wait-Process -Timeout 500
for($i=0;$i -lt $jobs.Count;$i++){ "$($jobs[$i][0]) exit $($ps[$i].ExitCode)"; if($ps[$i].ExitCode){Get-Content "$Folder\$($jobs[$i][0]).err" -Tail 12} }
& $py -X utf8 "$Folder\compare.py" "$Folder\state_before.json" "$Folder\state_after.json"
& $py -X utf8 "$Folder\compare_trace.py"
if($Extra){Get-Content "$Folder\check.log" -Encoding utf8 | Where-Object { $_ -match '^CHECK' }}