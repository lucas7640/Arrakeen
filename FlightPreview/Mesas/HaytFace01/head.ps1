# One round of the new head: body with the new face -> figure pieces -> onto the approved Hayt without hair. Nothing in Cast162 is written.
# .\head.ps1 -tag a1
param([string]$tag)
$b='C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'; $n=$PSScriptRoot; $w="$n\work"; $c=(Resolve-Path "$n\..\Cast162").Path
if(Test-Path "$w\bald_$tag.blend"){ "tag $tag exists already"; exit 1 }
$env:HAYT_REF='1.3209055226198159'
if(-not (Test-Path "$w\none.blend")){ & $b -b --factory-startup --python-expr "import bpy; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; bpy.ops.wm.save_as_mainfile(filepath=r'$w\none.blend')" | Out-Null }
if(-not (Test-Path "$w\fig_old.blend")){ & $b -b --factory-startup "$w\body_old.blend" --python-exit-code 1 --python "$n\finish.py" -- "$w\none.blend" none "$w\fig_old.blend" Hayt_old | Select-String 'FINISH|EYE|Error|Traceback|line ' }
& $b -b --factory-startup --python-exit-code 1 --python "$n\body.py" -- "$w\body_$tag.blend" Hayt_mix | Select-String '^BODY|missing|Error|Traceback|line '
& $b -b --factory-startup "$w\body_$tag.blend" --python-exit-code 1 --python "$n\finish.py" -- "$w\none.blend" none "$w\fig_$tag.blend" Hayt_mix | Select-String 'FINISH|EYE|Error|Traceback|line '
& $b -b --factory-startup "$c\Hayt_162_white02.blend" --python-exit-code 1 --python "$n\fit.py" -- "$w\fig_old.blend" "$w\fig_$tag.blend" "$w\bald_$tag.blend" | Select-String 'CONTROL|MARK|HEAD|height|EYES|FIT|Error|Traceback|line '

