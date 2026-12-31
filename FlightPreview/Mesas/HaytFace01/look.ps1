# Small test pictures. .\look.ps1 -file work\bald_a1.blend -name a1 -shots head_front,head_left,head_side -size 520x620 -samples 40
param([string]$file,[string]$name,[string[]]$shots=('h0','h40','h90'),[string]$size='520x620',[int]$samples=40,[int]$cols=3,[int]$width=520)
$b='C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'; $n=$PSScriptRoot; $o="$n\work\look_$name"
if(Get-Process blender -ErrorAction SilentlyContinue){ 'NOTE another Blender is running' }
& $b -b --factory-startup (Resolve-Path $file).Path --python-exit-code 1 --python "$n\shots.py" -- $o ($shots -join ",") $samples $size 2>$null | Select-String '^SHOT|^Error|Traceback'
$p=@($shots | ForEach-Object { "$o\$_.png=" })
& "$n\sheet.ps1" "$n\work\s_$name.jpg" $cols $width @p


